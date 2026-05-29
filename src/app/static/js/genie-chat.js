// static/js/genie-chat.js - Genie Chat Functionality

let reservationData = null;
let currentConversationId = null;
let isProcessing = false;

document.addEventListener('DOMContentLoaded', function() {
    loadReservationData();
    setupEventListeners();
});

function loadReservationData() {
    const dataStr = sessionStorage.getItem('genieReservation');

    if (!dataStr) {
        showNotification('No reservation data found. Redirecting...', 'warning');
        setTimeout(() => {
            window.location.href = '/talent-matching';
        }, 2000);
        return;
    }

    reservationData = JSON.parse(dataStr);

    // Display reservation ID
    document.getElementById('reservation-id-display').textContent = reservationData.reservation_id;

    // Display team members
    const teamList = document.getElementById('team-members-list');
    reservationData.team_members.forEach((member, index) => {
        const item = document.createElement('div');
        item.className = 'team-member-item';
        item.innerHTML = `${index + 1}. <strong>${member.full_name}</strong> - ${member.position}`;
        teamList.appendChild(item);
    });

    // Set suggested question
    const employeeNames = reservationData.team_members.map(m => m.full_name).join(', ');
    const suggestedQuestion = `Tell me about the backgrounds of the following employees: ${employeeNames}`;
    document.getElementById('suggested-question-text').textContent = suggestedQuestion;
}

function setupEventListeners() {
    const sendBtn = document.getElementById('send-btn');
    const chatInput = document.getElementById('chat-input');
    const suggestedBtn = document.getElementById('suggested-question-btn');

    if (sendBtn) sendBtn.addEventListener('click', handleSendMessage);
    if (chatInput) {
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !isProcessing) handleSendMessage();
        });
    }
    if (suggestedBtn) {
        suggestedBtn.addEventListener('click', () => {
            const question = document.getElementById('suggested-question-text').textContent;
            document.getElementById('chat-input').value = question;
            document.getElementById('chat-input').focus();
        });
    }
}

async function handleSendMessage() {
    const input = document.getElementById('chat-input');
    const question = input.value.trim();
    if (!question || isProcessing) return;

    input.value = '';
    isProcessing = true;
    updateControlsState(true);

    // Add user message
    addMessage(question, 'user');

    // Show thinking indicator
    showThinking(true);

    try {
        let messageId;

        if (!currentConversationId) {
            const startResponse = await apiCall('/genie/start-conversation', {
                method: 'POST',
                body: JSON.stringify({ question })
            });
            if (startResponse.status !== 'success') {
                throw new Error(startResponse.message || 'Failed to start conversation');
            }
            currentConversationId = startResponse.conversation_id;
            messageId = startResponse.message_id;
        } else {
            const sendResponse = await apiCall('/genie/send-message', {
                method: 'POST',
                body: JSON.stringify({ conversation_id: currentConversationId, question })
            });
            if (sendResponse.status !== 'success') {
                throw new Error(sendResponse.message || 'Failed to send message');
            }
            messageId = sendResponse.message_id;
        }

        // Poll for response
        let response = await pollForResponse(currentConversationId, messageId);

        // Auto-retry on error responses
        const isErrorResponse = response && (
            response.includes("couldn't extract") ||
            response.includes("didn't generate") ||
            response.includes("try rephrasing")
        );

        if (isErrorResponse) {
            const retryResponse = await apiCall('/genie/send-message', {
                method: 'POST',
                body: JSON.stringify({ conversation_id: currentConversationId, question })
            });
            if (retryResponse.status === 'success') {
                const retryResult = await pollForResponse(currentConversationId, retryResponse.message_id);
                if (retryResult && !retryResult.includes("couldn't extract") && !retryResult.includes("didn't generate")) {
                    response = retryResult;
                }
            }
        }

        // Hide thinking, show response
        showThinking(false);
        addMessage(response || 'I couldn\'t generate a response. Please try asking differently.', 'genie');

    } catch (error) {
        console.error('Error:', error);
        showThinking(false);
        addMessage(`Sorry, I encountered an error: ${error.message || 'Unknown error'}. Please try again.`, 'genie');
    } finally {
        isProcessing = false;
        updateControlsState(false);
    }
}

async function pollForResponse(conversationId, messageId, maxAttempts = 90) {
    for (let i = 0; i < maxAttempts; i++) {
        await new Promise(resolve => setTimeout(resolve, 2000));
        try {
            const statusResponse = await apiCall(`/genie/message-status/${conversationId}/${messageId}`);
            if (statusResponse.status === 'success') {
                if (statusResponse.message_status === 'COMPLETED') {
                    return statusResponse.content || 'I processed your question but couldn\'t generate a clear response.';
                } else if (statusResponse.message_status === 'FAILED') {
                    return 'I encountered an error. Please try again.';
                }
            }
        } catch (error) {
            console.error('Polling error:', error);
        }
    }
    return 'Response timed out. Please try a simpler question.';
}

function addMessage(content, type) {
    const container = document.getElementById('chat-messages');

    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${type}`;

    const icon = type === 'user' ? 'fa-user' : 'fa-robot';

    // Convert markdown-style formatting to HTML
    let formattedContent = content
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>')
        .replace(/^- /gm, '&bull; ');

    msgDiv.innerHTML = `
        <div class="message-icon"><i class="fas ${icon}"></i></div>
        <div class="message-content">${formattedContent}</div>
    `;

    container.appendChild(msgDiv);
    container.scrollTop = container.scrollHeight;
}

function showThinking(show) {
    const indicator = document.getElementById('thinking-indicator');
    if (indicator) {
        indicator.style.display = show ? 'flex' : 'none';
    }
}

function updateControlsState(disabled) {
    const sendBtn = document.getElementById('send-btn');
    const chatInput = document.getElementById('chat-input');
    const suggestedBtn = document.getElementById('suggested-question-btn');

    if (sendBtn) {
        sendBtn.disabled = disabled;
        sendBtn.innerHTML = disabled ? '<i class="fas fa-spinner fa-spin"></i>' : '<i class="fas fa-paper-plane"></i>';
    }
    if (chatInput) {
        chatInput.disabled = disabled;
        if (!disabled) chatInput.focus();
    }
    if (suggestedBtn) suggestedBtn.disabled = disabled;
}

console.log('Genie chat JavaScript loaded successfully');
