#!/usr/bin/env python3

# Import the necessary libraries
import time
import math
from ev3dev2.motor import *
from ev3dev2.sound import Sound
from ev3dev2.button import Button
from ev3dev2.sensor import *
from ev3dev2.sensor.lego import *
from ev3dev2.sensor.virtual import *

# Create the sensors and motors objects
motorA = LargeMotor(OUTPUT_A)
motorB = LargeMotor(OUTPUT_B)
left_motor = motorA
right_motor = motorB
tank_drive = MoveTank(OUTPUT_A, OUTPUT_B)
steering_drive = MoveSteering(OUTPUT_A, OUTPUT_B)

spkr = Sound()
btn = Button()
radio = Radio()
obtr = ObjectTracker()


# Here is where your code startsbtn = Button()
color_sensor = ColorSensor(INPUT_1)
ultrasonic_front = UltrasonicSensor(INPUT_2)
gyro = GyroSensor(INPUT_3)
ultrasonic_left = UltrasonicSensor(INPUT_6)
ultrasonic_right = UltrasonicSensor(INPUT_7)

# -----------------------------
# SENSORS
# -----------------------------
TURN_SPEED = 10
DIST_LIMIT = 16
SPEED = 50
GYRO_KP = 1

SIDE_TARGET = 8
MAX_SIDE_CORRECTION_PER_LOOP = 10
TARGET_COLOR = (192, 64, 64)

# ---------- PID FRONT ----------
TARGET_DISTANCE = 15
PID_KP = 1.2
PID_KI = 0.05
PID_KD = 0.8

pid_integral = 0
pid_last_error = 0

# ---------- STATE ----------
last_side_correction = 0
recent_turn_time = 0

# ---------- FUNCTIONS ----------
def stop():
    tank_drive.off()

def keep_center():
    global last_side_correction
    left_d = ultrasonic_left.distance_centimeters
    right_d = ultrasonic_right.distance_centimeters

    if left_d is None or right_d is None:
        return 0

    correction = 0

    if left_d < SIDE_TARGET or right_d < SIDE_TARGET:
        error = (left_d - SIDE_TARGET) - (right_d - SIDE_TARGET)
        SIDE_KP_FINE = 0.2
        target_correction = error * SIDE_KP_FINE

        MAX_CORR_FINE = 2
        correction_change = target_correction - last_side_correction
        correction_change = max(-MAX_CORR_FINE, min(MAX_CORR_FINE, correction_change))

        correction = last_side_correction + correction_change
        last_side_correction = correction
    else:
        correction = 0
        last_side_correction = 0

    return correction

def move_forward_straight(target_angle=0):
    current_angle = gyro.angle
    error_angle = current_angle - target_angle
    correction_angle = error_angle * GYRO_KP
    correction_sides = keep_center()

    left_speed = SPEED - correction_angle - correction_sides
    right_speed = SPEED + correction_angle + correction_sides

    left_speed = max(-100, min(100, left_speed))
    right_speed = max(-100, min(100, right_speed))

    tank_drive.on(left_speed, right_speed)

# ---------- PID CONTROL ----------
def pid_brake(dist):
    global pid_integral, pid_last_error

    error = dist - TARGET_DISTANCE
    pid_integral += error
    derivative = error - pid_last_error
    pid_last_error = error

    output = (PID_KP * error) + (PID_KI * pid_integral) + (PID_KD * derivative)

    output = max(0, min(50, output))  

    return output

# ---------- TURNS ----------
def turn_right_gyro(degrees=90):
    global recent_turn_time
    gyro.reset()
    tank_drive.on(TURN_SPEED, -TURN_SPEED)
    while abs(gyro.angle) < degrees:
        pass
    stop()
    recent_turn_time = time.time()

def turn_left_gyro(degrees=90):
    global recent_turn_time
    gyro.reset()
    tank_drive.on(-TURN_SPEED, TURN_SPEED)
    while abs(gyro.angle) < degrees:
        pass
    stop()
    recent_turn_time = time.time()

# ---------- SCANS ----------
def measure_distance_left():
    turn_left_gyro(90)
    time.sleep(0.2)
    d = ultrasonic_front.distance_centimeters
    turn_right_gyro(90)
    return d

def measure_distance_right():
    turn_right_gyro(90)
    time.sleep(0.2)
    d = ultrasonic_front.distance_centimeters
    turn_left_gyro(90)
    return d

# ---------- CHOOSE TURN ----------
def choose_turn_direction():
    front = ultrasonic_front.distance_centimeters
    left = ultrasonic_left.distance_centimeters
    right = ultrasonic_right.distance_centimeters

    if front is None or left is None or right is None:
        return

    if front < DIST_LIMIT:

        if left < DIST_LIMIT and right < DIST_LIMIT:
            turn_left_gyro(180)
            return

        if right > DIST_LIMIT and left <= DIST_LIMIT:
            turn_right_gyro(90)
            return

        if left > DIST_LIMIT and right <= DIST_LIMIT:
            turn_left_gyro(90)
            return

        if right > left:
            turn_right_gyro(90)
        else:
            turn_left_gyro(90)
        return

# ---------- MAIN LOOP ----------
gyro.reset()
target_angle = 0

while True:
    r, g, b = color_sensor.rgb
    if abs(r - TARGET_COLOR[0]) < 15 and abs(g - TARGET_COLOR[1]) < 15 and abs(b - TARGET_COLOR[2]) < 15:
        stop()
        spkr.speak("Target color found")
        break

    dist = ultrasonic_front.distance_centimeters
    if dist is None:
        continue

    # --------- NEW PID LOGIC HERE ---------
    if dist > 200:
        SPEED = 50
        move_forward_straight(target_angle)

    elif dist > TARGET_DISTANCE:
        SPEED = pid_brake(dist)
        move_forward_straight(target_angle)

    else:
        stop()
        pid_integral = 0
        pid_last_error = 0
        spkr.beep()
        time.sleep(0.2)
        choose_turn_direction()
        target_angle = gyro.angle

    print("Front:", ultrasonic_front.distance_centimeters)
    print("Left:", ultrasonic_left.distance_centimeters)
    print("Right:", ultrasonic_right.distance_centimeters)
    print("Gyro:", gyro.angle)
    print("==============================")

    time.sleep(0.05)