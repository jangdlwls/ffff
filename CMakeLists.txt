cmake_minimum_required(VERSION 3.8)
project(smart_jack)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(action_msgs REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/YardStatus.msg"
  "srv/SetOperation.srv"
  "action/MoveBlock.action"
)
install(PROGRAMS scripts/yard_publisher.py DESTINATION lib/${PROJECT_NAME} RENAME yard_publisher)
install(PROGRAMS scripts/yard_subscriber.py DESTINATION lib/${PROJECT_NAME} RENAME yard_subscriber)
install(PROGRAMS scripts/yard_transport.py DESTINATION lib/${PROJECT_NAME} RENAME yard_transport)
install(PROGRAMS scripts/yard_client.py DESTINATION lib/${PROJECT_NAME} RENAME yard_client)
install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})
ament_export_dependencies(rosidl_default_runtime)
ament_package()
