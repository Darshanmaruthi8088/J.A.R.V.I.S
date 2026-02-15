from flask import Flask, send_from_directory
from flask_socketio import SocketIO, emit
import psutil
import threading
import time
from jarvis import process_command

app = Flask(__name__, static_folder='static')
app.config['SECRET_KEY'] = 'jarvis-secret'

socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")


# =========================================
# SYSTEM METRICS BACKGROUND THREAD
# =========================================
def metrics_loop():
    while True:
        try:
            cpu = psutil.cpu_percent(interval=0.5)
            ram = psutil.virtual_memory().percent
            storage = psutil.disk_usage('/').percent

            data = {
                "cpu": f"{int(cpu)}%",
                "ram": f"{int(ram)}%",
                "storage": f"{int(storage)}%"
            }

            socketio.emit("metrics_update", data)

        except Exception as e:
            print("Metrics error:", e)

        time.sleep(2)


# =========================================
# COMMAND HANDLER
# =========================================
@socketio.on("command")
def handle_command(data):
    try:
        user_command = data.get("command", "")
        response = process_command(user_command)
        emit("reply", {"response": response})

    except Exception as e:
        print("Command error:", e)
        emit("reply", {"response": "JARVIS: Internal processing error."})


# =========================================
# ROUTE
# =========================================
@app.route("/")
def index():
    return send_from_directory("static", "jarvis.html")


# =========================================
# START SERVER
# =========================================
if __name__ == "__main__":
    threading.Thread(target=metrics_loop, daemon=True).start()
    socketio.run(app, debug=True)
