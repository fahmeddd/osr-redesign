# OSR playground

Drive JPL's Open Source Rover software before you own the rover. JPL's real steering code runs unmodified. Only the control board is simulated.

## 1. Set it up on Windows

ROS 2 runs most smoothly on Linux. WSL gives you a real Ubuntu inside Windows, and its windows appear on your normal desktop.

1. Open **PowerShell** from the Start menu. The normal one is fine.
2. Paste this and press Enter:

   ```powershell
   irm https://raw.githubusercontent.com/fahmeddd/osr-redesign/master/setup/install-windows.ps1 | iex
   ```

3. Follow what it says. The first time, it asks you to **restart and paste the same line again**. It then asks you to choose an Ubuntu username and password, and downloads a few GB.
4. Double-click **Rover playground** on your desktop.

If anything stops partway, paste the same line again. It skips whatever is already done.

From then on, open **Ubuntu 24.04** from the Start menu whenever this guide shows a command. To start the rover from there:

```bash
ros2 launch osr_playground playground.launch.py
```

If the 3D window is blank or closes by itself, the graphics driver is the usual cause. Run `export LIBGL_ALWAYS_SOFTWARE=1` first, then the launch command again.

A window called RViz opens and the rover drives a 1.5 m square. Press `Ctrl+C` in the terminal to stop. Red "process has died" lines after that are normal: it means you stopped them.

## 2. What you are looking at

A robot is several small programs talking to each other. Each program is a **node**. Nodes talk by publishing messages on named channels called **topics**. A node never knows who is listening, so you can swap one out without touching the others.

```
drive_square ──/cmd_vel──► rover (JPL) ──/cmd_drive, /cmd_corner──► virtual_board
     ▲                       │    ▲                                      │
     └────────/odom──────────┘    └──────/drive_state, /corner_state─────┘
```

| Node | Its one job |
|---|---|
| `drive_square` | Decides where to go: "forward at 0.4 m/s" |
| `rover` (JPL's) | Turns that into 6 wheel speeds and 4 steering angles |
| `virtual_board` | Moves pretend motors and reports what they did |
| `joint_relay` | Turns the board's reports into joint angles, fixing JPL's sign conventions |
| `robot_state_publisher` | Works out where each part is, so RViz can draw it |

**Your redesigned PCB takes the place of `virtual_board`.** Start your own node, then launch with `board:=none`. These four topics are what it has to speak:

| Topic | Direction | Contents |
|---|---|---|
| `/cmd_drive` | into the board | 6 wheel speeds, rad/s |
| `/cmd_corner` | into the board | 4 steering angles, rad |
| `/drive_state` | out of the board | 6 measured wheel angles and speeds |
| `/corner_state` | out of the board | 4 steering angles |

On the real rover, JPL splits this job between two nodes: `roboclaw_wrapper` for the drive motors and `servo_control` for steering.

Three details matter. Angles and speeds are for the **wheel**, after the gearbox. Always publish all six drive names and all four corner names, because JPL's `rover` node waits for all ten before it publishes `/odom`. And if the board can't read its encoders, it should stop the motors, not keep driving.

Two sign rules will catch you out. The right-hand motors are mounted mirrored, so "forward" is a **negative** speed for them. And JPL measures steering angles with the z axis pointing **down**, so a left turn is a negative angle on the front wheels.

## 3. The math, from the ground up

**Speed.** A wheel of radius $r$ spinning at $\omega_\text{wheel}$ radians per second rolls forward at

$$v = \omega_\text{wheel}\, r$$

With $r = 0.075$ m, driving at 0.4 m/s needs $0.4 / 0.075 = 5.33$ rad/s.

**Turning.** When the rover turns, its whole body swings around one point on the ground. Call the distance from that point to the rover's center $R$, the turning radius. If the body rotates at $\omega$, then

$$R = \frac{v}{\omega}$$

A wheel rolls without scraping only if it points at a right angle to the line joining it to that point. For a front wheel, $d_3$ ahead of center and $d_1$ to the side, that gives

$$\theta_\text{inner} = \arctan\frac{d_3}{R - d_1} \qquad \theta_\text{outer} = \arctan\frac{d_3}{R + d_1}$$

The inner wheel is closer to the center of the turn, so it steers more sharply and travels a shorter path. That is why all six wheels need different speeds.

**Knowing where you are (odometry).** The middle wheels never steer. If the left one rolls at $v_L$ and the right one at $v_R$, and each sits $d_4$ from the centerline, then

$$v = \frac{v_L + v_R}{2} \qquad \omega = \frac{v_R - v_L}{2\,d_4}$$

Add up those small movements over time and you have a position. JPL's `rover` node publishes it on `/odom`.

> **The catch:** odometry is where the rover *thinks* it is. If a wheel slips, the estimate drifts and nothing here can tell. This playground has no slip, so RViz draws the estimate as if it were the truth. JPL's Gazebo simulation adds real physics, and it's the natural next step.

## 4. Look inside while it runs

Open a second Ubuntu window:

```bash
ros2 node list                      # who is running
ros2 topic list                     # which channels exist
ros2 topic echo /cmd_drive          # watch the wheel commands live
ros2 topic hz /odom                 # how often a topic updates
```

Drive it yourself instead. Start the rover without the square:

```bash
ros2 launch osr_playground playground.launch.py mission:=none
```

Then, in the second window (`i` forward, `u` and `o` turn, `k` stop):

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=cmd_vel_intuitive
```

If the rover stops getting position updates, or stops getting closer to its target, `drive_square` stops it and says why. You can see this happen: run `ros2 node list`, then kill the virtual board with `pkill -f virtual_board` while the rover is moving.

The rover keeps going for 2 seconds after your last key press, then stops. That is the board's safety timeout. If the computer crashes, the rover must not drive on forever, so your PCB needs one too.

## 5. Exercises, in order

**1. Change the mission.** In `osr_playground/drive_square.py`, change `side` from 1.5 to 1.0. Run it again. Then try a triangle: find every place that assumes four sides.

**2. Make the motors worse.** In `launch/playground.launch.py`, find the `virtual_board` line and add `parameters=[{'max_accel': 3.0}]`. This is a weak motor or a heavy rover. Watch how the corners change, and work out why.

**3. Improve JPL's back-wheel steering.** *[START_HERE.md](../../docs/START_HERE.md) walks through this one step by step.* The back wheels sit $d_2 = 0.310$ m from center and the front wheels $d_3 = 0.274$ m. In normal turns, JPL's code uses $d_3$ for both, so the back wheels point slightly wrong and scrape:

| Turning radius | Back-wheel scrape, as a share of driving speed |
|---|---|
| 3 m | 1.2% |
| 1 m | 3.6% |
| 0.45 m (tightest) | 8.0% |

The fix belongs in `calculate_corner_positions` and `calculate_drive_velocities`, in `ROS/osr_control/osr_control/kinematics.py`. A test is already waiting for it:

```bash
cd ~/osr_ws/src/osr-rover-code/ROS/osr_playground && python3 -m pytest test
```

The test checks left and right turns, forward and in reverse. It reports `1 xfailed` now, meaning "known not to work yet". When your fix is right it says `1 xpassed`. Hint: JPL's turn-on-the-spot function already uses $d_2$ correctly. One of JPL's own tests, `test_corner_positions_use_closest_and_farthest`, checks for the old angles, so it will fail until you update it too.

**4. Write your own node.** Subscribe to `/drive_state` and publish the total distance driven. It's about 25 lines, and `drive_square.py` shows the pattern.

**5. Start the real board node.** Copy `virtual_board.py` to `my_board.py`, and replace the simulated motors with messages to a microcontroller. You can start this with only a microcontroller on your desk, long before the PCB is done.

## Credits

JPL's rover code: [nasa-jpl/osr-rover-code](https://github.com/nasa-jpl/osr-rover-code), Apache License 2.0. Tested with commit `faa36b9` (8 December 2026).
