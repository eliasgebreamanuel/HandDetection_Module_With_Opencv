# import cv2
# import time
# import os
# import HandTrackingModule as htm
#
# wCam, hCam = 640, 480
# cap = cv2.VideoCapture(0)
# cap.set(3, wCam)
# cap.set(4, hCam)
#
# folderPath = "Images"
# myList = os.listdir(folderPath)
#
# # Sort numerically based on the number in the filename
# myList.sort(key=lambda x: int(os.path.splitext(x)[0]))
#
# print(myList)
#
# overlayList = []
# pTime = 0
# for imPath in myList:
#     image = cv2.imread(f'{folderPath}/{imPath}')
#     print(f'{folderPath}/{imPath}')
#     overlayList.append(image)
# detector = htm.handDetector(detectionCon=0.75)
#
# tipIds = [4, 8, 12, 16, 20]
#
# while True:
#     success, img = cap.read()
#
#
#     if not success:
#         break
#
#     img = detector.findHands(img)
#     lmList = detector.findPosition(img, draw=False)
#     # print(lmList)
#
#     if len(lmList) != 0:
#         fingers = []
#         if lmList[tipIds[0]][1] > lmList[tipIds[0] - 1][1]:
#             fingers.append(1)
#         else:
#             fingers.append(0)
#         for id in range(0, 5):
#             if lmList[tipIds[id]][2] < lmList[tipIds[id] - 2][2]:
#                 fingers.append(1)
#             else:
#                 fingers.append(0)
#         #print(fingers)
#         totalFingers = fingers.count(1)
#         print(totalFingers)
#         h, w, c = overlayList[totalFingers - 1].shape
#         img[0:h, 0:w] = overlayList[totalFingers -1]
#
#     cTime = time.time()
#     fps = 1 / (cTime - pTime)
#     pTime = cTime
#
#     cv2.putText(img, f'FPS: {int(fps)}', (400, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
#     cv2.imshow("Image", img)
#     cv2.waitKey(1)


# import cv2
# import time
# import os
# import HandTrackingModule as htm
#
# # -----------------------------
# # Setup
# # -----------------------------
# wCam, hCam = 640, 480
# cap = cv2.VideoCapture(0)
# cap.set(3, wCam)
# cap.set(4, hCam)
#
# folderPath = "Images"
# myList = os.listdir(folderPath)
#
# # Sort numerically based on the number in the filename
# myList.sort(key=lambda x: int(os.path.splitext(x)[0]))
# print(myList)
#
# overlayList = []
# for imPath in myList:
#     image = cv2.imread(f'{folderPath}/{imPath}')
#     print(f'{folderPath}/{imPath}')
#     overlayList.append(image)
#
# pTime = 0
#
# # Initialize Hand Detector
# detector = htm.handDetector(detectionCon=0.75)
#
# # Finger tip IDs (from MediaPipe hand landmarks)
# tipIds = [4, 8, 12, 16, 20]
#
# # -----------------------------
# # Main Loop
# # -----------------------------
# while True:
#     success, img = cap.read()
#     if not success:
#         break
#
#     img = detector.findHands(img)
#     lmList = detector.findPosition(img, draw=False)
#
#     if len(lmList) != 0:
#         fingers = []
#
#         # -----------------------------
#         # Thumb Logic
#         # -----------------------------
#         # Assuming the hand is facing palm towards camera.
#         # For right hand: thumb tip x > thumb joint x → open
#         # For left hand: thumb tip x < thumb joint x → open
#         if lmList[tipIds[0]][1] > lmList[tipIds[0] - 1][1]:
#             fingers.append(1)
#         else:
#             fingers.append(0)
#
#         # -----------------------------
#         # Other 4 Fingers Logic
#         # -----------------------------
#         for id in range(1, 5):  # ✅ Start from index 1 (index finger)
#             if lmList[tipIds[id]][2] < lmList[tipIds[id] - 2][2]:
#                 fingers.append(1)
#             else:
#                 fingers.append(0)
#
#         # Count total raised fingers
#         totalFingers = fingers.count(1)
#         print(f"Detected Fingers: {fingers} → Total: {totalFingers}")
#
#         # Display corresponding image
#         if totalFingers > 0 and totalFingers <= len(overlayList):
#             h, w, c = overlayList[totalFingers - 1].shape
#             img[0:h, 0:w] = overlayList[totalFingers - 1]
#
#     # -----------------------------
#     # FPS Display
#     # -----------------------------
#     cTime = time.time()
#     fps = 1 / (cTime - pTime)
#     pTime = cTime
#
#     cv2.putText(img, f'FPS: {int(fps)}', (400, 70),
#                 cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
#
#     cv2.imshow("Image", img)
#     cv2.waitKey(1)



import cv2
import time
import os
import HandTrackingModule as htm

# -----------------------------
# Setup
# -----------------------------
wCam, hCam = 640, 480
cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)

folderPath = "Images"
myList = os.listdir(folderPath)

# Sort numerically based on the number in the filename
myList.sort(key=lambda x: int(os.path.splitext(x)[0]))
print(myList)

overlayList = []
for imPath in myList:
    image = cv2.imread(f'{folderPath}/{imPath}')
    print(f'{folderPath}/{imPath}')
    overlayList.append(image)

pTime = 0
detector = htm.handDetector(detectionCon=0.75)
tipIds = [4, 8, 12, 16, 20]

# -----------------------------
# Main Loop
# -----------------------------
while True:
    success, img = cap.read()
    if not success:
        break

    img = detector.findHands(img)
    lmList = detector.findPosition(img, draw=False)

    if len(lmList) != 0:
        fingers = []

        # Thumb logic
        if lmList[tipIds[0]][1] > lmList[tipIds[0] - 1][1]:
            fingers.append(1)
        else:
            fingers.append(0)

        # Other fingers
        for id in range(1, 5):
            if lmList[tipIds[id]][2] < lmList[tipIds[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        totalFingers = fingers.count(1)
        print(f"Detected Fingers: {fingers} → Total: {totalFingers}")

        # Show image based on number of fingers
        if totalFingers == 0:
            # Show 6.jpeg when no fingers are up
            h, w, c = overlayList[5].shape   # index 5 → sixth image (6.jpeg)
            img[0:h, 0:w] = overlayList[5]
        else:
            if totalFingers <= len(overlayList):
                h, w, c = overlayList[totalFingers - 1].shape
                img[0:h, 0:w] = overlayList[totalFingers - 1]
                cv2.rectangle(img, (20, 225), (170, 425), (0, 255, 0), cv2.FILLED)
                cv2.putText(img, str(totalFingers), (45, 375), cv2.FONT_HERSHEY_PLAIN, 10, (255, 0, 0), 25)

    # -----------------------------
    # FPS Display
    # -----------------------------
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime

    cv2.putText(img, f'FPS: {int(fps)}', (400, 70),
                cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)

    cv2.imshow("Image", img)
    cv2.waitKey(1)

