import cv2

print("--- TESTING CAMERAS ---")

# Try numbers 0 through 3
for index in range(4):
    print(f"Testing Camera Index: {index}...")
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    
    if cap.isOpened():
        print(f"--> SUCCESS! Camera {index} is working.")
        print("    (Check the popup window to see which camera this is)")
        
        while True:
            ret, frame = cap.read()
            if not ret: break
            
            # Write the number on the video so you can't miss it
            cv2.putText(frame, f"THIS IS CAMERA {index}", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.imshow(f"Camera {index}", frame)
            
            # Press 'q' to close this window and try the next camera
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    else:
        print(f"--> Camera {index} failed to open.")