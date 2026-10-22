"""
Runs the controller against a simulated sensor stream and measures its
behaviour. The stream is generated in this file with a fixed seed and
is labelled simulation everywhere it is reported. Simulated INPUT is
fine; what this script reports (state counts, transitions, alerts) is
the real measured behaviour of the control logic on that input.

Stream design, 1 sample per second for 2 hours (7200 samples):
- Empty road: distance wanders between 200 and 400 cm.
- Vehicle passes: 14 passes. During a pass the distance ramps down to
  about 25 cm, stays under the 50 cm threshold for a few seconds, and
  ramps back up.
- Panic: pressed for 10 seconds at two fixed points in the stream.

Reported energy related figure is the mean PWM duty only, labelled as
brightness duty. It is not an energy saving measurement; no power was
measured on any hardware, and this repo does not claim one.
"""

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from controller import PWM_BASELINE, PWM_FULL, StreetLightController

SAMPLES = 7200
SEED = 42


def build_stream(rng: random.Random):
    distances = [rng.uniform(200, 400) for _ in range(SAMPLES)]
    panic = [False] * SAMPLES
    starts = sorted(rng.sample(range(300, SAMPLES - 300), 14))
    for s in starts:
        hold = rng.randint(3, 6)
        for i in range(4):
            distances[s + i] = 120 - 25 * i  # ramp down: 120, 95, 70, 45
        for i in range(hold):
            distances[s + 4 + i] = rng.uniform(20, 40)
        base = s + 4 + hold
        for i, v in enumerate([45, 70, 95, 120]):
            distances[base + i] = v
    for start in (1800, 5400):
        for i in range(10):
            panic[start + i] = True
    return distances, panic


def main() -> int:
    rng = random.Random(SEED)
    distances, panic = build_stream(rng)
    ctl = StreetLightController()
    states = {"baseline": 0, "vehicle": 0, "panic": 0}
    pwm_total = 0
    transitions = 0
    prev = None
    for d, p in zip(distances, panic):
        pwm = ctl.update(d, p)
        states[ctl.state] += 1
        pwm_total += pwm
        if prev is not None and ctl.state != prev:
            transitions += 1
        prev = ctl.state

    metrics = {
        "repo": "smart-street-light-iot",
        "input": "SIMULATED sensor stream generated in src/simulate.py with a fixed seed. No hardware was attached. Behaviour numbers below are the real measured response of the control logic to that stream.",
        "samples": SAMPLES,
        "sample_rate": "1 per second, 2 simulated hours",
        "vehicle_passes_scripted": 14,
        "panic_presses_scripted": 2,
        "seconds_in_state": states,
        "pct_time_at_full_brightness": round((states["vehicle"] + states["panic"]) / SAMPLES * 100, 2),
        "pct_time_at_baseline": round(states["baseline"] / SAMPLES * 100, 2),
        "state_transitions": transitions,
        "alerts_sent": ctl.alerts_sent,
        "mean_pwm_duty_pct": round(pwm_total / SAMPLES / 255 * 100, 2),
        "note": "Mean PWM duty is a brightness figure, not an energy measurement. The share of the night a real road spends empty, LED driver losses, and sensor power all change real energy use, and none of that was measured. No energy saving percentage is claimed.",
    }
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    (out / "run_log.txt").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))
    ok = ctl.alerts_sent == 2 and states["panic"] == 20 and states["vehicle"] > 0
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
