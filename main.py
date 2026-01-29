import cv2
import serial
import time
import serial.tools.list_ports
from ultralytics import YOLO
import pygame
import os
import winsound

# --- CONFIGURATION ---
# UPDATED: Matches your exact filename
SOUND_FILE = "alert.wav.wav" 
TARGET_ANIMALS = [16, 17, 18, 19, 20, 21, 22, 23, 63] 

# --- 1. SETUP SOUND (Bluetooth/Speaker Check) ---
print("🔊 TESTING AUDIO SYSTEM...")
sound_enabled = False
try:
    pygame.mixer.init()
    if os.path.exists(SOUND_FILE):
        pygame.mixer.music.load(SOUND_FILE)
        print(f"✅ Found Sound File: {SOUND_FILE}")
        pygame.mixer.music.play() # Play ONCE at startup to test speaker
        sound_enabled = True
    else:
        print(f"⚠️ ERROR: Could not find '{SOUND_FILE}'. Check folder!")
except Exception as e:
    print(f"⚠️ Audio Error: {e}")

# If sound file failed, beep system speaker
if not sound_enabled:
    winsound.Beep(1000, 500) 
    print(">>> USING SYSTEM BEEP INSTEAD <<<")

# --- 2. AUTO-CONNECT TO ARDUINO ---
print("\n🔌 SEARCHING FOR ARDUINO...")
arduino_port = None
ports = list(serial.tools.list_ports.comports())

for p in ports:
    if "Arduino" in p.description or "CH340" in p.description or "USB" in p.description:
        arduino_port = p.device
        print(f"✅ Found Arduino at {arduino_port}")
        break

if arduino_port:
    try:
        ser = serial.Serial(arduino_port, 9600, timeout=1)
        time.sleep(2) 
        print(">>> HARDWARE CONNECTED <<<")
        ser.write(b'1') # Flash lights to prove connection
        time.sleep(0.5)
        ser.write(b'0')
    except:
        print("❌ Port Busy. Close Arduino IDE.")
        ser = None
else:
    print("⚠️ NO ARDUINO FOUND. Running in Video-Only Mode.")
    ser = None

# --- 3. AUTO-CONNECT CAMERA ---
print("\n📷 SEARCHING FOR CAMERA...")
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) 
if not cap.isOpened():
    cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("❌ ERROR: No Camera found!")
    exit()

# --- 4. START SECURITY SYSTEM ---
print("\n🧠 LOADING AI MODEL...")
model = YOLO("yolov8n.pt")
print(">>> SYSTEM ARMED - SHOW ANIMAL TO TEST <<<")

last_state = "OFF"

while True:
    success, frame = cap.read()
    if not success: break

    # AI Detection
    results = model(frame, stream=True, verbose=False)
    animal_detected = False
    label_name = ""
    
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            
            if cls in TARGET_ANIMALS and conf > 0.5:
                animal_detected = True
                label_name = model.names[cls]
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                cv2.putText(frame, f"ALERT: {label_name.upper()}", (x1, y1-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    # Trigger Alarm
    if animal_detected:
        if last_state != "ON":
            print(f"!!! {label_name.upper()} DETECTED -> ALARM ON !!!")
            
            # 1. Send Signal to Arduino
            if ser: ser.write(b'1')
            
            # 2. Play Sound (File OR Backup Beep)
            if sound_enabled:
                if not pygame.mixer.music.get_busy():
                    pygame.mixer.music.play()
            else:
                winsound.Beep(2000, 200) # Backup beep
            
            last_state = "ON"
    else:
        if last_state != "OFF":
            print("... Area Clear ...")
            if ser: ser.write(b'0')
            last_state = "OFF"

    cv2.imshow("Guardian AI", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()
if ser: ser.close()