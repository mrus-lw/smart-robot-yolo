#!/usr/bin/env python3
# Robot autonome (YOLO + Rotation et Avance Aveugles)

import time
import sys
import os
from datetime import datetime
from statistics import median
from gpiozero import DistanceSensor
from board import SCL, SDA
import busio
from adafruit_pca9685 import PCA9685
from adafruit_motor import motor, servo
import cv2
from ultralytics import YOLO

# ================= 1. CONFIGURATION =================
DISTANCE_STOP = 35

# VITESSES
SPEED_FWD = 0.35
SPEED_TURN = 0.45       # Ta vitesse calibrée

# TEMPS
TIME_TURN = 0.5        # Temps du 90°
TIME_WAIT_AFTER_PHOTO = 2.0

# C'est ici que tu règles la distance parcourue "sans capteur"
TIME_ESCAPE = 1.2       # Le robot avance pendant 1.2s SANS regarder le capteur

ANGLE_RIGHT = 0
ANGLE_LEFT = 180
ANGLE_CENTER = 105

DISTANCE_FREE_SIDE = 25
UTURN_MULT = 2.0

READS_PER_MEASURE = 5
READ_SLEEP = 0.02
MAX_VALID_CM = 200
MIN_VALID_CM = 2

POST_MOVE_SETTLE = 0.15
VERIFY_TRIES = 3

# Par défaut : model/my_model.pt à la racine du dépôt (modifiable via la variable d'environnement MODEL_PATH)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.environ.get("MODEL_PATH", os.path.join(BASE_DIR, "..", "model", "my_model.pt"))
CONF_THRESHOLD = 0.50
CONF_THRESHOLD_STOP = 0.63

CLASS_MAPPING = {
    0: "droite",
    1: "gauche",
    2: "interdit",
    3: "stop"
}

SAVE_IMAGES = True
IMAGE_FOLDER = "logs_photos"

# ================= 2. INITIALISATION MATÉRIEL =================

if SAVE_IMAGES:
    if not os.path.exists(IMAGE_FOLDER):
        os.makedirs(IMAGE_FOLDER)

print(">>> Chargement du modèle YOLO...")
try:
    model = YOLO(MODEL_PATH)
    # Inférence de chauffe sur une image vide (évite la latence au premier panneau, sans besoin d'Internet)
    import numpy as np
    model(np.zeros((480, 640, 3), dtype=np.uint8), verbose=False)
except Exception as e:
    print(f"Erreur chargement modèle: {e}")
    sys.exit(1)

print(">>> Initialisation Caméra USB...")
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("!!! Erreur: Caméra non détectée !!!")

i2c = busio.I2C(SCL, SDA)
pwm = PCA9685(i2c, address=0x5f)
pwm.frequency = 50

m1 = motor.DCMotor(pwm.channels[15], pwm.channels[14])
m2 = motor.DCMotor(pwm.channels[12], pwm.channels[13])
m3 = motor.DCMotor(pwm.channels[11], pwm.channels[10])
m4 = motor.DCMotor(pwm.channels[8],  pwm.channels[9])

for m in [m1, m2, m3, m4]:
    m.decay_mode = motor.SLOW_DECAY

motors_gauche = [m1, m3]
motors_droite = [m2, m4]

DIR_AVANT = -1
DIR_ARRIERE = 1

head_servo = servo.Servo(pwm.channels[0], min_pulse=500, max_pulse=2500)
sensor = DistanceSensor(echo=24, trigger=23, max_distance=2.0)

# ================= 3. MOTEURS =================
def set_group_speed(group, speed):
    for m in group:
        m.throttle = speed

def stop_all():
    set_group_speed(motors_gauche, 0)
    set_group_speed(motors_droite, 0)

def move_forward():
    val = SPEED_FWD * DIR_AVANT
    set_group_speed(motors_gauche, val)
    set_group_speed(motors_droite, val)

def move_backward():
    val = SPEED_FWD * DIR_ARRIERE
    set_group_speed(motors_gauche, val)
    set_group_speed(motors_droite, val)

def turn_left_on_spot():
    set_group_speed(motors_gauche, SPEED_TURN * DIR_ARRIERE)
    set_group_speed(motors_droite, SPEED_TURN * DIR_AVANT)

def turn_right_on_spot():
    set_group_speed(motors_gauche, SPEED_TURN * DIR_AVANT)
    set_group_speed(motors_droite, SPEED_TURN * DIR_ARRIERE)

def uturn_on_spot(prefer_left=True):
    if prefer_left:
        turn_left_on_spot()
    else:
        turn_right_on_spot()
    time.sleep(TIME_TURN * UTURN_MULT)
    stop_all()

# ================= 4. CAPTEUR =================
def _read_distance_once_cm():
    try:
        return sensor.distance * 100.0
    except:
        return None

def get_distance_cm():
    vals = []
    for _ in range(READS_PER_MEASURE):
        d = _read_distance_once_cm()
        if d is not None and MIN_VALID_CM <= d <= MAX_VALID_CM:
            vals.append(d)
        time.sleep(READ_SLEEP)
    if not vals:
        return 0.0
    return float(median(vals))

def center_head():
    head_servo.angle = ANGLE_CENTER
    time.sleep(0.25)

def look_and_measure(angle):
    print(f"   > Regarde à {angle}°...")
    head_servo.angle = angle
    time.sleep(0.45)
    d = get_distance_cm()
    print(f"   > Distance mesurée : {d:.1f} cm")
    return d

def verify_front():
    stop_all()
    center_head()
    time.sleep(POST_MOVE_SETTLE)
    last = 0.0
    for _ in range(VERIFY_TRIES):
        last = get_distance_cm()
        if last >= DISTANCE_STOP:
            return True, last
        time.sleep(0.05)
    return False, last

# ================= 5. FONCTION VISION =================
def detect_sign():
    print(">>> Analyse CAMERA en cours...")
    for _ in range(10): cap.grab()

    ret, frame = cap.read()
    if not ret: return None

    frame = cv2.flip(frame, -1)
    results = model(frame, conf=CONF_THRESHOLD, verbose=False)

    detected_label = None
    max_conf = 0

    for result in results:
        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            my_code_name = CLASS_MAPPING.get(cls_id, "???")
            print(f"   [DEBUG] ID={cls_id} ({my_code_name}) -> Confiance: {conf:.2f}")

            if my_code_name == "stop" and conf < CONF_THRESHOLD_STOP:
                continue

            if conf > max_conf:
                max_conf = conf
                if cls_id in CLASS_MAPPING:
                    detected_label = CLASS_MAPPING[cls_id]

    if detected_label:
        print(f">>> PANNEAU VALIDÉ : {detected_label.upper()} (Conf: {max_conf:.2f})")
        annotated_frame = results[0].plot()
    else:
        print(">>> Aucun panneau détecté.")
        annotated_frame = frame

    if SAVE_IMAGES:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        label_str = detected_label if detected_label else "rien"
        filename = f"{IMAGE_FOLDER}/img_{timestamp}_{label_str}.jpg"
        cv2.imwrite(filename, annotated_frame)
        print(f"   [PHOTO] Enregistrée : {filename}")

    return detected_label

# ================= 6. DÉCISION (SCAN) =================
def scan_and_choose():
    stop_all()
    print("--- SCAN SERVO: ANALYSE DROITE/GAUCHE ---")

    dist_right = look_and_measure(ANGLE_RIGHT)
    dist_left  = look_and_measure(ANGLE_LEFT)
    center_head()

    print(f"--- RÉSULTAT: GAUCHE={dist_left:.1f}cm | DROITE={dist_right:.1f}cm ---")

    right_free = dist_right >= DISTANCE_FREE_SIDE
    left_free  = dist_left  >= DISTANCE_FREE_SIDE

    if left_free or right_free:
        if dist_left > dist_right:
            print(">>> Choix: GAUCHE (plus d'espace)")
            turn_left_on_spot()
            # Rotation aveugle
            time.sleep(TIME_TURN)
        else:
            print(">>> Choix: DROITE (plus d'espace)")
            turn_right_on_spot()
            # Rotation aveugle
            time.sleep(TIME_TURN)

        # Avance aveugle après le scan aussi
        print(">>> Dégagement Aveugle (Capteur ignoré)...")
        move_forward()
        time.sleep(TIME_ESCAPE)
        stop_all()
        return

    print(">>> Coincé devant + gauche + droite : demi-tour")
    move_backward()
    time.sleep(0.35)
    stop_all()
    uturn_on_spot(prefer_left=True)

    ok, df = verify_front()
    if not ok:
        return scan_and_choose()

# ================= 7. BOUCLE PRINCIPALE =================
if __name__ == '__main__':
    print(">>> Démarrage du Robot Autonome.")
    center_head()

    try:
        while True:
            # 1. Le capteur est ACTIF (Seuil 35cm)
            dist_front = get_distance_cm()

            if dist_front < DISTANCE_STOP:
                print(f"!!! OBSTACLE DÉTECTÉ ({dist_front:.1f} cm) -> ANALYSE !!!")
                stop_all()
                time.sleep(0.5)

                sign = detect_sign()
                print(f">>> PAUSE DE {TIME_WAIT_AFTER_PHOTO}s...")
                time.sleep(TIME_WAIT_AFTER_PHOTO)

                if sign == "droite":
                    print(">>> ACTION: VIRAGE DROITE")
                    # 1. Rotation 90°
                    turn_right_on_spot()
                    time.sleep(TIME_TURN) # Le capteur est OFF

                    # 2. Avance Aveugle (Capteur OFF)
                    print(">>> Avance Aveugle (Capteur désactivé)...")
                    move_forward()
                    time.sleep(TIME_ESCAPE)

                    stop_all()

                elif sign == "gauche":
                    print(">>> ACTION: VIRAGE GAUCHE")
                    # 1. Rotation 90°
                    turn_left_on_spot()
                    time.sleep(TIME_TURN) # Le capteur est OFF

                    # 2. Avance Aveugle (Capteur OFF)
                    print(">>> Avance Aveugle (Capteur désactivé)...")
                    move_forward()
                    time.sleep(TIME_ESCAPE)

                    stop_all()

                elif sign == "stop":
                    print(">>> STOP DÉFINITIF")
                    stop_all()
                    while True: time.sleep(1)

                elif sign == "interdit":
                    print(">>> INTERDIT -> Scan standard")
                    scan_and_choose()

                else:
                    print(">>> Pas de panneau -> Scan standard")
                    scan_and_choose()

                print(">>> Réactivation du capteur...")
                # La boucle recommence ici, le capteur sera lu à la ligne 'dist_front = ...'
            else:
                move_forward()

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nArrêt d'urgence !")
        stop_all()
        center_head()
        pwm.deinit()
        cap.release()
        cv2.destroyAllWindows()