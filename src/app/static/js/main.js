// static/js/main.js - Core JavaScript functionality

// ===========================
// GLOBAL UTILITIES
// ===========================

// API base configuration
const API_BASE = '/api';

// Utility function for making API calls
async function apiCall(endpoint, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    const config = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, config);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        throw error;
    }
}

// Show notification messages
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    const iconMap = {
        'success': 'fa-circle-check',
        'error': 'fa-circle-exclamation',
        'warning': 'fa-triangle-exclamation',
        'info': 'fa-circle-info'
    };
    const icon = iconMap[type] || iconMap['info'];

    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas ${icon}" style="font-size:1rem;opacity:0.9;flex-shrink:0;"></i>
            <span class="notification-message">${message}</span>
            <button class="notification-close" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Format numbers with commas
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Debounce function for search inputs
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ===========================
// NAVIGATION FUNCTIONALITY
// ===========================

// Smooth page transitions
function navigateToPage(url) {
    // Add loading state
    document.body.classList.add('page-loading');
    
    // Navigate after short delay for smooth transition
    setTimeout(() => {
        window.location.href = url;
    }, 150);
}

// Update active navigation link
function updateActiveNavLink() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });
}

// ===========================
// FORM ENHANCEMENTS
// ===========================

// Initialize range sliders with value display
function initializeRangeSliders() {
    const rangeInputs = document.querySelectorAll('.form-range');
    
    rangeInputs.forEach(input => {
        const valueDisplay = input.parentNode.querySelector('.range-value');
        
        if (valueDisplay) {
            // Update display on input
            input.addEventListener('input', function() {
                valueDisplay.textContent = this.value;
            });
            
            // Set initial value
            valueDisplay.textContent = input.value;
        }
    });
}

// Enhanced form validation
function validateForm(formElement) {
    const requiredFields = formElement.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('error');
            isValid = false;
        } else {
            field.classList.remove('error');
        }
    });
    
    return isValid;
}

// ===========================
// TABLE FUNCTIONALITY
// ===========================

// Generic table search functionality
function initializeTableSearch(tableId, searchInputId) {
    const searchInput = document.getElementById(searchInputId);
    const table = document.getElementById(tableId);
    
    if (!searchInput || !table) return;
    
    const searchFunction = debounce((searchTerm) => {
        const rows = table.querySelectorAll('tbody tr');
        const lowerSearchTerm = searchTerm.toLowerCase();
        
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            const shouldShow = text.includes(lowerSearchTerm);
            row.style.display = shouldShow ? '' : 'none';
        });
        
        // Update result count
        const visibleRows = table.querySelectorAll('tbody tr[style=""], tbody tr:not([style])');
        const countElement = document.getElementById('table-count');
        if (countElement) {
            countElement.textContent = `${visibleRows.length} candidates`;
        }
    }, 300);
    
    searchInput.addEventListener('input', (e) => {
        searchFunction(e.target.value);
    });
}

// Table sorting functionality
function initializeTableSorting(tableId) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    const headers = table.querySelectorAll('th[data-sortable]');
    
    headers.forEach(header => {
        header.style.cursor = 'pointer';
        header.addEventListener('click', () => {
            sortTable(table, header.cellIndex, header.dataset.type || 'string');
        });
    });
}

function sortTable(table, columnIndex, dataType) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    // Determine sort direction
    const currentDirection = table.dataset.sortDirection || 'asc';
    const newDirection = currentDirection === 'asc' ? 'desc' : 'asc';
    table.dataset.sortDirection = newDirection;
    
    // Sort rows
    rows.sort((a, b) => {
        const aValue = a.cells[columnIndex].textContent.trim();
        const bValue = b.cells[columnIndex].textContent.trim();
        
        let comparison = 0;
        
        if (dataType === 'number') {
            comparison = parseFloat(aValue) - parseFloat(bValue);
        } else {
            comparison = aValue.localeCompare(bValue);
        }
        
        return newDirection === 'asc' ? comparison : -comparison;
    });
    
    // Re-append sorted rows
    rows.forEach(row => tbody.appendChild(row));
}

// ===========================
// TAB FUNCTIONALITY
// ===========================

function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const targetTab = button.dataset.tab;
            
            // Update active button
            tabButtons.forEach(btn => btn.classList.remove('active'));
            button.classList.add('active');
            
            // Update active content
            tabContents.forEach(content => {
                content.classList.remove('active');
                if (content.id === `${targetTab}-tab`) {
                    content.classList.add('active');
                }
            });
        });
    });
}

// ===========================
// LOADING STATES
// ===========================

function showLoadingState(containerId) {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = `
            <div class="loading-state">
                <div class="spinner"></div>
                <p>Loading...</p>
            </div>
        `;
    }
}

function hideLoadingState(containerId) {
    const container = document.getElementById(containerId);
    if (container) {
        const loadingState = container.querySelector('.loading-state');
        if (loadingState) {
            loadingState.style.display = 'none';
        }
    }
}

// ===========================
// EXPORT FUNCTIONALITY
// ===========================

function exportToCSV(data, filename) {
    if (!data || data.length === 0) {
        showNotification('No data to export', 'warning');
        return;
    }
    
    // Convert data to CSV
    const headers = Object.keys(data[0]);
    const csvContent = [
        headers.join(','),
        ...data.map(row => 
            headers.map(header => {
                const value = row[header];
                // Escape commas and quotes
                if (typeof value === 'string' && (value.includes(',') || value.includes('"'))) {
                    return `"${value.replace(/"/g, '""')}"`;
                }
                return value;
            }).join(',')
        )
    ].join('\n');
    
    // Download file
    downloadFile(csvContent, `${filename}.csv`, 'text/csv');
}

function exportToJSON(data, filename) {
    if (!data || data.length === 0) {
        showNotification('No data to export', 'warning');
        return;
    }
    
    const jsonContent = JSON.stringify(data, null, 2);
    downloadFile(jsonContent, `${filename}.json`, 'application/json');
}

function downloadFile(content, filename, contentType) {
    const blob = new Blob([content], { type: contentType });
    const url = URL.createObjectURL(blob);
    
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    URL.revokeObjectURL(url);
    showNotification(`Downloaded ${filename}`, 'success');
}

// ===========================
// GRADE UTILITIES
// ===========================

function getGradeColor(grade) {
    const gradeColors = {
        'A+': '#166534', 'A': '#166534',
        'B+': '#854d0e', 'B': '#854d0e',
        'C+': '#78716c', 'C': '#78716c',
        'D+': '#9a3412', 'D': '#9a3412',
        'F': '#991b1b'
    };
    return gradeColors[grade] || '#6a717f';
}

function getGradeBadgeClass(grade) {
    if (grade.startsWith('A')) return 'grade-a';
    if (grade.startsWith('B')) return 'grade-b';
    if (grade.startsWith('C')) return 'grade-c';
    if (grade.startsWith('D')) return 'grade-d';
    return 'grade-f';
}

// ===========================
// ANIMATION UTILITIES
// ===========================

function animateValue(element, start, end, duration = 1000) {
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        const value = Math.floor(progress * (end - start) + start);
        element.textContent = formatNumber(value);
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    };
    window.requestAnimationFrame(step);
}

function fadeIn(element, duration = 300) {
    element.style.opacity = '0';
    element.style.display = 'block';
    
    let start = null;
    function animate(timestamp) {
        if (!start) start = timestamp;
        const progress = timestamp - start;
        const opacity = Math.min(progress / duration, 1);
        element.style.opacity = opacity;
        
        if (progress < duration) {
            requestAnimationFrame(animate);
        }
    }
    requestAnimationFrame(animate);
}

function fadeOut(element, duration = 300) {
    let start = null;
    function animate(timestamp) {
        if (!start) start = timestamp;
        const progress = timestamp - start;
        const opacity = Math.max(1 - (progress / duration), 0);
        element.style.opacity = opacity;
        
        if (progress < duration) {
            requestAnimationFrame(animate);
        } else {
            element.style.display = 'none';
        }
    }
    requestAnimationFrame(animate);
}

// ===========================
// ERROR HANDLING
// ===========================

function handleError(error, userMessage = 'An error occurred') {
    console.error('Error:', error);
    showNotification(userMessage, 'error');
}

// Global error handler
window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
    showNotification('Something went wrong. Please refresh the page.', 'error');
});

// ===========================
// INITIALIZATION
// ===========================

// Initialize everything when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Update active navigation
    updateActiveNavLink();
    
    // Initialize range sliders
    initializeRangeSliders();
    
    // Initialize tabs
    initializeTabs();
    
    // Initialize table functionality
    initializeTableSearch('results-table', 'table-search');
    initializeTableSorting('results-table');
    
    // Add smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
    
    // Add loading states to forms
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const submitButton = form.querySelector('button[type="submit"]');
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
            }
        });
    });
    
    console.log('Main JavaScript initialized successfully');
});

// ===========================
// NOTIFICATION STYLES (injected CSS)
// ===========================

// Add notification styles to head
const notificationStyles = `
<style>
.notification {
    position: fixed;
    top: 20px;
    right: 20px;
    z-index: 10000;
    max-width: 400px;
    padding: 1rem;
    border-radius: 8px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    animation: slideInRight 0.3s ease-out;
}

.notification-info {
    background: #3c83f5;
    color: white;
}

.notification-success {
    background: #2fa26c;
    color: white;
}

.notification-warning {
    background: #f97415;
    color: white;
}

.notification-error {
    background: #ee4343;
    color: white;
}

.notification-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
}

.notification-close {
    background: none;
    border: none;
    color: inherit;
    cursor: pointer;
    padding: 0.25rem;
    border-radius: 4px;
    transition: background-color 0.2s;
}

.notification-close:hover {
    background: rgba(255, 255, 255, 0.2);
}

@keyframes slideInRight {
    from {
        transform: translateX(100%);
        opacity: 0;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}

.page-loading {
    pointer-events: none;
    opacity: 0.8;
    transition: opacity 0.3s ease;
}

.form-control.error {
    border-color: #ee4343;
    box-shadow: 0 0 0 3px rgba(238, 67, 67, 0.1);
}
</style>
`;

document.head.insertAdjacentHTML('beforeend', notificationStyles);