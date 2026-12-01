from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='smart_jack', executable='yard_publisher', output='screen'),
        Node(package='smart_jack', executable='yard_subscriber', output='screen',
             parameters=[{'temperature_limit': 35.0}]),
        Node(package='smart_jack', executable='yard_transport', output='screen'),
    ])
