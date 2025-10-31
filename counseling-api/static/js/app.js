// App State
const state = {
    messageCount: 0,
    contextCount: 0,
    isLoading: false
};

// DOM Elements
const elements = {
    userId: document.getElementById('userId'),
    sessionId: document.getElementById('sessionId'),
    messageInput: document.getElementById('messageInput'),
    sendButton: document.getElementById('sendButton'),
    sendButtonText: document.getElementById('sendButtonText'),
    sendButtonLoader: document.getElementById('sendButtonLoader'),
    chatMessages: document.getElementById('chatMessages'),
    clearChat: document.getElementById('clearChat'),
    messageCount: document.getElementById('messageCount'),
    contextCount: document.getElementById('contextCount'),
    apiStatus: document.getElementById('apiStatus')
};

// API Configuration
const API_BASE_URL = window.location.origin;

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    checkAPIStatus();
    setupEventListeners();
    loadChatHistory();
});

// Event Listeners
function setupEventListeners() {
    elements.sendButton.addEventListener('click', sendMessage);
    elements.messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    elements.clearChat.addEventListener('click', clearChat);
}

// Check API Status
async function checkAPIStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/health`);
        if (response.ok) {
            elements.apiStatus.textContent = '온라인';
            elements.apiStatus.className = 'status-value status-online';
        } else {
            throw new Error('API not responding');
        }
    } catch (error) {
        elements.apiStatus.textContent = '오프라인';
        elements.apiStatus.className = 'status-value status-offline';
        console.error('API Status Check Failed:', error);
    }
}

// Send Message
async function sendMessage() {
    const message = elements.messageInput.value.trim();
    const userId = elements.userId.value.trim();
    const sessionId = elements.sessionId.value.trim();

    // Validation
    if (!message) {
        alert('메시지를 입력해주세요.');
        return;
    }

    if (!userId || !sessionId) {
        alert('사용자 ID와 세션 ID를 입력해주세요.');
        return;
    }

    if (state.isLoading) {
        return;
    }

    // Set loading state
    setLoadingState(true);

    // Add user message to chat
    addMessage('user', message);
    elements.messageInput.value = '';

    try {
        // Call API
        const response = await fetch(`${API_BASE_URL}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                user_id: userId,
                session_id: sessionId,
                message: message
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'API 요청 실패');
        }

        const data = await response.json();

        // Add assistant message to chat
        addMessage('assistant', data.assistant_message);

        // Update stats
        state.contextCount = data.context_used;
        updateStats();

        // Save to localStorage
        saveChatHistory();

    } catch (error) {
        console.error('Send Message Error:', error);
        addMessage('assistant', `❌ 오류가 발생했습니다: ${error.message}\n\n서버가 실행 중인지 확인해주세요.`);
    } finally {
        setLoadingState(false);
    }
}

// Add Message to Chat
function addMessage(role, content) {
    // Remove welcome message if exists
    const welcomeMessage = elements.chatMessages.querySelector('.welcome-message');
    if (welcomeMessage) {
        welcomeMessage.remove();
    }

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const time = new Date().toLocaleTimeString('ko-KR', {
        hour: '2-digit',
        minute: '2-digit'
    });

    messageDiv.innerHTML = `
        <div class="message-header">${role === 'user' ? '나' : 'AI 상담사'}</div>
        <div class="message-content">${escapeHtml(content)}</div>
        <div class="message-time">${time}</div>
    `;

    elements.chatMessages.appendChild(messageDiv);
    elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;

    // Update message count
    state.messageCount++;
    updateStats();
}

// Set Loading State
function setLoadingState(loading) {
    state.isLoading = loading;
    elements.sendButton.disabled = loading;
    elements.messageInput.disabled = loading;

    if (loading) {
        elements.sendButtonText.style.display = 'none';
        elements.sendButtonLoader.style.display = 'block';
    } else {
        elements.sendButtonText.style.display = 'block';
        elements.sendButtonLoader.style.display = 'none';
    }
}

// Update Stats
function updateStats() {
    elements.messageCount.textContent = state.messageCount;
    elements.contextCount.textContent = state.contextCount;
}

// Clear Chat
function clearChat() {
    if (confirm('대화를 초기화하시겠습니까?')) {
        elements.chatMessages.innerHTML = `
            <div class="welcome-message">
                <h3>안녕하세요! 심리상담 AI입니다. 😊</h3>
                <p>편안한 마음으로 이야기를 나눠보세요.</p>
                <p class="note">※ 이것은 데모 버전입니다. 실제 심리상담이 필요한 경우 전문가와 상담하세요.</p>
            </div>
        `;
        state.messageCount = 0;
        state.contextCount = 0;
        updateStats();
        clearChatHistory();

        // Generate new session ID
        elements.sessionId.value = 'session' + Date.now();
    }
}

// Save Chat History to localStorage
function saveChatHistory() {
    const userId = elements.userId.value.trim();
    const sessionId = elements.sessionId.value.trim();
    const key = `chat_${userId}_${sessionId}`;

    const messages = Array.from(elements.chatMessages.querySelectorAll('.message')).map(msg => ({
        role: msg.classList.contains('user') ? 'user' : 'assistant',
        content: msg.querySelector('.message-content').textContent,
        time: msg.querySelector('.message-time').textContent
    }));

    localStorage.setItem(key, JSON.stringify({
        messages,
        stats: {
            messageCount: state.messageCount,
            contextCount: state.contextCount
        }
    }));
}

// Load Chat History from localStorage
function loadChatHistory() {
    const userId = elements.userId.value.trim();
    const sessionId = elements.sessionId.value.trim();
    const key = `chat_${userId}_${sessionId}`;

    const saved = localStorage.getItem(key);
    if (saved) {
        try {
            const data = JSON.parse(saved);

            // Clear welcome message
            elements.chatMessages.innerHTML = '';

            // Restore messages
            data.messages.forEach(msg => {
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${msg.role}`;
                messageDiv.innerHTML = `
                    <div class="message-header">${msg.role === 'user' ? '나' : 'AI 상담사'}</div>
                    <div class="message-content">${escapeHtml(msg.content)}</div>
                    <div class="message-time">${msg.time}</div>
                `;
                elements.chatMessages.appendChild(messageDiv);
            });

            // Restore stats
            state.messageCount = data.stats.messageCount || data.messages.length;
            state.contextCount = data.stats.contextCount || 0;
            updateStats();

            elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
        } catch (error) {
            console.error('Failed to load chat history:', error);
        }
    }
}

// Clear Chat History from localStorage
function clearChatHistory() {
    const userId = elements.userId.value.trim();
    const sessionId = elements.sessionId.value.trim();
    const key = `chat_${userId}_${sessionId}`;
    localStorage.removeItem(key);
}

// Utility: Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML.replace(/\n/g, '<br>');
}

// Auto-save on user/session change
elements.userId.addEventListener('change', () => {
    loadChatHistory();
});

elements.sessionId.addEventListener('change', () => {
    loadChatHistory();
});

// Check API status periodically
setInterval(checkAPIStatus, 30000); // Every 30 seconds
