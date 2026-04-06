# ==============================
# IMPORT REQUIRED LIBRARIES
# ==============================
import cv2                     # OpenCV for video capture & processing
import mediapipe as mp         # MediaPipe for hand tracking
import serial                  # For communication with ESP32
import time

# ==============================
# SERIAL COMMUNICATION SETUP
# ==============================
ser = serial.Serial('COM10', 115200, timeout=1)  # Change COM port if needed
time.sleep(2)  # Allow ESP32 to initialize

# ==============================
# MEDIAPIPE HAND INITIALIZATION
# ==============================
mp_hands = mp.solutions.hands
hands = mp_hands.Hands()  # Create hand detection object
mp_draw = mp.solutions.drawing_utils  # For drawing landmarks

# ==============================
# CAMERA INITIALIZATION
# ==============================
cap = cv2.VideoCapture(0)  # 0 = default webcam

# ==============================
# CONTROL VARIABLES
# ==============================
last_state = None   # Stores last light state (ON/OFF)
last_time = 0       # Stores last command time
delay = 1           # Delay to avoid repeated signals

# ==============================
# FUNCTION: CHECK THUMB OPEN
# ==============================
def thumb_open(hand):
    # Thumb tip above joints → OPEN
    return (hand.landmark[4].y < hand.landmark[3].y and
            hand.landmark[3].y < hand.landmark[2].y)

# ==============================
# FUNCTION: CHECK THUMB CLOSED
# ==============================
def thumb_closed(hand):
    # Thumb tip below joints → CLOSED
    return (hand.landmark[4].y > hand.landmark[3].y and
            hand.landmark[3].y > hand.landmark[2].y)

# ==============================
# MAIN LOOP
# ==============================
while True:
    success, frame = cap.read()         # Capture frame
    frame = cv2.flip(frame, 1)          # Mirror image

    # Convert BGR → RGB (required for MediaPipe)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)         # Detect hands

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:

            # Draw hand landmarks on screen
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            current_time = time.time()

            # ==============================
            # GESTURE: THUMB OPEN → LIGHT ON
            # ==============================
            if thumb_open(hand_landmarks):
                if last_state != "ON" and current_time - last_time > delay:
                    print("LIGHT ON")
                    ser.write(b'ON\n')     # Send ON command
                    last_state = "ON"
                    last_time = current_time

            # ==============================
            # GESTURE: THUMB CLOSED → LIGHT OFF
            # ==============================
            elif thumb_closed(hand_landmarks):
                if last_state != "OFF" and current_time - last_time > delay:
                    print("LIGHT OFF")
                    ser.write(b'OFF\n')    # Send OFF command
                    last_state = "OFF"
                    last_time = current_time

    # Show output window
    cv2.imshow("Gesture Control", frame)

    # Press ESC to exit
    if cv2.waitKey(1) & 0xFF == 27:
        break

# ==============================
# RELEASE RESOURCES
# ==============================
cap.release()
ser.close()
cv2.destroyAllWindows()