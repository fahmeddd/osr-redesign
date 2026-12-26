"""Turns the board's reports into joint angles RViz can draw.

It listens to /drive_state and /corner_state, so it works the same with the virtual
board, JPL's drivers, or your own board.

RViz follows ROS's convention, where z points up. JPL's motor frame differs in two ways:
corner angles are measured with z pointing down, and the right-hand motors are mounted
mirrored. Both are fixed with a minus sign.
"""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import JointState


def joint_angle(name, position):
    flip = name.startswith('corner_') or name.startswith('drive_right')
    return -position if flip else position


class JointRelay(Node):
    def __init__(self):
        super().__init__('joint_relay')
        self.pub = self.create_publisher(JointState, '/joint_states', 10)
        self.create_subscription(JointState, '/drive_state', self.relay, 1)
        self.create_subscription(JointState, '/corner_state', self.relay, 1)

    def relay(self, msg):
        out = JointState()
        out.header = msg.header
        out.name = msg.name
        out.position = [joint_angle(n, p) for n, p in zip(msg.name, msg.position)]
        self.pub.publish(out)


def main():
    rclpy.init()
    try:
        rclpy.spin(JointRelay())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        rclpy.try_shutdown()
