# import cv2
# import time
# import numpy as np
# import HandTrackingModule as htm
# import math
# # from ctypes import cast, POINTER
# # from comtypes import CLSCTX_ALL
# # from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
# wCam, hCam = 640, 480
# cap = cv2.VideoCapture(0)
# cap.set(3, wCam)
# cap.set(4, hCam)
# pTime =0
#
# detector = htm.handDetector(detectionCon=0.7)
#
#
# # devices = AudioUtilities.GetSpeakers()
# # interface = devices.Activate(
# #     IAudioEndpointVolume._iid_, CLSCTX_ALL, None
# # )
# # volume = cast(interface, POINTER(IAudioEndpointVolume))
# # volume.GetMute()
# # volume.GetMasterVolumeLevel()
# # volume.GetVolumeRange()
# # print(volume.GetVolumeRange())
# # volume.SetMasterVolumeLevel(-20.0, None)
# import pulsectl
# # Connect to PulseAudio
# pulse = pulsectl.Pulse('volume-hand-control')
#
# # Get default output device (sink)
# sink = pulse.sink_list()[0]
#
# # Get volume of all channels
# volumes = sink.volume.values  # List of channel volumes (0.0 to 1.0)
#
# # Print each channel's volume as percentage
# for i, v in enumerate(volumes):
#     print(f"Channel {i}: {v*100:.1f}%")
#
# # Optionally, print average volume
# avg_volume = sum(volumes) / len(volumes)
# print(f"Average volume: {avg_volume*100:.1f}%")
# while True:
#     success, img = cap.read()
#     img = detector.findHands(img)
#     lmList = detector.findPosition(img, draw=False)
#     if len(lmList) != 0:
#         # print(lmList[2])
#         x1, y1 = lmList[4][1], lmList[4][2]
#         x2, y2 = lmList[8][1], lmList[8][2]
#         cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
#
#         cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
#         cv2.circle(img, (x2, y2), 15, (255, 0, 255), cv2.FILLED)
#         cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
#         cv2.circle(img, (cx, cy), 15, (255, 0, 255), cv2.FILLED)
#
#         length = math.hypot(x2 - x1, y2 - y1)
#         print(length)
#         if length <=50:
#             cv2.circle(img, (cx, cy), 15, (0, 255, 0), cv2.FILLED)
#
#     cTime  = time.time()
#     fps = 1/(cTime-pTime)
#     pTime=cTime
#     cv2.putText(img, f'FPS: {int(fps)}', (40, 70), cv2.FONT_HERSHEY_PLAIN, 2, (250,0, 0), 3)
#     cv2.imshow("Img", img)
#     cv2.waitKey(1)



import cv2
import time
import math
import numpy as np
import HandTrackingModule as htm
import pulsectl

# Camera settings
wCam, hCam = 640, 480
cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)

pTime = 0

detector = htm.handDetector(detectionCon=0.7)

pulse = pulsectl.Pulse('volume-hand-control')
sink = pulse.sink_list()[0]

minVol, maxVol = 0.0, 1.0

minLen, maxLen = 20, 200

while True:
    success, img = cap.read()
    img = detector.findHands(img)
    lmList = detector.findPosition(img, draw=False)

    if len(lmList) != 0:
        # Tip of thumb and index finger
        x1, y1 = lmList[4][1], lmList[4][2]
        x2, y2 = lmList[8][1], lmList[8][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        # Draw circles and line between fingers
        cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
        cv2.circle(img, (x2, y2), 15, (255, 0, 255), cv2.FILLED)
        cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
        cv2.circle(img, (cx, cy), 15, (255, 0, 255), cv2.FILLED)

        length = math.hypot(x2 - x1, y2 - y1)

        vol = np.interp(length, [minLen, maxLen], [minVol, maxVol])
        pulse.volume_set_all_chans(sink, vol)

        volBar = np.interp(length, [minLen, maxLen], [400, 150])
        cv2.rectangle(img, (50, 150), (85, 400), (0, 0, 0), 3)
        cv2.rectangle(img, (50, int(volBar)), (85, 400), (0, 255, 0), cv2.FILLED)
        volPercent = int(vol * 100)
        cv2.putText(img, f'{volPercent} %', (40, 430), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 3)

        if length <= minLen + 10:
            cv2.circle(img, (cx, cy), 15, (0, 0, 255), cv2.FILLED)

    # FPS counter
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime
    cv2.putText(img, f'FPS: {int(fps)}', (40, 70), cv2.FONT_HERSHEY_PLAIN, 2, (250, 0, 0), 3)

    cv2.imshow("Img", img)
    cv2.waitKey(1)
