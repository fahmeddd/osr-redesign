"""Drives the rover around a square, using /odom to know when to stop and turn.

This is a feedback loop: measure where we are, compare with where we want to be,
push in proportion to the difference, repeat.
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
        self.pose = None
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

    def tick(self):
        if self.pose is None or self.state == 'done':
            return
        x, y, heading = self.pose
        if self.start is None:
            self.start = (x, y)
        cmd = Twist()

        if self.state == 'drive':
            remaining = self.side - math.hypot(x - self.start[0], y - self.start[1])
            if remaining > 0.01:
                cmd.linear.x = clamp(1.5 * remaining, 0.05, self.speed)
            else:
                self.sides_done += 1
                self.state = 'turn'
                self.get_logger().info(f'Side {self.sides_done} of 4 done')
        else:
            # Aim for an absolute heading, so small errors don't pile up turn by turn.
            error = wrap(self.sides_done * math.pi / 2 - heading)
            if abs(error) > 0.01:
                rate = math.copysign(clamp(2.0 * abs(error), 0.05, self.turn_speed), error)
                # JPL uses angular.y for "turn on the spot", and positive is clockwise.
                cmd.angular.y = -rate
            elif self.sides_done == 4:
                self.state = 'done'
                self.get_logger().info(
                    f'Square finished. Distance from start: {math.hypot(x, y) * 100:.1f} cm')
            else:
                self.state = 'drive'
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
