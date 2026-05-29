// static/js/review-team.js - Team Review Page Functionality

let currentTeamMembers = [];
let currentReservationId = null;

document.addEventListener('DOMContentLoaded', function() {
    loadTeamData();
    setupEventListeners();
});

function setupEventListeners() {
    const reserveBtn = document.getElementById('reserve-btn');
    if (reserveBtn) {
        reserveBtn.addEventListener('click', handleReserveTeam);
    }

    const closeModalBtn = document.getElementById('close-modal-btn');
    if (closeModalBtn) {
        closeModalBtn.addEventListener('click', closeSuccessModal);
    }

    const learnMoreBtn = document.getElementById('learn-more-btn');
    if (learnMoreBtn) {
        learnMoreBtn.addEventListener('click', handleLearnMore);
    }
}

function loadTeamData() {
    const teamDataStr = sessionStorage.getItem('selectedTeam');

    if (!teamDataStr) {
        showNotification('No team selected. Please go back and select candidates.', 'warning');
        setTimeout(() => {
            window.location.href = '/talent-matching';
        }, 2000);
        return;
    }

    const teamMembers = JSON.parse(teamDataStr);

    if (teamMembers.length === 0) {
        showNotification('No team members found.', 'warning');
        setTimeout(() => {
            window.location.href = '/talent-matching';
        }, 2000);
        return;
    }

    currentTeamMembers = teamMembers;
    calculateAndDisplayStats(teamMembers);
}

function calculateAndDisplayStats(teamMembers) {
    // Calculate average margin
    const margins = teamMembers.map(m => m.profit_margin || 0);
    const avgMargin = margins.reduce((a, b) => a + b, 0) / margins.length;
    document.getElementById('avg-margin').textContent = `${avgMargin.toFixed(1)}%`;

    // Calculate costs (40 hours/week)
    const hourlyRates = teamMembers.map(m => m.hourly_rate || 0);
    const weeklyCost = hourlyRates.reduce((sum, rate) => sum + (rate * 40), 0);
    const cost12Weeks = weeklyCost * 12;
    const cost24Weeks = weeklyCost * 24;

    document.getElementById('cost-12-weeks').textContent = `$${cost12Weeks.toLocaleString()}`;
    document.getElementById('cost-24-weeks').textContent = `$${cost24Weeks.toLocaleString()}`;
    document.getElementById('team-size').textContent = teamMembers.length;

    // Position breakdown
    const positions = {};
    teamMembers.forEach(member => {
        const pos = member.position || 'Unknown';
        positions[pos] = (positions[pos] || 0) + 1;
    });
    displayBreakdown('positions-breakdown', positions);

    // Region breakdown
    const regions = {};
    teamMembers.forEach(member => {
        const region = member.region || 'Unknown';
        regions[region] = (regions[region] || 0) + 1;
    });
    displayBreakdown('regions-breakdown', regions);

    // Skills breakdown (top 10)
    const skillsCount = {};
    teamMembers.forEach(member => {
        let skills = member.skills || [];

        // Handle different skill formats
        if (typeof skills === 'string') {
            try {
                skills = JSON.parse(skills);
            } catch (e) {
                skills = skills.split(',').map(s => s.trim());
            }
        }

        if (Array.isArray(skills)) {
            skills.forEach(skill => {
                const skillName = skill.trim();
                if (skillName) {
                    skillsCount[skillName] = (skillsCount[skillName] || 0) + 1;
                }
            });
        }
    });

    // Get top 10 skills
    const topSkills = Object.entries(skillsCount)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 10)
        .reduce((obj, [key, value]) => {
            obj[key] = value;
            return obj;
        }, {});
    displayBreakdown('skills-breakdown', topSkills);

    // Service lines breakdown
    const serviceLines = {};
    teamMembers.forEach(member => {
        const service = member.service_line || 'Unknown';
        serviceLines[service] = (serviceLines[service] || 0) + 1;
    });
    displayBreakdown('service-lines-breakdown', serviceLines);

    // Populate team members table
    displayTeamMembers(teamMembers);
}

function displayBreakdown(elementId, data) {
    const container = document.getElementById(elementId);
    container.innerHTML = '';

    const sortedData = Object.entries(data).sort((a, b) => b[1] - a[1]);

    if (sortedData.length === 0) {
        container.innerHTML = '<p style="color: var(--db-accent-gray);">No data available</p>';
        return;
    }

    sortedData.forEach(([label, count]) => {
        const item = document.createElement('div');
        item.className = 'breakdown-item';
        item.innerHTML = `
            <span class="breakdown-label">${label}</span>
            <span class="breakdown-value">${count}</span>
        `;
        container.appendChild(item);
    });
}

function displayTeamMembers(teamMembers) {
    const tbody = document.getElementById('team-members-body');
    tbody.innerHTML = '';

    teamMembers.forEach(member => {
        const row = document.createElement('tr');
        const hourlyRate = member.hourly_rate ? `$${member.hourly_rate}` : 'N/A';
        const margin = member.profit_margin ? `${member.profit_margin}%` : 'N/A';

        row.innerHTML = `
            <td><strong>${member.full_name}</strong></td>
            <td>${member.position}</td>
            <td>${member.service_line}</td>
            <td>
                <span class="region-badge region-${member.region.toLowerCase()}">
                    ${member.region}
                </span>
            </td>
            <td>${hourlyRate}</td>
            <td>${margin}</td>
            <td>
                <span class="grade-badge ${getGradeBadgeClass(member.match_grade)}">
                    ${member.match_grade}
                </span>
            </td>
        `;
        tbody.appendChild(row);
    });
}

async function handleReserveTeam() {
    if (currentTeamMembers.length === 0) {
        showNotification('No team members to reserve', 'warning');
        return;
    }

    const reserveBtn = document.getElementById('reserve-btn');
    reserveBtn.disabled = true;
    reserveBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Reserving...';

    try {
        const response = await apiCall('/reserve-team', {
            method: 'POST',
            body: JSON.stringify({
                team_members: currentTeamMembers
            })
        });

        if (response.status === 'success') {
            showSuccessModal(response.reservation_id, response.count);
        } else {
            throw new Error(response.message || 'Reservation failed');
        }
    } catch (error) {
        console.error('Reservation error:', error);
        showNotification('Failed to reserve resources. Please try again.', 'error');
        reserveBtn.disabled = false;
        reserveBtn.innerHTML = '<i class="fas fa-check-circle"></i> Reserve Resources';
    }
}

function showSuccessModal(reservationId, count) {
    currentReservationId = reservationId;
    document.getElementById('reserved-count').textContent = count;
    document.getElementById('reservation-id').textContent = reservationId;
    document.getElementById('success-modal').classList.add('show');

    // Re-enable button
    const reserveBtn = document.getElementById('reserve-btn');
    reserveBtn.disabled = false;
    reserveBtn.innerHTML = '<i class="fas fa-check-circle"></i> Reserve Resources';
}

function closeSuccessModal() {
    document.getElementById('success-modal').classList.remove('show');

    // Redirect to talent matching page after closing
    setTimeout(() => {
        window.location.href = '/talent-matching';
    }, 300);
}

function handleLearnMore() {
    // Store reservation data for Genie chat
    const genieData = {
        reservation_id: currentReservationId,
        team_members: currentTeamMembers
    };
    sessionStorage.setItem('genieReservation', JSON.stringify(genieData));

    // Navigate to Genie chat page
    window.location.href = '/genie-chat';
}

console.log('Review team JavaScript loaded successfully');