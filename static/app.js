// app.js - Frontend JavaScript for RAG Chatbot with Speech-to-Text and Text-to-Speech

// Configuration
const API_BASE_URL = '';
const SPEECH_RECOGNITION = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;
let isListening = false;
let sessionId = 'session_' + Date.now();

// Elements
const messagesContainer = document.getElementById('messagesContainer');
const messageInput = document.getElementById('messageInput');
const chatForm = document.getElementById('chatForm');
const micButton = document.getElementById('micButton');
const retrieveButton = document.getElementById('retrieveButton');
const fileInput = document.getElementById('fileInput');
const clearHistoryBtn = document.getElementById('clearHistoryBtn');
const statusMessage = document.getElementById('statusMessage');
const loadingSpinner = document.getElementById('loadingSpinner');
const appStatus = document.getElementById('appStatus');
const enableTTSCheckbox = document.getElementById('enableTTS');
const autoPlayCheckbox = document.getElementById('autoPlay');
const speedModeCheckbox = document.getElementById('speedMode');
const audioPlayer = document.getElementById('audioPlayer');
const retrievalInfo = document.getElementById('retrievalInfo');
const retrievalList = document.getElementById('retrievalList');
const chatHistoryPanel = document.getElementById('chatHistoryPanel');
const documentsList = document.getElementById('documentsList');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeSpeechRecognition();
    setupEventListeners();
    checkAppStatus();
});

// ==================== Speech Recognition ====================
function initializeSpeechRecognition() {
    if (!SPEECH_RECOGNITION) {
        console.warn('Speech Recognition API not supported');
        micButton.disabled = true;
        return;
    }

    recognition = new SPEECH_RECOGNITION();
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
        isListening = true;
        micButton.classList.add('active', 'listening');
        showStatus('🎤 Listening...', 'info');
    };

    recognition.onresult = (event) => {
        let transcript = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript;
        }
        messageInput.value = transcript;
        if (event.results[event.results.length - 1].isFinal) {
            isListening = false;
            micButton.classList.remove('active', 'listening');
        }
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        showStatus('🎤 Error: ' + event.error, 'error');
        isListening = false;
        micButton.classList.remove('active', 'listening');
    };

    recognition.onend = () => {
        isListening = false;
        micButton.classList.remove('active', 'listening');
    };
}

// ==================== Event Listeners ====================
function setupEventListeners() {
    // Chat form
    chatForm.addEventListener('submit', (e) => {
        e.preventDefault();
        sendMessage();
    });

    // Mic button
    micButton.addEventListener('click', () => {
        if (!recognition) {
            showStatus('🎤 Speech Recognition not supported', 'error');
            return;
        }
        if (isListening) {
            recognition.stop();
        } else {
            messageInput.value = '';
            recognition.start();
        }
    });

    // Retrieve button
    retrieveButton.addEventListener('click', showRetrievalContext);

    // File upload
    fileInput.addEventListener('change', handleFileUpload);

    // Clear history
    clearHistoryBtn.addEventListener('click', clearChatHistory);

    // Auto-expand textarea
    messageInput.addEventListener('input', () => {
        messageInput.style.height = 'auto';
        messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
    });
}

// ==================== Chat Functions ====================
function sendMessage() {
    const message = messageInput.value.trim();
    if (!message) return;

    // Add user message to UI
    addMessage(message, 'user');
    messageInput.value = '';
    messageInput.style.height = 'auto';

    // Show loading
    showLoading(true);

    // Send to backend
    fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            message: message,
            session_id: sessionId,
            include_tts: enableTTSCheckbox.checked
        })
    })
        .then(response => {
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return response.json();
        })
        .then(data => {
            showLoading(false);
            
            // Add assistant response
            const responseDiv = addMessage(data.response, 'assistant', data.sources);
            
            // Play audio if available
            if (data.audio && enableTTSCheckbox.checked) {
                playAudio(data.audio, responseDiv);
            }

            // Update chat history panel
            updateChatHistoryPanel();
            
            showStatus('✅ Message processed', 'success');
        })
        .catch(error => {
            showLoading(false);
            console.error('Chat error:', error);
            showStatus('❌ Error: ' + error.message, 'error');
        });
}

function addMessage(text, sender, sources = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message message-${sender}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    // Text content
    const textP = document.createElement('p');
    textP.className = 'message-text';
    textP.textContent = text;
    contentDiv.appendChild(textP);

    // Sources (if assistant message)
    if (sender === 'assistant' && sources && sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'message-sources';
        sourcesDiv.innerHTML = '<strong>📚 Sources:</strong>';
        sources.forEach((source, idx) => {
            const sourceP = document.createElement('div');
            sourceP.className = 'message-source';
            sourceP.textContent = `${idx + 1}. ${source.source}: "${source.text}"`;
            sourcesDiv.appendChild(sourceP);
        });
        contentDiv.appendChild(sourcesDiv);
    }

    messageDiv.appendChild(contentDiv);
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    
    return messageDiv;
}

function playAudio(audioBase64, messageDiv) {
    try {
        const audioDiv = document.createElement('div');
        audioDiv.className = 'message-audio';
        
        const playBtn = document.createElement('button');
        playBtn.type = 'button';
        playBtn.textContent = '🔊 Play Audio';
        
        playBtn.addEventListener('click', () => {
            const audio = new Audio('data:audio/mp3;base64,' + audioBase64);
            audio.play().catch(e => console.error('Playback error:', e));
        });
        
        audioDiv.appendChild(playBtn);
        messageDiv.querySelector('.message-content').appendChild(audioDiv);

        // Auto-play if enabled
        if (autoPlayCheckbox.checked) {
            const audio = new Audio('data:audio/mp3;base64,' + audioBase64);
            audio.play().catch(e => console.error('Auto-play error:', e));
        }
    } catch (error) {
        console.error('Audio playback error:', error);
    }
}

// ==================== Retrieval Functions ====================
function showRetrievalContext() {
    const message = messageInput.value.trim();
    if (!message) {
        showStatus('❌ Enter a query first', 'error');
        return;
    }

    showLoading(true);
    showStatus('🔍 Retrieving context (fast mode)...', 'info');

    // For faster retrieval, disable reranking in the retrieve endpoint
    fetch(`${API_BASE_URL}/api/retrieve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
            query: message, 
            top_k: 5,
            use_rerank: false  // Disable reranking for faster retrieval
        })
    })
        .then(response => response.json())
        .then(data => {
            showLoading(false);
            displayRetrievalResults(data.results);
        })
        .catch(error => {
            showLoading(false);
            showStatus('❌ Retrieval error: ' + error.message, 'error');
        });
}

function displayRetrievalResults(results) {
    retrievalList.innerHTML = '';
    
    results.forEach((result, idx) => {
        const itemDiv = document.createElement('div');
        itemDiv.className = 'retrieval-item';
        
        const sourceDiv = document.createElement('div');
        sourceDiv.className = 'retrieval-item-source';
        sourceDiv.textContent = `${idx + 1}. ${result.source} (${result.kind})`;
        
        const textDiv = document.createElement('div');
        textDiv.className = 'retrieval-item-text';
        textDiv.textContent = result.text;
        
        itemDiv.appendChild(sourceDiv);
        itemDiv.appendChild(textDiv);
        retrievalList.appendChild(itemDiv);
    });

    retrievalInfo.style.display = 'block';
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        document.getElementById('closeRetrievalBtn').addEventListener('click', () => {
            retrievalInfo.style.display = 'none';
        });
    }, 100);
}

// ==================== File Upload ====================
function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    showLoading(true);
    showStatus('📤 Uploading and indexing document...', 'info');

    fetch(`${API_BASE_URL}/api/upload-doc`, {
        method: 'POST',
        body: formData
    })
        .then(response => response.json())
        .then(data => {
            showLoading(false);
            if (data.success) {
                showStatus('✅ ' + data.message, 'success');
                fileInput.value = '';
                updateDocumentsList();
            } else {
                showStatus('❌ ' + (data.error || 'Upload failed'), 'error');
            }
        })
        .catch(error => {
            showLoading(false);
            showStatus('❌ Upload error: ' + error.message, 'error');
        });
}

// ==================== History Functions ====================
function updateChatHistoryPanel() {
    fetch(`${API_BASE_URL}/api/history`)
        .then(response => response.json())
        .then(data => {
            const history = data.history;
            chatHistoryPanel.innerHTML = '';
            
            if (history.length === 0) {
                chatHistoryPanel.innerHTML = '<p class="placeholder">No messages yet</p>';
                return;
            }

            history.forEach((msg, idx) => {
                const histItem = document.createElement('div');
                histItem.className = 'history-item';
                histItem.title = msg.user;
                histItem.textContent = `Q${idx + 1}: ${msg.user.substring(0, 30)}...`;
                histItem.addEventListener('click', () => {
                    messageInput.value = msg.user;
                    messageInput.focus();
                });
                chatHistoryPanel.appendChild(histItem);
            });
        })
        .catch(error => console.error('History fetch error:', error));
}

function clearChatHistory() {
    if (!confirm('Clear all chat history?')) return;

    fetch(`${API_BASE_URL}/api/clear-history`, { method: 'POST' })
        .then(response => response.json())
        .then(() => {
            chatHistoryPanel.innerHTML = '<p class="placeholder">No messages yet</p>';
            showStatus('✅ History cleared', 'success');
        })
        .catch(error => showStatus('❌ Error: ' + error.message, 'error'));
}

// ==================== UI Functions ====================
function showStatus(message, type = 'info') {
    statusMessage.textContent = message;
    statusMessage.className = `status-message ${type}`;
    
    if (type !== 'error') {
        setTimeout(() => {
            statusMessage.className = 'status-message';
        }, 4000);
    }
}

function showLoading(show) {
    loadingSpinner.style.display = show ? 'block' : 'none';
}

function checkAppStatus() {
    fetch(`${API_BASE_URL}/api/status`)
        .then(response => response.json())
        .then(data => {
            if (data.status === 'ready') {
                appStatus.textContent = `✅ Ready • ${data.documents_uploaded} docs`;
                updateDocumentsList();
                updateChatHistoryPanel();
            }
        })
        .catch(error => {
            console.error('Status check error:', error);
            appStatus.textContent = '❌ Error connecting to server';
        });
}

function updateDocumentsList() {
    // This would require a new API endpoint to list documents
    // For now, we'll just update the count
    fetch(`${API_BASE_URL}/api/status`)
        .then(response => response.json())
        .then(data => {
            if (data.documents_uploaded > 0) {
                documentsList.innerHTML = `<p class="placeholder">${data.documents_uploaded} document(s) uploaded</p>`;
            }
        })
        .catch(error => console.error('Docs list error:', error));
}

// Auto-refresh status and history periodically
setInterval(checkAppStatus, 30000);
setInterval(updateChatHistoryPanel, 30000);
