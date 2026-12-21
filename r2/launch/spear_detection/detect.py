import cv2
from ultralytics import YOLO

# 1. Load your custom-trained model
# Replace 'best.pt' with the actual path to your weights if it's in a different folder
model = YOLO(r'C:\Users\jeyaagastin\OneDrive\Desktop\spear_detection\runs\detect\weight2\weights\best.pt') 

# 2. Open the webcam (0 is usually the default camera)
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit()

print("Starting detection... Press 'q' to quit.")

while True:
    # Capture frame-by-frame
    ret, frame = cap.read()
    if not ret:
        break

    # 3. Run inference on the frame
    # conf=0.5 means it only shows detections it is 50% sure about
    results = model.predict(source=frame, conf=0.3, show=False)

    # 4. Visualize the results on the frame
    annotated_frame = results[0].plot()

    # Display the resulting frame
    cv2.imshow('Robocon 2026 - OBC Detection', annotated_frame)

    # Break the loop if 'q' is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release the capture and close windows
cap.release()
cv2.destroyAllWindows()