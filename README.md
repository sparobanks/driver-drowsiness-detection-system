# Driver Drowsiness Detection System

![Python](https://img.shields.io/badge/python-3.9%20to%203.12-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-4.11-5C3EE8)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Face%20Mesh-0097A7)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B)

**A real-time computer vision system that watches a driver through a webcam and warns them when they show signs
of tiredness or stop looking at the road.**

It tracks the driver's eyes, mouth and head position from a normal webcam, works out a fatigue score from 0 to 100,
and sounds an alarm when the driver needs to take a break. Every event is logged, and a dashboard shows what
happened over the session.

▶️ **[Watch the video demo on LinkedIn](https://www.linkedin.com/posts/sparobanks_i-built-an-system-that-detects-driver-drowsiness-activity-7450317510870093825-M4CQ)**

---

## Why it matters

Tired driving is a major cause of road accidents, and drivers often don't notice how tired they are until it is too
late. This project shows how a cheap webcam and open-source computer vision can spot the early warning signs
(long eye closures, yawning and looking away from the road) and alert the driver in real time.

---

## What it detects

| Sign | How it is measured | When it triggers |
|---|---|---|
| **Eyes closing** | Eye Aspect Ratio (EAR): how open the eyes are, from 6 points around each eye | Eyes stay below 0.23 for 20 frames in a row (about 0.7 seconds) |
| **Blinks** | A short dip in EAR | Eyes closed for 3 frames or fewer |
| **Yawning** | Mouth Aspect Ratio (MAR): how wide the mouth is open, from 8 points around the lips | Mouth stays above 0.60 for 15 frames in a row |
| **Looking away** | Head turn angle, from where the nose sits between the edges of the face | Head turned more than 18° left or right |

### Fatigue score

Each frame, the signs above are combined into one score from 0 to 100:

| Sign | Points |
|---|---|
| Eyes closed long enough to trigger an alert | 50 (up to 25 while they are still closing) |
| Yawn long enough to trigger an alert | 30 (up to 15 while it is building) |
| Looking away from the road | 20 |

| Score | Status | What happens |
|---|---|---|
| 0 to 39 | 🟢 **NORMAL** | Nothing |
| 40 to 74 | 🟠 **WARNING** | On-screen warning |
| 75 and above | 🔴 **HIGH RISK** | "TAKE A BREAK NOW" message and alarm |

A drowsiness or yawn alert also plays the alarm. The alarm has a 2.5 second cooldown so it doesn't play
non-stop.

---

## How it works

```mermaid
flowchart LR
    A[Webcam frame] --> B[MediaPipe Face Mesh<br/>478 face landmarks]
    B --> C[Eye Aspect Ratio]
    B --> D[Mouth Aspect Ratio]
    B --> E[Head turn angle]
    C --> F[Fatigue score<br/>0 to 100]
    D --> F
    E --> F
    F --> G[On-screen status<br/>and alarm]
    F --> H[Event log<br/>logs/events.csv]
    H --> I[Streamlit dashboard]
```

1. **Capture.** OpenCV reads frames from the webcam and mirrors them so left and right match what the driver sees.
2. **Find the face.** MediaPipe Face Mesh finds 478 points on the face in every frame.
3. **Measure.** The system works out how open the eyes and mouth are, and which way the head is turned.
4. **Score and alert.** The measurements are turned into a fatigue score. If it is too high, the driver sees a
   warning and hears an alarm.
5. **Log.** Blinks, yawns and alerts are saved to `logs/events.csv` with a timestamp and the measurements at
   that moment.
6. **Review.** The dashboard reads the log and shows what happened.

---

## Dashboard

![Dashboard](docs/img/dashboard.png)

*The dashboard showing a sample session of about two minutes (included in `logs/events.csv`).*

- Totals for events, blinks, yawns, drowsiness alerts and high-risk moments
- Fatigue score over time
- How often each type of event happened
- Average eye, mouth, fatigue and head-turn readings
- The 50 most recent events
- Filter by event type and download the filtered data as CSV

---

## Getting started

### Requirements

- Python 3.9 to 3.12 (the MediaPipe version used here does not support Python 3.13)
- A webcam

### Install

```bash
git clone https://github.com/sparobanks/driver-drowsiness-detection-system.git
cd driver-drowsiness-detection-system
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Run the detector

Run from the project folder so the app can find the alarm sound and the log folder:

```bash
python app/main.py
```

A window opens showing the live camera feed with the face outline, the readings and the current status.
Press **q** to quit.

### Open the dashboard

```bash
streamlit run app/dashboard.py
```

It opens in your browser. It works straight away with the sample log, and updates with your own sessions once you
have run the detector.

---

## Settings

All thresholds are in [`app/config.py`](app/config.py), so the system can be tuned without touching the main code.

| Setting | Default | What it controls |
|---|---|---|
| `EAR_THRESHOLD` | 0.23 | Below this, the eyes count as closed |
| `EAR_CONSEC_FRAMES` | 20 | How many closed frames before a drowsiness alert |
| `MAR_THRESHOLD` | 0.60 | Above this, the mouth counts as yawning |
| `MAR_CONSEC_FRAMES` | 15 | How many yawning frames before a yawn alert |
| `BLINK_MAX_FRAMES` | 3 | Eye closures this short count as a blink |
| `HEAD_POSE_YAW_LEFT_THRESHOLD` / `RIGHT` | -18 / 18 | Head turn (degrees) that counts as looking away |
| `ALARM_COOLDOWN_SECONDS` | 2.5 | Minimum gap between alarms |
| `CAMERA_INDEX` | 0 | Which camera to use |
| `SHOW_FACE_MESH` | True | Draw the face outline on the video |

To use a different alarm sound, replace `assets/alarm.wav`.

---

## Project structure

```
driver-drowsiness-detection-system/
├── app/
│   ├── main.py         live detection loop, fatigue score and on-screen display
│   ├── detector.py     face landmark detection with MediaPipe Face Mesh
│   ├── metrics.py      eye and mouth aspect ratios, head turn angle
│   ├── alert.py        alarm sound (Windows, macOS and Linux) with cooldown
│   ├── logger.py       writes events to CSV
│   ├── dashboard.py    Streamlit dashboard
│   └── config.py       thresholds and settings
├── assets/alarm.wav    alarm sound
├── logs/events.csv     event log (includes a sample session)
├── docs/img/           screenshots
└── requirements.txt
```

### Log format

| Column | Meaning |
|---|---|
| `timestamp` | When the event happened |
| `event_type` | `blink`, `yawn`, `drowsiness_alert`, `yawn_alert` or `high_risk` |
| `ear` / `mar` | Eye and mouth readings at that moment |
| `fatigue_score` | Score from 0 to 100 |
| `blink_count` / `yawn_count` | Running totals for the session |
| `yaw_angle` | Head turn in degrees (negative is left, positive is right) |

---

## Tech stack

| Area | Tools |
|---|---|
| Computer vision | OpenCV, MediaPipe Face Mesh |
| Calculations | Python, NumPy |
| Dashboard | Streamlit, Pandas, Matplotlib |
| Alerts | Built-in system audio (winsound, afplay, aplay) |

---

## Limitations

- **Fixed thresholds.** The same thresholds are used for everyone. People's eye shapes differ, so the thresholds
  may need adjusting per driver.
- **Not tested on a labelled dataset.** The system has been tested live on a webcam, not measured against a
  public drowsiness dataset, so there are no accuracy figures yet.
- **Simple head-turn estimate.** The angle is an approximation from three face points, not a full 3D head pose.
- **Lighting and glasses.** It works best with the face clearly lit. Night driving, sunglasses and strong glare
  have not been tested.
- **Alerts are logged every frame.** While an alert is active it is logged on each frame, so the alert counts on
  the dashboard show how long alerts lasted rather than how many separate alerts there were.
- **A demo, not a safety device.** This is a portfolio project and should not be relied on to keep anyone safe on
  the road.

## Future improvements

- Calibrate thresholds to each driver during the first few seconds
- Measure accuracy on a public driver drowsiness dataset
- Detect phone use with a YOLO object detector
- Save a snapshot when an alert is triggered
- Group alert frames into separate alert episodes in the log
- Infrared camera support for night driving
- Cloud deployment and a mobile version

---

## Author

**Jasper Chinedu Nwangere** ([@sparobanks](https://github.com/sparobanks)), AI/ML Engineer
