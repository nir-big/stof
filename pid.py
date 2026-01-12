from machine import time_pulse_us
import time

class RobotBrain:
    def __init__(self, front_pins, left_pins, right_pins):
        # הגדרת חיישנים
        self.trig_f = Pin(front_pins[0], Pin.OUT)
        self.echo_f = Pin(front_pins[1], Pin.IN)
        self.trig_l = Pin(left_pins[0], Pin.OUT)
        self.echo_l = Pin(left_pins[1], Pin.IN)
        self.trig_r = Pin(right_pins[0], Pin.OUT)
        self.echo_r = Pin(right_pins[1], Pin.IN)

        # משתני PID
        self.target_dist = 15
        self.kp, self.ki, self.kd = 1.2, 0.05, 0.8
        self.integral = 0
        self.last_error = 0
        self.side_kp = 0.6

    def get_distance(self, trig, echo):
        trig.value(0); time.sleep_us(5)
        trig.value(1); time.sleep_us(10)
        trig.value(0)
        try:
            duration = time_pulse_us(echo, 1, 30000)
            return (duration * 0.0343) / 2 if duration > 0 else 300
        except:
            return 300

    def calculate_navigation(self):
        # קריאת כל החיישנים
        dist_f = self.get_distance(self.trig_f, self.echo_f)
        dist_l = self.get_distance(self.trig_l, self.echo_l)
        dist_r = self.get_distance(self.trig_r, self.echo_r)

        # חישוב PID למרחק חזית
        error = dist_f - self.target_dist
        self.integral += error
        derivative = error - self.last_error
        self.last_error = error
        
        base_speed = (self.kp * error) + (self.ki * self.integral) + (self.kd * derivative)
        base_speed = max(0, min(50, base_speed)) # הגבלת מהירות מקסימלית

        # חישוב תיקון מרכז (צדדים)
        correction = 0
        if dist_l < 20 or dist_r < 20:
            correction = (dist_l - dist_r) * self.side_kp
            correction = max(-15, min(15, correction)) # הגבלת תיקון

        return base_speed, correction, dist_f