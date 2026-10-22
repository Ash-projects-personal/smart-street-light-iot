import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from controller import PWM_BASELINE, PWM_FULL, StreetLightController


def test_vehicle_gives_full_brightness():
    c = StreetLightController()
    assert c.update(30, False) == PWM_FULL
    assert c.state == "vehicle"


def test_empty_road_gives_baseline():
    c = StreetLightController()
    assert c.update(300, False) == PWM_BASELINE
    assert c.state == "baseline"


def test_threshold_boundary():
    c = StreetLightController()
    assert c.update(50, False) == PWM_BASELINE  # rule is strictly below 50
    assert c.update(49, False) == PWM_FULL


def test_panic_is_steady_full_and_alerts_once_per_press():
    c = StreetLightController()
    for _ in range(5):
        assert c.update(300, True) == PWM_FULL
    assert c.alerts_sent == 1
    c.update(300, False)
    c.update(300, True)
    assert c.alerts_sent == 2


def test_panic_overrides_vehicle_state():
    c = StreetLightController()
    c.update(30, True)
    assert c.state == "panic"
