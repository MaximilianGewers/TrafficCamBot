import socket
import threading
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient
from dotenv import load_dotenv
from os.path import join, dirname
import os

# Load .env
dotenv_path = join(dirname(__file__), '.env')
load_dotenv(dotenv_path)

# Initializes your app with your bot token and the socket mode token
app = App(
    token=os.getenv('SLACK_BOT_TOKEN')# xoxb- bot token for accessing Slack APIs
)

client = WebClient(token=os.getenv("SLACK_BOT_TOKEN"))

# Number of bytes to read from camera.py's socket; must match SOCKET_MESSAGE_SIZE
# in camera.py.
SOCKET_MESSAGE_SIZE = 1024

# Prevent simultaneous /snap requests
snap_lock = threading.Lock()

def send_save_signal(say, channel_id):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.connect(("localhost", 12345))
            sock.sendall(b"save")
            data = sock.recv(SOCKET_MESSAGE_SIZE).decode()  # Receive the filename from camera.py
            if data.startswith("Saved:"):
                filename = data.split("Saved:")[1]
                say(
                    text=f":crossed_fingers: Almost done!!! Video saved and uploaded as {filename}.",
                    channel=channel_id,
                )
                try:
                    client.files_upload_v2(file=filename, channel=channel_id)
                    say(text=":car: :vertical_traffic_light: :blue_car: :trumpet:", channel=channel_id)
                except Exception as e:
                    say(text=f"Failed to upload video: {str(e)}", channel=channel_id)
    except ConnectionError as e:
        say(text=f"Failed to initiate video saving: {str(e)}", channel=channel_id)

@app.command("/snap")
def handle_save_command(ack, say, body, context):
    snap_received(ack, say, body['user_id'], context.channel_id)

# This sample custom step formats an input and outputs it
@app.function("snap_step")
def handle_snap_step(ack, say, inputs, complete):
    print(f'Workflow Step Snap revived.')
    snap_received(ack, say, inputs['from_user'], inputs['from_channel'])
    complete()

def snap_received(ack, say, user_id, channel_id):
    print(f"handling snap")
    ack()  # Acknowledge the command request from Slack immediately

    if not snap_lock.acquire(blocking=False):
        say(
            text=f":x: <@{user_id}>, video is already being processed.",
            channel=channel_id,
        )
        return

    try:
        say(text=f":white_check_mark: <@{user_id}>, your gif is being processed...", channel=channel_id)
        send_save_signal(say, channel_id)
    finally:
        snap_lock.release()

# Start your app with the socket mode handler
if __name__ == "__main__":
    handler = SocketModeHandler(app, os.getenv("SLACK_APP_TOKEN"))  # xapp- token from the App configuration
    handler.start()
