"""
Flask API Server for Customer Service Chatbot
Provides REST endpoints for chat functionality
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from nlp_engine import create_chatbot
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Create chatbot instance
chatbot = create_chatbot()

# Store conversations per session
sessions = {}


def get_session(session_id: str):
    """Get or create session chatbot"""
    if session_id not in sessions:
        sessions[session_id] = {
            'chatbot': create_chatbot(),
            'created_at': datetime.now().isoformat(),
            'message_count': 0
        }
    return sessions[session_id]


@app.route('/')
def home():
    """Home endpoint"""
    return jsonify({
        'status': 'online',
        'service': 'AI Customer Service Chatbot',
        'version': '1.0.0',
        'endpoints': {
            'chat': 'POST /api/chat',
            'history': 'GET /api/history/<session_id>',
            'clear': 'POST /api/clear/<session_id>',
            'health': 'GET /api/health'
        }
    })


@app.route('/api/chat', methods=['POST'])
def chat():
    """Process chat message"""
    try:
        data = request.json
        
        if not data or 'message' not in data:
            return jsonify({
                'error': 'Message is required',
                'status': 'error'
            }), 400
        
        message = data['message'].strip()
        session_id = data.get('session_id', 'default')
        
        if not message:
            return jsonify({
                'error': 'Message cannot be empty',
                'status': 'error'
            }), 400
        
        # Get session chatbot
        session = get_session(session_id)
        bot = session['chatbot']
        session['message_count'] += 1
        
        # Process message
        result = bot.process_message(message)
        
        logger.info(f"Session {session_id}: '{message}' -> Intent: {result['intent']}")
        
        return jsonify({
            'status': 'success',
            'response': result['response'],
            'intent': result['intent'],
            'confidence': result['confidence'],
            'entities': result['entities'],
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'status': 'error'
        }), 500


@app.route('/api/history/<session_id>', methods=['GET'])
def get_history(session_id: str):
    """Get conversation history"""
    try:
        if session_id not in sessions:
            return jsonify({
                'history': [],
                'message': 'No conversation found'
            })
        
        session = sessions[session_id]
        history = session['chatbot'].get_history()
        
        return jsonify({
            'status': 'success',
            'session_id': session_id,
            'history': history,
            'message_count': session['message_count'],
            'created_at': session['created_at']
        })
        
    except Exception as e:
        logger.error(f"Error getting history: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'status': 'error'
        }), 500


@app.route('/api/clear/<session_id>', methods=['POST'])
def clear_conversation(session_id: str):
    """Clear conversation history"""
    try:
        if session_id in sessions:
            sessions[session_id]['chatbot'].clear_conversation()
            sessions[session_id]['message_count'] = 0
            
        return jsonify({
            'status': 'success',
            'message': 'Conversation cleared'
        })
        
    except Exception as e:
        logger.error(f"Error clearing conversation: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'status': 'error'
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'AI Customer Service Chatbot',
        'timestamp': datetime.now().isoformat(),
        'active_sessions': len(sessions)
    })


@app.route('/api/intents', methods=['GET'])
def get_intents():
    """Get available intents (for debugging)"""
    try:
        intents = chatbot.classifier.intents['intents']
        intent_list = [
            {
                'tag': i['tag'],
                'pattern_count': len(i['patterns']),
                'sample_patterns': i['patterns'][:3] if i['patterns'] else []
            } 
            for i in intents
        ]
        return jsonify({
            'status': 'success',
            'intents': intent_list,
            'total': len(intent_list)
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500


if __name__ == '__main__':
    print("=" * 50)
    print("🤖 AI Customer Service Chatbot API")
    print("=" * 50)
    print("Server starting on http://localhost:5000")
    print("Endpoints:")
    print("  - POST /api/chat - Send message")
    print("  - GET  /api/history/<session_id> - Get history")
    print("  - POST /api/clear/<session_id> - Clear conversation")
    print("  - GET  /api/health - Health check")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
