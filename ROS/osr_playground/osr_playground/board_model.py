"""The physics of the virtual control board. Plain Python, no ROS.

A real motor cannot jump to a new speed, and a real servo cannot jump to a new
angle. Both move toward their target a little at a time. That is all this models.

It also refuses bad commands, as the real firmware must: a target that is not a
real number (NaN or infinity) means the sender is broken, so the wheels stop.
"""
import math

DRIVE = ['left_front', 'left_middle', 'left_back',
         'right_front', 'right_middle', 'right_back']
CORNER = ['left_front', 'left_back', 'right_front', 'right_back']


def step_toward(current, target, max_step):
    """Move current toward target, but by no more than max_step."""
    error = target - current
    if abs(error) <= max_step:
        return target
    return current + (max_step if error > 0 else -max_step)


class BoardModel:
    def __init__(self, max_accel=18.0, max_speed=23.35, servo_speed=3.49, timeout=2.0,
                 max_steer=1.15):
        self.max_accel = max_accel      # [rad/s^2] how fast a wheel can change speed
        self.max_speed = max_speed      # [rad/s]   223 rpm, the motor's no-load speed
        self.servo_speed = servo_speed  # [rad/s]   200 deg/s, JPL's servo estimate
        self.timeout = timeout          # [s]       stop if commands go quiet this long
        self.max_steer = max_steer      # [rad]     66 deg, the limit JPL's Gazebo model uses
        self.drive_target = dict.fromkeys(DRIVE, 0.0)
        self.drive_speed = dict.fromkeys(DRIVE, 0.0)
        self.wheel_angle = dict.fromkeys(DRIVE, 0.0)
        self.corner_target = dict.fromkeys(CORNER, 0.0)
        self.corner_angle = dict.fromkeys(CORNER, 0.0)
        self.corner_rate = dict.fromkeys(CORNER, 0.0)
        self.quiet_time = 0.0

    def command_drive(self, targets):
        self.quiet_time = 0.0
        if not all(math.isfinite(targets[k]) for k in DRIVE):
            self.drive_target = dict.fromkeys(DRIVE, 0.0)
            return
        for k in DRIVE:
            self.drive_target[k] = max(-self.max_speed, min(self.max_speed, targets[k]))

    def command_corner(self, targets):
        if not all(math.isfinite(v) for v in targets.values()):
            return  # keep the last good angles
        for k, v in targets.items():
            self.corner_target[k] = max(-self.max_steer, min(self.max_steer, v))

    def step(self, dt):
        """Advance the motors by dt seconds."""
        self.quiet_time += dt
        if self.quiet_time > self.timeout:  # safety stop: the computer went silent
            self.drive_target = dict.fromkeys(DRIVE, 0.0)
        for k in DRIVE:
            self.drive_speed[k] = step_toward(
                self.drive_speed[k], self.drive_target[k], self.max_accel * dt)
            self.wheel_angle[k] += self.drive_speed[k] * dt
        for k in CORNER:
            before = self.corner_angle[k]
            self.corner_angle[k] = step_toward(
                before, self.corner_target[k], self.servo_speed * dt)
            self.corner_rate[k] = (self.corner_angle[k] - before) / dt if dt > 0 else 0.0
