"""Street light control logic, mirrored 1 to 1 from the firmware.

Rules (same constants as SmartStreetLight.ino):
- An ultrasonic reading below 50 cm means a vehicle is near: PWM 255.
- No vehicle: PWM 76, which is the 30 percent safety baseline.
- Panic button pressed: PWM 255 steady for as long as the panic state
  is active, and one alert event per press.

The firmware bug this rebuild fixes: the button pin uses INPUT_PULLUP,
so a pressed button reads LOW. The original sketch tested for HIGH,
which means on a normally wired button the panic branch fired when the
button was NOT pressed. Here, and in the rebuilt sketch, pressed means
LOW on the pin, modelled in this Python twin as panic_pressed=True.
"""

VEHICLE_THRESHOLD_CM = 50
PWM_FULL = 255
PWM_BASELINE = 76  # 30 percent of 255


class StreetLightController:
    def __init__(self) -> None:
        self.pwm = PWM_BASELINE
        self.state = "baseline"
        self.alerts_sent = 0
        self._panic_was_active = False

    def update(self, distance_cm: float, panic_pressed: bool) -> int:
        if panic_pressed:
            self.pwm = PWM_FULL
            self.state = "panic"
            if not self._panic_was_active:
                self.alerts_sent += 1
            self._panic_was_active = True
            return self.pwm
        self._panic_was_active = False
        if distance_cm < VEHICLE_THRESHOLD_CM:
            self.pwm = PWM_FULL
            self.state = "vehicle"
        else:
            self.pwm = PWM_BASELINE
            self.state = "baseline"
        return self.pwm
