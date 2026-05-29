// static/js/talent-matching.js - Complete Talent Matching Page Functionality

// ===========================
// GLOBAL STATE
// ===========================
let currentResults = [];
let currentProjectInfo = {};
let searchCharts = {};
let selectedCandidates = [];

// ===========================
// PAGE INITIALIZATION
// ===========================
document.addEventListener('DOMContentLoaded', function() {
    initializeTalentMatchingPage();
});

function initializeTalentMatchingPage() {
    console.log('Initializing talent matching page...');
    
    // Load initial data
    loadRFPList();
    
    // Set up event listeners
    setupEventListeners();
    
    // Initialize form state
    updateSearchButtonState();
    
    console.log('Talent matching page initialized');
}

// ===========================
// EVENT LISTENERS
// ===========================
function setupEventListeners() {
    // RFP selection change
    const rfpSelect = document.getElementById('rfp-select');
    if (rfpSelect) {
        rfpSelect.addEventListener('change', handleRFPSelection);
    }
    
    // Number of candidates slider
    const numCandidatesSlider = document.getElementById('num-candidates');
    if (numCandidatesSlider) {
        numCandidatesSlider.addEventListener('input', handleSliderChange);
    }
    
    // Search button
    const searchBtn = document.getElementById('search-btn');
    if (searchBtn) {
        searchBtn.addEventListener('click', handleSearch);
    }
    
    // Tab navigation
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(button => {
        button.addEventListener('click', handleTabChange);
    });

    // Review Team button
    const reviewTeamBtn = document.getElementById('review-team-btn');
    if (reviewTeamBtn) {
        reviewTeamBtn.addEventListener('click', handleReviewTeam);
    }
}

// ===========================
// DATA LOADING
// ===========================
async function loadRFPList() {
    const rfpSelect = document.getElementById('rfp-select');
    
    try {
        rfpSelect.innerHTML = '<option value="">Loading projects...</option>';
        
        const response = await apiCall('/rfps');
        
        if (response.status === 'success') {
            populateRFPDropdown(response.data);
            showNotification(`Successfully loaded ${response.count} RFPs`, 'success');
        } else {
            throw new Error('Failed to load RFPs');
        }
    } catch (error) {
        console.error('Error loading RFPs:', error);
        rfpSelect.innerHTML = '<option value="">Error loading projects</option>';
        showNotification('Failed to load projects. Please refresh the page.', 'error');
    }
}

function populateRFPDropdown(rfps) {
    const rfpSelect = document.getElementById('rfp-select');
    
    // Clear existing options
    rfpSelect.innerHTML = '<option value="">Select a project...</option>';
    
    // Add RFP options
    rfps.forEach(rfp => {
        const option = document.createElement('option');
        option.value = rfp.RFP_ID;
        option.textContent = `RFP ${rfp.RFP_ID}: ${rfp.client_name} - ${rfp.project_title}`;
        rfpSelect.appendChild(option);
    });
    
    updateSearchButtonState();
}

// ===========================
// EVENT HANDLERS
// ===========================
function handleRFPSelection(event) {
    const selectedRFP = event.target.value;
    console.log('RFP selected:', selectedRFP);
    
    updateSearchButtonState();
    
    if (selectedRFP) {
        // Load project details if needed
        loadProjectDetails(selectedRFP);
    }
}

function handleSliderChange(event) {
    const value = event.target.value;
    const valueDisplay = event.target.parentNode.querySelector('.range-value');
    if (valueDisplay) {
        valueDisplay.textContent = value;
    }
}

async function handleSearch() {
    const rfpId = document.getElementById('rfp-select').value;
    const numCandidates = document.getElementById('num-candidates').value;
    
    if (!rfpId) {
        showNotification('Please select a project first', 'warning');
        return;
    }
    
    try {
        // Show loading state
        showSearchLoading();
        
        // Prepare search parameters with budget optimization
        const searchParams = {
            rfp_id: parseInt(rfpId),
            num_candidates: parseInt(numCandidates),
            project_budget: document.getElementById('project-budget')?.value || null,
            project_duration: document.getElementById('project-duration')?.value || null,
            target_margin: document.getElementById('target-margin')?.value || null,
            optimization_mode: document.getElementById('optimization-mode')?.value || 'skills'
        };
        
        console.log('🔍 Searching with params:', searchParams);
        
        // Make API call
        const response = await apiCall('/search', {
            method: 'POST',
            body: JSON.stringify(searchParams)
        });
        
        if (response.status === 'success') {
            currentResults = response.data;
            currentProjectInfo = response.project_info || {};
            
            // Display results
            displaySearchResults(response);
            showNotification(`Found ${response.count} matching candidates`, 'success');
        } else {
            throw new Error(response.message || 'Search failed');
        }
        
    } catch (error) {
        console.error('Search error:', error);
        showNotification('Search failed. Please try again.', 'error');
        showWelcomeState();
    }
}

function handleTabChange(event) {
    const targetTab = event.target.closest('.tab-btn').dataset.tab;
    
    // Update active tab
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.closest('.tab-btn').classList.add('active');
    
    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    
    const targetContent = document.getElementById(`${targetTab}-tab`);
    if (targetContent) {
        targetContent.classList.add('active');
        
        // Load tab-specific content
        if (targetTab === 'analytics') {
            loadAnalyticsTab();
        }
    }
}

// ===========================
// SEARCH RESULTS DISPLAY
// ===========================
function showSearchLoading() {
    document.getElementById('welcome-state').style.display = 'none';
    document.getElementById('results-content').style.display = 'none';
    document.getElementById('loading-state').style.display = 'flex';
    
    // Disable search button
    const searchBtn = document.getElementById('search-btn');
    searchBtn.disabled = true;
    searchBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Searching...';
}

function showWelcomeState() {
    document.getElementById('loading-state').style.display = 'none';
    document.getElementById('results-content').style.display = 'none';
    document.getElementById('welcome-state').style.display = 'flex';
    
    // Re-enable search button
    updateSearchButtonState();
}

function displaySearchResults(response) {
    // Hide loading and welcome states
    document.getElementById('loading-state').style.display = 'none';
    document.getElementById('welcome-state').style.display = 'none';
    document.getElementById('results-content').style.display = 'block';
    
    // Update project overview
    updateProjectOverview(response);
    
    // Populate results table
    populateResultsTable(response.data);
    
    // Re-enable search button
    updateSearchButtonState();
}

function updateProjectOverview(response) {
    const projectInfo = response.project_info || {};
    
    document.getElementById('project-title').textContent = 
        projectInfo.project_title || `Project Results for RFP ${response.rfp_id}`;
    document.getElementById('client-name').textContent = 
        projectInfo.client_name || 'Unknown Client';
    document.getElementById('industry').textContent = 
        projectInfo.primary_industry || 'Unknown Industry';
    document.getElementById('candidates-count').textContent = response.count || 0;
}

function populateResultsTable(results) {
    const tableBody = document.getElementById('results-table-body');
    const tableCount = document.getElementById('table-count');
    
    // Clear existing rows
    tableBody.innerHTML = '';
    
    if (!results || results.length === 0) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="10" style="text-align: center; padding: 2rem; color: #6a717f;">
                    No matching candidates found
                </td>
            </tr>
        `;
        tableCount.textContent = '0 candidates';
        return;
    }
    
    // Populate table rows
    results.forEach((candidate, index) => {
        const row = document.createElement('tr');
        const hourlyRate = candidate.hourly_rate ? `$${candidate.hourly_rate}` : 'N/A';
        const margin = candidate.profit_margin ? `${candidate.profit_margin}%` : 'N/A';
        const isSelected = selectedCandidates.some(c => c.employee_id === candidate.employee_id);

        row.innerHTML = `
            <td>
                <input type="checkbox" class="candidate-checkbox" data-index="${index}" ${isSelected ? 'checked' : ''}>
            </td>
            <td>
                <span class="grade-badge ${getGradeBadgeClass(candidate.match_grade)}">
                    ${candidate.match_grade}
                </span>
            </td>
            <td>${candidate.employee_id}</td>
            <td><strong>${candidate.full_name}</strong></td>
            <td>${candidate.position}</td>
            <td>${candidate.service_line}</td>
            <td>
                <span class="region-badge region-${candidate.region.toLowerCase()}">
                    ${candidate.region}
                </span>
            </td>
            <td>${hourlyRate}</td>
            <td>${margin}</td>
            <td>
                <div class="skills-container">
                    ${formatSkillsDisplay(candidate.skills)}
                </div>
            </td>
        `;

        if (isSelected) {
            row.classList.add('selected-row');
        }

        row.dataset.employeeId = candidate.employee_id;
        tableBody.appendChild(row);
    });
    
    // Update count
    tableCount.textContent = `${results.length} candidates`;

    // Add checkbox event listeners
    document.querySelectorAll('.candidate-checkbox').forEach(checkbox => {
        checkbox.addEventListener('change', handleCandidateSelection);
    });

    // Update selection UI
    updateSelectionUI();
}

function formatSkillsDisplay(skills) {
    if (!skills) return '';
    
    // Handle both array and string formats
    let skillsArray = skills;
    if (typeof skills === 'string') {
        try {
            skillsArray = JSON.parse(skills);
        } catch (e) {
            skillsArray = skills.split(',').map(s => s.trim());
        }
    }
    
    if (Array.isArray(skillsArray)) {
        return skillsArray.map(skill => 
            `<span class="skill-tag">${skill.trim()}</span>`
        ).join('');
    }
    
    return skills.toString();
}

// ===========================
// CANDIDATE SELECTION
// ===========================
function handleCandidateSelection(event) {
    const checkbox = event.target;
    const index = parseInt(checkbox.dataset.index);
    const candidate = currentResults[index];
    const row = checkbox.closest('tr');

    if (checkbox.checked) {
        // Add to selected candidates if not already there
        if (!selectedCandidates.some(c => c.employee_id === candidate.employee_id)) {
            selectedCandidates.push(candidate);
        }
        row.classList.add('selected-row');
    } else {
        // Remove from selected candidates
        selectedCandidates = selectedCandidates.filter(c => c.employee_id !== candidate.employee_id);
        row.classList.remove('selected-row');
    }

    updateSelectionUI();
}

function updateSelectionUI() {
    const selectedCount = selectedCandidates.length;
    const selectedCountElement = document.getElementById('selected-count');
    const selectedNumberElement = document.getElementById('selected-number');
    const reviewTeamBtn = document.getElementById('review-team-btn');

    if (selectedCount > 0) {
        selectedCountElement.style.display = 'inline';
        selectedNumberElement.textContent = selectedCount;
        reviewTeamBtn.style.display = 'inline-block';
    } else {
        selectedCountElement.style.display = 'none';
        reviewTeamBtn.style.display = 'none';
    }
}

function handleReviewTeam() {
    if (selectedCandidates.length === 0) {
        showNotification('Please select at least one candidate', 'warning');
        return;
    }

    // Store selected candidates in sessionStorage to pass to review page
    sessionStorage.setItem('selectedTeam', JSON.stringify(selectedCandidates));

    // Navigate to review team page
    window.location.href = '/review-team';
}

// ===========================
// ANALYTICS TAB
// ===========================
function loadAnalyticsTab() {
    if (!currentResults || currentResults.length === 0) {
        document.getElementById('analytics-summary').innerHTML = 
            '<p>No data available for analytics. Please run a search first.</p>';
        return;
    }
    
    // Create charts if Chart.js is available
    if (typeof Chart !== 'undefined') {
        createGradeDistributionChart();
        createRegionDistributionChart();
        createServiceLineChart();
    }
    
    // Update summary statistics
    updateAnalyticsSummary();
}

function createGradeDistributionChart() {
    const ctx = document.getElementById('grade-chart');
    if (!ctx) return;
    
    // Destroy existing chart
    if (searchCharts.gradeChart) {
        searchCharts.gradeChart.destroy();
    }
    
    // Count grades
    const gradeCounts = {};
    currentResults.forEach(candidate => {
        const grade = candidate.match_grade;
        gradeCounts[grade] = (gradeCounts[grade] || 0) + 1;
    });
    
    // Sort grades
    const sortedGrades = Object.keys(gradeCounts).sort();
    const data = sortedGrades.map(grade => gradeCounts[grade]);
    const colors = sortedGrades.map(grade => getGradeColor(grade));
    
    searchCharts.gradeChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: sortedGrades,
            datasets: [{
                data: data,
                backgroundColor: colors,
                borderWidth: 2,
                borderColor: '#e5e7eb'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

function createRegionDistributionChart() {
    const ctx = document.getElementById('region-chart');
    if (!ctx) return;
    
    // Destroy existing chart
    if (searchCharts.regionChart) {
        searchCharts.regionChart.destroy();
    }
    
    // Count regions
    const regionCounts = {};
    currentResults.forEach(candidate => {
        const region = candidate.region;
        regionCounts[region] = (regionCounts[region] || 0) + 1;
    });
    
    const regions = Object.keys(regionCounts);
    const data = regions.map(region => regionCounts[region]);
    
    // Better color palette for visibility
    const colors = [
        '#2fa26c',  // db-accent-primary
        '#3c83f5',  // db-accent-blue  
        '#f97415',  // db-accent-green
        '#6a26d8',  // db-accent-orange
        '#ee4343',  // db-accent-teal
        '#3c83f5'   // db-accent-red
    ];
    
    searchCharts.regionChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: regions,
            datasets: [{
                data: data,
                backgroundColor: colors.slice(0, regions.length),
                borderWidth: 2,
                borderColor: '#e5e7eb'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#14171e'  // White text for legend
                    }
                }
            }
        }
    });
}

function createServiceLineChart() {
    const ctx = document.getElementById('service-chart');
    if (!ctx) return;
    
    // Destroy existing chart
    if (searchCharts.serviceChart) {
        searchCharts.serviceChart.destroy();
    }
    
    // Count service lines
    const serviceCounts = {};
    currentResults.forEach(candidate => {
        const service = candidate.service_line;
        serviceCounts[service] = (serviceCounts[service] || 0) + 1;
    });
    
    const services = Object.keys(serviceCounts);
    const data = services.map(service => serviceCounts[service]);
    
    searchCharts.serviceChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: services,
            datasets: [{
                label: 'Number of Candidates',
                data: data,
                backgroundColor: '#ee4343',  // db-accent-teal
                borderColor: '#14171e',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    ticks: {
                        color: '#14171e'  // White text for x-axis labels
                    }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1,
                        color: '#14171e'  // White text for y-axis labels
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

function updateAnalyticsSummary() {
    const summaryContainer = document.getElementById('analytics-summary');
    
    if (!currentResults || currentResults.length === 0) {
        summaryContainer.innerHTML = '<p>No data available</p>';
        return;
    }
    
    // Calculate statistics
    const aGrades = currentResults.filter(c => c.match_grade.startsWith('A')).length;
    const uniqueRegions = [...new Set(currentResults.map(c => c.region))].length;
    const uniqueServices = [...new Set(currentResults.map(c => c.service_line))].length;
    const mostCommonGrade = getMostCommonValue(currentResults.map(c => c.match_grade));
    
    summaryContainer.innerHTML = `
        <div class="summary-list">
            <div class="summary-item-text">A-Level Candidates: ${aGrades}</div>
            <div class="summary-item-text">Most Common Grade: ${mostCommonGrade}</div>
            <div class="summary-item-text">Regions Represented: ${uniqueRegions}</div>
            <div class="summary-item-text">Service Lines: ${uniqueServices}</div>
        </div>
    `;
}

// ===========================
// EXPORT FUNCTIONS
// ===========================
function exportCSV() {
    if (!currentResults || currentResults.length === 0) {
        showNotification('No data to export', 'warning');
        return;
    }
    
    const filename = `talent_matches_rfp_${document.getElementById('rfp-select').value}`;
    exportToCSV(currentResults, filename);
}

function exportJSON() {
    if (!currentResults || currentResults.length === 0) {
        showNotification('No data to export', 'warning');
        return;
    }
    
    const filename = `talent_matches_rfp_${document.getElementById('rfp-select').value}`;
    exportToJSON(currentResults, filename);
}

function exportReport() {
    if (!currentResults || currentResults.length === 0) {
        showNotification('No data to export', 'warning');
        return;
    }
    
    const rfpId = document.getElementById('rfp-select').value;
    const selectedOption = document.getElementById('rfp-select').selectedOptions[0];
    const projectTitle = selectedOption ? selectedOption.textContent : `RFP ${rfpId}`;
    
    const reportContent = `
# Talent Matching Report

**Project:** ${projectTitle}
**Date:** ${new Date().toLocaleString()}
**Total Candidates:** ${currentResults.length}

## Summary Statistics
- A-Level Candidates: ${currentResults.filter(c => c.match_grade.startsWith('A')).length}
- Most Common Grade: ${getMostCommonValue(currentResults.map(c => c.match_grade))}
- Regions: ${[...new Set(currentResults.map(c => c.region))].join(', ')}

## Top 5 Candidates
${currentResults.slice(0, 5).map((c, i) => `
${i + 1}. ${c.full_name} (${c.match_grade})
   - Position: ${c.position}
   - Service Line: ${c.service_line}
   - Region: ${c.region}
   - Raw Score: ${c.raw_score.toFixed(6)}
`).join('')}

Generated by Billable Brilliance System
    `.trim();
    
    downloadFile(reportContent, `talent_report_rfp_${rfpId}.txt`, 'text/plain');
}

// ===========================
// UTILITY FUNCTIONS
// ===========================
function updateSearchButtonState() {
    const searchBtn = document.getElementById('search-btn');
    const rfpSelect = document.getElementById('rfp-select');
    
    if (searchBtn && rfpSelect) {
        const hasSelection = rfpSelect.value !== '';
        searchBtn.disabled = !hasSelection;
        searchBtn.innerHTML = '<i class="fas fa-search"></i> Find Matches';
    }
}

async function loadProjectDetails(rfpId) {
    try {
        const response = await apiCall(`/project-details/${rfpId}`);
        if (response.status === 'success') {
            currentProjectInfo = response.data;
        }
    } catch (error) {
        console.error('Error loading project details:', error);
    }
}

function getMostCommonValue(array) {
    const counts = {};
    array.forEach(item => {
        counts[item] = (counts[item] || 0) + 1;
    });
    
    return Object.keys(counts).reduce((a, b) => 
        counts[a] > counts[b] ? a : b
    );
}

console.log('Talent matching JavaScript loaded successfully');