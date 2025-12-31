/**
 * AI Customer Service Chatbot - Frontend Application
 * Handles chat functionality, API communication, and UI interactions
 */

// Configuration
const CONFIG = {
    API_URL: 'http://localhost:5000',
    SESSION_ID: generateSessionId(),
    SOUND_ENABLED: true,
    TYPING_DELAY: 500,  // ms before showing typing indicator
    MAX_MESSAGE_LENGTH: 1000
};

// DOM Elements
const elements = {
    chatMessages: document.getElementById('chatMessages'),
    messageInput: document.getElementById('messageInput'),
    sendBtn: document.getElementById('sendBtn'),
    clearChat: document.getElementById('clearChat'),
    themeToggle: document.getElementById('themeToggle'),
    soundToggle: document.getElementById('soundToggle'),
    typingIndicator: document.getElementById('typingIndicator'),
    toastContainer: document.getElementById('toastContainer'),
    quickBtns: document.querySelectorAll('.quick-btn'),
    sendSound: document.getElementById('sendSound'),
    receiveSound: document.getElementById('receiveSound')
};

// State
const state = {
    isLoading: false,
    messageCount: 0,
    hasGreeted: false
};

/**
 * Generate unique session ID
 */
function generateSessionId() {
    return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
}

/**
 * Format timestamp
 */
function formatTime(date = new Date()) {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

/**
 * Create message bubble HTML
 */
function createMessageHTML(content, isUser = false, meta = {}) {
    const avatar = isUser ? '👤' : '🤖';
    const intentBadge = meta.intent && !isUser ? 
        `<span class="intent-badge">
            <svg xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
            </svg>
            ${meta.intent}
        </span>` : '';

    return `
        <div class="message ${isUser ? 'user' : 'bot'}">
            <div class="message-avatar">${avatar}</div>
            <div class="message-content">
                <div class="message-text">${formatMessageContent(content)}</div>
                <div class="message-meta">
                    <span class="message-time">${formatTime()}</span>
                    ${intentBadge}
                </div>
            </div>
        </div>
    `;
}

/**
 * Format message content with markdown-like support
 */
function formatMessageContent(content) {
    // Convert **bold** to <strong>
    content = content.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Convert bullet points
    content = content.replace(/^• (.+)$/gm, '<span class="bullet">• $1</span>');
    
    // Convert newlines to <br>
    content = content.replace(/\n/g, '<br>');
    
    return content;
}

/**
 * Add message to chat
 */
function addMessage(content, isUser = false, meta = {}) {
    // Hide welcome message after first message
    const welcomeMessage = elements.chatMessages.querySelector('.welcome-message');
    if (welcomeMessage && state.messageCount === 0) {
        welcomeMessage.style.display = 'none';
    }
    
    const messageHTML = createMessageHTML(content, isUser, meta);
    elements.chatMessages.insertAdjacentHTML('beforeend', messageHTML);
    
    // Scroll to bottom
    scrollToBottom();
    
    state.messageCount++;
    
    // Play sound
    if (CONFIG.SOUND_ENABLED) {
        const sound = isUser ? elements.sendSound : elements.receiveSound;
        sound.currentTime = 0;
        sound.volume = 0.3;
        sound.play().catch(() => {}); // Ignore autoplay errors
    }
}

/**
 * Scroll chat to bottom
 */
function scrollToBottom() {
    elements.chatMessages.scrollTo({
        top: elements.chatMessages.scrollHeight,
        behavior: 'smooth'
    });
}

/**
 * Show/hide typing indicator
 */
function setTyping(isTyping) {
    elements.typingIndicator.classList.toggle('active', isTyping);
    if (isTyping) {
        scrollToBottom();
    }
}

/**
 * Send message to API
 */
async function sendMessage(message) {
    if (state.isLoading || !message.trim()) return;
    
    state.isLoading = true;
    
    // Add user message
    addMessage(message, true);
    
    // Clear input
    elements.messageInput.value = '';
    elements.messageInput.focus();
    
    // Show typing indicator after short delay
    setTimeout(() => {
        if (state.isLoading) {
            setTyping(true);
        }
    }, CONFIG.TYPING_DELAY);
    
    try {
        const response = await fetch(`${CONFIG.API_URL}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: message,
                session_id: CONFIG.SESSION_ID
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Hide typing indicator
        setTyping(false);
        
        // Add bot response
        addMessage(data.response, false, {
            intent: data.intent,
            confidence: data.confidence
        });
        
    } catch (error) {
        console.error('Error sending message:', error);
        setTyping(false);
        
        // Show error message
        addMessage("I'm having trouble connecting to the server. Please make sure the backend is running on http://localhost:5000", false);
        
        showToast('Connection error. Please try again.', 'error');
    }
    
    state.isLoading = false;
}

/**
 * Clear chat history
 */
async function clearChat() {
    try {
        await fetch(`${CONFIG.API_URL}/api/clear/${CONFIG.SESSION_ID}`, {
            method: 'POST'
        });
    } catch (error) {
        console.error('Error clearing chat:', error);
    }
    
    // Reset UI
    elements.chatMessages.innerHTML = `
        <div class="welcome-message">
            <div class="welcome-icon">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M20 2H4c-1.1 0-1.99.9-1.99 2L2 22l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-7 12h-2v-2h2v2zm0-4h-2V6h2v4z"/>
                </svg>
            </div>
            <h2>Welcome to AI Customer Support!</h2>
            <p>I'm here to help you 24/7. Ask me about:</p>
            <div class="quick-actions">
                <button class="quick-btn" data-message="Where is my order?">
                    <span class="quick-icon">📦</span>
                    Track Order
                </button>
                <button class="quick-btn" data-message="I want to return a product">
                    <span class="quick-icon">🔄</span>
                    Returns
                </button>
                <button class="quick-btn" data-message="What are your shipping options?">
                    <span class="quick-icon">🚚</span>
                    Shipping
                </button>
                <button class="quick-btn" data-message="I need help">
                    <span class="quick-icon">🤝</span>
                    Support
                </button>
            </div>
        </div>
    `;
    
    // Re-attach quick button listeners
    attachQuickButtonListeners();
    
    state.messageCount = 0;
    
    showToast('Chat cleared!', 'success');
}

/**
 * Toggle theme
 */
function toggleTheme() {
    const isDark = document.documentElement.getAttribute('data-theme') !== 'light';
    document.documentElement.setAttribute('data-theme', isDark ? 'light' : 'dark');
    localStorage.setItem('theme', isDark ? 'light' : 'dark');
}

/**
 * Toggle sound
 */
function toggleSound() {
    CONFIG.SOUND_ENABLED = !CONFIG.SOUND_ENABLED;
    elements.soundToggle.classList.toggle('sound-muted', !CONFIG.SOUND_ENABLED);
    localStorage.setItem('sound', CONFIG.SOUND_ENABLED);
    showToast(`Sound ${CONFIG.SOUND_ENABLED ? 'enabled' : 'disabled'}`, 'success');
}

/**
 * Show toast notification
 */
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    elements.toastContainer.appendChild(toast);
    
    // Remove after 3 seconds
    setTimeout(() => {
        toast.style.animation = 'toastSlide 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/**
 * Attach event listeners to quick buttons
 */
function attachQuickButtonListeners() {
    document.querySelectorAll('.quick-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const message = btn.getAttribute('data-message');
            if (message) {
                sendMessage(message);
            }
        });
    });
}

/**
 * Initialize app
 */
function init() {
    // Load saved preferences
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        document.documentElement.setAttribute('data-theme', savedTheme);
    }
    
    const savedSound = localStorage.getItem('sound');
    if (savedSound !== null) {
        CONFIG.SOUND_ENABLED = savedSound === 'true';
        elements.soundToggle.classList.toggle('sound-muted', !CONFIG.SOUND_ENABLED);
    }
    
    // Event Listeners
    elements.sendBtn.addEventListener('click', () => {
        sendMessage(elements.messageInput.value);
    });
    
    elements.messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage(elements.messageInput.value);
        }
    });
    
    elements.clearChat.addEventListener('click', clearChat);
    elements.themeToggle.addEventListener('click', toggleTheme);
    elements.soundToggle.addEventListener('click', toggleSound);
    
    attachQuickButtonListeners();
    
    // Focus input on load
    elements.messageInput.focus();
    
    console.log('🤖 AI Customer Service Chatbot initialized');
    console.log(`📡 Session ID: ${CONFIG.SESSION_ID}`);
    console.log(`🔗 API URL: ${CONFIG.API_URL}`);
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', init);
