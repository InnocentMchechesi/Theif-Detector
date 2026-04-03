# 🔍 Thief Detector — Motion Detection System

A real-time motion detection system that monitors your premises via webcam and raises an alarm when an intruder is detected using **Background Subtraction** with OpenCV.

---

## 📌 Overview

| | |
|---|---|
| **Input** | Live video feed from webcam |
| **Output** | Motion detected **(1)** / No motion detected **(0)** |
| **Method** | Background subtraction via `cv2.absdiff()` |
| **Alert** | `UNSAFE` label in red + green bounding box |
| **Saves** | Annotated output video to disk |

---

## 🗂️ Project Structure

```
Thief_Detector/
│
├── Thief_Detector.ipynb       # Jupyter Notebook (step-by-step)
├── thief_detector.py          # Standalone Python script
├── thief_detector_output.avi  # Saved output video (generated on run)
└── README.md                  # This file
```

---

## ⚙️ How It Works

```
Webcam Feed
    │
    ▼
┌─────────────────────────────┐
│  Frame 1 → Reference BG     │  Grayscale + Gaussian Blur
└─────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐
│  Current Frame               │  Grayscale + Gaussian Blur
└─────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐
│  cv2.absdiff()               │  Pixel-wise absolute difference
└─────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐
│  cv2.threshold()             │  Binary mask of changed regions
│  + cv2.dilate()              │  Fill gaps in detected regions
└─────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐
│  cv2.findContours()          │  Extract regions of motion
└─────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐
│  contourArea > threshold?    │
│  YES → Motion = 1 → UNSAFE  │  Red label + green bounding box
│  NO  → Motion = 0 → SAFE    │  Green label
└─────────────────────────────┘
    │
    ▼
 Save Video + Display Windows
```

---

## 🚀 Getting Started

### 1. Clone / Download the project

```bash
git clone https://github.com/your-username/thief-detector.git
cd thief-detector
```

### 2. Install Dependencies

```bash
pip install opencv-python numpy
```

### 3. Run the Notebook

Open `Thief_Detector.ipynb` in Jupyter and run cells top-to-bottom:

```bash
jupyter notebook Thief_Detector.ipynb
```

### 4. Run the Python Script

```bash
python thief_detector.py
```

> Press **`q`** in any OpenCV window to quit and save the output video.

---

## 🛠️ Configuration

All tunable parameters are at the top of both files:

| Parameter | Default | Description |
|---|---|---|
| `THRESHOLD_VALUE` | `25` | Pixel intensity change sensitivity. Lower = more sensitive |
| `MIN_CONTOUR_AREA` | `5000` | Minimum area (px²) to classify as motion |
| `BLUR_KERNEL_SIZE` | `(21, 21)` | Gaussian blur kernel — reduces noise |
| `DILATE_ITERATIONS` | `2` | Fills gaps in detected motion regions |
| `CAMERA_INDEX` | `0` | `0` = default webcam; change for external cameras |
| `OUTPUT_VIDEO_FILE` | `thief_detector_output.avi` | Path for saved output video |

---

## 🖥️ Output Windows

Three windows are displayed during detection:

| Window | Description |
|---|---|
| **Thief Detector — Live Feed** | Annotated webcam feed with status label and bounding boxes |
| **Difference Frame** | Raw pixel difference between reference and current frame |
| **Threshold Frame** | Binary mask highlighting regions of motion |

---

## 📊 Output Labels

| Label | Color | Motion Flag | Meaning |
|---|---|---|---|
| `SAFE` | 🟢 Green | `0` | No motion detected — premises are secure |
| `UNSAFE` | 🔴 Red | `1` | Motion detected — intruder alert! |

---

## 📋 Notebook Steps & Marks

| Step | Description | Marks |
|---|---|---|
| 1 | Get live video feed from webcam | 10 |
| 2 | Read first frame → grayscale → store as reference background | 10 |
| 3 | Setup VideoWriter to save the live feed | 5 |
| 4 | Compute `cv2.absdiff()` between current and reference frame | 20 |
| 5 | Apply `cv2.threshold()` + dilation | 5 |
| 6 | Find contours with `cv2.findContours()` | 10 |
| 7 | Check contour area → draw rectangle → display **UNSAFE** in red | 30 |
| 8 | Display live feed, difference & threshold windows | 10 |
| 9 | Release camera, writer & destroy all windows | 5 |
| **Total** | | **105** |

---

## 📦 Dependencies

| Library | Version | Purpose |
|---|---|---|
| `opencv-python` | ≥ 4.0 | Video capture, image processing, display |
| `numpy` | ≥ 1.18 | Array operations |

Install all at once:

```bash
pip install opencv-python numpy
```

---

## ⚠️ Troubleshooting

**Camera won't open**
- Ensure no other app (Zoom, Teams, etc.) is using the webcam
- Try changing `CAMERA_INDEX` to `1` or `2` for external cameras

**Too many false alarms**
- Increase `THRESHOLD_VALUE` (e.g. `40`) to reduce sensitivity
- Increase `MIN_CONTOUR_AREA` (e.g. `8000`) to ignore small movements

**Missing motion detection**
- Decrease `THRESHOLD_VALUE` (e.g. `15`) to increase sensitivity
- Decrease `MIN_CONTOUR_AREA` (e.g. `2000`) to catch smaller movements

**Flickering / noisy detections**
- Increase `BLUR_KERNEL_SIZE` (e.g. `(31, 31)`) for stronger smoothing
- Increase `DILATE_ITERATIONS` (e.g. `3`) to better fill contour gaps

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).

---

## 👤 Author

Built as part of an **Image Processing** assignment to demonstrate real-time motion detection using background subtraction techniques with OpenCV.
