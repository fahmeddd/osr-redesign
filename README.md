# OSR redesign

My build of the [JPL Open Source Rover](https://github.com/nasa-jpl/open-source-rover), a six-wheeled, home-buildable cousin of the Mars rovers. The goal is to redesign its electronics and software to be better and cheaper, one phase at a time. The mechanical parts stay as JPL designed them.

This is a fork of [nasa-jpl/osr-rover-code](https://github.com/nasa-jpl/osr-rover-code), with the control board design added alongside.

**Status:** Phase 0. JPL's steering code drives a virtual rover, with no hardware needed. The first board has a design sheet and an empty KiCad project, ready to draw.

**New here, or picking this back up?** Go to [START_HERE.md](docs/START_HERE.md).

## Try it

**On Windows,** open PowerShell and paste this. It installs everything and puts a shortcut on your desktop ([details](ROS/osr_playground/README.md)):

```powershell
irm https://raw.githubusercontent.com/fahmeddd/osr-redesign/master/setup/install-windows.ps1 | iex
```

**On Ubuntu 24.04:**

```bash
sudo apt update && sudo apt install -y git
mkdir -p ~/osr_ws/src
git clone https://github.com/fahmeddd/osr-redesign.git ~/osr_ws/src/osr-rover-code
bash ~/osr_ws/src/osr-rover-code/setup/playground.sh
```

Then, in a new terminal:

```bash
ros2 launch osr_playground playground.launch.py
```

The rover drives a 1.5 m square in a 3D viewer. The [playground guide](ROS/osr_playground/README.md) explains every piece from the ground up.

## What's here

| Folder | What it is | From |
|---|---|---|
| [`docs/START_HERE.md`](docs/START_HERE.md) | How the lessons work, and a few questions to find your level | New |
| [`docs/learn`](docs/learn) | The lessons, [ROS](docs/learn/ros.md) and [PCB](docs/learn/pcb.md), and a [progress map](docs/learn/progress.md) | New |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | The plan, phase by phase | New |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | Why each choice was made, and what would change it | New |
| [`ROS/osr_playground`](ROS/osr_playground) | Virtual control board, rover model and guide | New |
| [`hardware/motor_board`](hardware/motor_board) | Design sheet and KiCad 10 project for the redesigned motor board | New |
| [`hardware/jpl_reference`](hardware/jpl_reference) | JPL's stock board files and full rover CAD, unmodified | JPL |
| [`ROS`](ROS), everything else | Rover code: steering, drivers, Gazebo simulation | JPL |
| [`setup`](setup) | Raspberry Pi setup, plus installers for a laptop | JPL, plus new |

JPL's original front page is [README_JPL.md](README_JPL.md). It mentions ROS 2 Foxy, but the code now targets **ROS 2 Jazzy**.

## Changes to JPL's code

- `osr_launch.py` declares `publish_transform`. Without it, the launch file for the real rover stops at startup.
- `roboclaw_wrapper.py` reports wheel angle after the gearbox (it was 26.9 times too large) and the correct motor current in `/drive_state`.

## License

Apache License 2.0, the same as JPL's code. JPL's work is copyright California Institute of Technology. This project is not affiliated with or endorsed by NASA or JPL.
