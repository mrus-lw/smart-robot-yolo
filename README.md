# 🤖 Smart Robot: Autonomous Navigation with Traffic Sign Recognition (YOLOv11 on Raspberry Pi 4)

🇫🇷 [Version française](README.fr.md)

An autonomous mobile robot that navigates a maze, detects obstacles with an ultrasonic sensor and **reads traffic signs using on-board AI** (a YOLOv11s model trained on our own dataset) to decide where to go.

> University robotics project, built in a team of two.
> 🏆 Highest grade in the class.

<p align="center">
  <img src="media/demo.gif" alt="Robot demo in the maze (4x speed)" width="260">
  <br><em>Maze demo (4× speed). Full video: <a href="media/demo.mp4">media/demo.mp4</a></em>
</p>

<p align="center">
  <img src="docs/photos/robot_face.jpg" alt="Front view: camera and ultrasonic sensor on a servo" width="300">
  <img src="docs/photos/robot_cote.jpg" alt="Side view: Raspberry Pi 4 + Adeept Robot HAT" width="400">
</p>

---

## ✨ What the robot does

1. It **drives forward** while continuously measuring the distance ahead (ultrasonic sensor, median of 5 readings).
2. When an obstacle is **closer than 35 cm**, it stops and **takes a picture** with the USB camera.
3. The **YOLOv11s** model analyses the image and recognises one of 4 signs:

| Detected sign | Robot behaviour |
|---|---|
| ➡️ **Right** | turns 90° right, then drives forward |
| ⬅️ **Left** | turns 90° left, then drives forward |
| 🛑 **Stop** | stops permanently |
| ⛔ **No entry** / nothing | scans left and right with the servo and turns towards the most open side (U-turn if everything is blocked) |

Every analysed frame is saved with its bounding boxes in `logs_photos/`, which keeps a record of each decision.

```mermaid
flowchart TD
    A[Drive forward] --> B{Obstacle < 35 cm?}
    B -- no --> A
    B -- yes --> C[Stop + take picture]
    C --> D[YOLOv11s inference]
    D --> E{Sign?}
    E -- right --> F[Turn right 90° + drive]
    E -- left --> G[Turn left 90° + drive]
    E -- stop --> H[Permanent stop]
    E -- no entry / none --> I[Servo scan left / right]
    I --> J{A side free ≥ 25 cm?}
    J -- yes --> K[Turn to the most open side + drive]
    J -- no --> L[Back up + U-turn]
    F --> A
    G --> A
    K --> A
    L --> A
```

---

## 🔧 Hardware

| Component | Details |
|---|---|
| Chassis | Elegoo Smart Robot Car Kit V4 (4 DC motors) |
| Main board | Raspberry Pi 4, Ubuntu 22.04 |
| Motor driver | Adeept Robot HAT (PCA9685 over I²C, address `0x5F`). The kit wiring was adapted to the HAT |
| Distance | HC-SR04 ultrasonic sensor (TRIG = GPIO 23, ECHO = GPIO 24) |
| "Head" | Servo motor (PWM channel 0) that rotates the ultrasonic sensor |
| Vision | USB camera (`/dev/video0`) |

---

## 🧠 Artificial intelligence

- **Model**: YOLOv11**s** (Ultralytics), a good trade-off between accuracy and speed on a resource-limited board like the Raspberry Pi 4.
- **Custom dataset**: we printed the 4 signs and photographed them from many angles, with different backgrounds and lighting.
- **Labelling**: bounding boxes drawn by hand in **Label Studio**, exported in YOLO format.
- **Training**: on Google Colab (GPU), see [`training/`](training/).
- **Deployment**: the trained model (`my_model.pt`) runs directly on the Raspberry Pi with Ultralytics.

---

## 🎛️ Calibration

The robot has no wheel encoders, so turns and movements are controlled by speed and duration. All parameters were tuned through repeated real-world tests:

| Parameter | Value | Reason |
|---|---|---|
| `DISTANCE_STOP` | 35 cm | early enough to avoid collisions and leave time for the camera analysis, without unnecessary stops |
| `ANGLE_CENTER` | 105° | the servo isn't exactly centred at 90° because of the mechanical mounting |
| `DISTANCE_FREE_SIDE` | 25 cm | minimum space for a side to count as free |
| `SPEED_FWD` / `SPEED_TURN` | 0.35 / 0.45 | stable forward motion and clean on-the-spot turns |
| `TIME_TURN` | 0.5 s | roughly a 90° turn |
| `TIME_ESCAPE` | 1.2 s | "blind" forward move after a turn so the robot doesn't re-detect the same wall |
| `CONF_THRESHOLD` | 0.50 | general YOLO confidence threshold |
| `CONF_THRESHOLD_STOP` | 0.63 | stricter for **stop**, since a false detection halts the robot for good |

The camera is mounted upside down, so each frame is flipped (`cv2.flip(frame, -1)`) before inference.

---

## 📁 Repository structure

```
├── src/
│   ├── aller.py                     # final program (ultrasonic + servo + YOLO)
│   └── etapes/                      # development steps
│       ├── 01_test_moteurs.py         # 4-motor test (forward / backward)
│       ├── 02_arret_obstacle_15cm.py  # drives and stops 15 cm from an obstacle
│       └── 03_scan_servo_photo.py     # obstacle avoidance with servo scan + photo
├── training/                        # YOLO training notebook (Colab)
├── model/                           # trained model weights (my_model.pt)
├── docs/                            # project report (EN + FR) and photos
├── media/                           # demo video and GIF
└── requirements.txt
```

Code comments and console messages are in French.

---

## 🚀 Running it on the Raspberry Pi

```bash
git clone https://github.com/mrus-lw/smart-robot-yolo.git
cd smart-robot-yolo

python3 -m venv --system-site-packages venv
source venv/bin/activate
pip install -r requirements.txt

# Check that the camera is detected
ls /dev/video*

# Put the model in model/my_model.pt, then:
python3 src/aller.py
```

`Ctrl+C` stops the motors and releases the camera cleanly. To use another model: `MODEL_PATH=/path/to/model.pt python3 src/aller.py`.

---

## 🛣️ Limitations and next steps

- **No encoders**: turns depend on battery level and floor surface. Encoders or an IMU would make rotations more precise.
- **ROS 2 Humble and Gazebo** were installed and tested early in the project (on the Pi and in a VM), but the final program is a standalone Python script. The natural next step is to split the code into ROS 2 nodes (sensor, vision, decision, motors) and simulate the robot in Gazebo.
- **Inference speed**: exporting the model to NCNN or ONNX would speed up detection on the Pi.

---

## 👥 Authors

Built by [mrus-lw](https://github.com/mrus-lw) and a teammate.
