import cv2
import time
import winsound
import threading
from datetime import datetime
# SETTINGS
CAMERA_INDEX = 0
DETECTION_SECONDS = 4
MIN_TARGET_AREA = 1000
CANNY_LOW = 50
CANNY_HIGH = 150
APPROXIMATION_FACTOR = 0.02
# GLOBAL VARIABLES
beeping = False
detection_count = 0
# CONTINUOUS BEEP
def beep_loop():
    global beeping
    while beeping:
        try:
            winsound.Beep(1000, 250)
        except:
            break
        time.sleep(0.15)
# START BEEP
def start_beeping():
    global beeping
    beeping = True
    thread = threading.Thread(
        target=beep_loop
    )
    thread.daemon = True
    thread.start()
# STOP BEEP
def stop_beeping():
    global beeping
    beeping = False
# CAMERA
camera = cv2.VideoCapture(
    CAMERA_INDEX
)
if not camera.isOpened():
    print("ERROR: Camera could not be opened.")
    exit()
# CAMERA WINDOW
cv2.namedWindow(
    "Target Detection",
    cv2.WINDOW_NORMAL
)
cv2.resizeWindow(
    "Target Detection",
    1000,
    700
)
print()
print("=" * 50)
print("SMART TARGET DETECTION")
print("=" * 50)
print()
print("Camera started.")
print("Show the target to the camera.")
print("Press Q to quit.")
print()
# TARGET STATE
target_was_detected = False
# MAIN LOOP
while True:
    # READ CAMERA FRAME
    success, frame = camera.read()
    if not success:
        print("Could not read camera frame.")
        break
    # CREATE COPY
    display = frame.copy()
    # GRAYSCALE
    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )
    # BLUR
    blurred = cv2.GaussianBlur(
        gray,
        (7, 7),
        0
    )
    # EDGE DETECTION
    edges = cv2.Canny(
        blurred,
        CANNY_LOW,
        CANNY_HIGH
    )
    # FIND CONTOURS
    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
    # TARGET VARIABLES
    target_found = False
    target_contour = None
    target_area = 0
    center_x = 0
    center_y = 0
    # CHECK CONTOURS
    for contour in contours:
        area = cv2.contourArea(
            contour
        )
        # Ignore small objects
        if area < MIN_TARGET_AREA:
            continue
        # Perimeter
        perimeter = cv2.arcLength(
            contour,
            True
        )
        if perimeter == 0:

            continue
        # Approximate shape
        approx = cv2.approxPolyDP(
            contour,
            APPROXIMATION_FACTOR * perimeter,
            True
        )
        # TARGET = PENTAGON
        if len(approx) != 5:
            continue
        # Convex check
        if not cv2.isContourConvex(
            approx
        ):
            continue
        # TARGET FOUND
        target_found = True
        target_contour = approx
        target_area = area
        # FIND CENTER
        moments = cv2.moments(
            approx
        )
        if moments["m00"] != 0:
            center_x = int(
                moments["m10"] /
                moments["m00"]
            )
            center_y = int(
                moments["m01"] /
                moments["m00"]
            )
        break
    # NORMAL CAMERA DISPLAY
    if not target_found:
        cv2.putText(
            display,
            "SEARCHING FOR TARGET...",
            (30, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 0, 255),
            2
        )
        cv2.putText(
            display,
            f"DETECTIONS: {detection_count}",
            (30, 85),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2
        )
    # NEW TARGET DETECTION
    if (
        target_found
        and
        not target_was_detected
    ):
        # INCREASE COUNT
        detection_count += 1
        # DRAW TARGET IN RED
        cv2.drawContours(
            display,
            [target_contour],
            -1,
            (0, 255, 0),
            4
        )
        # BOUNDING BOX 
        x, y, w, h = cv2.boundingRect(
            target_contour
        )
        cv2.rectangle(
            display,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            3
        )
        # CENTER    
        cv2.circle(
            display,
            (center_x, center_y),
            7,
            (0, 255, 0),
            -1
        )
        # TIME
        current_time = datetime.now().strftime(
            "%H:%M:%S"
        )
        current_date = datetime.now().strftime(
            "%d-%m-%Y"
        )
        # START BEEP
        start_beeping()
        # 4 SECOND DETECTION SCREEN
        start_time = time.time()
        while True:
            elapsed = (
                time.time() -
                start_time
            )
            remaining = (
                DETECTION_SECONDS -
                elapsed
            )
            # STOP AFTER 4 SECONDS
            if remaining <= 0:
                break
            # CREATE DETECTION SCREEN
            detection_screen = display.copy()
            screen_height, screen_width = (
                detection_screen.shape[:2]
            )
            # DARK INFORMATION PANEL
            panel_height = 190
            panel_y = (
                screen_height -
                panel_height
            )
            overlay = detection_screen.copy()
            cv2.rectangle(
                overlay,
                (0, panel_y),
                (
                    screen_width,
                    screen_height
                ),
                (0, 0, 0),
                -1
            )
            cv2.addWeighted(
                overlay,
                0.75,
                detection_screen,
                0.25,
                0,
                detection_screen
            )
            # TITLE
            cv2.putText(
                detection_screen,
                "!!! TARGET DETECTED !!!",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 255, 0),
                3
            )
            # DETAILS
            cv2.putText(
                detection_screen,
                f"DETECTION NUMBER: {detection_count}",
                (30, panel_y + 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 0),
                2
            )
            cv2.putText(
                detection_screen,
                f"DATE: {current_date}",
                (30, panel_y + 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 0, 255),
                2
            )
            cv2.putText(
                detection_screen,
                f"TIME: {current_time}",
                (30, panel_y + 95),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 0, 255),
                2
            )
            cv2.putText(
                detection_screen,
                f"TARGET AREA: {int(target_area)} px",
                (30, panel_y + 125),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 0, 255),
                2
            )
            cv2.putText(
                detection_screen,
                f"CENTER: ({center_x}, {center_y})",
                (30, panel_y + 155),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 0, 255),
                2
            )
            # COUNTDOWN
            countdown = (
                f"{remaining:.1f} SEC"
            )
            text_size = cv2.getTextSize(
                countdown,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                2
            )[0]
            countdown_x = (
                screen_width -
                text_size[0] -
                30
            )
            cv2.putText(
                detection_screen,
                countdown,
                (
                    countdown_x,
                    50
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 0, 255),
                3
            )
            # SHOW DETECTION SCREEN
            cv2.imshow(
                "Target Detection",
                detection_screen
            )
            # KEEP WINDOW RESPONSIVE
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                stop_beeping()
                camera.release()
                cv2.destroyAllWindows()
                exit()
        # STOP BEEP AFTER 4 SECONDS
        stop_beeping()
        # WAIT FOR TARGET TO DISAPPEAR
        target_was_detected = True
        continue
    # UPDATE TARGET STATE
    target_was_detected = target_found
    # SHOW NORMAL CAMERA
    cv2.imshow(
        "Target Detection",
        display
    )  
    # KEYBOARD
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
# CLEANUP
stop_beeping()
camera.release()
cv2.destroyAllWindows()
print()
print("Program closed.")
print(
    f"Total detections: {detection_count}"
)