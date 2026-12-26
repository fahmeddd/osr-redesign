# Roadmap

Build JPL's rover in four phases, redesigning the electronics and software to be better and cheaper. Mechanical parts stay exactly as JPL designed them.

The rule that ties it together: **software runs against the virtual board first, then real hardware takes its place.** Because the ROS topics stay the same, the code above them never has to change.

## Phase 0: Drive it in software

*No hardware. This is where the project is now.*

- [x] JPL's steering code driving a virtual rover ([`osr_playground`](../ROS/osr_playground))
- [x] Fix JPL's rover launch file, which stopped on an undeclared setting
- [ ] Get the playground running on my own laptop
- [ ] Fix the back-wheel steering (exercise 3 in the playground guide)
- [ ] Drive the same code in JPL's [Gazebo simulation](../ROS/osr_gazebo), which adds real physics
- [ ] Offer both fixes back to JPL

## Phase 1: Control board and Pi

*Goal: a Raspberry Pi running this code, powered by a motor board I designed.*

**Hardware**
- [ ] Finish reviewing JPL's board, then design and order mine ([design sheet](../hardware/motor_board))
- [ ] Pass every mark on the design sheet

**Software**
- [ ] Set up the Pi ([JPL's guide](../setup/rpi.md)) and put the steps in one script, so a dead SD card is a quick fix
- [ ] Write a self-test that scans the I2C bus, reads the INA260 and prints pass or fail
- [ ] Watch the playground's topics from the laptop while the Pi runs the nodes

## Phase 2: One wheel

*Goal: one motor holding its speed on my own driver channel, measured against a RoboClaw.*

**Hardware**
- [ ] Design a PCB with a Raspberry Pi Pico 2, three motor channels and two servo headers. Solder one channel
- [ ] Current sensing on each motor, and encoders powered from 3.3 V so they connect straight to the Pico

**Software**
- [ ] Pico firmware: count encoder pulses, hold speed with PID, limit current, stop if commands go quiet for 0.5 s
- [ ] A ROS node that takes `/cmd_drive`, talks to the Pico over USB, and publishes `/drive_state`. This replaces `virtual_board` for one wheel
- [ ] Update the virtual motor to match the measured one, so later simulations are realistic

**Pass marks:** speed within 5% of target, stall current at or below the set limit, stops within 0.5 s of losing commands, under $10 in parts per channel.

If a channel fails, fall back to RoboClaws. The Phase 1 board keeps their sockets.

## Phase 3: All six wheels and steering

*Goal: the whole drivetrain running on blocks, with no RoboClaws and no separate servo board.*

**Hardware**
- [ ] Two Picos, one per side, each running three motors and two servos
- [ ] Fits the stock mounting holes

**Software**
- [ ] The board node covers all six wheels and four corners: `/cmd_drive`, `/cmd_corner`, `/drive_state`, `/corner_state`
- [ ] Servo calibration kept in a config file
- [ ] Any fault on one side stops all six wheels
- [ ] Every steering change passes in simulation before it runs on hardware

**Pass marks:** each wheel within 5% of its calculated speed in a turn, steering within 2°, and the Pi stays up with all four servos stalled.

## Phase 4: Battery and first drive

*Goal: the finished rover driving on its battery.*

**Hardware**
- [ ] A cutoff circuit that disconnects the battery at 13.2 V and stays off until power is cycled
- [ ] Emergency stop that cuts motor power but leaves the Pi running

**Software**
- [ ] Battery monitor node: warn at 14.4 V, half speed at 14.0 V, clean shutdown at 13.6 V
- [ ] Keep total current under 8 A, so the 10 A fuse never blows mid-drive
- [ ] Phone dashboard: voltage, current, energy left, and each wheel
- [ ] Stop within 0.5 s if the gamepad disconnects
- [ ] Record every drive with `ros2 bag`

Voltages are for a 4-cell LiPo and are starting points to tune.

## After that

- Mapping and self-driving, with wheel odometry plus an IMU and a depth camera or lidar
- Following a person with the camera
