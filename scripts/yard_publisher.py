#!/usr/bin/env python3
import random
import rclpy
from rclpy.node import Node
from smart_jack.msg import YardStatus

class YardPublisher(Node):
    def __init__(self):
        super().__init__('yard_publisher')
        self.pub = self.create_publisher(YardStatus, '/yard/status', 10)
        self.timer = self.create_timer(1.0, self.publish_status)

    def publish_status(self):
        msg = YardStatus()
        msg.zone = 'Zone-A'
        msg.temperature = round(random.uniform(25.0, 42.0), 1)
        msg.block_count = random.randint(5, 15)
        self.pub.publish(msg)
        self.get_logger().info(f'Published: {msg.zone}, {msg.temperature:.1f} C, {msg.block_count} blocks')

def main():
    rclpy.init()
    node = YardPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
