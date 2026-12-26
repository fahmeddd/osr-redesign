"""Starts everything:  ros2 launch osr_playground playground.launch.py

Options:  mission:=square | none     rviz:=true | false     board:=virtual | none

Use board:=none when a real board node is running instead.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, EqualsSubstitution, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    here = get_package_share_directory('osr_playground')
    osr_params = os.path.join(
        get_package_share_directory('osr_bringup'), 'config', 'osr_params.yaml')
    model = ParameterValue(
        Command(['xacro ', os.path.join(here, 'urdf', 'rover.urdf.xacro')]), value_type=str)

    return LaunchDescription([
        DeclareLaunchArgument('mission', default_value='square'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('board', default_value='virtual'),
        # JPL's own node, unmodified: turns "go forward and turn" into ten motor commands
        Node(package='osr_control', executable='rover', name='rover', output='screen',
             parameters=[osr_params, {'enable_odometry': True, 'publish_transform': True}]),
        # Our stand-in for the control board
        Node(package='osr_playground', executable='virtual_board', output='screen',
             condition=IfCondition(EqualsSubstitution(LaunchConfiguration('board'), 'virtual'))),
        # Turns the board's reports into joint angles
        Node(package='osr_playground', executable='joint_relay'),
        # Works out where each part of the rover is, from the joint angles
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': model}]),
        Node(package='osr_playground', executable='drive_square', output='screen',
             condition=IfCondition(EqualsSubstitution(LaunchConfiguration('mission'), 'square'))),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', os.path.join(here, 'rviz', 'playground.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
