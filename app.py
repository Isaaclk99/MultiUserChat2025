from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'chat_app_secret_key_123'
socketio = SocketIO(app, cors_allowed_origins="*")

# Store users and messages
users = {}
messages = []

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connect():
    print('✅ Client connected:', request.sid)

@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in users:
        username = users[request.sid]['username']
        room = users[request.sid]['room']
        print('❌ Client disconnected:', username)
        
        # Remove user
        del users[request.sid]
        
        # Notify others
        emit('user_left', {
            'username': username,
            'message': f'{username} left the chat',
            'timestamp': datetime.now().isoformat()
        }, broadcast=True)

@socketio.on('join')
def handle_join(data):
    username = data['username']
    room = data.get('room', 'general')
    
    # Store user info
    users[request.sid] = {
        'username': username,
        'room': room,
        'sid': request.sid
    }
    
    print(f'🎉 {username} joined room: {room}')
    
    # Send join message to all clients
    emit('user_joined', {
        'username': username,
        'message': f'{username} joined the chat',
        'timestamp': datetime.now().isoformat(),
        'type': 'system'
    }, broadcast=True)
    
    # Send previous messages to the new user
    for msg in messages[-20:]:
        emit('new_message', msg)

@socketio.on('send_message')
def handle_send_message(data):
    if request.sid in users:
        user = users[request.sid]
        message_data = {
            'id': len(messages) + 1,
            'username': user['username'],
            'message': data['message'],
            'timestamp': datetime.now().isoformat(),
            'type': 'user'
        }
        
        # Store message
        messages.append(message_data)
        
        print(f'💬 {user["username"]}: {data["message"]}')
        
        # Send to ALL clients (including sender)
        emit('new_message', message_data, broadcast=True)

@socketio.on('typing')
def handle_typing(data):
    if request.sid in users:
        user = users[request.sid]
        emit('user_typing', {
            'username': user['username'],
            'isTyping': data['isTyping']
        }, broadcast=True, include_self=False)

if __name__ == '__main__':
    print('🚀 Starting Flask Chat Server...')
    print('📧 Access at: http://localhost:5000')
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)