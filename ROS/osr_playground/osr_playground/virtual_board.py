"""Stands in for the rover's control board.

On the real rover, JPL's roboclaw_wrapper and servo_control nodes talk to motor
drivers over wires. This node has the same inputs and outputs, but the motors are
simulated. When your own PCB is ready, a node that talks to it replaces this one
and nothing else has to change.

In:   /cmd_drive, /cmd_corner      what the wheels should do
Out:  /drive_state, /corner_state  what the wheels are doing (the encoders)
      /joint_states                the same thing, for drawing the rover in RViz
"""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from osr_interfaces.msg import CommandCorner, CommandDrive
from sensor_msgs.msg import JointState

from osr_playground.board_model import CORNER, DRIVE, BoardModel


class VirtualBoard(Node):
    def __init__(self):
        super().__init__('virtual_board')
        accel = self.declare_parameter('max_accel', 18.0).value
        timeout = self.declare_parameter('velocity_timeout', 2.0).value
        rate = self.declare_parameter('rate', 50.0).value
        self.board = BoardModel(max_accel=accel, timeout=timeout)

        self.create_subscription(CommandDrive, '/cmd_drive', self.on_drive, 1)
        self.create_subscription(CommandCorner, '/cmd_corner', self.on_corner, 1)
        self.drive_pub = self.create_publisher(JointState, '/drive_state', 1)
        self.corner_pub = self.create_publisher(JointState, '/corner_state', 1)
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 1)

        self.last = self.get_clock().now()
        self.create_timer(1.0 / rate, self.tick)
        self.get_logger().info('Virtual control board running')

    def on_drive(self, msg):
        self.board.command_drive({k: getattr(msg, k + '_vel') for k in DRIVE})

    def on_corner(self, msg):
        self.board.command_corner({k: getattr(msg, k + '_pos') for k in CORNER})

    def tick(self):
        now = self.get_clock().now()
        dt = (now - self.last).nanoseconds / 1e9
        self.last = now
        b = self.board
        b.step(dt)

        drive = JointState()
        drive.header.stamp = now.to_msg()
        drive.name = ['drive_' + k for k in DRIVE]
        drive.position = [b.wheel_angle[k] for k in DRIVE]
        drive.velocity = [b.drive_speed[k] for k in DRIVE]
        self.drive_pub.publish(drive)

        corner = JointState()
        corner.header.stamp = now.to_msg()
        corner.name = ['corner_' + k for k in CORNER]
        corner.position = [b.corner_angle[k] for k in CORNER]
        corner.velocity = [b.corner_rate[k] for k in CORNER]
        self.corner_pub.publish(corner)

        # RViz follows ROS's convention (z points up). JPL's motor frame differs in two
        # ways: corner angles are measured with z pointing down, and the right-hand
        # motors are mounted mirrored. Both are fixed with a minus sign.
        joints = JointState()
        joints.header.stamp = now.to_msg()
        joints.name = drive.name + corner.name
        joints.position = (
            [b.wheel_angle[k] * (-1 if k.startswith('right') else 1) for k in DRIVE]
            + [-b.corner_angle[k] for k in CORNER])
        self.joint_pub.publish(joints)


def main():
    rclpy.init()
    try:
        rclpy.spin(VirtualBoard())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        rclpy.try_shutdown()
