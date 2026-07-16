from flask import Blueprint, render_template, request, jsonify, session
from app.models import execute_query
from app.routes.auth import login_required, role_required
from app.services.chat_service import parse_marathi_query

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/')
@login_required
@role_required(['Sarpanch', 'Gramsevak', 'Admin'])
def chat_home():
    """
    Render the AI Marathi Chat Assistant terminal.
    """
    return render_template('chat_dashboard.html')

@chat_bp.route('/ask', methods=['POST'])
@login_required
@role_required(['Sarpanch', 'Gramsevak', 'Admin'])
def ask_question():
    """
    JSON API parsing Marathi queries.
    """
    data = request.get_json() or {}
    query = data.get('query', '')
    
    if not query:
        return jsonify({'success': False, 'response': 'कृपया प्रश्न प्रविष्ट करा (Please enter a question).'})
        
    try:
        response_text = parse_marathi_query(query)
        return jsonify({
            'success': True,
            'response': response_text
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'response': f"त्रुटी: {str(e)} (An error occurred while running query)."
        }), 500
