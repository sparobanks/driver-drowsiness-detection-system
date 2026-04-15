# AI Driver Drowsiness Detection System

## Overview

This project is a real-time AI-based driver monitoring system that detects drowsiness, yawning, and distraction using computer vision.

It uses webcam input to analyse facial landmarks and provides alerts when fatigue is detected. The system also logs events and visualises them through an interactive dashboard.

SEE VIDEO DEMONSTRATION ON LINKEDIN: https://www.linkedin.com/posts/sparobanks_i-built-an-system-that-detects-driver-drowsiness-activity-7450317510870093825-M4CQ

## Key Features

* Real-time face and landmark detection
* Eye Aspect Ratio (EAR) for drowsiness detection
* Mouth Aspect Ratio (MAR) for yawn detection
* Blink and yawn counting
* Head pose estimation (driver distraction detection)
* Fatigue scoring system
* Audio alert system
* Event logging (CSV)
* Streamlit dashboard for analytics

## Tech Stack

* Python
* OpenCV
* MediaPipe
* NumPy
* Streamlit
* Pandas
* Matplotlib

## Dashboard Features

* Event statistics (blinks, yawns, alerts)
* Fatigue score trends over time
* Event distribution charts
* Recent event logs
* CSV export functionality

## How to Run

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run detection system

```bash
python app/main.py
```

### 3. Run dashboard

```bash
streamlit run app/dashboard.py
```


## Project Structure

```bash
app/
├── main.py
├── detector.py
├── metrics.py
├── alert.py
├── logger.py
├── config.py
├── dashboard.py
```

---

## Future Improvements

* YOLO-based phone detection
* Screenshot capture on alerts
* Cloud deployment
* Mobile integration

## Author

Jasper Chinedu Nwangere
