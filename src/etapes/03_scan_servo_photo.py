#!/usr/bin/env python3
# Description : Robot Explorateur (Avance -> Stop -> Photo -> Scan -> Décision)
# Matériel : Raspberry Pi 4 + Adeept Hat + Caméra USB + Ultrasons

import time
import datetime
import cv2  # Bibliothèque pour la caméra
from gpiozero import DistanceSensor
from board import SCL, SDA
import busio
from adafruit_pca9685 import PCA9685
from adafruit_motor import motor, servo

# ================= 1. CONFIGURATION GÉNÉRALE =================
DISTANCE_STOP = 30   # Distance d'arrêt en cm
SPEED_FWD = 0.5      # Vitesse avant
SPEED_TURN = 0.5     # Vitesse rotation
TIME_TURN = 0.6      # Durée du virage

# ================= 2. INITIALISATION CAMÉRA (USB) =================
print("Initialisation de la caméra USB...")
# Sur Ubuntu, on force l'API V4L2 pour éviter les erreurs
cap = cv2.VideoCapture(0, cv2.CAP_V4L2)

# Réglage de la résolution (640x480 est suffisant et rapide)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
# On force le format MJPG pour la fluidité USB
cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))

if not cap.isOpened():
    print("ATTENTION : Caméra non détectée sur index 0 !")
    print("Si cela plante, essayez de changer VideoCapture(0) par (1)")
else:
    print("Caméra prête.")

# ================= 3. INITIALISATION ROBOT =================
i2c = busio.I2C(SCL, SDA)
pwm = PCA9685(i2c, address=0x5f)
pwm.frequency = 50

# Moteurs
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

# Servo & Capteur
head_servo = servo.Servo(pwm.channels[0], min_pulse=500, max_pulse=2500)
sensor = DistanceSensor(echo=24, trigger=23, max_distance=2.0)

# ================= 4. FONCTIONS DE CONTRÔLE =================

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

# ================= 5. FONCTIONS INTELLIGENTES & PHOTO =================

def prendre_photo():
    """Capture une image et la sauvegarde avec la date"""
    if not cap.isOpened():
        print("Erreur : Pas de caméra pour la photo.")
        return

    # On vide le buffer (lire quelques images vides pour que l'auto-focus/luminosité se fasse)
    for _ in range(5):
        cap.read()

    # La vraie capture
    ret, frame = cap.read()

    if ret:
        # Création du nom de fichier : "obstacle_20231025_143001.jpg"
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"obstacle_{timestamp}.jpg"

        cv2.imwrite(filename, frame)
        print(f"📸 CLIC ! Photo enregistrée : {filename}")
    else:
        print("Erreur lors de la capture de l'image.")

def get_distance_cm():
    try:
        return sensor.distance * 100
    except:
        return 0

def look_and_measure(angle):
    print(f"   > Regarde à {angle}°...")
    head_servo.angle = angle
    time.sleep(0.5)
    dist = get_distance_cm()
    print(f"   > Distance : {dist:.1f} cm")
    return dist

def scan_surroundings():
    stop_all()
    print("\n--- OBSTACLE DÉTECTÉ ---")

    # 1. PRENDRE LA PHOTO
    print(">>> Souriez ! Prise de photo en cours...")
    prendre_photo()

    print("--- ANALYSE DU CHEMIN ---")

    # 2. Regarder à GAUCHE (180°)
    dist_left = look_and_measure(180)

    # 3. Regarder à DROITE (0°)
    dist_right = look_and_measure(0)

    # Remise au centre
    head_servo.angle = 100
    time.sleep(0.3)

    # 4. Décision
    print(f"--- Résultat : G={dist_left:.1f}cm | D={dist_right:.1f}cm ---")

    if dist_left > dist_right:
        print(">>> VIRAGE GAUCHE <<<")
        turn_left_on_spot()
        time.sleep(TIME_TURN)
        stop_all()

    elif dist_right > dist_left:
        print(">>> VIRAGE DROITE <<<")
        turn_right_on_spot()
        time.sleep(TIME_TURN)
        stop_all()

    else:
        print(">>> BLOQUÉ : Recul <<<")
        move_backward()
        time.sleep(0.8)
        turn_left_on_spot()
        time.sleep(TIME_TURN)
        stop_all()

# ================= 6. PROGRAMME PRINCIPAL =================

if __name__ == '__main__':
    print(">>> ROBOT EXPLORATEUR PRÊT.")

    head_servo.angle = 100
    time.sleep(0.5)

    try:
        while True:
            dist_front = get_distance_cm()

            if dist_front < DISTANCE_STOP:
                # C'est ici que tout se déclenche
                scan_surroundings()
                print(">>> Route dégagée, on repart !\n")

            else:
                move_forward()

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nArrêt...")
        stop_all()
        head_servo.angle = 100
        cap.release() # Libère la caméra proprement
        pwm.deinit()