# Roadmap

Build JPL's rover in four phases, redesigning the electronics and software to be better and cheaper. Mechanical parts stay exactly as JPL designed them.

The rule that ties it together: **software runs against the virtual board first, then real hardware takes its place.** Because the ROS topics stay the same, the steering code above them doesn't have to change.

For what to do first, see [START_HERE.md](START_HERE.md). The reasons behind the choices here are in [DECISIONS.md](DECISIONS.md).

## Phase 0: Drive it in software

*No hardware. This is where the project is now.*

- [x] JPL's steering code driving a virtual rover ([`osr_playground`](../ROS/osr_playground))
- [x] Fix JPL's rover launch file, which stopped on an undeclared setting
- [x] Fix the wheel angle and motor current that JPL's RoboClaw driver reports
- [x] Stop the rover if its position updates stop
- [ ] Get the playground running on my own laptop
- [ ] Fix the back-wheel steering ([ROS session 1](learn/ros.md#session-1-why-do-the-back-wheels-scrape))
- [ ] Drive the same code in JPL's [Gazebo simulation](../ROS/osr_gazebo), which adds real physics
- [ ] Drive to a chosen point, then plan a route around obstacles ([ROS sessions 3, 9 and 10](learn/ros.md))
- [ ] Offer the fixes back to JPL

## Phase 1: Control board and Pi

*Goal: a Raspberry Pi running this code, powered by a motor board I designed. This board stays in the rover for good.*

**Hardware**
- [ ] Settle the driver board's outline, holes and connectors first, so this board can carry two of them later
- [ ] Finish reviewing JPL's board, then design and order mine ([design sheet](../hardware/motor_board))
- [ ] Pass every mark on the design sheet

**Software**
- [ ] Set up the Pi ([JPL's guide](../setup/rpi.md)) and put the steps in one script, so a dead SD card is a quick fix
- [ ] Write a self-test that scans the I2C bus, reads the INA260 and prints pass or fail
- [ ] Watch the playground's topics from the laptop while the Pi runs the nodes

## Phase 2: One wheel

*Goal: one motor holding its speed on my own driver channel, measured against a RoboClaw.*

**Hardware**
- [ ] A driver board that fits the RoboClaw space (95 × 85 mm): a Pico 2, three DRV8262 channels and two servo outputs. Build one channel
- [ ] Current limit in hardware, set to 6 A. The STOP line wired straight to the drivers' nSLEEP pins
- [ ] Pico powered from the board, so unplugging USB doesn't switch it off
- [ ] Encoders on 3.3 V, with footprints for pull-up resistors
- [ ] Filled copper for motor current, not JPL's 1.2 mm traces

**Software**
- [ ] Pico firmware: time encoder pulses, hold speed with PID, latch a fault after 1 s stalled, brake if the Pi is silent for 0.2 s
- [ ] A ROS node that takes `/cmd_drive`, talks to the Pico over USB and publishes `/drive_state` with all six wheel names. It brakes if commands are older than 0.5 s
- [ ] Set `duty_mode: false` on the RoboClaw, so the comparison is fair
- [ ] Update the virtual motor to match the measured one

**Pass marks**
- [ ] Speed within 5% of target at 10, 20 and 100 RPM
- [ ] With 16.8 V and a bench limit above 5 A, a blocked wheel's **motor** current stays at 6 A, then faults
- [ ] 10 minutes at a steady 3 A inside the driver's rated temperature
- [ ] Braking starts within 0.5 s when the ROS node is killed, when USB is pulled, and when the firmware is halted
- [ ] The STOP line stops the wheel with the firmware halted
- [ ] Releasing STOP doesn't restart the wheel until a fresh command arrives
- [ ] About $10–15 in parts per channel

If a channel fails, fall back to RoboClaws. The Phase 1 board keeps their sockets.

## Phase 3: All six wheels and steering

*Goal: the whole drivetrain running on blocks, with no RoboClaws and no separate servo board.*

**Hardware**
- [ ] Two fully built driver boards, one per side, on the Phase 1 board. No new board design

**Software**
- [ ] The board node covers all six wheels and four corners: `/cmd_drive`, `/cmd_corner`, `/drive_state`, `/corner_state`
- [ ] Find each Pico by its serial number, so left and right can't swap
- [ ] Any fault stops all six wheels and stays latched until reset
- [ ] Servo calibration kept in a config file
- [ ] Every steering change passes in simulation before it runs on hardware

**Pass marks**
- [ ] Each wheel within 5% of its calculated speed in a turn
- [ ] Steering within 2° after calibration
- [ ] The Pi stays up with all four servos stalled
- [ ] The STOP line stops all six wheels with both Picos halted

## Phase 4: Battery and first drive

*Goal: the finished rover driving on its battery.*

**Hardware**
- [ ] Fit the cutoff parts on the Phase 1 board: disconnect at 12.8 V after 1–2 s, and stay off until power is cycled
- [ ] Emergency-stop button in the motor power line, rated for the full **DC** current. The Pi stays on. Give this line its own soft start, or release the button only with the main switch off
- [ ] A second fuse in the battery lead, close to the battery, about 15 A. The board's fuse can't protect that lead
- [ ] A low-cell alarm on the battery's balance plug. The cutoff sees only the total, so it can miss one weak cell
- [ ] Check the battery adapter's polarity with a meter before it first touches the board
- [ ] LiPo habits: use a balance charger, stay with it while it charges on a surface that can't burn, unplug the battery after every drive, and retire one that is puffed or damaged

**Software**
- [ ] Battery monitor node: warn at 14.4 V, half speed at 14.0 V, clean shutdown at 13.6 V. Each step latches
- [ ] Read the INA260 at 10–20 Hz and keep the **total** under 7.5 A by lowering the motor current limits
- [ ] Phone dashboard: voltage, current, energy left, and each wheel
- [ ] Brake within 0.5 s of losing the gamepad. Linux can keep repeating the last stick position for seconds, so "no messages" is not enough to detect it
- [ ] Record every drive with `ros2 bag`

**Pass marks**
- [ ] The four battery steps act in order, including during a sudden 10 A load
- [ ] Under 1 mA at the battery lead when switched off, and after the cutoff trips
- [ ] Pulling the gamepad's battery with the stick held forward stops the rover

Voltages are for a 4-cell LiPo and are starting points to tune.

## After that

- Mapping and self-driving, with wheel odometry plus an IMU and a depth camera or lidar
  - Learn the ideas first from the mapping and SLAM chapters of [PythonRobotics](https://atsushisakai.github.io/PythonRobotics/index.html)
  - Run them on the rover with [Nav2](https://docs.nav2.org/), ROS 2's navigation package, instead of maintaining my own planner
- Following a person with the camera
