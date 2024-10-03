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

color_sensor_in1 = ColorSensor(INPUT_1)
ultrasonic_sensor_in2 = UltrasonicSensor(INPUT_2)
gyro_sensor_in3 = GyroSensor(INPUT_3)
gps_sensor_in4 = GPSSensor(INPUT_4)
pen_in5 = Pen(INPUT_5)

motorC = LargeMotor(OUTPUT_C) # Magnet

# Here is where your code starts

def drive_go():
    tank_drive.on(50, 50)
    while True:
        print(ultrasonic_sensor_in2.distance_centimeters)
        if ultrasonic_sensor_in2.distance_centimeters <= 74:
            tank_drive.off(brake=True)
            return
            
       
        
def spin_go(r):        
    tank_drive.on(20, 0)
    while True:
        print(gyro_sensor_in3.angle)
        if gyro_sensor_in3.angle > r:
            tank_drive.off(brake=True)
            return
i = 0
r = 0
while i < 10:       
    drive_go()   
    spin_go(r)
    i+=1 
    r+=90
    print(i)

