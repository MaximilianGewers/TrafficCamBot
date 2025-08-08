import cv2
import time
import socket
import threading
from collections import deque
from datetime import datetime

# Constants
CAPTURE_DEVICE = 0
FRAME_RATE = 30

# Video duration settings
SECONDS_BEFORE_SAVE = 25   # How many seconds of video to keep before the save command
SECONDS_AFTER_SAVE = 25   # How many seconds to continue recording after the save command

# The frame buffer needs to store the entire clip we intend to save
BUFFER_TIME = SECONDS_BEFORE_SAVE + SECONDS_AFTER_SAVE

# Max bytes expected from snap.py over the socket. Keep in sync with sna.py.
SOCKET_MESSAGE_SIZE = 1024
PORT = 12345
HOST = 'localhost'

# Initialize video capture
cap = cv2.VideoCapture(CAPTURE_DEVICE)
cap.set(cv2.CAP_PROP_FPS, FRAME_RATE)

# Check if camera opened successfully
if not cap.isOpened():
    print("Error: Could not open video capture device.")
    cap.release()
    exit()

# Frame storage
buffer_lock = threading.Lock()
frame_buffer = deque()

def capture_frames():
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        timestamp = time.time()
        with buffer_lock:
            frame_buffer.append((timestamp, frame))
            while frame_buffer and timestamp - frame_buffer[0][0] > BUFFER_TIME:
                frame_buffer.popleft()

# Start capturing frames
thread = threading.Thread(target=capture_frames)
thread.daemon = True
thread.start()

def save_video(conn):
    """Write the current buffered frames to disk."""
    filename = datetime.now().strftime("%Y-%m-%d_%H-%M") + "_video.mp4"
    print(f"Saving video as {filename}...")
    out = cv2.VideoWriter(
        filename,
        cv2.VideoWriter_fourcc(*"mp4v"),
        FRAME_RATE,
        (int(cap.get(3)), int(cap.get(4))),
    )

    # Grab a snapshot of the buffer so we don't capture new frames
    with buffer_lock:
        frames_to_write = list(frame_buffer)

    for _, save_frame in frames_to_write:
        out.write(save_frame)

    out.release()
    print("Video saved successfully.")
    conn.sendall(f"Saved:{filename}".encode())  # Send confirmation and filename back to bot.py


# Setup socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen(1)
print("Server is always listening for connections...")

try:
    while True:
        print("Waiting for a connection...")
        conn, addr = server_socket.accept()
        with conn:
            print(f'Connected by {addr}')
            while True:
                data = conn.recv(SOCKET_MESSAGE_SIZE)
                if not data:
                    break
                if data == b'save':
                    print(
                        f"Received save command. Recording for {SECONDS_AFTER_SAVE} more seconds..."
                    )
                    end_time = time.time() + SECONDS_AFTER_SAVE
                    while time.time() < end_time:
                        time.sleep(0.1)
                    save_video(conn)
finally:
    cap.release()
    server_socket.close()
