from flask import Blueprint, render_template, request, jsonify, session
from app.models import execute_query
from app.routes.auth import login_required, role_required

whatsapp_bp = Blueprint('whatsapp', __name__)

@whatsapp_bp.route('/simulator')
@login_required
def simulator():
    """
    Render WhatsApp simulator interface for exhibition testing.
    """
    # Fetch recent logs from database to pre-populate chat bubbles
    logs = execute_query(
        "SELECT phone_number, message_direction, message_text, created_at "
        "FROM whatsapp_logs ORDER BY created_at ASC LIMIT 25", fetchall=True
    )
    
    return render_template('whatsapp_simulator.html', logs=logs)

@whatsapp_bp.route('/webhook', methods=['POST'])
def webhook():
    """
    Simulated WhatsApp Webhook Receiver.
    Accepts payload: From, Body.
    Returns: Reply XML or JSON.
    """
    data = request.get_json() or {}
    phone = data.get('From', '+919876543210')
    body = data.get('Body', '').strip()
    
    if not body:
        return jsonify({'success': False, 'message': 'Empty Body'}), 400
        
    # Log incoming message
    execute_query(
        "INSERT INTO whatsapp_logs (phone_number, message_direction, message_text) VALUES (%s, 'Incoming', %s)",
        (phone, body), commit=True
    )
    
    # Process auto-replies
    body_lower = body.lower()
    reply_text = ""
    
    if 'hi' in body_lower or 'hello' in body_lower or 'नमस्कार' in body_lower:
        reply_text = (
            "🙏 Welcome to DGPIS Smart Village WhatsApp Governance! \n\n"
            "Please choose a command:\n"
            "1. Reply *COMPLAINT* to file issues.\n"
            "2. Reply *TRACK [ID]* to check complaint status (e.g. TRACK 3).\n"
            "3. Reply *SCHEMES* to view welfare programs."
        )
    elif body_lower.startswith('complaint') or 'तक्रार' in body_lower:
        if ':' in body:
            # Format expected: COMPLAINT: [Category]: [Description]
            parts = body.split(':')
            if len(parts) >= 3:
                cat = parts[1].strip()
                desc = parts[2].strip()
                
                try:
                    # Create complaint on behalf of phone matched citizen (fallback to citizen ID 1)
                    citizen = execute_query("SELECT id FROM citizens WHERE phone LIKE %s", (f"%{phone[-10:]}",), fetchone=True)
                    cit_id = citizen[0] if citizen else 1
                    
                    comp_id = execute_query(
                        "INSERT INTO complaints (citizen_id, category, description, latitude, longitude, status, priority) "
                        "VALUES (%s, %s, %s, 18.9630, 72.8280, 'Pending', 'Medium')",
                        (cit_id, cat, desc), commit=True
                    )
                    
                    reply_text = f"✅ Success! Your complaint for Category '{cat}' is registered. Ticket ID: #{comp_id}. Track it anytime!"
                except Exception as e:
                    reply_text = f"❌ Error registering complaint: {str(e)}"
            else:
                reply_text = "⚠️ Format incorrect. Send: `COMPLAINT: [Category]: [Description]` (e.g., COMPLAINT: Water: Leakage near temple)."
        else:
            reply_text = "💡 To file a complaint via WhatsApp, reply in this format:\n`COMPLAINT: [Category]: [Description]`"
            
    elif body_lower.startswith('track') or 'स्टेटस' in body_lower:
        # Extract complaint ID
        digits = [int(s) for s in body.split() if s.isdigit()]
        if digits:
            comp_id = digits[0]
            comp = execute_query("SELECT status, priority, category FROM complaints WHERE id = %s", (comp_id,), fetchone=True)
            if comp:
                reply_text = f"📋 Complaint ID: #{comp_id}\nCategory: {comp[2]}\nStatus: *{comp[0]}*\nPriority: {comp[1]}"
            else:
                reply_text = f"🔍 Complaint ID #{comp_id} not found in database records."
        else:
            reply_text = "⚠️ Please specify Complaint ID. Format: `TRACK [ID]` (e.g., TRACK 2)."
            
    elif 'scheme' in body_lower or 'योजना' in body_lower:
        schemes = execute_query("SELECT scheme_name, category FROM schemes LIMIT 3", fetchall=True)
        if schemes:
            s_list = "\n".join([f"- {row[0]} ({row[1]})" for row in schemes])
            reply_text = f"🎁 Active Welfare Schemes:\n{s_list}\n\nApply via Gram Panchayat portal."
        else:
            reply_text = "No welfare schemes available currently."
    else:
        reply_text = "🤖 Sorry, I didn't recognize that instruction. Reply *HELLO* to view option commands."
        
    # Log outgoing reply
    execute_query(
        "INSERT INTO whatsapp_logs (phone_number, message_direction, message_text) VALUES (%s, 'Outgoing', %s)",
        (phone, reply_text), commit=True
    )
    
    return jsonify({
        'success': True,
        'reply': reply_text
    })
