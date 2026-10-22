# Smart Street Light (IoT prototype)

Made this for my Green Computing class to tackle street light energy
waste and safety. It is a desk prototype: NodeMCU ESP8266, an HC-SR04
ultrasonic sensor, and LEDs standing in for street lights.

## How it works

- The sensor checks distance continuously. An object within 50 cm
  stands in for a vehicle on the bench prototype, and the light goes
  to full brightness (PWM 255).
- With nothing near, the light sits at a 30 percent baseline (PWM 76)
  so the road is never pitch black.
- The panic button drives the light to full brightness, steady, for as
  long as it is active, and fires a Blynk logEvent that names the
  light ("Street Light #4" in the sketch). The push notification lands
  only if the event is configured in the Blynk app; the firmware side
  is all here.

## One real bug fixed in this rebuild

The panic pin is INPUT_PULLUP, which reads LOW when pressed. The
original sketch tested for HIGH, so on a standard wired button the
panic branch would trigger when the button was NOT pressed. The
rebuilt sketch in `firmware/` tests for LOW, and the Python twin of
the logic has a test that pins the behaviour.

## What the logic does on a test stream

`src/controller.py` mirrors the firmware rules exactly, and
`src/simulate.py` runs it against a simulated sensor stream (fixed
seed, generated in the script, labelled simulation in every output).
The stream covers 2 hours at 1 sample per second, 14 vehicle passes,
and 2 panic presses of 10 seconds each. Measured behaviour, in
`outputs/metrics.json`:

- Time at baseline: 98.53 percent. Time at full brightness: 1.47
  percent (86 seconds of vehicle presence, 20 seconds of panic).
- State transitions: 32, which is exactly 14 passes and 2 presses,
  each entering and leaving once.
- Alerts sent: 2, one per press, not one per second held.
- Mean PWM duty: 30.84 percent.

## What I am not claiming

Energy savings. Dimming to 30 percent cuts the light's power draw
while it is dimmed, but I have never measured power on hardware, and
the duty cycle of a real road is nothing like my scripted stream.
The mean PWM duty above is a brightness figure for this test stream,
not an energy percentage, and the earlier version of this README
quoting 70 percent savings was brightness arithmetic dressed up as a
measurement. It is removed.

Also corrected: the panic button does not flash the lights. It holds
them at full brightness. The README now says so.

## Run it

```
python3 src/simulate.py
pytest tests/
```

The sketch in `firmware/` needs your own Blynk token and WiFi
credentials filled in before it will run on a board.
