"""Checks that the virtual board and JPL's math agree. Run:  python3 -m pytest test"""
import math

import pytest
from osr_control.kinematics import RoverDimensions, RoverKinematics
from osr_playground.board_model import CORNER, DRIVE, BoardModel, step_toward
from osr_playground.joint_relay import joint_angle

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


TURNS = [(r, v) for r in (0.45, 1.0, 3.0, -0.45, -1.0, -3.0) for v in (0.3, -0.3)]


def turn_slip(kin, radius, v):
    return slip(kin.calculate_corner_positions(radius),
                kin.calculate_drive_velocities(v, radius), v, v / radius)


@pytest.mark.parametrize('radius, v', TURNS)
def test_front_and_middle_wheels_roll_cleanly(kin, radius, v):
    s = turn_slip(kin, radius, v)
    assert max(s[k] for k in SPOT if 'back' not in k) < 1e-9


@pytest.mark.xfail(reason='Exercise 3 in the README: improve the back-wheel steering')
def test_back_wheels_roll_cleanly(kin):
    # Left and right turns, forward and reverse. All of them have to pass together.
    assert max(max(s['left_back'], s['right_back'])
               for s in (turn_slip(kin, r, v) for r, v in TURNS)) < 1e-9


@pytest.mark.parametrize('bad', [math.nan, math.inf])
def test_board_stops_on_commands_that_are_not_numbers(bad):
    b = BoardModel()
    b.command_drive(dict.fromkeys(DRIVE, 5.0))
    b.command_drive({**dict.fromkeys(DRIVE, 5.0), 'left_back': bad})
    assert set(b.drive_target.values()) == {0.0}
    b.command_corner(dict.fromkeys(CORNER, 0.3))
    b.command_corner(dict.fromkeys(CORNER, bad))
    assert set(b.corner_target.values()) == {0.3}


def test_board_limits_steering():
    b = BoardModel()
    b.command_corner(dict.fromkeys(CORNER, 10.0))
    assert set(b.corner_target.values()) == {b.max_steer}


def test_steering_needed_fits_inside_the_limit(kin):
    corner, _ = kin.calculate_rotate_in_place_cmd(1.0)
    assert max(abs(v) for v in vars(corner).values()) < BoardModel().max_steer


def test_names_match_jpl_messages():
    from osr_interfaces.msg import CommandCorner, CommandDrive
    assert {k + '_vel' for k in DRIVE} == set(CommandDrive.get_fields_and_field_types())
    assert {k + '_pos' for k in CORNER} == set(CommandCorner.get_fields_and_field_types())


def test_joint_relay_signs():
    assert joint_angle('drive_left_front', 1.0) == 1.0
    assert joint_angle('drive_right_front', 1.0) == -1.0
    assert joint_angle('corner_left_front', 1.0) == -1.0
