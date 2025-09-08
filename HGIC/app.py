from flask import Flask, render_template, Response
import cv2
import mediapipe as mp
import numpy as np
import os
import time
from collections import deque

app = Flask(__name__)

IMAGES_FOLDER = "static/images"
START_SCALE = 200
ZOOM_SENSITIVITY = 2.0
SWIPE_DISTANCE = 150
SWIPE_COOLDOWN = 1.0
SMOOTHING_WINDOW = 5

image_files = [f for f in os.listdir(IMAGES_FOLDER) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
if not image_files:
    raise FileNotFoundError(f"No images found in '{IMAGES_FOLDER}'")
current_img_index = 0

def load_image(index):
    img = cv2.imread(os.path.join(IMAGES_FOLDER, image_files[index]), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"Could not read image: {image_files[index]}")
    if img.shape[2] == 3:
        alpha_channel = np.ones((img.shape[0], img.shape[1]), dtype=np.uint8) * 255
        img = np.dstack((img, alpha_channel))
    return img

overlay_img = load_image(current_img_index)

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
cap = cv2.VideoCapture(0)

scale = START_SCALE
prev_hand_x = None
last_swipe_time = 0
prev_distances = deque(maxlen=SMOOTHING_WINDOW)

def generate_frames():
    global overlay_img, scale, prev_hand_x, last_swipe_time, current_img_index

    with mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6
    ) as hands:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Thumb & Index tips
                    thumb_tip = hand_landmarks.landmark[4]
                    index_tip = hand_landmarks.landmark[8]
                    thumb_pos = (thumb_tip.x * w, thumb_tip.y * h)
                    index_pos = (index_tip.x * w, index_tip.y * h)

                    # Zoom
                    dist = np.hypot(index_pos[0] - thumb_pos[0], index_pos[1] - thumb_pos[1])
                    prev_distances.append(dist)
                    smoothed_dist = np.mean(prev_distances)
                    scale = int(max(50, min(600, START_SCALE + (smoothed_dist - 50) * ZOOM_SENSITIVITY)))

                    # Swipe
                    hand_center_x = np.mean([lm.x for lm in hand_landmarks.landmark]) * w
                    if prev_hand_x is not None:
                        movement = hand_center_x - prev_hand_x
                        current_time = time.time()
                        if abs(movement) > SWIPE_DISTANCE and (current_time - last_swipe_time) > SWIPE_COOLDOWN:
                            if movement > 0:
                                current_img_index = (current_img_index + 1) % len(image_files)
                            else:
                                current_img_index = (current_img_index - 1) % len(image_files)
                            overlay_img = load_image(current_img_index)
                            last_swipe_time = current_time
                    prev_hand_x = hand_center_x

                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Overlay image
            cx, cy = w // 2, h // 2
            resized_overlay = cv2.resize(overlay_img, (scale, scale), interpolation=cv2.INTER_AREA)
            oh, ow = resized_overlay.shape[:2]
            x1, y1 = cx - ow // 2, cy - oh // 2
            x2, y2 = x1 + ow, y1 + oh

            alpha = resized_overlay[:, :, 3] / 255.0
            for c in range(3):
                frame[y1:y2, x1:x2, c] = (alpha * resized_overlay[:, :, c] +
                                          (1 - alpha) * frame[y1:y2, x1:x2, c])

            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    app.run(debug=True)
