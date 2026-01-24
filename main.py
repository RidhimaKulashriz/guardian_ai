import cv2
import serial
import time
import pygame
import os
import serial.tools.list_ports

# --- SETTINGS ---
SOUND_FILE = "alert.wav.wav"
BAUD_RATE = 9600

# --- 1. FIND PORT AUTOMATICALLY ---
arduino_port = None
ports = list(serial.tools.list_ports.comports())
for p in ports:
    if "Arduino" in p.description or "CH340" in p.description or "USB" in p.description:
        arduino_port = p.device
        break

if arduino_port is None:
    # Fallback if auto-detect fails
    print("Warning: Arduino not found automatically. Using COM3.")
    arduino_port = 'COM3' 

print(f"--- USING PORT: {arduino_port} ---")

# --- 2. CONNECT AND WAIT ---
try:
    ser = serial.Serial(arduino_port, BAUD_RATE, timeout=1)
    
    # !!! THE FIX IS HERE !!!
    print("Waiting 3 seconds for Arduino to Initialize...")
    time.sleep(3) 
    # !!! FIX END !!!
    
    print(">>> ARDUINO CONNECTED SUCCESSFULLY <<<")
except Exception as e:
    print(f"Error connecting to Arduino: {e}")
    ser = None

# --- 3. MEDIA & CAMERA SETUP ---
pygame.mixer.init()
if os.path.exists(SOUND_FILE):
    try: pygame.mixer.music.load(SOUND_FILE)
    except: pass

# --- EDITED: CHANGED TO 0 ---
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
# ----------------------------

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cv2.namedWindow('SECURITY', cv2.WINDOW_NORMAL)

ret, frame1 = cap.read()
ret, frame2 = cap.read()

last_trigger = 0

print(">>> SYSTEM ARMED <<<")

while cap.isOpened():
    # Motion Detection Logic
    diff = cv2.absdiff(frame1, frame2)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, 20, 255, cv2.THRESH_BINARY)
    dilated = cv2.dilate(thresh, None, iterations=3)
    contours, _ = cv2.findContours(dilated, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    motion = False
    for c in contours:
        if cv2.contourArea(c) < 2500: continue
        motion = True
        (x,y,w,h) = cv2.boundingRect(c)
        cv2.rectangle(frame1, (x,y), (x+w,y+h), (0,0,255), 2)

    # Trigger Logic
    if motion:
        if time.time() - last_trigger > 2:
            print("!!! MOTION DETECTED !!!")
            
            # SEND '1' TO ARDUINO (Matches your working test)
            if ser:
                ser.write(b'1') 
            
            if pygame.mixer.get_init():
                try: pygame.mixer.music.play()
                except: pass
            
            last_trigger = time.time()
            
        cv2.putText(frame1, "ALARM!", (10,30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
    else:
        # TURN OFF IF NO MOTION (Optional)
        # Only send '0' if we are sure the alarm finished
        if time.time() - last_trigger > 2 and ser:
             ser.write(b'0')

    cv2.imshow("SECURITY", frame1)
    frame1 = frame2
    ret, frame2 = cap.read()

    if cv2.waitKey(1) & 0xFF == ord('q'): break

if ser: ser.close()
cap.release()
cv2.destroyAllWindows()