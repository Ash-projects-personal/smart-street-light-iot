# How this works, in plain words

The control rule is three lines long: panic wins, then a vehicle
within 50 cm wins, otherwise sit at the 30 percent baseline. All the
interesting parts of this repo are around that rule. The Blynk gauge
gets 100 or 30 to match the PWM state. The alert fires on the edge of
a press, tracked with a was-active flag, so holding the button for ten
seconds sends one alert, not ten.

Two honesty fixes to be ready to explain. First, the energy claim: a
PWM duty cycle is not an energy measurement. Real savings depend on
how empty the road actually is at night, on driver efficiency at low
dim levels, and on the power the sensor and controller themselves
draw. None of that was measured, so the rebuilt README reports the
duty cycle of a labelled simulated stream and stops there. Second, the
panic pin bug: INPUT_PULLUP inverts the logic, pressed is LOW. Testing
for HIGH meant the panic state was active exactly when nobody was
pressing the button. That is the kind of bug a desk demo hides because
you watch the LED do something and assume it is the right something.

## What got re scoped from the original

Very little, because the original was mostly honest. Changes: the 70
percent energy saving sentence replaced with a no measurement
statement, "flashes" replaced with steady full brightness, the panic
pin logic fixed in the sketch, and the whole logic now also exists as
a tested Python twin so the behaviour is verifiable without hardware.
