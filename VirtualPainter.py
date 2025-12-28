import cv2
import numpy as np
import os
import HandTrackingModule as htm

# Configuration
brushThickness = 25  # Increased for better visibility
eraserThickness = 80  # Increased for better erasing

# Menu items
menu_items = ["Pen", "Red", "Blue", "Green", "Eraser"]
current_tool = "Pen"
drawColor = (255, 0, 255)  # Default pink color


# Create header with menu
def create_header(width, selected_index=-1):
    header = np.zeros((100, width, 3), np.uint8)  # Reduced header height
    header[:] = (50, 50, 50)  # Dark gray background

    # Calculate button dimensions
    button_width = width // len(menu_items)

    for i, item in enumerate(menu_items):
        x_start = i * button_width
        x_end = (i + 1) * button_width

        # Button background color (highlight if selected)
        if i == selected_index:
            color = (100, 100, 100)  # Light gray for selected
        else:
            color = (70, 70, 70)  # Dark gray for unselected

        cv2.rectangle(header, (x_start, 0), (x_end, 100), color, -1)
        cv2.rectangle(header, (x_start, 0), (x_end, 100), (255, 255, 255), 2)

        # Text color based on menu item
        if item == "Red":
            text_color = (0, 0, 255)
        elif item == "Blue":
            text_color = (255, 0, 0)
        elif item == "Green":
            text_color = (0, 255, 0)
        elif item == "Eraser":
            text_color = (255, 255, 255)
        else:  # Pen
            text_color = (255, 0, 255)

        # Add text
        text_size = cv2.getTextSize(item, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
        text_x = x_start + (button_width - text_size[0]) // 2
        text_y = 60
        cv2.putText(header, item, (text_x, text_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, text_color, 2)

    return header


# Set larger window size
cap = cv2.VideoCapture(0)
cap.set(3, 1920)  # Increased width to 1920
cap.set(4, 1080)  # Increased height to 1080

detector = htm.handDetector(detectionCon=0.85, maxHands=1)
xp, yp = 0, 0
imgCanvas = np.zeros((1080, 1920, 3), np.uint8)  # Larger canvas

# Create a named window that can be maximized
cv2.namedWindow("Virtual Painter", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Virtual Painter", 1920, 1080)

print("Application started! Tips:")
print("- Sit further back from camera for larger drawing area")
print("- Use smooth hand movements")
print("- Press 'f' to toggle fullscreen")
print("- Press 'c' to clear canvas")
print("- Press 'q' to quit")

fullscreen = False

while True:
    success, img = cap.read()
    if not success:
        break

    # Flip image horizontally for mirror effect
    img = cv2.flip(img, 1)

    # Get image dimensions
    h, w, _ = img.shape

    # Create header (smaller to maximize drawing area)
    header = create_header(w)

    # Create a copy of the original image for display
    img_display = img.copy()

    # Add header to display image
    img_display[0:100, 0:w] = header  # Reduced header area

    img = detector.findHands(img)
    lmList = detector.findPosition(img, draw=False)

    if len(lmList) != 0:
        x1, y1 = lmList[8][1:]  # Index finger tip

        fingers = detector.fingersUp()

        # Check if only index finger is up (selection mode)
        if fingers[1] and not fingers[2]:
            cv2.circle(img_display, (x1, y1), 20, (0, 255, 255), cv2.FILLED)

            # Check if finger is in header area for menu selection
            if y1 < 100:  # Adjusted for smaller header
                button_width = w // len(menu_items)
                selected_index = x1 // button_width

                if selected_index < len(menu_items):
                    current_tool = menu_items[selected_index]

                    # Update drawing color based on selected tool
                    if current_tool == "Red":
                        drawColor = (0, 0, 255)  # Red in BGR
                    elif current_tool == "Blue":
                        drawColor = (255, 0, 0)  # Blue in BGR
                    elif current_tool == "Green":
                        drawColor = (0, 255, 0)  # Green in BGR
                    elif current_tool == "Eraser":
                        drawColor = (0, 0, 0)  # Black for eraser
                    else:  # Pen (default pink)
                        drawColor = (255, 0, 255)  # Pink in BGR

                    print(f"Selected: {current_tool}")

                    # Update header with selection
                    header = create_header(w, selected_index)
                    img_display[0:100, 0:w] = header

        # Check if both index and middle fingers are up (drawing mode)
        elif fingers[1] and fingers[2]:
            # Only draw if not in header area
            if y1 > 120:  # Increased margin below header
                if xp == 0 and yp == 0:
                    xp, yp = x1, y1

                if current_tool == "Eraser":
                    # Eraser - draw thick black lines to "erase"
                    cv2.line(imgCanvas, (xp, yp), (x1, y1), (0, 0, 0), eraserThickness)
                    # Show eraser preview
                    cv2.circle(img_display, (x1, y1), eraserThickness // 2, (255, 255, 255), 2)
                else:
                    # Regular drawing with selected color
                    cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, brushThickness)
                    # Show brush preview
                    cv2.circle(img_display, (x1, y1), brushThickness // 2, drawColor, 2)

                xp, yp = x1, y1
            else:
                xp, yp = 0, 0  # Reset when entering header area
        else:
            xp, yp = 0, 0  # Reset when not in drawing mode
    else:
        xp, yp = 0, 0  # Reset when no hand detected

    # Merge canvas with webcam feed for single window display
    img_gray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
    _, img_inv = cv2.threshold(img_gray, 1, 255, cv2.THRESH_BINARY_INV)
    img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)

    # Ensure proper sizing
    img_inv = cv2.resize(img_inv, (w, h))
    imgCanvas_resized = cv2.resize(imgCanvas, (w, h))

    # Blend: remove drawn areas from webcam feed, then add canvas
    img_display = cv2.bitwise_and(img_display, img_inv)
    img_display = cv2.bitwise_or(img_display, imgCanvas_resized)

    # Add header back on top
    img_display[0:100, 0:w] = header

    # Add status information (smaller font, less intrusive)
    status_text = f"Tool: {current_tool} | 1 Finger: Select | 2 Fingers: Draw"
    cv2.putText(img_display, status_text, (10, h - 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # Add controls information
    controls_text = "Press 'c': Clear | 'f': Fullscreen | 'q': Quit"
    cv2.putText(img_display, controls_text, (10, h - 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # Show current color/tool indicator (smaller, less intrusive)
    indicator_size = 30
    indicator_x = w - 50
    indicator_y = 120

    if current_tool == "Eraser":
        cv2.rectangle(img_display, (indicator_x, indicator_y),
                      (indicator_x + indicator_size, indicator_y + indicator_size),
                      (100, 100, 100), -1)
        cv2.putText(img_display, "E", (indicator_x + 10, indicator_y + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    else:
        cv2.rectangle(img_display, (indicator_x, indicator_y),
                      (indicator_x + indicator_size, indicator_y + indicator_size),
                      drawColor, -1)
        cv2.rectangle(img_display, (indicator_x, indicator_y),
                      (indicator_x + indicator_size, indicator_y + indicator_size),
                      (255, 255, 255), 1)

    # Display the image
    cv2.imshow("Virtual Painter", img_display)

    key = cv2.waitKey(1)
    if key == ord('q'):
        break
    elif key == ord('c'):
        imgCanvas = np.zeros((1080, 1920, 3), np.uint8)  # Clear canvas
        print("Canvas cleared!")
    elif key == ord('f'):
        # Toggle fullscreen
        fullscreen = not fullscreen
        if fullscreen:
            cv2.setWindowProperty("Virtual Painter", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        else:
            cv2.setWindowProperty("Virtual Painter", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_NORMAL)
    elif key == ord('s'):
        # Save drawing
        cv2.imwrite("my_drawing.png", imgCanvas)
        print("Drawing saved as my_drawing.png")

cap.release()
cv2.destroyAllWindows()





















