"""
Simple web server with enhanced chat UI for AI Customer Support Agent.
"""
from flask import Flask, request, jsonify
import os
import sys
from pathlib import Path
import traceback
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.enhanced_main import EnhancedCustomerSupportAgent
from src.models.email import IncomingEmail

app = Flask(__name__)

# Initialize the enhanced agent
try:
    agent = EnhancedCustomerSupportAgent()
    print("✅ Enhanced AI Customer Support Agent initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize enhanced agent: {e}")
    agent = None

@app.route('/')
def chat_ui():
    """Serve the enhanced chat UI"""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Customer Support Agent - Enhanced</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <style>
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        .fade-in { animation: fadeIn 0.3s ease-out; }
        .typing-indicator { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background-color: #6366f1; animation: typing 1.4s infinite; }
        .typing-indicator:nth-child(2) { animation-delay: 0.2s; }
        .typing-indicator:nth-child(3) { animation-delay: 0.4s; }
        @keyframes typing { 0%, 60%, 100% { transform: translateY(0); } 30% { transform: translateY(-10px); } }
        .message-bubble { max-width: 70%; word-wrap: break-word; }
        .scrollbar-thin::-webkit-scrollbar { width: 6px; }
        .scrollbar-thin::-webkit-scrollbar-track { background: #f1f5f9; }
        .scrollbar-thin::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 3px; }
        .scrollbar-thin::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
        .scenario-badge { animation: pulse 2s infinite; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.7; } }
    </style>
</head>
<body class="bg-gray-50 h-screen flex">
    <!-- Sidebar -->
    <div class="w-80 bg-white border-r border-gray-200 flex flex-col">
        <div class="p-6 border-b border-gray-200">
            <div class="flex items-center space-x-3">
                <div class="w-10 h-10 bg-indigo-600 rounded-lg flex items-center justify-center">
                    <i data-lucide="headphones" class="w-6 h-6 text-white"></i>
                </div>
                <div>
                    <h1 class="text-lg font-semibold text-gray-900">AI Support Agent</h1>
                    <p class="text-sm text-gray-500">Enhanced with Scenarios</p>
                </div>
            </div>
        </div>
        <div class="p-4 border-b border-gray-200">
            <div class="flex items-center space-x-2">
                <div class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span class="text-sm text-gray-600">Online</span>
                <span class="text-xs text-gray-400 ml-auto" id="responseTime">~400ms</span>
            </div>
        </div>
        <div class="p-4 border-b border-gray-200">
            <h3 class="text-sm font-medium text-gray-700 mb-3">Example Scenarios</h3>
            <div class="space-y-2">
                <button onclick="sendScenario('password_reset')" class="w-full text-left px-3 py-2 text-sm bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors">
                    🔐 Password Reset
                </button>
                <button onclick="sendScenario('export_crash')" class="w-full text-left px-3 py-2 text-sm bg-red-50 hover:bg-red-100 text-red-700 rounded-lg transition-colors">
                    🐛 Export Crash
                </button>
                <button onclick="sendScenario('double_charge')" class="w-full text-left px-3 py-2 text-sm bg-red-50 hover:bg-red-100 text-red-700 rounded-lg transition-colors">
                    💳 Double Charge
                </button>
                <button onclick="sendScenario('dark_mode_request')" class="w-full text-left px-3 py-2 text-sm bg-green-50 hover:bg-green-100 rounded-lg transition-colors">
                    🌙 Dark Mode Request
                </button>
                <button onclick="sendScenario('api_integration')" class="w-full text-left px-3 py-2 text-sm bg-red-50 hover:bg-red-100 text-red-700 rounded-lg transition-colors">
                    🔌 API Integration Issue
                </button>
            </div>
        </div>
        <div class="p-4 flex-1">
            <div class="bg-blue-50 rounded-lg p-4">
                <h3 class="text-sm font-medium text-blue-900 mb-2">Enhanced Features</h3>
                <p class="text-xs text-blue-700">
                    This AI agent now recognizes specific scenarios and provides tailored responses with appropriate urgency levels and escalation decisions.
                </p>
            </div>
        </div>
    </div>

    <!-- Main Chat Area -->
    <div class="flex-1 flex flex-col">
        <div class="bg-white border-b border-gray-200 px-6 py-4">
            <div class="flex items-center justify-between">
                <div>
                    <h2 class="text-xl font-semibold text-gray-900">Enhanced Customer Support Chat</h2>
                    <p class="text-sm text-gray-500">Scenario-aware AI responses</p>
                </div>
                <button onclick="clearChat()" class="px-4 py-2 text-sm bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors flex items-center space-x-2">
                    <i data-lucide="trash-2" class="w-4 h-4"></i>
                    <span>Clear Chat</span>
                </button>
            </div>
        </div>

        <div id="messagesContainer" class="flex-1 overflow-y-auto p-6 space-y-4 scrollbar-thin">
            <div class="flex items-start space-x-3 fade-in">
                <div class="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center flex-shrink-0">
                    <i data-lucide="bot" class="w-5 h-5 text-white"></i>
                </div>
                <div class="message-bubble bg-white rounded-lg shadow-sm p-4">
                    <p class="text-gray-800">
                        Hello! 👋 I'm your enhanced AI customer support agent. I can now recognize specific scenarios like password resets, billing issues, bug reports, and feature requests. Try the example scenarios or type your own message!
                    </p>
                    <div class="mt-2 flex items-center space-x-4 text-xs text-gray-500">
                        <span>AI Agent</span>
                        <span>•</span>
                        <span>Just now</span>
                    </div>
                </div>
            </div>
        </div>

        <div class="bg-white border-t border-gray-200 p-4">
            <form id="messageForm" class="flex items-end space-x-4">
                <div class="flex-1">
                    <div class="relative">
                        <textarea id="messageInput" rows="3" placeholder="Type your message here..." class="w-full px-4 py-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" onkeydown="handleKeyDown(event)"></textarea>
                        <div class="absolute bottom-2 right-2 text-xs text-gray-400"><span id="charCount">0</span>/1000</div>
                    </div>
                </div>
                <button type="submit" id="sendButton" class="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors flex items-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed">
                    <i data-lucide="send" class="w-4 h-4"></i>
                    <span>Send</span>
                </button>
            </form>
        </div>
    </div>

    <script>
        lucide.createIcons();
        let isTyping = false;
        const messagesContainer = document.getElementById('messagesContainer');
        const messageForm = document.getElementById('messageForm');
        const messageInput = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');
        const charCount = document.getElementById('charCount');
        const responseTime = document.getElementById('responseTime');

        // Scenario messages
        const scenarioMessages = {
            'password_reset': 'How do I reset my password?',
            'export_crash': 'The export feature crashes when I select PDF format.',
            'double_charge': 'I was charged twice for my subscription!',
            'dark_mode_request': 'Can you add dark mode to the mobile app?',
            'api_integration': 'Our API integration fails intermittently with 504 errors.'
        };

        messageInput.addEventListener('input', () => {
            const length = messageInput.value.length;
            charCount.textContent = length;
            if (length > 1000) {
                messageInput.value = messageInput.value.substring(0, 1000);
                charCount.textContent = 1000;
            }
        });

        messageForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            await sendMessage();
        });

        function handleKeyDown(event) {
            if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                sendMessage();
            }
        }

        function sendScenario(scenarioType) {
            messageInput.value = scenarioMessages[scenarioType];
            sendMessage();
        }

        async function sendMessage() {
            const message = messageInput.value.trim();
            if (!message || isTyping) return;

            addMessage(message, 'user');
            messageInput.value = '';
            charCount.textContent = '0';
            showTypingIndicator();

            try {
                const startTime = Date.now();
                const response = await fetch('/process', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        subject: message.split(' ').slice(0, 6).join(' ') + '...',
                        body: message,
                        sender: 'chat-user@example.com'
                    })
                });

                const data = await response.json();
                const processingTime = Date.now() - startTime;
                responseTime.textContent = `~${processingTime}ms`;

                hideTypingIndicator();

                if (data.success) {
                    addMessage(data.response.draft, 'ai', {
                        urgency: data.classification.urgency,
                        topic: data.classification.topic,
                        decision: data.decision.action,
                        scenario: data.scenario_type || 'general'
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
                    const urgencyColor = metadata.urgency === 'high' ? 'red' : metadata.urgency === 'medium' ? 'yellow' : 'green';
                    const decisionColor = metadata.decision === 'escalate_to_human' ? 'orange' : 'green';
                    
                    metadataHtml = `
                        <div class="mt-2 flex flex-wrap gap-2">
                            <span class="px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded">Urgency: ${metadata.urgency}</span>
                            <span class="px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded">Topic: ${metadata.topic}</span>
                            <span class="px-2 py-1 text-xs bg-${urgencyColor}-100 text-${urgencyColor}-700 rounded">Scenario: ${metadata.scenario}</span>
                            <span class="px-2 py-1 text-xs bg-${decisionColor}-100 text-${decisionColor}-700 rounded">${metadata.decision === 'escalate_to_human' ? 'Escalated' : 'Auto Reply'}</span>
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
            lucide.createIcons();
        }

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

        function hideTypingIndicator() {
            isTyping = false;
            sendButton.disabled = false;
            const typingIndicator = document.getElementById('typingIndicator');
            if (typingIndicator) typingIndicator.remove();
        }

        function clearChat() {
            if (confirm('Are you sure you want to clear the chat history?')) {
                messagesContainer.innerHTML = `
                    <div class="flex items-start space-x-3 fade-in">
                        <div class="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center flex-shrink-0">
                            <i data-lucide="bot" class="w-5 h-5 text-white"></i>
                        </div>
                        <div class="message-bubble bg-white rounded-lg shadow-sm p-4">
                            <p class="text-gray-800">Chat cleared. Try the example scenarios to see enhanced scenario detection!</p>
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

        function escapeHtml(text) {
            const map = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;'};
            return text.replace(/[&<>"']/g, m => map[m]);
        }

        document.addEventListener('DOMContentLoaded', () => {
            messageInput.focus();
        });
    </script>
</body>
</html>
"""

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    if agent is None:
        return jsonify({
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": "Enhanced agent not initialized"
        }), 503
    
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0-enhanced",
        "features": ["scenario_detection", "enhanced_responses", "improved_classification"]
    })

@app.route('/process', methods=['POST'])
def process_email():
    """Process an email through the enhanced AI support agent"""
    if agent is None:
        return jsonify({
            "error": "Service unavailable - enhanced agent not initialized"
        }), 503
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        required_fields = ['subject', 'body']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                "error": f"Missing required fields: {', '.join(missing_fields)}"
            }), 400
        
        incoming_email = IncomingEmail(
            subject=data['subject'],
            body=data['body'],
            sender=data.get('sender', 'chat-user@example.com')
        )
        
        result = agent.process_email(incoming_email)
        
        # Identify scenario type for response
        scenario_type = agent.topic_classifier.get_scenario_type(data['subject'], data['body'])
        
        return jsonify({
            "success": True,
            "email_id": result.email_id,
            "scenario_type": scenario_type,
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

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get enhanced statistics about the service"""
    if agent is None:
        return jsonify({"error": "Service unavailable"}), 503
    
    return jsonify({
        "status": "running",
        "agent_type": "enhanced",
        "llm_provider": agent.llm_provider,
        "llm_model": agent.llm_model,
        "scenario_stats": agent.get_scenario_statistics(),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api', methods=['GET'])
def api_docs():
    """Enhanced API documentation"""
    return jsonify({
        "name": "Enhanced AI Customer Support Agent API",
        "version": "2.0.0-enhanced",
        "supported_providers": ["openai", "anthropic", "gemini"],
        "features": [
            "Scenario detection",
            "Enhanced response generation",
            "Improved classification",
            "Scenario-specific escalation"
        ],
        "supported_scenarios": [
            "password_reset",
            "export_crash", 
            "double_charge",
            "dark_mode_request",
            "api_integration"
        ],
        "endpoints": {
            "GET /": "Enhanced chat UI interface",
            "GET /health": "Health check",
            "GET /stats": "Enhanced service statistics",
            "GET /api": "Enhanced API documentation",
            "POST /process": "Process with scenario detection"
        },
        "chat_ui": {
            "url": "http://localhost:8000/",
            "features": [
                "Scenario quick actions",
                "Enhanced classification display",
                "Scenario badges",
                "Improved response tracking"
            ]
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    print(f"🚀 Starting Enhanced AI Customer Support Agent on port {port}")
    print(f"💬 Enhanced Chat Interface: http://localhost:{port}/")
    print(f"📊 Health Check: http://localhost:{port}/health")
    print(f"📖 Enhanced API Docs: http://localhost:{port}/api")
    
    app.run(host='0.0.0.0', port=port, debug=debug)