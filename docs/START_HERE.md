# Start here

Two tracks that don't block each other. Each has a small first session with a clear finish line.

| | ROS | PCB |
|---|---|---|
| **First session** | Fix the back-wheel steering | Draw one schematic sheet: the power path |
| **Finished when** | A waiting test passes | Electrical check is clean and the sheet is reviewed |
| **Needs** | Ubuntu in WSL | KiCad 10 on Windows |

Keep two copies of the repo, one in each place, and sync them through GitHub:

- **Ubuntu:** `~/osr_ws/src/osr-rover-code`, for ROS
- **Windows:** any normal folder, for KiCad

Commit and push in one before you pull in the other.

---

# Track 1: ROS

## Session 1: make the back wheels roll cleanly

### Set up

Follow [the playground guide](../ROS/osr_playground/README.md) until the rover drives its square. Then open a new Ubuntu window and run:

```bash
ros2 run osr_playground scrape
```

It prints a left turn of radius 1 m:

```
wheel          steer (deg)  speed (m/s)   scrape
left_front            18.4        0.347     0.0%
left_middle            0.0        0.299     0.0%
left_back            -18.4        0.347     3.6%
right_front           13.1        0.483     0.0%
right_middle           0.0        0.501     0.0%
right_back           -13.1        0.483     3.6%
```

Four wheels roll cleanly. The two back ones don't. Your job is to make that column all zeros.

### The idea

When the rover turns, every part of it swings around one point on the ground, a distance $R$ to the side of its center. Tie a string from that point to a wheel. The wheel rolls cleanly only if it is **square to the string**, and its speed depends on how **long** the string is.

### Worked example: the left front wheel

The wheel sits $d_3 = 0.274$ m ahead of center and $d_1 = 0.177$ m to the left. With $R = 1$ m, the turning point is also on the left, so the wheel is $R - d_1 = 0.823$ m from it sideways.

That makes a right triangle: 0.274 m forward, 0.823 m sideways. The steering angle is

$$\theta = \arctan\frac{d_3}{R - d_1} = \arctan\frac{0.274}{0.823} = 18.4^\circ$$

The string's length is the long side of the triangle:

$$L = \sqrt{(R - d_1)^2 + d_3^2} = 0.867\ \text{m}$$

The body turns at $\omega = v/R = 0.4$ rad/s, so the wheel rolls at $\omega L = 0.347$ m/s. Both match the table.

### Your turn

1. Sketch the same triangle for the **left back** wheel. It sits $d_2 = 0.310$ m behind center.
2. Work out its angle and speed for $R = 1$ m. Do the right back wheel too, where the sideways distance is $R + d_1$.
3. Compare with the table. JPL's code uses the front distance for the back wheels.

<details>
<summary>Check your numbers</summary>

| Wheel | Angle | Speed |
|---|---|---|
| Left back | 20.6° | 0.352 m/s |
| Right back | 14.8° | 0.487 m/s |

The angles in the table are negative because the back wheels steer the opposite way to the front ones.

</details>

4. Open `ROS/osr_control/osr_control/kinematics.py`. Change two functions: `calculate_corner_positions` for the angles, and `calculate_drive_velocities` for the speeds. Each handles left turns (`radius > 0`) and right turns separately, so fix both.
5. Run `ros2 run osr_playground scrape` again. You don't need to rebuild. Try `0.45` and `-1.0` after it too.

### Finish line

```bash
cd ~/osr_ws/src/osr-rover-code/ROS/osr_playground && python3 -m pytest test
```

- `1 xfailed` becomes `1 xpassed`. Then delete the `@pytest.mark.xfail(...)` line above `test_back_wheels_roll_cleanly`, so it guards your fix from now on.
- In `ROS/osr_control`, JPL's own test `test_corner_positions_use_closest_and_farthest` now fails, because it checks for the old angles. Update its two back-wheel lines.

Commit it. This is your first real improvement to JPL's rover.

## Where this goes next: a rover that finds its own way

| Session | Build | Learn | Study first |
|---|---|---|---|
| 2 | A node that adds up distance driven from `/drive_state` | Writing a node from scratch | |
| 3 | A node that drives to a point you choose | Steering by feedback | [Move to pose][mtp] |
| 4 | Slip in the virtual board, and a `/true_pose` topic | Simulating a flaw on purpose | |
| 5 | A six-wheel position estimator | Least squares | |
| 6 | Naming the slipping wheel, and ignoring it | Spotting bad data | |
| 7 | Adding a motion sensor (IMU) | Kalman filters | [Extended Kalman filter][ekf], then [GPS and IMU fusion][imu] |
| 8 | The same code in Gazebo, on rough ground | Testing against real physics | |
| 9 | A route around obstacles on a map you draw | Searching a grid | [A*][astar] |
| 10 | Dodging obstacles while driving that route | Choosing a safe speed and turn | [Dynamic window approach][dwa] |

The idea behind sessions 5 and 6: a rover on flat ground has three unknowns, its forward speed, sideways speed and turn rate. Six wheels give twelve clues, because each one reports how fast it rolls and which way it points. When the clues disagree, something is slipping.

### Using PythonRobotics

The "Study first" links go to [PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics), a set of small simulations with a free [textbook](https://atsushisakai.github.io/PythonRobotics/index.html). They are for understanding an idea. They don't use ROS, so you write the rover's version yourself.

Set it up once, in Ubuntu. It gets its own Python environment, so it can't disturb ROS:

```bash
sudo apt install -y python3-venv python3-tk
git clone --depth 1 https://github.com/AtsushiSakai/PythonRobotics.git ~/PythonRobotics
cd ~/PythonRobotics
python3 -m venv .venv
.venv/bin/pip install -r requirements/requirements.txt
```

Then run any example, such as the one for session 3:

```bash
.venv/bin/python PathTracking/move_to_pose/move_to_pose.py
```

Its README asks for Python 3.13, but the five examples linked above also ran on 3.12, the version in Ubuntu 24.04.

For each one: run it, change one number and predict what will happen, then close it and write your own. If you copy any code, keep its copyright and MIT license notice.

### Session 3: drive to a point

Subscribe to `/odom`, publish `/cmd_vel`, and start from `drive_square.py`. Keep its two safety stops. Three things differ from the example:

- **Speed.** The example allows 15 m/s. Cap yours at 0.4 m/s and retune the three gains.
- **Turning.** The example can turn as sharply as it likes. While driving, the rover can't turn tighter than a 0.45 m radius.
- **Stopping.** The example runs until it is 1 mm away. Pick a distance the rover can really hit.

**Finish line**

- [ ] From the start, the rover stops within 5 cm of (2, 1), facing roughly forward
- [ ] Ask for (0, 1), directly to its left and still facing forward. If it misses, explain why, then fix it

### Skip for now

- **The car-style path trackers** (pure pursuit, Stanley, rear-wheel feedback, LQR, MPC). They assume only the front wheels steer, and this rover steers at all four corners.
- **Mapping and SLAM**, until the rover has a lidar or depth camera. See [the roadmap](ROADMAP.md#after-that).
- **Arms, drones and walking robots.**

[mtp]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/PathTracking/move_to_pose
[ekf]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/Localization/extended_kalman_filter
[imu]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/Localization/gps_imu_fusion
[astar]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/PathPlanning/AStar
[dwa]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/PathPlanning/DynamicWindowApproach

---

# Track 2: PCB

## Session 1: draw the power path

### Set up

1. Clone the repo on Windows with GitHub Desktop, or `git clone https://github.com/fahmeddd/osr-redesign.git`.
2. Open `hardware/motor_board/kicad/osr_motor_board.kicad_pro` in KiCad 10.
3. Open JPL's schematic beside it: `hardware/jpl_reference/control_board/documentation/schematics.pdf`.

The board file already has JPL's outline, the mounting holes, and J21 in JPL's exact position. Leave it alone for now. You'll see 13 warnings in its design check about mounting holes not matching the library. They are expected.

### Draw this

Open the **Power path** sheet. Current flows left to right:

```
J1 ─► F1 ─► Q1 ─► Q2 ─► U1 ─┬─► LOGIC
     D1 across F1           └─► link ─► MOTOR
```

| Part | KiCad symbol | Its job |
|---|---|---|
| J1 | `Connector:Conn_01x02_Pin` | Battery in. Pin 1 is negative, as on JPL's board |
| F1 | `Device:Fuse` | 10 A, nearest the battery |
| D1 | `Device:D_Schottky` | Across F1, cathode to the battery side |
| Q1 | `Device:Q_PMOS` | Blocks a reversed battery |
| Q2 | `Device:Q_PMOS` | The main switch |
| U1 | `JPL_Robotics_Lib:INA260` | Measures voltage and current |

Then add the smaller parts: each MOSFET's gate resistor and zener, the bulk capacitor, the TVS diodes, the battery light after Q2, and a test point on every net.

### How the two MOSFETs work

A P-channel MOSFET is a switch that turns on when its gate is pulled **below** its source. Inside, it also has an unavoidable diode that conducts from drain to source.

**Q1, reverse protection. Drain to the battery, source to the board.**
- *Battery the right way:* the built-in diode conducts first and lifts the source. The gate is tied to ground through a resistor, so it is now far below the source, and Q1 turns fully on.
- *Battery backwards:* the diode blocks and the gate can't go below the source. Q1 stays off and nothing gets through.

**Q2, main switch. Source to the battery, drain to the board. The other way round from Q1.**
- A small switch pulls the gate toward ground to turn it on. A resistor from gate to source turns it off.
- A capacitor slows the gate, so the board's capacitors fill gently.

Getting Q1 and Q2 the right way round is the most important thing on this sheet.

### Four numbers to work out

**1. Heat in each MOSFET.** At 10 A with 5 mΩ of resistance:

$$P = I^2 R = 10^2 \times 0.005 = 0.5\ \text{W}$$

**2. Gate protection.** Most MOSFETs allow 20 V between gate and source. The battery gives up to 16.8 V, and the plug-in spike far more. A 12 V zener from gate to source keeps it safe.

**3. Inrush current.** If the board has 2000 µF in total and Q2 takes 20 ms to turn on:

$$I = C\frac{\Delta V}{\Delta t} = 0.002 \times \frac{16.8}{0.020} = 1.7\ \text{A}$$

An instant turn-on would be limited only by the wiring, at tens of amps or more.

**4. Can Q2 survive that turn-on?** Filling the capacitors puts about as much energy into Q2 as heat:

$$E = \tfrac{1}{2} C V^2 = \tfrac{1}{2} \times 0.002 \times 16.8^2 = 0.28\ \text{J}$$

That is an average of 14 W for 20 ms. Find the "safe operating area" graph in the MOSFET's datasheet and check that it allows this, with room to spare. If not, use less capacitance or a bigger MOSFET.

### Choosing Q1 and Q2

Search JLCPCB's parts library for a P-channel MOSFET with:

- 40 V or more, drain to source
- 5 mΩ or less at a gate voltage of −10 V
- A package with a large metal tab or pad for heat, such as TO-252 or PDFN 5×6
- Good stock, and a datasheet with a safe-operating-area graph

Using the same part for both keeps the parts list short.

### Finish line

- [ ] Trace the current with your finger from J1 to LOGIC and back to J1 through ground, without lifting it
- [ ] Trace a **reversed** battery and find the part that stops it
- [ ] With Q2 off, nothing after it is powered, and only tiny gate-resistor currents flow (well under 1 mA)
- [ ] The electrical check (Inspect → Electrical Rules Checker) has no errors you can't explain
- [ ] Commit, push, and get the sheet reviewed before starting the next one

## Then, in this order

1. **Driver board fit.** Prove a Pico, three drivers and the connectors fit in about 90 × 75 mm. Do this before laying out the motor board, because the whole plan rests on it.
2. **Brain board connector** sheet. Copy the pin table exactly.
3. **Regulators** sheet. Design one, then repeat it.
4. **RoboClaws** and **Driver boards** sheets.
5. Layout.

Don't order anything until every box in [the design sheet](../hardware/motor_board/README.md) is ticked.
