from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import TimerAction

def generate_launch_description():

    cam1 = Node(
        package='zed_pkg',
        executable='zed_node',
        name='zed_cam_1',
        parameters=[{'serial_number': 19372172}],
        namespace='zed1'
    )

    cam2 = TimerAction(
        period=2.0,
        actions=[Node(
        package='zed_pkg',
        executable='zed_node',
        name='zed_cam_2',
        parameters=[{'serial_number': 19274125}],
        namespace='zed2'
    )])

    cam3 = TimerAction(
        period=4.0,
        actions=[Node(
        package='zed_pkg',
        executable='zed_node',
        name='zed_cam_3',
        parameters=[{'serial_number': 16471270}],
        namespace='zed3'
    )])

    return LaunchDescription([cam1, cam2, cam3])