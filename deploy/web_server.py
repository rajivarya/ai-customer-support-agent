"""
Web server for AI Customer Support Agent - Simple REST API interface.
"""
from flask import Flask, request, jsonify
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
            sender=data.get('sender', 'customer@example.com')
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

@app.route('/', methods=['GET'])
def index():
    """Simple index page with API documentation"""
    return jsonify({
        "name": "AI Customer Support Agent API",
        "version": "1.0.0",
        "supported_providers": ["openai", "anthropic", "gemini"],
        "endpoints": {
            "GET /": "API documentation",
            "GET /health": "Health check",
            "GET /stats": "Service statistics",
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
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    print(f"🚀 Starting AI Customer Support Agent Web Server on port {port}")
    print(f"📊 Health check: http://localhost:{port}/health")
    print(f"📖 API docs: http://localhost:{port}/")
    
    app.run(host='0.0.0.0', port=port, debug=debug)