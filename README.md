# smart_jack — ROS 2 Smart Yard

WSL2 / Ubuntu 22.04 / ROS 2 Humble / Python 3에서 실행하는 조선소 가상 센서 및 블록 운반 교육용 예제입니다. 실제 장비를 제어하지 않습니다.

## 구성

- `yard_publisher`: 1초마다 가상 온도(25~42 °C), 블록 수량(5~15) 발행
- `yard_subscriber`: `/yard/status` 수신, `temperature_limit` 이상일 때 경고
- `yard_transport`: `/yard/set_operation` 서비스와 `/yard/move_block` 액션 서버. 초기 비활성 상태, 한 번에 한 작업만 허용. 비활성 요청 시 진행 작업 중단.
- `yard_client`: 서비스로 운반 허용 후 액션 목표 전송, 피드백 및 결과 출력
- `msg/YardStatus.msg`, `srv/SetOperation.srv`, `action/MoveBlock.action`: 사용자 정의 인터페이스

## 빌드

이 폴더를 `~/smart_jack_ws/src/smart_jack`에 배치합니다. ROS 2 Humble이 설치되어 있어야 합니다.

```bash
source /opt/ros/humble/setup.bash
sudo apt update
sudo apt install -y python3-colcon-common-extensions ros-humble-rosidl-default-generators ros-humble-rosidl-default-runtime ros-humble-rqt-graph git unzip
cd ~/smart_jack_ws
colcon build --symlink-install --packages-select smart_jack
source install/setup.bash
ros2 pkg executables smart_jack
```

## 실행

터미널 1:

```bash
source /opt/ros/humble/setup.bash
source ~/smart_jack_ws/install/setup.bash
ros2 launch smart_jack smart_yard.launch.py
```

터미널 2 (별도 창):

```bash
source /opt/ros/humble/setup.bash
source ~/smart_jack_ws/install/setup.bash
ros2 run smart_jack yard_client
```

다른 블록 운반: `ros2 run smart_jack yard_client --ros-args -p block_id:=B-202 -p destination:=Dock-2 -p duration_sec:=15`

## CLI 확인 (별도 터미널, 동일한 source 명령 실행 후)

```bash
ros2 node list
ros2 topic list
ros2 topic echo /yard/status
```

`Ctrl+C`로 echo만 종료한 후:

```bash
ros2 interface show smart_jack/msg/YardStatus
ros2 interface show smart_jack/srv/SetOperation
ros2 interface show smart_jack/action/MoveBlock
ros2 param get /yard_subscriber temperature_limit
ros2 param set /yard_subscriber temperature_limit 30.0
ros2 service call /yard/set_operation smart_jack/srv/SetOperation "{enabled: true}"
ros2 action send_goal /yard/move_block smart_jack/action/MoveBlock "{block_id: 'B-102', destination: 'Dock-2', duration_sec: 10}" --feedback
```

운반 작업 중지 테스트: 새 터미널에서 source 후, 진행 중인 액션에 대해 다음 명령 실행:

```bash
ros2 service call /yard/set_operation smart_jack/srv/SetOperation "{enabled: false}"
```

`rqt_graph`로 publisher와 subscriber 연결 확인. 서비스 및 액션은 `ros2 service list`, `ros2 action list`, `ros2 action info /yard/move_block`로 별도 확인합니다.

## GitHub 업로드

GitHub에서 빈 public 저장소 `smart_jack`을 생성한 후:

```bash
cd ~/smart_jack_ws/src/smart_jack
git init
git config user.name "YOUR_NAME"
git config user.email "YOUR_EMAIL"
git add .
git commit -m "Implement ROS2 Smart Yard example"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_ID/smart_jack.git
git push -u origin main
```

YOUR_NAME, YOUR_EMAIL, YOUR_GITHUB_ID를 본인 값으로 변경합니다. GitHub 인증은 브라우저 로그인, credential helper 또는 개인 액세스 토큰 등으로 처리하며 토큰을 저장소에 올리지 않습니다. `package.xml`의 예시 관리자 정보도 수정할 수 있습니다.

## 참고
- https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Custom-ROS2-Interfaces.html
- https://docs.ros.org/en/humble/Tutorials/Intermediate/Creating-an-Action.html

Python 구문 및 package.xml 구문 검사 완료. ROS 2가 설치된 실제 WSL 환경에서의 colcon 빌드 및 통신 실행은 아직 검증하지 않았습니다.
