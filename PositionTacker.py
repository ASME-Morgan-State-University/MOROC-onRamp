"""
Chalmers Phua Dec 2022
"""
import math
import time
import cv2
from pupil_apriltags import Detector

def main():
    # Doc: https://docs.opencv.org/3.4/d8/dfe/classcv_1_1VideoCapture.html#a57c0e81e83e60f36c83027dc2a188e80
    cap = cv2.VideoCapture(0)

    # Src: https://pypi.org/project/pupil-apriltags/
    at_detector = Detector(
        families="tag16h5",
        nthreads=1,
        quad_decimate=1.0,
        quad_sigma=0.0,
        refine_edges=1,
        decode_sharpening=0.25,
        debug=0
    )

    # Camera calibration parameters (fx, fy, cx, cy) in pixels
    # Replace with your actual camera intrinsics!
    camera_params = [600.0, 600.0, 320.0, 240.0]  # fx, fy, cx, cy (example values)
    tag_size = 0.064  # Tag size in meters (64mm)

    # Velocity tracking state
    prev_tracks = {}   # {tag_id: {"center": (x, y), "distance_mm": d, "vx_m_s":..., "vy_m_s":..., "vr_m_s":..., "speed_m_s":...}}
    prev_t = None

    # Src: https://github.com/Kazuhito00/AprilTag-Detection-Python-Sample/blob/main/sample.py
    window_name = "Test 1"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL | cv2.WINDOW_GUI_EXPANDED)
    cv2.resizeWindow(window_name, 1280, 720)  # optional initial size

    while True:
        ret, image = cap.read()
        if not ret:
            break

        debug_image = image
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        tags = at_detector.detect(
            gray,
            estimate_tag_pose=True,
            camera_params=camera_params,
            tag_size=tag_size
        )

        debug_image = process_image(debug_image, tags, [0, 1, 2])
        cv2.imshow(window_name, debug_image)
        cv2.waitKey(1)

def process_image(image, tags, targets):
    min_decision_margin = 40.0
    tags = [tag for tag in tags if getattr(tag, 'decision_margin', 100.0) > min_decision_margin]

    h, w = image.shape[:2]
    cx, cy = w // 2, h // 2

    tag_centers = {}  # {tag_id: (x, y)}

    for tag in tags:
        center = (int(tag.center[0]), int(tag.center[1]))
        tag_centers[tag.tag_id] = center

        centered_coords = (center[0] - cx, center[1] - cy)
        draw_tag(image, tag, centered_coords)

    # Midpoint between id 13 and id 10
    if 13 in tag_centers and 10 in tag_centers:
        c13 = tag_centers[13]
        c10 = tag_centers[10]
        mid = ((c13[0] + c10[0]) // 2, (c13[1] + c10[1]) // 2)

        cv2.circle(image, mid, 6, (255, 0, 255), -1)
        cv2.putText(image, "mid(13,10)", (mid[0] + 8, mid[1] - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 255), 2, cv2.LINE_AA)

        # Distance from midpoint to id 7 (pixels)
        if 7 in tag_centers:
            c7 = tag_centers[7]
            dist_px = math.hypot(c7[0] - mid[0], c7[1] - mid[1])

            cv2.line(image, mid, c7, (255, 255, 0), 2)
            cv2.putText(
                image,
                f"d(mid->7): {dist_px:.1f}px",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0),
                2,
                cv2.LINE_AA
            )
            print(f"Distance midpoint(10,13) -> id7: {dist_px:.2f} px")

    return image

def draw_tag(image, tag, centered_coords):
    center = (int(tag.center[0]), int(tag.center[1]))
    cv2.putText(
        image,
        f"id:{tag.tag_id} x:{centered_coords[0]} y:{centered_coords[1]}",
        (center[0] - 10, center[1] - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2,
        cv2.LINE_AA
    )

if __name__ == "__main__":
    main()