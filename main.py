"""
AI Gesture Mouse Controller
Controls the mouse using one hand detected by your webcam.

Gestures:
- Move index finger: move the mouse
- Pinch thumb + index finger: left click
- Press Q: quit

Tested design target: Python 3.11 + MediaPipe Solutions API.
"""

import cv2
import mediapipe as mp
import pyautogui
import math
import time

# -------------------- SETTINGS --------------------
CAMERA_INDEX = 0
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

# Smaller value = smoother movement, but more lag.
SMOOTHING = 0.25

# Screen-edge margin avoids reaching the very edge of the camera frame.
FRAME_MARGIN = 0.08

# Pinch threshold is measured in normalized hand-landmark coordinates.
PINCH_THRESHOLD = 0.045

# Prevents repeated clicks while fingers remain pinched.
CLICK_COOLDOWN = 0.35

# Safety: move mouse to the top-left corner to trigger PyAutoGUI failsafe.
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.01

# -------------------- INITIALIZE --------------------
screen_width, screen_height = pyautogui.size()

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    model_complexity=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

camera = cv2.VideoCapture(CAMERA_INDEX)
camera.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

if not camera.isOpened():
    print("ERROR: Camera could not be opened.")
    print("Check that your webcam is connected and not being used by another app.")
    raise SystemExit

print("\nAI Gesture Mouse Controller Started!")
print("Move your INDEX finger to move the mouse.")
print("Bring THUMB + INDEX finger together to LEFT CLICK.")
print("Press Q in the camera window to exit.\n")

previous_x, previous_y = 0, 0
last_click_time = 0
pinch_was_active = False

# -------------------- MAIN LOOP --------------------
try:
    while True:
        success, frame = camera.read()

        if not success:
            print("ERROR: Could not read from webcam.")
            break

        # Mirror the frame so movement feels natural.
        frame = cv2.flip(frame, 1)
        frame_height, frame_width, _ = frame.shape

        # MediaPipe expects RGB, while OpenCV reads BGR.
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        cv2.putText(
            frame, "AI GESTURE MOUSE",
            (20, 35), cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (0, 255, 255), 2
        )

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks = hand_landmarks.landmark

            # Draw the hand skeleton and landmark points.
            mp_drawing.draw_landmarks(
                frame, hand_landmarks, mp_hands.HAND_CONNECTIONS
            )

            # Landmark 8 = index fingertip; landmark 4 = thumb tip.
            index_tip = landmarks[8]
            thumb_tip = landmarks[4]

            # Map index-finger position from camera frame to screen.
            margin_x = int(frame_width * FRAME_MARGIN)
            margin_y = int(frame_height * FRAME_MARGIN)

            camera_x = int(index_tip.x * frame_width)
            camera_y = int(index_tip.y * frame_height)

            # Clamp the camera coordinates inside the active area.
            camera_x = max(margin_x, min(frame_width - margin_x, camera_x))
            camera_y = max(margin_y, min(frame_height - margin_y, camera_y))

            target_x = (camera_x - margin_x) / (frame_width - 2 * margin_x)
            target_y = (camera_y - margin_y) / (frame_height - 2 * margin_y)

            target_x = int(target_x * screen_width)
            target_y = int(target_y * screen_height)

            # Smooth movement to reduce shaking.
            current_x = previous_x + (target_x - previous_x) * SMOOTHING
            current_y = previous_y + (target_y - previous_y) * SMOOTHING

            pyautogui.moveTo(int(current_x), int(current_y))
            previous_x, previous_y = current_x, current_y

            # Calculate distance between thumb tip and index fingertip.
            pinch_distance = math.hypot(
                index_tip.x - thumb_tip.x,
                index_tip.y - thumb_tip.y
            )

            pinch_active = pinch_distance < PINCH_THRESHOLD
            current_time = time.time()

            # Click only when pinch starts, not continuously while held.
            if (
                pinch_active
                and not pinch_was_active
                and current_time - last_click_time > CLICK_COOLDOWN
            ):
                pyautogui.click()
                last_click_time = current_time
                cv2.putText(
                    frame, "CLICK!",
                    (camera_x + 15, camera_y - 20),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 0), 3
                )

            pinch_was_active = pinch_active

            # Visual indicator for the two fingertips.
            cv2.circle(
                frame, (camera_x, camera_y), 10,
                (0, 255, 0), cv2.FILLED
            )

            thumb_x = int(thumb_tip.x * frame_width)
            thumb_y = int(thumb_tip.y * frame_height)
            cv2.circle(
                frame, (thumb_x, thumb_y), 10,
                (255, 0, 255), cv2.FILLED
            )

            status = "CLICK" if pinch_active else "MOVE"
            cv2.putText(
                frame, f"Gesture: {status}",
                (20, 75), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 255, 0), 2
            )
        else:
            pinch_was_active = False
            cv2.putText(
                frame, "Show one hand to the camera",
                (20, 75), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 0, 255), 2
            )

        cv2.putText(
            frame, "Press Q to Exit",
            (20, frame_height - 20), cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (255, 255, 255), 2
        )

        cv2.imshow("AI Gesture Mouse Controller", frame)

        # Press Q while the camera window is active to quit.
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

except pyautogui.FailSafeException:
    print("\nPyAutoGUI safety stop activated (mouse reached top-left corner).")

except KeyboardInterrupt:
    print("\nProgram stopped by keyboard.")

finally:
    camera.release()
    hands.close()
    cv2.destroyAllWindows()
    print("AI Gesture Mouse Controller closed.")
