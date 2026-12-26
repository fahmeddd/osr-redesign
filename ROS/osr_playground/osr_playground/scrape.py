"""Shows how badly each wheel scrapes in a turn. Plain math, no ROS running needed.

    ros2 run osr_playground scrape              a left turn of radius 1 m
    ros2 run osr_playground scrape 0.45         the tightest turn

A wheel rolls cleanly only when the ground under it moves exactly the way the wheel
points, at exactly the speed the wheel rolls. Anything left over is scrape.
"""
import math
import sys

from osr_control.kinematics import RoverDimensions, RoverKinematics

DIMS = RoverDimensions(d1=0.177, d2=0.310, d3=0.274, d4=0.253, wheel_radius=0.075)

# Where each wheel touches the ground: (x forward, y left), in meters from the center
SPOT = {
    'left_front': (DIMS.d3, DIMS.d1),
    'left_middle': (0, DIMS.d4),
    'left_back': (-DIMS.d2, DIMS.d1),
    'right_front': (DIMS.d3, -DIMS.d1),
    'right_middle': (0, -DIMS.d4),
    'right_back': (-DIMS.d2, -DIMS.d1),
}


def slip(corner, drive, v, w):
    """Scrape speed [m/s] of each wheel when the body moves at v [m/s] and turns at w [rad/s]."""
    out = {}
    for name, (x, y) in SPOT.items():
        # How the rover carries this wheel over the ground
        ground_x, ground_y = v - w * y, w * x
        # How the wheel itself rolls (minus signs: JPL's z-down angles and mirrored motors)
        steer = -getattr(corner, name + '_pos', 0.0)
        roll = getattr(drive, name + '_vel') * DIMS.wheel_radius
        if name.startswith('right'):
            roll = -roll
        out[name] = math.hypot(ground_x - roll * math.cos(steer), ground_y - roll * math.sin(steer))
    return out


def main():
    radius = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    speed = 0.4
    kin = RoverKinematics(DIMS, drive_no_load_rpm=223.0)
    if not kin.min_radius <= abs(radius) < kin.max_radius:
        sys.exit(f'Pick a radius from {kin.min_radius} to {kin.max_radius} m (negative turns right).')
    corner = kin.calculate_corner_positions(radius)
    drive = kin.calculate_drive_velocities(speed, radius)
    scrape = slip(corner, drive, speed, speed / radius)
    print(f"{'left' if radius > 0 else 'right'} turn, radius {abs(radius)} m, {speed} m/s\n")
    print(f"{'wheel':<14}{'steer (deg)':>12}{'speed (m/s)':>13}{'scrape':>9}")
    for name in SPOT:
        steer = math.degrees(-getattr(corner, name + '_pos', 0.0))
        roll = abs(getattr(drive, name + '_vel')) * DIMS.wheel_radius
        print(f'{name:<14}{steer + 0.0:>12.1f}{roll:>13.3f}{100 * scrape[name] / speed:>8.1f}%')
