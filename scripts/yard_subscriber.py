#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from smart_jack.msg import YardStatus

class YardSubscriber(Node):
    def __init__(self):
        super().__init__('yard_subscriber')
        self.declare_parameter('temperature_limit', 35.0)
        self.sub = self.create_subscription(YardStatus, '/yard/status', self.receive_status, 10)

    def receive_status(self, msg):
        limit = self.get_parameter('temperature_limit').value
        status = f'{msg.zone}: {msg.temperature:.1f} C, blocks={msg.block_count}, limit={limit:.1f} C'
        if msg.temperature >= limit:
            self.get_logger().warning('HIGH TEMPERATURE | ' + status)
        else:
            self.get_logger().info('NORMAL | ' + status)

def main():
    rclpy.init()
    node = YardSubscriber()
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
