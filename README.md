# GuardianAI – Smart Motion Detection Security System

GuardianAI is a hybrid Arduino and Python based security system that detects motion in real time and triggers an automated alert workflow including a physical alarm, webcam capture, and audio alert via a Bluetooth speaker.

The project demonstrates practical integration of hardware sensors with computer vision and serial communication.

## Key Features

- Real-time motion detection using PIR sensor and OpenCV  
- Physical alert using LED and buzzer controlled by Arduino  
- Automatic webcam image capture on motion detection  
- Alarm playback through Bluetooth speaker  
- Serial communication between Arduino and Python  
- Modular and extensible design  

## Hardware Components

- Arduino UNO  
- PIR Motion Sensor  
- LED  
- Buzzer  
- USB Webcam  
- Bluetooth Speaker  

## Software and Technologies

- Python 3  
- OpenCV  
- PySerial  
- Audio playback library  
- Arduino IDE  

## System Architecture

PIR Sensor → Arduino → Serial USB → Python Script  
Python Script → LED, Buzzer, Webcam, Bluetooth Speaker  

## How to Run

1. Upload the Arduino code to the Arduino UNO  
2. Connect the Arduino to the PC using USB  
3. Connect the USB webcam and Bluetooth speaker  
4. Install the required Python libraries:
   ```bash
   pip install opencv-python pyserial playsound
