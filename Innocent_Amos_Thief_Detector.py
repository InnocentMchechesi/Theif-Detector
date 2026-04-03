"""
Innocent Amos Mchechesi
Thief Detector - Motion Detection System
==========================================
Detects unwanted motion in your premises using background subtraction.
Output: Motion detected (1) or No motion detected (0)

Usage:
    python Innocent_Amos_Thief_Detector.py

Controls:
    Press 'q' to quit the detector.
"""

import cv2
import numpy as np


# ─────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────
THRESHOLD_VALUE      = 25       # Pixel intensity diff to count as change
MIN_CONTOUR_AREA     = 5000     # Min area (px²) to flag as motion
BLUR_KERNEL_SIZE     = (21, 21) # Gaussian blur kernel for noise reduction
DILATE_ITERATIONS    = 2        # Dilation passes to fill contour gaps
OUTPUT_VIDEO_FILE    = "thief_detector_output.avi"
CAMERA_INDEX         = 0        # 0 = default webcam


def initialize_camera(index: int = 0) -> cv2.VideoCapture:
    """Step 1 – Get live video feed from webcam."""
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        raise RuntimeError(
            f"Cannot open camera at index {index}. "
            "Make sure your webcam is connected and not in use."
        )
    print("[INFO] Camera initialised successfully.")
    return cap


def read_reference_frame(cap: cv2.VideoCapture):
    """
    Step 2 – Read the very first frame and convert it to grayscale.
    This acts as the static background reference.
    """
    ret, frame = cap.read()
    if not ret:
        raise RuntimeError("Failed to read the first frame from the camera.")

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    reference = cv2.GaussianBlur(gray, BLUR_KERNEL_SIZE, 0)

    print("[INFO] Reference background frame captured.")
    return reference


def compute_absolute_difference(reference_frame, current_gray):
    """Step 3a – Compute absolute difference between reference and current frame."""
    return cv2.absdiff(reference_frame, current_gray)


def apply_threshold(diff_frame):
    """
    Step 4 – Threshold the diff image so only significant changes survive.
    Returns a binary (black/white) image.
    """
    _, thresh = cv2.threshold(
        diff_frame, THRESHOLD_VALUE, 255, cv2.THRESH_BINARY
    )
    # Dilate to fill small holes and connect nearby regions
    thresh = cv2.dilate(thresh, None, iterations=DILATE_ITERATIONS)
    return thresh


def find_contours(thresh_frame):
    """Step 5 – Find contours in the thresholded frame."""
    contours, _ = cv2.findContours(
        thresh_frame.copy(),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
    return contours


def detect_motion(frame, contours):
    """
    Step 6 – Check each contour's area.
    If large enough → motion detected → draw bounding box + 'UNSAFE' label.

    Returns:
        motion_flag (int): 1 if motion detected, 0 otherwise.
        annotated frame.
    """
    motion_detected = 0

    for contour in contours:
        if cv2.contourArea(contour) < MIN_CONTOUR_AREA:
            continue  # ignore small/noisy contours

        motion_detected = 1

        # Draw green bounding rectangle around the moving object
        (x, y, w, h) = cv2.boundingRect(contour)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    # ── Step 6 cont. – Overlay UNSAFE / SAFE status text ──────────────────
    if motion_detected:
        label      = "UNSAFE"
        text_color = (0, 0, 255)          # Red  (BGR)
        bg_color   = (0, 0, 180)
    else:
        label      = "SAFE"
        text_color = (0, 255, 0)          # Green (BGR)
        bg_color   = (0, 140, 0)

    # Semi-transparent banner in the top-right corner
    h_frame, w_frame = frame.shape[:2]
    font       = cv2.FONT_HERSHEY_DUPLEX
    font_scale = 1.0
    thickness  = 2
    (tw, th), baseline = cv2.getTextSize(label, font, font_scale, thickness)

    margin  = 10
    x1 = w_frame - tw - margin * 2
    y1 = margin
    x2 = w_frame - margin
    y2 = margin + th + baseline + 4

    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), bg_color, -1)
    cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

    cv2.putText(
        frame, label,
        (x1 + margin // 2, y2 - baseline),
        font, font_scale, text_color, thickness, cv2.LINE_AA
    )

    # Motion flag in top-left corner
    flag_text = f"Motion: {motion_detected}"
    cv2.putText(
        frame, flag_text,
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2, cv2.LINE_AA
    )

    return motion_detected, frame


def create_video_writer(cap: cv2.VideoCapture, filename: str) -> cv2.VideoWriter:
    """Create a VideoWriter to save the annotated live feed."""
    fps    = cap.get(cv2.CAP_PROP_FPS) or 20.0
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    writer = cv2.VideoWriter(filename, fourcc, fps, (width, height))
    print(f"[INFO] Saving output to '{filename}'  ({width}×{height} @ {fps:.1f} fps)")
    return writer


# ─────────────────────────────────────────────
# MAIN LOOP
# ─────────────────────────────────────────────
def main():
    print("=" * 55)
    print("       THIEF DETECTOR – Motion Detection System")
    print("=" * 55)
    print(f"  Threshold  : {THRESHOLD_VALUE}")
    print(f"  Min Area   : {MIN_CONTOUR_AREA} px²")
    print(f"  Press 'q'  : quit")
    print("=" * 55)

    # ── Step 1: Open camera ────────────────────────────────────────────────
    cap = initialize_camera(CAMERA_INDEX)

    # ── Step 2: Capture reference background frame ────────────────────────
    reference_frame = read_reference_frame(cap)

    # ── Step 5 (setup): Video writer ───────────────────────────────────────
    writer = create_video_writer(cap, OUTPUT_VIDEO_FILE)

    print("\n[INFO] Monitoring started. Watching for motion...\n")

    try:
        while True:
            # ── Step 3: Read current frame ─────────────────────────────────
            ret, frame = cap.read()
            if not ret:
                print("[WARNING] Frame grab failed – retrying...")
                continue

            # Pre-process current frame the same way as the reference
            current_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            current_gray = cv2.GaussianBlur(current_gray, BLUR_KERNEL_SIZE, 0)

            # ── Step 3b: Absolute difference ──────────────────────────────
            diff = compute_absolute_difference(reference_frame, current_gray)

            # ── Step 4: Threshold ─────────────────────────────────────────
            thresh = apply_threshold(diff)

            # ── Step 5: Find contours ─────────────────────────────────────
            contours = find_contours(thresh)

            # ── Step 6: Detect motion & annotate frame ────────────────────
            motion_flag, annotated = detect_motion(frame, contours)

            # Console output
            status = "⚠  MOTION DETECTED (1) – UNSAFE!" if motion_flag else "✓  No motion (0) – SAFE"
            print(f"\r[STATUS] {status:<45}", end="", flush=True)

            # ── Step 7: Display frames ────────────────────────────────────
            cv2.imshow("Thief Detector – Live Feed", annotated)
            cv2.imshow("Difference Frame",            diff)
            cv2.imshow("Threshold Frame",             thresh)

            # ── Save frame ────────────────────────────────────────────────
            writer.write(annotated)

            # Press 'q' to quit
            if cv2.waitKey(1) & 0xFF == ord("q"):
                print("\n\n[INFO] 'q' pressed – shutting down.")
                break

    finally:
        # ── Step 8: Release objects ───────────────────────────────────────
        cap.release()
        writer.release()
        cv2.destroyAllWindows()
        print("[INFO] Resources released. Goodbye!")


if __name__ == "__main__":
    main()
