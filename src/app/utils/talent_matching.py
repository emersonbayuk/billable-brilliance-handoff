# utils/talent_matching.py - Core talent matching functionality

import logging
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd

from .databricks_client import (
    get_vector_search_client, 
    get_workspace_client, 
    get_warehouse_id,
    VECTOR_SEARCH_CONFIG,
    TABLE_CONFIG
)

# Configure logging
logger = logging.getLogger(__name__)

def get_rfp_list() -> Tuple[bool, List[Dict[str, Any]], str]:
    """
    Get list of available RFPs from Databricks
    
    Returns:
        Tuple of (success, data, error_message)
    """
    try:
        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()
        
        if not workspace_client:
            return False, [], "Workspace client not available"
        
        if not warehouse_id:
            return False, [], "SQL Warehouse ID not configured"
        
        # SQL query to get RFP list
        rfp_query = f"""
        SELECT
            RFP_ID,
            client_name,
            project_title,
            primary_industry
        FROM {TABLE_CONFIG['rfp_extract_structured']}
        ORDER BY RFP_ID
        """
        
        # Execute the query
        response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=rfp_query,
            wait_timeout="30s"
        )
        
        # Process results
        if response.result and response.result.data_array:
            columns = ['RFP_ID', 'client_name', 'project_title', 'primary_industry']
            results = response.result.data_array
            
            rfp_list = []
            for row in results:
                rfp_dict = dict(zip(columns, row))
                rfp_list.append(rfp_dict)
            
            logger.info(f"✅ Successfully loaded {len(rfp_list)} RFPs")
            return True, rfp_list, ""
        else:
            return False, [], "No RFP data found in the table"
            
    except Exception as e:
        error_msg = f"Error loading RFP list: {str(e)}"
        logger.error(error_msg)
        return False, [], error_msg

def get_project_details(rfp_id: int) -> Tuple[bool, Dict[str, Any], str]:
    """
    Get detailed information for a specific RFP
    
    Args:
        rfp_id: The RFP ID to get details for
        
    Returns:
        Tuple of (success, project_info, error_message)
    """
    try:
        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()
        
        if not workspace_client or not warehouse_id:
            return False, {}, "Databricks clients not available"
        
        # SQL query to get project details
        project_query = f"""
        SELECT 
            RFP_ID,
            client_name,
            project_title,
            primary_industry,
            required_skills,
            required_skills_embed
        FROM {TABLE_CONFIG['rfp_extract_structured']}
        WHERE RFP_ID = {rfp_id}
        """
        
        # Execute the query
        response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=project_query,
            wait_timeout="30s"
        )
        
        # Process results
        if response.result and response.result.data_array and len(response.result.data_array) > 0:
            result_row = response.result.data_array[0]
            project_info = {
                'rfp_id': result_row[0],
                'client_name': result_row[1],
                'project_title': result_row[2],
                'primary_industry': result_row[3],
                'required_skills': result_row[4],
                'skills_text': result_row[5]
            }
            
            return True, project_info, ""
        else:
            return False, {}, f"No project found with RFP ID: {rfp_id}"
            
    except Exception as e:
        error_msg = f"Error loading project details: {str(e)}"
        logger.error(error_msg)
        return False, {}, error_msg

def calculate_match_grade(score: float, all_scores: List[float]) -> str:
    """
    Convert similarity score to letter grade based on relative ranking
    
    Args:
        score: The similarity score for this candidate
        all_scores: All similarity scores for ranking
        
    Returns:
        Letter grade (A+, A, B+, B, C+, C, D+, D, F)
    """
    if not all_scores:
        return 'F'
    
    # Find percentile rank
    sorted_scores = sorted(all_scores, reverse=True)
    try:
        rank = sorted_scores.index(score) + 1
        percentile = (len(sorted_scores) - rank + 1) / len(sorted_scores)
        
        # Assign grades based on percentile
        if percentile >= 0.9:      # Top 10%
            return 'A+'
        elif percentile >= 0.8:    # Top 20%
            return 'A'
        elif percentile >= 0.7:    # Top 30%
            return 'B+'
        elif percentile >= 0.6:    # Top 40%
            return 'B'
        elif percentile >= 0.5:    # Top 50%
            return 'C+'
        elif percentile >= 0.4:    # Top 60%
            return 'C'
        elif percentile >= 0.3:    # Top 70%
            return 'D+'
        elif percentile >= 0.2:    # Top 80%
            return 'D'
        else:                      # Bottom 20%
            return 'F'
    except ValueError:
        return 'F'

def find_talent_matches(rfp_id: int, num_candidates: int = 15,
                       project_budget: Optional[float] = None,
                       project_duration: Optional[int] = None,
                       target_margin: Optional[float] = None,
                       optimization_mode: str = 'balanced') -> Tuple[bool, List[Dict[str, Any]], Dict[str, Any], str]:
    """
    Find talent matches for a given RFP using vector similarity search
    
    Args:
        rfp_id: The RFP ID to match against
        num_candidates: Number of top candidates to return
        budget_target: Future use - budget constraint
        margin_target: Future use - margin target
        
    Returns:
        Tuple of (success, results_list, project_info, error_message)
    """
    try:
        # Get project details first
        success, project_info, error = get_project_details(rfp_id)
        if not success:
            return False, [], {}, error
        
        vs_client = get_vector_search_client()
        if not vs_client:
            return False, [], project_info, "Vector Search client not available"
        
        skills_text = project_info.get('skills_text', '')
        if not skills_text:
            return False, [], project_info, "No skills text found for this project"
        
        # Configuration for Vector Search
        endpoint_name = VECTOR_SEARCH_CONFIG['endpoint_name']
        employees_index = VECTOR_SEARCH_CONFIG['employees_index']
        
        # Get the employee index
        try:
            employee_index = vs_client.get_index(
                endpoint_name=endpoint_name,
                index_name=employees_index
            )
        except Exception as index_error:
            error_msg = f"Failed to get vector search index: {index_error}"
            logger.error(error_msg)
            return False, [], project_info, error_msg
        
        # Perform similarity search
        try:
            search_results = employee_index.similarity_search(
                query_text=skills_text,
                columns=["employee_id", "full_name", "position", "service_line", "region", "skills", "hourly_rate", "profit_margin"],
                num_results=num_candidates
            )
        except Exception as search_error:
            error_msg = f"Vector search failed: {search_error}"
            logger.error(error_msg)
            return False, [], project_info, error_msg
        
        # Process search results
        results_data = search_results.get('result', {}).get('data_array', [])
        
        if not results_data:
            return True, [], project_info, "No matching employees found"
        
        # Extract similarity scores for grade calculation
        similarity_scores = []
        for row in results_data:
            if isinstance(row, (list, tuple)) and len(row) >= 9:
                similarity_scores.append(float(row[8]))  # Score is now at index 8
            elif isinstance(row, dict):
                similarity_scores.append(float(row.get('_9', row.get('score', 0))))
        
        # Process results into structured format
        processed_results = []
        for row in results_data:
            try:
                if isinstance(row, (list, tuple)) and len(row) >= 9:
                    similarity_score = float(row[8])  # Score is now at index 8
                    processed_row = {
                        'match_grade': calculate_match_grade(similarity_score, similarity_scores),
                        'match_score': similarity_score,
                        'raw_score': similarity_score,
                        'employee_id': int(float(row[0])),
                        'full_name': row[1],
                        'position': row[2],
                        'service_line': row[3],
                        'region': row[4],
                        'skills': row[5],
                        'hourly_rate': float(row[6]) if row[6] else 0,
                        'profit_margin': float(row[7]) if row[7] else 25.0
                    }
                    processed_results.append(processed_row)
                elif isinstance(row, dict):
                    # Handle dictionary format if needed
                    similarity_score = float(row.get('_9', row.get('score', 0)))
                    processed_row = {
                        'match_grade': calculate_match_grade(similarity_score, similarity_scores),
                        'match_score': similarity_score,
                        'raw_score': similarity_score,
                        'employee_id': int(float(row.get('_1', row.get('employee_id', 0)))),
                        'full_name': row.get('_2', row.get('full_name', '')),
                        'position': row.get('_3', row.get('position', '')),
                        'service_line': row.get('_4', row.get('service_line', '')),
                        'region': row.get('_5', row.get('region', '')),
                        'skills': row.get('_6', row.get('skills', '')),
                        'hourly_rate': float(row.get('_7', 0)) if row.get('_7') else 0,
                        'profit_margin': float(row.get('_8', 25.0)) if row.get('_8') else 25.0
                    }
                    processed_results.append(processed_row)
            except Exception as row_error:
                logger.warning(f"Error processing result row: {row_error}")
                continue
        
        # Apply budget calculations if budget is provided. If duration is
        # unspecified, fall back to the UI placeholder default (12 weeks) so that
        # budget_fit is still populated for downstream optimizers.
        if project_budget:
            effective_duration = project_duration if project_duration else 12

            for candidate in processed_results:
                hourly_rate = candidate.get('hourly_rate', 0)
                profit_margin_pct = candidate.get('profit_margin', 25.0)

                # Calculate costs and revenue
                weekly_cost = hourly_rate * 40  # 40 hours/week
                total_cost = weekly_cost * effective_duration

                # Revenue = Cost / (1 - margin%)
                revenue_multiplier = 1 / (1 - profit_margin_pct/100) if profit_margin_pct < 100 else 2.0
                weekly_revenue = hourly_rate * 40 * revenue_multiplier
                total_revenue = weekly_revenue * effective_duration
                total_profit = total_revenue - total_cost

                candidate.update({
                    'weekly_cost': round(weekly_cost, 2),
                    'total_cost': round(total_cost, 2),
                    'weekly_revenue': round(weekly_revenue, 2),
                    'total_revenue': round(total_revenue, 2),
                    'total_profit': round(total_profit, 2),
                    'budget_percentage': round((total_revenue / project_budget) * 100, 1) if project_budget > 0 else 0,
                    'budget_fit': 'Within Budget' if total_revenue <= project_budget else 'Over Budget',
                    'cost_efficiency': round(candidate['match_score'] / (total_cost / 1000), 3) if total_cost > 0 else 0
                })

                # Margin analysis
                if target_margin:
                    if profit_margin_pct >= target_margin:
                        candidate['margin_fit'] = 'Above Target'
                    elif profit_margin_pct >= target_margin * 0.9:
                        candidate['margin_fit'] = 'At Target'
                    else:
                        candidate['margin_fit'] = 'Below Target'
                else:
                    candidate['margin_fit'] = 'No Target Set'

        # Apply optimization mode
        if optimization_mode == 'margin':
            final_results = _optimize_by_margin(processed_results, num_candidates, target_margin)
        else:  # skills (default)
            final_results = _optimize_by_skills(processed_results, num_candidates, project_budget, target_margin)

        # Add final metadata
        for i, candidate in enumerate(final_results):
            candidate['final_rank'] = i + 1
            candidate['optimization_mode'] = optimization_mode

        logger.info(f"✅ Found {len(final_results)} optimized candidates for RFP {rfp_id} using {optimization_mode} mode")
        return True, final_results, project_info, ""
        
    except Exception as e:
        error_msg = f"Error in talent matching: {str(e)}"
        logger.error(error_msg)
        return False, [], {}, error_msg

def format_skills_for_display(skills) -> List[str]:
    """
    Format skills data for consistent display

    Args:
        skills: Skills data (could be string, list, or JSON)

    Returns:
        List of skill strings
    """
    if not skills:
        return []

    # Handle different skill formats
    if isinstance(skills, list):
        return [str(skill).strip() for skill in skills if skill]
    elif isinstance(skills, str):
        try:
            # Try to parse as JSON if it looks like a list
            if skills.startswith('[') and skills.endswith(']'):
                import json
                parsed_skills = json.loads(skills)
                return [str(skill).strip() for skill in parsed_skills if skill]
            else:
                # Split by comma if it's a comma-separated string
                return [skill.strip() for skill in skills.split(',') if skill.strip()]
        except:
            # If parsing fails, return as single item
            return [skills.strip()]
    else:
        return [str(skills)]

# ===========================
# OPTIMIZATION FUNCTIONS
# ===========================

def _optimize_by_skills(candidates: List[Dict], num_candidates: int,
                        project_budget: Optional[float], target_margin: Optional[float]) -> List[Dict]:
    """Skills Priority: rank purely by skills match score.

    Budget and margin information is still computed and attached to each
    candidate (budget_fit, margin_fit, total_revenue, etc.) for display, but
    does not influence ordering in this mode. Users who want budget-aware
    ordering should choose the Margin First mode.
    """
    candidates.sort(key=lambda x: x['match_score'], reverse=True)
    return candidates[:num_candidates]

def _optimize_by_budget(candidates: List[Dict], num_candidates: int,
                        project_budget: Optional[float], project_duration: Optional[int]) -> List[Dict]:
    """Budget Priority: Filter by budget first, then rank by cost efficiency"""
    if not project_budget:
        # No budget constraint, fall back to skills
        candidates.sort(key=lambda x: x['match_score'], reverse=True)
        return candidates[:num_candidates]

    # Hard budget filtering
    within_budget = [c for c in candidates if c.get('total_revenue', 0) <= project_budget]
    over_budget = [c for c in candidates if c.get('total_revenue', 0) > project_budget]

    # Sort within budget by cost efficiency (skills per dollar)
    within_budget.sort(key=lambda x: x.get('cost_efficiency', 0), reverse=True)

    # Sort over budget by how close to budget + skills
    over_budget.sort(key=lambda x: (
        x['match_score'] * 0.7 -
        ((x.get('total_revenue', 0) / project_budget - 1) * 0.3 if project_budget > 0 else 0)
    ), reverse=True)

    # Prioritize within budget
    result = within_budget[:num_candidates]
    if len(result) < num_candidates:
        result.extend(over_budget[:num_candidates - len(result)])

    return result

def _optimize_by_margin(candidates: List[Dict], num_candidates: int,
                        target_margin: Optional[float]) -> List[Dict]:
    """Margin Priority: Focus on profit margin targets first, then skills"""
    if not target_margin:
        target_margin = 35.0  # Default target

    # Separate candidates by margin performance
    above_target = [c for c in candidates if c.get('profit_margin', 0) >= target_margin]
    at_target = [c for c in candidates if target_margin * 0.9 <= c.get('profit_margin', 0) < target_margin]
    below_target = [c for c in candidates if c.get('profit_margin', 0) < target_margin * 0.9]

    # Sort each group by skills
    above_target.sort(key=lambda x: x['match_score'], reverse=True)
    at_target.sort(key=lambda x: x['match_score'], reverse=True)
    below_target.sort(key=lambda x: x['match_score'], reverse=True)

    # Combine with margin priority
    result = []
    result.extend(above_target[:num_candidates])
    if len(result) < num_candidates:
        result.extend(at_target[:num_candidates - len(result)])
    if len(result) < num_candidates:
        result.extend(below_target[:num_candidates - len(result)])

    return result

def _optimize_balanced(candidates: List[Dict], num_candidates: int,
                       project_budget: Optional[float], target_margin: Optional[float]) -> List[Dict]:
    """Balanced: Weight all factors equally in optimization score"""
    for candidate in candidates:
        skills_score = candidate['match_score']  # 0-1 scale

        # Budget score
        if project_budget and candidate.get('total_revenue'):
            budget_ratio = candidate['total_revenue'] / project_budget
            budget_score = max(0, 2 - budget_ratio) if budget_ratio <= 2 else 0
        else:
            budget_score = 0.5  # Neutral

        # Margin score
        if target_margin:
            margin_ratio = candidate.get('profit_margin', 0) / target_margin
            margin_score = min(margin_ratio, 1.5) / 1.5  # Cap at 1.5x target
        else:
            margin_score = candidate.get('profit_margin', 25) / 50

        # Weighted combination
        candidate['optimization_score'] = (
            skills_score * 0.4 +      # 40% skills match
            budget_score * 0.3 +      # 30% budget efficiency
            margin_score * 0.3        # 30% margin performance
        )

    # Sort by optimization score
    candidates.sort(key=lambda x: x.get('optimization_score', 0), reverse=True)
    return candidates[:num_candidates]