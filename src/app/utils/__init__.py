# utils/__init__.py - Initialize the utils package

"""
Utils package for Billable Brilliance AI Talent Matching System

This package contains:
- databricks_client: Databricks connection and client management
- talent_matching: Core talent matching functionality using vector search
"""

from .databricks_client import (
    initialize_databricks,
    get_databricks_manager,
    get_vector_search_client,
    get_workspace_client,
    get_warehouse_id,
    test_databricks_connection,
    VECTOR_SEARCH_CONFIG,
    TABLE_CONFIG
)

from .talent_matching import (
    get_rfp_list,
    get_project_details,
    find_talent_matches,
    format_skills_for_display,
    calculate_match_grade
)

__all__ = [
    # Databricks client functions
    'initialize_databricks',
    'get_databricks_manager', 
    'get_vector_search_client',
    'get_workspace_client',
    'get_warehouse_id',
    'test_databricks_connection',
    'VECTOR_SEARCH_CONFIG',
    'TABLE_CONFIG',
    
    # Talent matching functions
    'get_rfp_list',
    'get_project_details',
    'find_talent_matches',
    'format_skills_for_display',
    'calculate_match_grade'
]