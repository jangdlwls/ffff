#!/usr/bin/env python3
import threading
import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from smart_jack.srv import SetOperation
from smart_jack.action import MoveBlock

class YardTransport(Node):
    def __init__(self):
        super().__init__('yard_transport')
        self.lock = threading.Lock()
        self.enabled = False
        self.busy = False
        self.stop_requested = False
        self.group = ReentrantCallbackGroup()
        self.service = self.create_service(SetOperation, '/yard/set_operation', self.set_operation,
                                           callback_group=self.group)
        self.action = ActionServer(self, MoveBlock, '/yard/move_block', self.execute,
                                   goal_callback=self.accept_goal, cancel_callback=self.cancel_goal,
                                   callback_group=self.group)
        self.get_logger().info('Transport ready. Enable it using /yard/set_operation.')

    def set_operation(self, request, response):
        with self.lock:
            self.enabled = request.enabled
            if not self.enabled and self.busy:
                self.stop_requested = True
        response.success = True
        response.message = 'Transport enabled' if request.enabled else 'Transport disabled; active task will stop'
        self.get_logger().info(response.message)
        return response

    def accept_goal(self, request):
        with self.lock:
            if (not self.enabled or self.busy or not request.block_id.strip()
                    or not request.destination.strip() or not 1 <= request.duration_sec <= 120):
                self.get_logger().warning('Goal rejected: disabled, busy, or invalid goal')
                return GoalResponse.REJECT
            self.busy = True
            self.stop_requested = False
        return GoalResponse.ACCEPT

    def cancel_goal(self, goal_handle):
        return CancelResponse.ACCEPT

    def execute(self, goal_handle):
        goal = goal_handle.request
        result = MoveBlock.Result()
        result.success = False
        feedback = MoveBlock.Feedback()
        try:
            self.get_logger().info(f'Moving {goal.block_id} to {goal.destination}')
            start = time.monotonic()
            while True:
                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    result.message = 'Transport canceled by client'
                    return result
                with self.lock:
                    stopped = self.stop_requested or not self.enabled
                if stopped or not rclpy.ok():
                    if rclpy.ok():
                        goal_handle.abort()
                    result.message = 'Transport stopped'
                    return result
                progress = min(100.0, (time.monotonic() - start) / goal.duration_sec * 100.0)
                feedback.progress = float(progress)
                goal_handle.publish_feedback(feedback)
                if progress >= 100.0:
                    break
                time.sleep(0.25)
            # Recheck the state at completion before reporting success.
            with self.lock:
                if self.stop_requested or not self.enabled:
                    goal_handle.abort()
                    result.message = 'Transport stopped'
                    return result
                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    result.message = 'Transport canceled by client'
                    return result
                goal_handle.succeed()
                result.success = True
                result.message = f'{goal.block_id} delivered to {goal.destination}'
            self.get_logger().info(result.message)
            return result
        finally:
            with self.lock:
                self.busy = False
                self.stop_requested = False


def main():
    rclpy.init()
    node = YardTransport()
    executor = MultiThreadedExecutor(num_threads=3)
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        with node.lock:
            node.enabled = False
            node.stop_requested = True
        executor.shutdown()
        node.action.destroy()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
