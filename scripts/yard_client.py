#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from smart_jack.srv import SetOperation
from smart_jack.action import MoveBlock

class YardClient(Node):
    def __init__(self):
        super().__init__('yard_client')
        self.service = self.create_client(SetOperation, '/yard/set_operation')
        self.action = ActionClient(self, MoveBlock, '/yard/move_block')
        self.declare_parameter('block_id', 'B-101')
        self.declare_parameter('destination', 'Dock-1')
        self.declare_parameter('duration_sec', 10)

    def feedback(self, feedback_msg):
        self.get_logger().info(f'Progress: {feedback_msg.feedback.progress:.1f}%')

    def run(self):
        if not self.service.wait_for_service(timeout_sec=10.0):
            self.get_logger().error('Service unavailable. Start yard_transport first.')
            return
        if not self.action.wait_for_server(timeout_sec=10.0):
            self.get_logger().error('Action server unavailable.')
            return
        request = SetOperation.Request()
        request.enabled = True
        future = self.service.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=10.0)
        if not future.done() or future.result() is None or not future.result().success:
            self.get_logger().error('Could not enable transport')
            return
        self.get_logger().info(future.result().message)
        goal = MoveBlock.Goal()
        goal.block_id = self.get_parameter('block_id').value
        goal.destination = self.get_parameter('destination').value
        goal.duration_sec = self.get_parameter('duration_sec').value
        future = self.action.send_goal_async(goal, feedback_callback=self.feedback)
        rclpy.spin_until_future_complete(self, future)
        handle = future.result()
        if handle is None or not handle.accepted:
            self.get_logger().warning('Goal rejected')
            return
        result_future = handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        response = result_future.result()
        self.get_logger().info(f'Result: success={response.result.success}; {response.result.message}')


def main():
    rclpy.init()
    node = YardClient()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
