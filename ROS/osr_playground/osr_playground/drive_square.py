"""Drives the rover around a square, using /odom to know when to stop and turn.

This is a feedback loop: measure where we are, compare with where we want to be,
push in proportion to the difference, repeat.

A feedback loop is only as good as its measurement. If /odom goes quiet, or the rover
stops getting closer to its target, this node stops the rover and gives up.
"""
import math

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


def wrap(angle):
    """Put an angle in the range -pi to pi, so 350 degrees left becomes 10 right."""
    return math.atan2(math.sin(angle), math.cos(angle))


def clamp(value, low, high):
    return max(low, min(high, value))


class DriveSquare(Node):
    def __init__(self):
        super().__init__('drive_square')
        self.side = self.declare_parameter('side', 1.5).value          # [m]
        self.speed = self.declare_parameter('speed', 0.4).value        # [m/s]
        self.turn_speed = self.declare_parameter('turn_speed', 0.8).value  # [rad/s]
        self.odom_timeout = self.declare_parameter('odom_timeout', 0.5).value  # [s]
        self.stuck_timeout = self.declare_parameter('stuck_timeout', 3.0).value  # [s]
        self.pose = None
        self.pose_time = None
        self.best_error = math.inf   # closest we have been to the current target
        self.best_time = None
        self.start = None        # (x, y) where the current side began
        self.sides_done = 0
        self.state = 'drive'
        self.create_subscription(Odometry, '/odom', self.on_odom, 1)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 1)
        self.create_timer(0.05, self.tick)

    def on_odom(self, msg):
        q = msg.pose.pose.orientation
        p = msg.pose.pose.position
        self.pose = (p.x, p.y, 2 * math.atan2(q.z, q.w))
        self.pose_time = self.get_clock().now()

    def seconds_since(self, time):
        return (self.get_clock().now() - time).nanoseconds / 1e9

    def give_up(self, reason):
        self.pub.publish(Twist())  # all zeros: stop
        self.state = 'done'
        self.get_logger().error(f'Stopped: {reason}')

    def stuck(self, error):
        """True if the error has not shrunk for stuck_timeout seconds."""
        if self.best_time is None or error < self.best_error - 0.002:
            self.best_error, self.best_time = error, self.get_clock().now()
        return self.seconds_since(self.best_time) > self.stuck_timeout

    def next_state(self, state):
        self.state = state
        self.best_error, self.best_time = math.inf, None

    def tick(self):
        if self.pose is None or self.state == 'done':
            return
        if self.seconds_since(self.pose_time) > self.odom_timeout:
            return self.give_up('no position updates from /odom')
        x, y, heading = self.pose
        if self.start is None:
            self.start = (x, y)
        cmd = Twist()

        if self.state == 'drive':
            remaining = self.side - math.hypot(x - self.start[0], y - self.start[1])
            if self.stuck(remaining):
                return self.give_up('the rover is not getting closer to the corner')
            if remaining > 0.01:
                cmd.linear.x = clamp(1.5 * remaining, 0.05, self.speed)
            else:
                self.sides_done += 1
                self.next_state('turn')
                self.get_logger().info(f'Side {self.sides_done} of 4 done')
        else:
            # Aim for an absolute heading, so small errors don't pile up turn by turn.
            error = wrap(self.sides_done * math.pi / 2 - heading)
            if self.stuck(abs(error)):
                return self.give_up('the rover is not turning')
            if abs(error) > 0.01:
                rate = math.copysign(clamp(2.0 * abs(error), 0.05, self.turn_speed), error)
                # JPL uses angular.y for "turn on the spot", and positive is clockwise.
                cmd.angular.y = -rate
            elif self.sides_done == 4:
                self.next_state('done')
                self.get_logger().info(
                    f'Square finished. Distance from start: {math.hypot(x, y) * 100:.1f} cm')
            else:
                self.next_state('drive')
                self.start = (x, y)
        self.pub.publish(cmd)


def main():
    rclpy.init()
    try:
        rclpy.spin(DriveSquare())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        rclpy.try_shutdown()
