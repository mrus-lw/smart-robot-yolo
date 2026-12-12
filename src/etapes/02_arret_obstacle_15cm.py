#!/usr/bin/env python3
# Fonction : Avance tout droit et s'arrête à 15cm d'un obstacle.
# Correction : Intègre l'inversion des moteurs (Logique vs Physique).

import time
from gpiozero import DistanceSensor
from board import SCL, SDA
import busio
from adafruit_pca9685 import PCA9685
from adafruit_motor import motor

# ================= 1. CONFIGURATION DU CAPTEUR =================
# Trig = GPIO 23, Echo = GPIO 24
sensor = DistanceSensor(echo=24, trigger=23, max_distance=2)

# ================= 2. CONFIGURATION DES MOTEURS =================
# Adresse I2C du Adeept Robot Hat
i2c = busio.I2C(SCL, SDA)
pwm = PCA9685(i2c, address=0x5f)
pwm.frequency = 50

# Définition des broches du Hat (Ne pas modifier)
# M1 et M2 = Côté GAUCHE (généralement)
# M3 et M4 = Côté DROIT (généralement)
m1 = motor.DCMotor(pwm.channels[15], pwm.channels[14])
m2 = motor.DCMotor(pwm.channels[12], pwm.channels[13])
m3 = motor.DCMotor(pwm.channels[11], pwm.channels[10])
m4 = motor.DCMotor(pwm.channels[8],  pwm.channels[9])

# Mode de freinage doux
for m in [m1, m2, m3, m4]:
    m.decay_mode = motor.SLOW_DECAY

# ================= 3. FONCTIONS DE CONTRÔLE =================

def get_distance():
    """Retourne la distance en cm"""
    return sensor.distance * 100

def move_robot(speed_percent, direction):
    """
    speed_percent : 0 à 100
    direction :  1 = AVANCER
                -1 = RECULER
                 0 = STOP
    """
    # Sécurité : on borne la vitesse entre 0 et 100
    speed_percent = max(0, min(100, speed_percent))

    # Conversion en valeur 0.0 à 1.0
    spd = speed_percent / 100.0

    if direction == 0:
        m1.throttle = m2.throttle = m3.throttle = m4.throttle = 0
        return

    # --- CORRECTION MATERIELLE ---
    # Tes moteurs sont câblés à l'envers physiquement.
    # Donc on inverse le signal ici.
    # Si on demande 1 (Avancer), on envoie -spd.
    # Si on demande -1 (Reculer), on envoie +spd.
    real_throttle = -spd * direction

    # Application aux 4 moteurs
    # NOTE : Si la voiture tourne sur place (toupie), inversez le signe
    # uniquement pour m3 et m4 (ex: m3.throttle = -real_throttle)
    m1.throttle = real_throttle
    m2.throttle = real_throttle
    m3.throttle = real_throttle
    m4.throttle = real_throttle

def stop_robot():
    m1.throttle = 0
    m2.throttle = 0
    m3.throttle = 0
    m4.throttle = 0

def destroy():
    stop_robot()
    pwm.deinit()

# ================= 4. PROGRAMME PRINCIPAL =================

if __name__ == '__main__':
    print(">>> ROBOT DÉMARRÉ")
    print(">>> Le robot va avancer. Obstacle < 15cm = ARRÊT.")
    print(">>> Appuyez sur CTRL+C pour quitter proprement.")

    try:
        while True:
            # 1. Lecture Capteur
            dist = get_distance()

            # 2. Logique de décision
            if dist < 15:
                # OBSTACLE TROP PROCHE
                print(f"STOP ! Obstacle à {dist:.1f} cm")
                stop_robot()
                time.sleep(0.5) # Petite pause réflexe

            else:
                # VOIE LIBRE
                print(f"AVANCE... (Distance: {dist:.1f} cm)")
                # On demande d'avancer (direction = 1) à 50% de vitesse
                move_robot(50, 1)

            # Pause pour ne pas saturer le CPU
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n>>> Arrêt d'urgence demandé.")
        destroy()