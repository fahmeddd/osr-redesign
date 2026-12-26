"""Checks that the virtual board and JPL's math agree. Run:  python3 -m pytest test"""
import math

import pytest
from osr_control.kinematics import RoverDimensions, RoverKinematics
from osr_playground.board_model import CORNER, DRIVE, BoardModel, step_toward

DIMS = RoverDimensions(d1=0.177, d2=0.310, d3=0.274, d4=0.253, wheel_radius=0.075)
# Where each wheel touches the ground: (x forward, y left)
SPOT = {
    'left_front': (DIMS.d3, DIMS.d1), 'left_middle': (0, DIMS.d4), 'left_back': (-DIMS.d2, DIMS.d1),
    'right_front': (DIMS.d3, -DIMS.d1), 'right_middle': (0, -DIMS.d4), 'right_back': (-DIMS.d2, -DIMS.d1)}


def slip(corner, drive, v, w):
    """How fast [m/s] each wheel scrapes sideways or skids, if the body moves at (v, w)."""
    out = {}
    for k, (x, y) in SPOT.items():
        steer = -getattr(corner, k + '_pos', 0.0)          # z-up angle
        roll = getattr(drive, k + '_vel') * DIMS.wheel_radius * (-1 if 'right' in k else 1)
        out[k] = math.hypot(v - w * y - roll * math.cos(steer), w * x - roll * math.sin(steer))
    return out


@pytest.fixture
def kin():
    return RoverKinematics(DIMS, drive_no_load_rpm=223.0)


def test_step_never_overshoots():
    assert step_toward(0.0, 1.0, 0.3) == pytest.approx(0.3)
    assert step_toward(0.9, 1.0, 0.3) == 1.0
    assert step_toward(0.0, -1.0, 0.3) == pytest.approx(-0.3)


def test_board_reaches_target_then_stops_when_commands_go_quiet():
    b = BoardModel()
    b.command_drive(dict.fromkeys(DRIVE, 5.0))
    for _ in range(50):
        b.step(0.02)
    assert all(v == 5.0 for v in b.drive_speed.values())
    for _ in range(100):
        b.step(0.02)
    assert all(v == 0.0 for v in b.drive_speed.values())


def test_board_limits_speed():
    b = BoardModel()
    b.command_drive(dict.fromkeys(DRIVE, 1000.0))
    assert max(b.drive_target.values()) == b.max_speed


def test_rotate_in_place_rolls_cleanly(kin):
    corner, drive = kin.calculate_rotate_in_place_cmd(-0.8)  # counter-clockwise
    assert max(slip(corner, drive, 0.0, 0.8).values()) < 1e-9


def test_front_and_middle_wheels_roll_cleanly_in_a_left_turn(kin):
    radius, v = 1.0, 0.4
    s = slip(kin.calculate_corner_positions(radius),
             kin.calculate_drive_velocities(v, radius), v, v / radius)
    assert max(s[k] for k in SPOT if 'back' not in k) < 1e-9


@pytest.mark.xfail(reason='Exercise 3 in the README: improve the back-wheel steering')
def test_back_wheels_roll_cleanly_in_a_left_turn(kin):
    radius, v = 1.0, 0.4
    s = slip(kin.calculate_corner_positions(radius),
             kin.calculate_drive_velocities(v, radius), v, v / radius)
    assert max(s['left_back'], s['right_back']) < 1e-9


def test_names_match_jpl():
    assert set(CORNER) < set(DRIVE)
