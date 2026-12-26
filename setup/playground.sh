#!/usr/bin/env bash
# Installs ROS 2 Jazzy if needed and builds the hardware-free rover playground.
# For a desktop or laptop with Ubuntu 24.04 (WSL is fine). The rover's Raspberry Pi uses setup/rpi.md.
#   bash ~/osr_ws/src/osr-rover-code/setup/playground.sh
set -eo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ws="$(cd "$repo/../.." && pwd)"

if [ "$(. /etc/os-release && echo "$VERSION_ID")" != "24.04" ]; then
  echo "This needs Ubuntu 24.04, because ROS 2 Jazzy is built for it."; exit 1
fi
if [ "$(basename "$(dirname "$repo")")" != "src" ]; then
  echo "Clone this repo into ~/osr_ws/src first (see the README)."; exit 1
fi

if [ ! -f /opt/ros/jazzy/setup.bash ]; then
  echo "== Installing ROS 2 Jazzy (a few GB, so this takes a while)"
  sudo apt-get update
  sudo apt-get install -y curl ca-certificates software-properties-common
  sudo add-apt-repository -y universe
  sudo curl -fsSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
    -o /usr/share/keyrings/ros-archive-keyring.gpg
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu noble main" \
    | sudo tee /etc/apt/sources.list.d/ros2.list >/dev/null
fi
sudo apt-get update
sudo apt-get install -y ros-jazzy-desktop ros-jazzy-xacro ros-jazzy-teleop-twist-keyboard \
  python3-colcon-common-extensions python3-pytest

echo "== Building in $ws"
source /opt/ros/jazzy/setup.bash
cd "$ws"
colcon build --symlink-install --packages-select osr_interfaces osr_control osr_bringup osr_playground

for line in "source /opt/ros/jazzy/setup.bash" "source $ws/install/setup.bash"; do
  grep -qxF "$line" ~/.bashrc || echo "$line" >> ~/.bashrc
done
echo
echo "Done. Open a NEW terminal and run:"
echo "  ros2 launch osr_playground playground.launch.py"
