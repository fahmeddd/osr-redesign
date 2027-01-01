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

Two sign rules will catch you out.

<details>
<summary>The two sign rules (the first gives away part of ROS session 2)</summary>

The right-hand motors are mounted mirrored, so "forward" is a **negative** speed for them. And JPL measures steering angles with the z axis pointing **down**, so a left turn is a negative angle on the front wheels.

</details>

## 3. The math, as questions

Try each one on paper before you open it. Together they give away parts of [ROS sessions 1, 2 and 4](../../docs/learn/ros.md), so do those first if you want to work them out yourself.

**Speed.** A wheel has a radius of 0.075 m. How far does it roll in one radian of turning? How many radians per second does it need for 0.4 m/s?

<details>
<summary>Check your answer</summary>

One radian of turning rolls the wheel forward by one radius, so

$$v = \omega_\text{wheel}\, r$$

and 0.4 m/s needs $0.4 / 0.075 = 5.33$ rad/s.

</details>

**Turning.** When the rover turns, its whole body swings around one point on the ground. Call the distance from that point to the rover's center $R$. If the body rotates at $\omega$, how fast does the center move? Which of the front wheels has to steer more sharply, and why do all six wheels need different speeds?

<details>
<summary>Check your answer (gives away part of ROS session 1)</summary>

The center moves at $v = \omega R$, so $R = v/\omega$.

A wheel rolls without scraping only if it points at a right angle to the line joining it to that point. For a front wheel, $d_3$ ahead of center and $d_1$ to the side, that gives

$$\theta_\text{inner} = \arctan\frac{d_3}{R - d_1} \qquad \theta_\text{outer} = \arctan\frac{d_3}{R + d_1}$$

The inner wheel is closer to the center of the turn, so it steers more sharply and travels a shorter path.

</details>

**Knowing where you are.** The middle wheels never steer. The left one rolls at $v_L$ and the right one at $v_R$, and each sits $d_4$ from the center line. What is the rover's forward speed? What is its turn rate? Check your formulas with both wheels equal, then with one the exact opposite of the other.

<details>
<summary>Check your answer (gives away part of ROS sessions 2 and 4)</summary>

$$v = \frac{v_L + v_R}{2} \qquad \omega = \frac{v_R - v_L}{2\,d_4}$$

Equal wheels give no turn. Opposite wheels give no forward speed, which is a spin on the spot. Add up those small movements over time and you have a position. This is called **odometry**, and JPL's `rover` node publishes it on `/odom`.

</details>

**The catch.** `/odom` is where the rover *thinks* it is. What would make it wrong, and could anything in this playground notice?

<details>
<summary>Check your answer</summary>

If a wheel slips, the estimate drifts and nothing here can tell. This playground has no slip, so RViz draws the estimate as if it were the truth. From [ROS session 4](../../docs/learn/ros.md#session-4-make-a-wheel-slip) on, you fix that.

</details>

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

While the rover is standing still, `j` and `l` only steer the wheels. The keyboard can't make it spin on the spot.

If the rover stops getting position updates, or stops getting closer to its target, `drive_square` stops it and says why. You can see this happen: run `ros2 node list`, then kill the virtual board with `pkill -f virtual_board` while the rover is moving.

The rover keeps going for 2 seconds after your last key press, then stops. That is the board's safety timeout. If the computer crashes, the rover must not drive on forever, so your PCB needs one too.

## 5. Exercises

Write down what you expect before you run each one.

**Warm-up 1: change the mission.** In `osr_playground/drive_square.py`, change `side` from 1.5 to 1.0 and run it again. Then make it drive a triangle. First, without running anything, list every place that assumes four sides. How far does the rover have to turn at each corner of a triangle? It isn't 60°.

**Warm-up 2: make the motors worse.** In `launch/playground.launch.py`, find the `virtual_board` line and add `parameters=[{'max_accel': 3.0}]`. This is a weak motor or a heavy rover. Predict what happens at the corners, then watch. Were you right, and why does it happen?

**Then the lessons.** [START_HERE.md](../../docs/START_HERE.md) explains how they work, and [the ROS track](../../docs/learn/ros.md) begins with the back wheels of JPL's rover, which scrape in every turn.

**Later: start the real board node.** Copy `virtual_board.py` to `my_board.py`, and replace the simulated motors with messages to a microcontroller. You can start this with only a microcontroller on your desk, long before the PCB is done. Before you begin, write down what it must do when it can't read an encoder, and when the computer goes quiet.

## Credits

JPL's rover code: [nasa-jpl/osr-rover-code](https://github.com/nasa-jpl/osr-rover-code), Apache License 2.0. Tested with commit `faa36b9` (8 December 2026).
