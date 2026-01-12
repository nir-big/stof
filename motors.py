from machine import Pin, PWM

class RobotHardware:
    def __init__(self, pins):
        # הגדרת מנוע שמאל
        self.m1_fwd = Pin(pins['input1'], Pin.OUT)
        self.m1_bwd = Pin(pins['input2'], Pin.OUT)
        self.m1_en = PWM(Pin(pins['enable']), freq=1000)

        # הגדרת מנוע ימין
        self.m2_fwd = Pin(pins['input3'], Pin.OUT)
        self.m2_bwd = Pin(pins['input4'], Pin.OUT)
        self.m2_en = PWM(Pin(pins['enable2']), freq=1000)

    def drive(self, left_speed, right_speed):
        """מקבל מהירות מ-100- עד 100"""
        # מנוע שמאל
        if left_speed >= 0:
            self.m1_fwd.on(); self.m1_bwd.off()
        else:
            self.m1_fwd.off(); self.m1_bwd.on()
        self.m1_en.duty_u16(int(min(abs(left_speed), 100) * 655.35))

        # מנוע ימין
        if right_speed >= 0:
            self.m2_fwd.on(); self.m2_bwd.off()
        else:
            self.m2_fwd.off(); self.m2_bwd.on()
        self.m2_en.duty_u16(int(min(abs(right_speed), 100) * 655.35))

    def stop(self):
        self.m1_en.duty_u16(0)
        self.m2_en.duty_u16(0)
        self.m1_fwd.off(); self.m1_bwd.off()
        self.m2_fwd.off(); self.m2_bwd.off()