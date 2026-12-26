"""Units reported by the RoboClaw wrapper, checked without hardware."""

import math
from types import SimpleNamespace

import pytest

pytest.importorskip("rclpy")
pytest.importorskip("serial")
from osr_control.roboclaw_wrapper import RoboclawWrapper  # noqa: E402


def test_position_is_wheel_angle():
    # One turn of the wheel: 28 ticks per motor turn, 26.9 motor turns per wheel turn
    rad = RoboclawWrapper.tick2position(None, 28 * 26.9, None, None, 28, 26.9)
    assert rad == pytest.approx(2 * math.pi)


@pytest.mark.parametrize("channel, amps", [("M1", 1.5), ("M2", -0.25)])
def test_current_picks_the_right_motor(channel, amps):
    fake = SimpleNamespace(rc=SimpleNamespace(ReadCurrents=lambda address: (1, 150, -25)))
    assert RoboclawWrapper.read_encoder_current(fake, 128, channel) == pytest.approx(amps)


def test_failed_current_reading_is_nan():
    fake = SimpleNamespace(rc=SimpleNamespace(ReadCurrents=lambda address: (0, 0, 0)))
    assert math.isnan(RoboclawWrapper.read_encoder_current(fake, 128, "M1"))
