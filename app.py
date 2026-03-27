from flask import Flask, render_template
from flask_socketio import SocketIO, join_room, leave_room, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecret'  # replace with a random string
socketio = SocketIO(app)

# Keep track of active rooms
rooms = set()

@app.route("/")
def index():
    return render_template("chat.html")

# Create a new room
@socketio.on("create_room")
def handle_create(data):
    room = data["room"]
    if room not in rooms:
        rooms.add(room)
        emit("room_created", {"room": room}, broadcast=True)
    else:
        emit("error", {"msg": f"Room '{room}' already exists"})

# Join a room
@socketio.on("join")
def handle_join(data):
    username = data["username"]
    room = data["room"]
    if room in rooms:
        join_room(room)
        emit("message", f"{username} has joined {room}", room=room)
    else:
        emit("error", {"msg": f"Room '{room}' does not exist"})

# Leave a room
@socketio.on("leave")
def handle_leave(data):
    username = data["username"]
    room = data["room"]
    leave_room(room)
    emit("message", f"{username} has left {room}", room=room)

# Send a message
@socketio.on("send_message")
def handle_message(data):
    username = data["username"]
    room = data["room"]
    text = data["text"]
    emit("message", f"{username}: {text}", room=room)

if __name__ == "__main__":
    socketio.run(app, debug=True,port=5000)

