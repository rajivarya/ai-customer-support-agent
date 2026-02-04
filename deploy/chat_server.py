"""
Enhanced web server with chat UI for AI Customer Support Agent.
"""
from flask import Flask, request, jsonify, render_template_string
import os
import sys
from pathlib import Path
import traceback
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.main import CustomerSupportAgent
from src.models.email import IncomingEmail

app = Flask(__name__)

# Initialize the agent
try:
    agent = CustomerSupportAgent()
    print("✅ AI Customer Support Agent initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize agent: {e}")
    agent = None

# HTML template as string
CHAT_HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Customer Support Agent</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <style>
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .fade-in {
            animation: fadeIn 0.3s ease-out;
        }
        .typing-indicator {
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #6366f1;
            animation: typing 1.4s infinite;
        }
        .typing-indicator:nth-child(2) { animation-delay: 0.2s; }
        .typing-indicator:nth-child(3) { animation-delay: 0.4s; }
        @keyframes typing {
            0%, 60%, 100% { transform: translateY(0); }
            30% { transform: translateY(-10px); }
        }
        .message-bubble {
            max-width: 70%;
            word-wrap: break-word;
        }
        .scrollbar-thin::-webkit-scrollbar {
            width: 6px;
        }
        .scrollbar-thin::-webkit-scrollbar-track {
            background: #f1f5f9;
        }
        .scrollbar-thin::-webkit-scrollbar-thumb {
            background: #cbd5e1;
            border-radius: 3px;
        }
        .scrollbar-thin::-webkit-scrollbar-thumb:hover {
            background: #94a3b8;
        }
    </style>
</head>
<body class="bg-gray-50 h-screen flex">
    <!-- Sidebar -->
    <div class="w-80 bg-white border-r border-gray-200 flex flex-col">
        <!-- Header -->
        <div class="p-6 border-b border-gray-200">
            <div class="flex items-center space-x-3">
                <div class="w-10 h-10 bg-indigo-600 rounded-lg flex items-center justify-center">
                    <i data-lucide="headphones" class="w-6 h-6 text-white"></i>
                </div>
                <div>
                    <h1 class="text-lg font-semibold text-gray-900">AI Support Agent</h1>
                    <p class="text-sm text-gray-500">Powered by Gemini</p>
                </div>
            </div>
        </div>

        <!-- Status -->
        <div class="p-4 border-b border-gray-200">
            <div class="flex items-center space-x-2">
                <div class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span class="text-sm text-gray-600">Online</span>
                <span class="text-xs text-gray-400 ml-auto" id="responseTime">~413ms</span>
            </div>
        </div>

        <!-- Quick Actions -->
        <div class="p-4 border-b border-gray-200">
            <h3 class="text-sm font-medium text-gray-700 mb-3">Quick Actions</h3>
            <div class="space-y-2">
                <button onclick="sendQuickMessage('billing')" class="w-full text-left px-3 py-2 text-sm bg-gray-50 hover:bg-gray-100 rounded-lg transition-colors">
                    💳 Billing Question
                </button>
                <button onclick="sendQuickMessage('account')" class="w-full text-left px-3 py-2 text-sm bg-gray-50 hover:bg-gray-100 rounded-lg transition-colors">
                    🔐 Account Issue
                </button>
                <button onclick="sendQuickMessage('bug')" class="w-full text-left px-3 py-2 text-sm bg-gray-50 hover:bg-gray-100 rounded-lg transition-colors">
                    🐛 Bug Report
                </button>
                <button onclick="sendQuickMessage('feature')" class="w-full text-left px-3 py-2 text-sm bg-gray-50 hover:bg-gray-100 rounded-lg transition-colors">
                    💡 Feature Request
                </button>
                <button onclick="sendQuickMessage('urgent')" class="w-full text-left px-3 py-2 text-sm bg-red-50 hover:bg-red-100 text-red-700 rounded-lg transition-colors">
                    🚨 Urgent Issue
                </button>
            </div>
        </div>

        <!-- Info -->
        <div class="p-4 flex-1">
            <div class="bg-blue-50 rounded-lg p-4">
                <h3 class="text-sm font-medium text-blue-900 mb-2">About This Agent</h3>
                <p class="text-xs text-blue-700">
                    I'm an AI-powered customer support agent that can help with billing, account issues, bug reports, and more. I'll classify your request and provide appropriate assistance or escalate to human agents when needed.
                </p>
            </div>
        </div>
    </div>

    <!-- Main Chat Area -->
    <div class="flex-1 flex flex-col">
        <!-- Chat Header -->
        <div class="bg-white border-b border-gray-200 px-6 py-4">
            <div class="flex items-center justify-between">
                <div>
                    <h2 class="text-xl font-semibold text-gray-900">Customer Support Chat</h2>
                    <p class="text-sm text-gray-500">Get help with your questions and issues</p>
                </div>
                <button onclick="clearChat()" class="px-4 py-2 text-sm bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors flex items-center space-x-2">
                    <i data-lucide="trash-2" class="w-4 h-4"></i>
                    <span>Clear Chat</span>
                </button>
            </div>
        </div>

        <!-- Messages Container -->
        <div id="messagesContainer" class="flex-1 overflow-y-auto p-6 space-y-4 scrollbar-thin">
            <!-- Welcome Message -->
            <div class="flex items-start space-x-3 fade-in">
                <div class="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center flex-shrink-0">
                    <i data-lucide="bot" class="w-5 h-5 text-white"></i>
                </div>
                <div class="message-bubble bg-white rounded-lg shadow-sm p-4">
                    <p class="text-gray-800">
                        Hello! 👋 I'm your AI customer support agent. How can I help you today? You can ask me about billing, account issues, technical problems, or anything else related to our service.
                    </p>
                    <div class="mt-2 flex items-center space-x-4 text-xs text-gray-500">
                        <span>AI Agent</span>
                        <span>•</span>
                        <span>Just now</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- Input Area -->
        <div class="bg-white border-t border-gray-200 p-4">
            <form id="messageForm" class="flex items-end space-x-4">
                <div class="flex-1">
                    <div class="relative">
                        <textarea 
                            id="messageInput" 
                            rows="3" 
                            placeholder="Type your message here..."
                            class="w-full px-4 py-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                            onkeydown="handleKeyDown(event)"
                        ></textarea>
                        <div class="absolute bottom-2 right-2 text-xs text-gray-400">
                            <span id="charCount">0</span>/1000
                        </div>
                    </div>
                </div>
                <button 
                    type="submit" 
                    id="sendButton"
                    class="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors flex items-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    <i data-lucide="send" class="w-4 h-4"></i>
                    <span>Send</span>
                </button>
            </form>
        </div>
    </div>

    <script>
        // Initialize Lucide icons
        lucide.createIcons();

        // State management
        let isTyping = false;
        let messageHistory = [];

        // DOM elements
        const messagesContainer = document.getElementById('messagesContainer');
        const messageForm = document.getElementById('messageForm');
        const messageInput = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');
        const charCount = document.getElementById('charCount');
        const responseTime = document.getElementById('responseTime');

        // Character counter
        messageInput.addEventListener('input', () => {
            const length = messageInput.value.length;
            charCount.textContent = length;
            if (length > 1000) {
                messageInput.value = messageInput.value.substring(0, 1000);
                charCount.textContent = 1000;
            }
        });

        // Handle form submission
        messageForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            await sendMessage();
        });

        // Handle keyboard shortcuts
        function handleKeyDown(event) {
            if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                sendMessage();
            }
        }

        // Send message function
        async function sendMessage() {
            const message = messageInput.value.trim();
            if (!message || isTyping) return;

            // Add user message to chat
            addMessage(message, 'user');
            messageInput.value = '';
            charCount.textContent = '0';

            // Show typing indicator
            showTypingIndicator();

            try {
                const startTime = Date.now();
                
                // Send to API
                const response = await fetch('/process', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        subject: extractSubject(message),
                        body: message,
                        sender: 'chat-user@example.com'
                    })
                });

                const data = await response.json();
                const endTime = Date.now();
                const processingTime = endTime - startTime;

                // Update response time display
                responseTime.textContent = `~${processingTime}ms`;

                // Hide typing indicator
                hideTypingIndicator();

                // Add AI response
                if (data.success) {
                    addMessage(data.response.draft, 'ai', {
                        urgency: data.classification.urgency,
                        topic: data.classification.topic,
                        decision: data.decision.action,
                        confidence: data.classification.urgency_confidence
                    });
                } else {
                    addMessage("I apologize, but I encountered an error processing your request. Please try again or contact our human support team.", 'ai', { error: true });
                }

            } catch (error) {
                hideTypingIndicator();
                addMessage("I'm having trouble connecting to my systems. Please try again in a moment.", 'ai', { error: true });
                console.error('API Error:', error);
            }
        }

        // Extract subject from message
        function extractSubject(message) {
            const words = message.split(' ');
            return words.slice(0, 6).join(' ') + (words.length > 6 ? '...' : '');
        }

        // Add message to chat
        function addMessage(content, sender, metadata = {}) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `flex items-start space-x-3 fade-in ${sender === 'user' ? 'justify-end' : ''}`;

            if (sender === 'user') {
                messageDiv.innerHTML = `
                    <div class="message-bubble bg-indigo-600 text-white rounded-lg shadow-sm p-4">
                        <p class="text-white">${escapeHtml(content)}</p>
                        <div class="mt-2 flex items-center space-x-4 text-xs text-indigo-200">
                            <span>You</span>
                            <span>•</span>
                            <span>${new Date().toLocaleTimeString()}</span>
                        </div>
                    </div>
                    <div class="w-8 h-8 bg-gray-300 rounded-full flex items-center justify-center flex-shrink-0">
                        <i data-lucide="user" class="w-5 h-5 text-gray-600"></i>
                    </div>
                `;
            } else {
                let metadataHtml = '';
                if (metadata.urgency && metadata.topic) {
                    metadataHtml = `
                        <div class="mt-2 flex flex-wrap gap-2">
                            <span class="px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded">Urgency: ${metadata.urgency}</span>
                            <span class="px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded">Topic: ${metadata.topic}</span>
                            ${metadata.decision ? `<span class="px-2 py-1 text-xs bg-${metadata.decision === 'auto_reply' ? 'green' : 'orange'}-100 text-${metadata.decision === 'auto_reply' ? 'green' : 'orange'}-700 rounded">${metadata.decision === 'auto_reply' ? 'Auto Reply' : 'Escalated'}</span>` : ''}
                        </div>
                    `;
                }

                messageDiv.innerHTML = `
                    <div class="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center flex-shrink-0">
                        <i data-lucide="bot" class="w-5 h-5 text-white"></i>
                    </div>
                    <div class="message-bubble bg-white rounded-lg shadow-sm p-4">
                        <p class="text-gray-800">${escapeHtml(content)}</p>
                        ${metadataHtml}
                        <div class="mt-2 flex items-center space-x-4 text-xs text-gray-500">
                            <span>AI Agent</span>
                            <span>•</span>
                            <span>${new Date().toLocaleTimeString()}</span>
                        </div>
                    </div>
                `;
            }

            messagesContainer.appendChild(messageDiv);
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
            
            // Re-initialize icons for new elements
            lucide.createIcons();

            // Add to history
            messageHistory.push({ content, sender, metadata, timestamp: new Date() });
        }

        // Show typing indicator
        function showTypingIndicator() {
            isTyping = true;
            sendButton.disabled = true;

            const typingDiv = document.createElement('div');
            typingDiv.id = 'typingIndicator';
            typingDiv.className = 'flex items-start space-x-3 fade-in';
            typingDiv.innerHTML = `
                <div class="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center flex-shrink-0">
                    <i data-lucide="bot" class="w-5 h-5 text-white"></i>
                </div>
                <div class="bg-white rounded-lg shadow-sm p-4">
                    <div class="flex items-center space-x-2">
                        <div class="typing-indicator"></div>
                        <div class="typing-indicator"></div>
                        <div class="typing-indicator"></div>
                    </div>
                </div>
            `;

            messagesContainer.appendChild(typingDiv);
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
            lucide.createIcons();
        }

        // Hide typing indicator
        function hideTypingIndicator() {
            isTyping = false;
            sendButton.disabled = false;

            const typingIndicator = document.getElementById('typingIndicator');
            if (typingIndicator) {
                typingIndicator.remove();
            }
        }

        // Send quick message
        function sendQuickMessage(type) {
            const quickMessages = {
                billing: "I have a question about my bill and charges",
                account: "I need help with my account login or password",
                bug: "I found a bug in your system",
                feature: "I'd like to suggest a new feature",
                urgent: "URGENT: I need immediate help with a critical issue"
            };

            messageInput.value = quickMessages[type];
            sendMessage();
        }

        // Clear chat
        function clearChat() {
            if (confirm('Are you sure you want to clear the chat history?')) {
                messageHistory = [];
                messagesContainer.innerHTML = `
                    <div class="flex items-start space-x-3 fade-in">
                        <div class="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center flex-shrink-0">
                            <i data-lucide="bot" class="w-5 h-5 text-white"></i>
                        </div>
                        <div class="message-bubble bg-white rounded-lg shadow-sm p-4">
                            <p class="text-gray-800">
                                Chat cleared. How can I help you today?
                            </p>
                            <div class="mt-2 flex items-center space-x-4 text-xs text-gray-500">
                                <span>AI Agent</span>
                                <span>•</span>
                                <span>Just now</span>
                            </div>
                        </div>
                    </div>
                `;
                lucide.createIcons();
            }
        }

        // Escape HTML to prevent XSS
        function escapeHtml(text) {
            const map = {
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                '"': '&quot;',
                "'": '&#039;'
            };
            return text.replace(/[&<>"']/g, m => map[m]);
        }

        // Initialize
        document.addEventListener('DOMContentLoaded', () => {
            messageInput.focus();
        });
    </script>
</body>
</html>
"""

@app.route('/')
def chat_ui():
    """Serve the chat UI"""
    return CHAT_HTML_TEMPLATE

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    if agent is None:
        return jsonify({
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": "Agent not initialized"
        }), 503
    
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })

@app.route('/process', methods=['POST'])
def process_email():
    """Process an email through the AI support agent"""
    if agent is None:
        return jsonify({
            "error": "Service unavailable - agent not initialized"
        }), 503
    
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        required_fields = ['subject', 'body']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                "error": f"Missing required fields: {', '.join(missing_fields)}"
            }), 400
        
        # Create incoming email
        incoming_email = IncomingEmail(
            subject=data['subject'],
            body=data['body'],
            sender=data.get('sender', 'chat-user@example.com')
        )
        
        # Process the email
        result = agent.process_email(incoming_email)
        
        # Return the processed result
        return jsonify({
            "success": True,
            "email_id": result.email_id,
            "classification": {
                "urgency": result.urgency.value,
                "urgency_confidence": result.urgency_confidence,
                "topic": result.topic.value,
                "topic_confidence": result.topic_confidence
            },
            "response": {
                "draft": result.response_draft,
                "tone": result.response_tone
            },
            "decision": {
                "action": result.decision.value,
                "reason": result.escalation_reason
            },
            "followup": {
                "action": result.followup_action.value,
                "scheduled_time": result.followup_scheduled_time.isoformat() if result.followup_scheduled_time else None,
                "notes": result.followup_notes
            },
            "metadata": {
                "processing_time_ms": result.processing_time_ms,
                "processed_at": result.processed_at.isoformat(),
                "knowledge_articles_count": len(result.retrieved_knowledge),
                "knowledge_relevance_score": result.knowledge_relevance_score
            }
        })
        
    except Exception as e:
        print(f"Error processing email: {e}")
        print(traceback.format_exc())
        return jsonify({
            "error": f"Processing failed: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/batch_process', methods=['POST'])
def batch_process_emails():
    """Process multiple emails in batch"""
    if agent is None:
        return jsonify({
            "error": "Service unavailable - agent not initialized"
        }), 503
    
    try:
        data = request.get_json()
        
        if not data or 'emails' not in data:
            return jsonify({"error": "Missing 'emails' field in request"}), 400
        
        emails = data['emails']
        if not isinstance(emails, list):
            return jsonify({"error": "'emails' must be a list"}), 400
        
        results = []
        errors = []
        
        for i, email_data in enumerate(emails):
            try:
                incoming_email = IncomingEmail(
                    subject=email_data['subject'],
                    body=email_data['body'],
                    sender=email_data.get('sender', f'customer{i}@example.com')
                )
                
                result = agent.process_email(incoming_email)
                results.append({
                    "index": i,
                    "email_id": result.email_id,
                    "subject": result.original_email.subject,
                    "urgency": result.urgency.value,
                    "topic": result.topic.value,
                    "decision": result.decision.value,
                    "processing_time_ms": result.processing_time_ms
                })
                
            except Exception as e:
                errors.append({
                    "index": i,
                    "error": str(e),
                    "subject": email_data.get('subject', 'Unknown')
                })
        
        return jsonify({
            "success": True,
            "processed": len(results),
            "errors": len(errors),
            "results": results,
            "errors": errors
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Batch processing failed: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get basic statistics about the service"""
    if agent is None:
        return jsonify({"error": "Service unavailable"}), 503
    
    return jsonify({
        "status": "running",
        "agent_initialized": True,
        "llm_provider": agent.llm_provider,
        "llm_model": agent.llm_model,
        "embeddings_enabled": agent.use_embeddings,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api', methods=['GET'])
def api_docs():
    """API documentation"""
    return jsonify({
        "name": "AI Customer Support Agent API",
        "version": "1.0.0",
        "supported_providers": ["openai", "anthropic", "gemini"],
        "endpoints": {
            "GET /": "Chat UI interface",
            "GET /health": "Health check",
            "GET /stats": "Service statistics",
            "GET /api": "API documentation",
            "POST /process": "Process single email",
            "POST /batch_process": "Process multiple emails"
        },
        "example_usage": {
            "process_email": {
                "method": "POST",
                "url": "/process",
                "body": {
                    "subject": "Password Reset Help",
                    "body": "I forgot my password and can't log in",
                    "sender": "user@example.com"
                }
            }
        },
        "chat_ui": {
            "url": "http://localhost:8000/",
            "features": [
                "Real-time chat interface",
                "Quick action buttons",
                "Typing indicators",
                "Message history",
                "Classification display",
                "Response time tracking"
            ]
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    print(f"🚀 Starting AI Customer Support Agent with Chat UI on port {port}")
    print(f"💬 Chat Interface: http://localhost:{port}/")
    print(f"📊 Health Check: http://localhost:{port}/health")
    print(f"📖 API Docs: http://localhost:{port}/api")
    
    app.run(host='0.0.0.0', port=port, debug=debug)