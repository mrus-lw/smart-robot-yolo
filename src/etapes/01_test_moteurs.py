#!/usr/bin/env python3
# Description : Test des 4 moteurs pour Adeept Robot Hat
import time
from board import SCL, SDA
import busio
from adafruit_pca9685 import PCA9685
from adafruit_motor import motor

# --- Définition des Pins (Ne pas toucher) ---
MOTOR_M1_IN1 = 15       # M1 Positive
MOTOR_M1_IN2 = 14       # M1 Negative
MOTOR_M2_IN1 = 12       # M2 Positive
MOTOR_M2_IN2 = 13       # M2 Negative
MOTOR_M3_IN1 = 11       # M3 Positive
MOTOR_M3_IN2 = 10       # M3 Negative
MOTOR_M4_IN1 = 8        # M4 Positive
MOTOR_M4_IN2 = 9        # M4 Negative

# --- Fonction de mappage ---
def map_value(x, in_min, in_max, out_min, out_max):
    return (x - in_min) / (in_max - in_min) * (out_max - out_min) + out_min

# --- Initialisation I2C et PCA9685 ---
i2c = busio.I2C(SCL, SDA)
# Adresse 0x5f pour le Adeept Robot Hat (parfois 0x40 sur d'autres cartes)
pwm_motor = PCA9685(i2c, address=0x5f)
pwm_motor.frequency = 50

# --- Création des objets Moteurs ---
motor1 = motor.DCMotor(pwm_motor.channels[MOTOR_M1_IN1], pwm_motor.channels[MOTOR_M1_IN2])
motor1.decay_mode = motor.SLOW_DECAY
motor2 = motor.DCMotor(pwm_motor.channels[MOTOR_M2_IN1], pwm_motor.channels[MOTOR_M2_IN2])
motor2.decay_mode = motor.SLOW_DECAY
motor3 = motor.DCMotor(pwm_motor.channels[MOTOR_M3_IN1], pwm_motor.channels[MOTOR_M3_IN2])
motor3.decay_mode = motor.SLOW_DECAY
motor4 = motor.DCMotor(pwm_motor.channels[MOTOR_M4_IN1], pwm_motor.channels[MOTOR_M4_IN2])
motor4.decay_mode = motor.SLOW_DECAY

# --- Fonction de contrôle individuel ---
def Motor(channel, direction, motor_speed):
    if motor_speed > 100:
        motor_speed = 100
    elif motor_speed < 0:
        motor_speed = 0

    # Conversion 0-100 vers 0.0-1.0
    speed = map_value(motor_speed, 0, 100, 0, 1.0)

    if direction == -1:
        speed = -speed

    if channel == 1:
        motor1.throttle = speed
    elif channel == 2:
        motor2.throttle = speed
    elif channel == 3:
        motor3.throttle = speed
    elif channel == 4:
        motor4.throttle = speed

# --- Nouvelle fonction pour tout bouger en même temps ---
def Move_All(direction, speed):
    # Active les 4 moteurs
    # NOTE : Si les roues d'un côté tournent à l'envers, mettez -direction
    # pour Motor(3...) et Motor(4...) ou inversement.
    Motor(1, direction, speed)
    Motor(2, direction, speed)
    Motor(3, direction, speed)
    Motor(4, direction, speed)

def motorStop():
    motor1.throttle = 0
    motor2.throttle = 0
    motor3.throttle = 0
    motor4.throttle = 0

def destroy():
    motorStop()
    pwm_motor.deinit()

# --- Programme Principal ---
if __name__ == '__main__':
    print("Démarrage du test 4 moteurs...")
    try:
        while True: # Boucle infinie pour tester
            speed_set = 50

            print("Avancer (Forward)")
            # On active les 4 moteurs en avant (1)
            Move_All(1, speed_set)
            time.sleep(2)

            print("Arrêt")
            motorStop()
            time.sleep(0.5)

            print("Reculer (Backward)")
            # On active les 4 moteurs en arrière (-1)
            Move_All(-1, speed_set)
            time.sleep(2)

            print("Arrêt")
            motorStop()
            time.sleep(0.5)

    except KeyboardInterrupt:
        destroy()
        print("\nArrêt du programme")