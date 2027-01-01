# ROS track: a rover that finds its own way

Read [how the lessons work](../START_HERE.md#how-the-lessons-work) first. Write each prediction down before you run anything or open a fold.

Set up once with [the playground guide](../../ROS/osr_playground/README.md), until the rover drives its square. In VS Code, open the **Rover code** shortcut.

---

## Session 1: why do the back wheels scrape?

**Skill:** steering geometry

Run this in an Ubuntu window:

```bash
ros2 run osr_playground scrape
```

It shows a left turn of radius 1 m, measured to the center of the rover. Scrape is how much a wheel is dragged instead of rolling:

```
wheel          steer (deg)  speed (m/s)   scrape
left_front            18.4        0.347     0.0%
left_middle            0.0        0.299     0.0%
left_back            -18.4        0.347     3.6%
right_front           13.1        0.483     0.0%
right_middle           0.0        0.501     0.0%
right_back           -13.1        0.483     3.6%
```

The dimensions, from `osr_params.yaml`:

| | Distance | Meters |
|---|---|---|
| $d_1$ | Center line to a corner wheel, sideways | 0.177 |
| $d_2$ | Center to the back axle | 0.310 |
| $d_3$ | Center to the front axle | 0.274 |
| $d_4$ | Center line to a middle wheel, sideways | 0.253 |

### Predict

1. Push a shopping trolley in a curve with one front wheel jammed straight. What does that wheel do, and what direction would it need to point to roll cleanly?
2. Sketch the rover from above in this turn. The whole body swings around one point on the ground. Where is that point?
3. Draw a line from that point to the left front wheel. How must the wheel sit relative to that line?
4. Why do the middle wheels roll cleanly without steering?
5. Look only at the table. What is suspicious about the back wheels?

<details>
<summary>Hint 1: the turning point</summary>

Every part of a turning body moves in a circle around the same point. The rover is turning left with a radius of 1 m, and its middle wheels can't steer. Which line must the point be on?

</details>

<details>
<summary>Hint 2: the triangle</summary>

Your line, the forward distance and the sideways distance make a right triangle. Which two sides do you know for the left front wheel? Check your method against the 18.4° in the table.

</details>

### Build

1. Write a formula for the left front wheel's angle and speed that reproduces the table. Don't go on until it does.
2. Use the same reasoning to work out the angle and speed of both **back** wheels.
3. Open `ROS/osr_control/osr_control/kinematics.py`. Find out what JPL's code does instead, and say in one sentence why that is wrong.
4. Fix it. Before running anything, predict the new back-wheel rows of the table.

<details>
<summary>Hint 3: where to look</summary>

`calculate_corner_positions` sets the angles and `calculate_drive_velocities` sets the speeds.

</details>

<details>
<summary>Hint 4: you fixed something, but some scrape is left</summary>

Scrape has two causes: a wheel pointing the wrong way, and a wheel rolling at the wrong speed. Which have you fixed? Then try `scrape -1.0`. Which way does the rover turn now?

</details>

<details>
<summary>Check your numbers, after you've written yours</summary>

| Wheel | Angle | Speed |
|---|---|---|
| Left back | 20.6° | 0.352 m/s |
| Right back | 14.8° | 0.487 m/s |

The tool prints the angles as negative, because the back wheels steer the opposite way to the front ones.

</details>

### Finish line

- [ ] `scrape`, `scrape 0.45` and `scrape -1.0` all show 0% on every wheel
- [ ] `cd ~/osr_ws/src/osr-rover-code/ROS/osr_playground && python3 -m pytest test` says `1 xpassed` instead of `1 xfailed`. Then delete the `@pytest.mark.xfail(...)` line above `test_back_wheels_roll_cleanly`, so the test guards your fix
- [ ] One of JPL's own tests in `ROS/osr_control` now fails. Work out whether your fix or the test is wrong, then change the right one
- [ ] Committed. This is your first real improvement to JPL's rover

### Explain

You can pass those tests without understanding why your fix works, so these matter more:

1. Why does a wheel have to sit at a right angle to the line to the turning point? Use the word "velocity".
2. As the turn gets wider, what happens to the difference between the inner and outer angles? Why?
3. Someone suggests a shortcut: keep JPL's code, and treat the turning point as lying midway between the front and back axles. What gets better, and what gets worse?

<details>
<summary>Check your explanations</summary>

1. Each point on a turning body has a velocity square to its line to the turning point. A wheel can only roll along the way it points. Any velocity in another direction has to be a slide.
2. It shrinks toward zero. $d_1$ matters less and less compared with $R$, and in a straight line both angles are zero.
3. The front and back axles would then be the same distance from the point, so the corners could roll cleanly with one angle per side. But the middle wheels would no longer be level with the point, and they can't steer, so they would scrape.

</details>

### Re-check, two days later

From memory: a different rover has its front axle 0.40 m ahead of center and wheels 0.20 m to each side. It turns **right** with a radius of 2 m. What is the angle of each front wheel, and which one is steeper?

---

## Session 2: how far have we driven?

**Skill:** writing a node

You'll write a node from an empty file. It listens to `/drive_state` and reports the distance the center of the rover has driven.

### Predict

Start the playground with `mission:=none`, and in a second window drive it forward with the keyboard ([how](../../ROS/osr_playground/README.md#4-look-inside-while-it-runs)). Before you look at anything:

1. What would you need to know about a wheel to turn "it has rotated this far" into meters?
2. All six wheels are rolling forward at the same speed. You average their six reported speeds. What do you get?

Now run `ros2 topic echo /drive_state --once` while the rover drives, and compare.

3. The square has four sides of 1.5 m, and the rover spins on the spot at each corner. What **should** your node say at the end?
4. During a spin, the wheels turn but the center goes nowhere. Which ways of combining the wheels would be fooled?

<details>
<summary>Hint 1: that average</summary>

Which way round is a motor on the right side of the rover bolted on, compared with one on the left?

</details>

### Build

Create `ROS/osr_playground/osr_playground/distance.py`. Use `drive_square.py` to see how a node subscribes, but write your own. Decide these yourself, and be ready to defend them:

- Which wheels do you use, and how do you combine them?
- Do you use the reported speed or the reported angle? What happens with each if one message is lost?
- Does reversing add or subtract? Pick one and name your output to match.

Register the node next to the others in `setup.py`. Then rebuild, because ROS doesn't know about the new node yet:

```bash
cd ~/osr_ws && colcon build --symlink-install --packages-select osr_playground && source install/setup.bash
```

<details>
<summary>Hint 2: my total keeps growing during spins</summary>

Look at the signs of one left wheel and one right wheel while the rover spins. Did you throw a sign away with `abs()`?

</details>

<details>
<summary>Hint 3: which wheels</summary>

On a curve, the corner wheels travel a longer path than the center does. Which pair sits level with the center, so that its average is exactly the center's speed?

</details>

### Finish line

- [ ] After one full square, your node reads between 5.9 m and 6.1 m
- [ ] Spinning on the spot changes it by less than 1 cm
- [ ] You can say why it isn't exactly 6.00

<details>
<summary>If yours reads something else</summary>

In a simulation of the same square, the signed average of the two middle wheels gave 5.97 m. Taking `abs()` of those two first gave about 7.6 m, and `abs()` of all six gave about 7.9 m. Averaging all six with their raw signs gave about −1.9 m.

`drive_square` counts a side as done when it is within 1 cm of the corner, which is where the missing few centimeters go.

</details>

### Explain

1. `/odom` already contains a position. Why isn't the distance from the start the same as the distance driven?
2. Your node never speaks to `virtual_board` directly. Why is that useful when the real PCB arrives?
3. If one wheel spins on ice, what does your node report?

### Re-check

From an empty file and without opening `distance.py`: write a node that prints a warning whenever `/drive_state` goes quiet for half a second. Then, separately, redo the session 1 re-check with a left turn.

---

## Session 3: drive to a point

**Skill:** steering by feedback

### Study first

[Set up PythonRobotics](#setting-up-pythonrobotics), then open [move to pose][mtp]. Its robot chases a target using three gains. **Before** running it, say what each gain seems to do. Then change one gain at a time, and predict the path before each run.

### Predict

1. Your rover is at (0, 0) facing along x. The target is (2, 1). Sketch the path you expect.
2. If the speed is proportional to the distance left, what does the rover do as it arrives? What could stop it from ever finishing?
3. The example allows 15 m/s. What goes wrong if you copy its gains to a rover capped at 0.4 m/s?
4. While driving, the rover can't turn tighter than a 0.45 m radius. Can it reach (0, 1), directly to its left, **still facing forward**? Sketch it.

### Build

Subscribe to `/odom`, publish `/cmd_vel`, and start from `drive_square.py`. Keep its two safety stops: find them and say what each one guards against. Cap the speed at 0.4 m/s, and choose a stopping distance that the rover can really hit.

<details>
<summary>Hint 1: it circles the target</summary>

What turning radius is your node asking for near the target? What does JPL's code do with a request below 0.45 m? Print both.

</details>

<details>
<summary>Hint 2: it can't reach (0, 1)</summary>

Driving and steering isn't the rover's only way to move. What does `drive_square` do at a corner?

</details>

### Finish line

- [ ] From the start, the rover stops within 5 cm of (2, 1), facing roughly forward
- [ ] Ask for (0, 1), still facing forward. If it misses, explain why in writing **before** you fix it
- [ ] Kill the virtual board mid-drive. The rover's node stops and says why

### Explain

1. Why is this "feedback", when driving for a set time isn't?
2. What does too high a steering gain look like? Too low?
3. `/odom` is wrong by 10 cm. Where does the rover stop, and does your node know?

<details>
<summary>Check your explanations</summary>

1. It keeps measuring the remaining error and correcting. A timed drive never finds out that it was wrong.
2. Too high makes it swing from side to side. Too low makes it turn lazily and run wide.
3. 10 cm from the target, and it has no idea. Feedback is only as good as its measurement, which is what the next four sessions are about.

</details>

### Re-check

Without running it: what would your node do if the target were directly **behind** the rover? Predict, then test. Separately: why would averaging all six raw wheel speeds have failed in session 2?

---

## Session 4: make a wheel slip

**Skill:** simulating a flaw on purpose

So far the simulated rover grips perfectly, so RViz draws the estimate as if it were the truth. You'll break that.

### Predict

The rover drives straight at 0.4 m/s for 10 s. The **left middle** wheel spins 20% faster than the ground under it. The other five grip, so the rover really does go straight.

1. What does JPL's odometry use to work out position? Find the function.
2. Which way will `/odom` think the rover is curving?
3. Guess how wrong the heading is after 10 s: about 1°, 10° or 90°? Then calculate it.
4. Now the **left front** wheel slips instead. What happens to `/odom`?

<details>
<summary>Hint 1: the two-wheel formula</summary>

Two wheels sit $d_4 = 0.253$ m each side of the center. One rolls at 0.48 m/s and the other at 0.40 m/s. How fast does a body have to turn for that to be true?

</details>

<details>
<summary>Check your numbers</summary>

The turn rate is $(0.40 - 0.48) / 0.506 = -0.158$ rad/s, to the right. After 10 s that is −1.58 rad, or about **−91°**. The rover is really at (4.0, 0). `/odom` says about (2.8, −2.8).

With the left front wheel slipping instead, `/odom` is still perfect, because it never looks at that wheel.

</details>

### Build

1. Give the virtual board a way to make a chosen wheel slip by a chosen amount, set while it runs or at launch.
2. Publish `/true_pose`, where the rover really is, next to the estimate.

Decide first: what does the encoder on a slipping wheel report? What does the ground see? Write down your slip model and one way it differs from real sand.

<details>
<summary>Hint 2: where the truth comes from</summary>

The commanded wheel speeds describe how the body would move with perfect grip. Keep that separate from what the encoders report. Your session 1 geometry already links wheel speeds to body motion.

</details>

### Finish line

- [ ] With no slip, `/true_pose` and `/odom` agree within 1 cm after a full square
- [ ] The 20% slip above reproduces your calculated heading error within 5°
- [ ] A test covers both cases

### Explain

1. Why does such a small slip ruin the heading so much faster than the distance?
2. You run your session 3 node with this slip. `/odom` says it arrived. Where is the rover really: left or right of the target?
3. Why build the flaw before building the fix?

<details>
<summary>Check your explanations</summary>

1. The distance error comes from the average of the wheels, so it stays a fixed fraction. The turn error is their **difference** divided by a short width, and it adds up every second. A wrong heading then points all later motion the wrong way.
2. To the left. The estimate drifts right, so the node steers left to correct a drift that isn't real.
3. Without a known truth, you can't measure whether the fix helps.

</details>

### Re-check

The **right** middle wheel slips by 10% at 0.3 m/s. Which way does `/odom` curve, and how fast? No notes.

---

## Session 5: use all six wheels

**Skill:** least squares

### Predict

1. A rover sliding around on flat ground can move in only three independent ways. Name them.
2. Each wheel reports how fast it rolls and which way it points. How many facts is that in total?
3. Three unknowns and that many facts. What does it mean if the facts all agree? If they don't?
4. Three people measure one table as 100, 101 and 108 cm. What single answer would you give? How much does the 108 pull it?
5. The left middle wheel slips by 20% again. Will using all six wheels be better or worse than JPL's two? Will it be perfect?

<details>
<summary>Hint 1: one wheel's equations</summary>

The body moves forward at $v_x$, sideways at $v_y$ and turns at $\omega$. A wheel sits at $(x, y)$. How fast does the ground pass under that wheel, forward and sideways? If $v_x = v_y = 0$ and the body only spins, what are they?

</details>

<details>
<summary>Check your equations</summary>

For a wheel at $(x, y)$, steered by $\delta$ and rolling at speed $s$:

$$v_x - \omega y = s\cos\delta \qquad v_y + \omega x = s\sin\delta$$

Six wheels give twelve of these. They are linear in the three unknowns, so they stack into $A\mathbf{u} = \mathbf{b}$.

</details>

### Build

Write the estimator as a plain function with no ROS in it, and test it. Then wrap it in a node that publishes its own odometry. Use `numpy.linalg.lstsq`, but first solve a two-wheel case by hand, so you know what it should say.

Your session 1 fix has to be in place. Why would this estimator notice if it weren't?

### Finish line

- [ ] With no slip, it matches `/true_pose` on straight lines, curves and spins
- [ ] With the left middle wheel slipping by 20%, its heading error is much smaller than `/odom`'s
- [ ] A test feeds it made-up wheel speeds from a known motion and gets that motion back

<details>
<summary>Check your numbers</summary>

Driving straight at 0.4 m/s with that slip, two wheels say −0.158 rad/s. Six wheels say about −0.034 rad/s. That is nearly five times better, and still wrong.

</details>

### Explain

1. Now the left **front** wheel slips. Is your estimator better or worse than JPL's? Why?
2. Why does least squares square the errors instead of adding them up?
3. What can your estimator measure that JPL's assumes is always zero?

<details>
<summary>Check your explanations</summary>

1. Worse. JPL's method ignores that wheel, so it stays perfect. Yours listens to it and drifts at about −0.024 rad/s. More data helps only if you can tell which data is bad.
2. Plain sums let a positive and a negative error cancel. Squaring also gives one clear best answer, but it makes a single bad wheel pull hard.
3. Sideways motion, $v_y$.

</details>

### Re-check

Write one wheel's two equations from memory, and test them on a pure spin. Then: in session 3, why couldn't the rover simply drive to (0, 1)?

---

## Session 6: name the slipping wheel

**Skill:** spotting bad data

### Predict

1. After the least-squares fit, each wheel disagrees with the answer by some amount. Which wheel would you suspect?
2. Could the fit blame a healthy wheel? Invent a case.
3. You drop one wheel and fit again. How would you know that you dropped the right one?
4. **All six** wheels slip by 20%. What do your disagreements look like?

### Build

Make the estimator name a slipping wheel, ignore it and recover when it grips again. Choose a threshold, and justify it with measurements from runs with no slip.

<details>
<summary>Hint 1: testing a suspect</summary>

If you remove the only liar, what should happen to everyone else's disagreement?

</details>

<details>
<summary>Hint 2: it flickers on and off</summary>

Wheels speed up at different times, so they disagree briefly in every turn. How long should a wheel misbehave before you believe it? What does waiting cost you?

</details>

### Finish line

- [ ] Any single wheel slipping by 20% is named correctly
- [ ] With that wheel ignored, the heading error over 10 s is under 2°
- [ ] No false alarms over three normal squares
- [ ] All three left wheels slipping together is reported as "not sure", not as one guilty wheel

### Explain

1. What does your detector say when all six wheels slip equally? Why can no amount of cleverness fix that using wheels alone?
2. What is the cost of a threshold that is too low? Too high?
3. How many wheels can you ignore before you can no longer check the answer?

<details>
<summary>Check your explanations</summary>

1. Nothing at all. The wheels agree perfectly on a motion that isn't happening. The mistake is shared, so you need a sensor that doesn't touch the ground.
2. Too low throws away good wheels. Too high lets bad ones through.
3. Two wheels at different places already give four facts for three unknowns, so there is one spare to check with. One wheel gives two facts, which isn't enough to solve. In practice you want more spares than that.

</details>

### Re-check

Three thermometers read 20.1, 20.3 and 26.0. A fourth reads 20.2. Explain how your method from this session handles them. Then predict the same for 20, 20, 26 and 26.

---

## Session 7: add a motion sensor

**Skill:** sensor fusion

An IMU measures turn rate without touching the ground. Its weakness is **bias**: a small constant error, such as reading 0.01 rad/s while sitting still.

### Study first

[Extended Kalman filter][ekf], then [GPS and IMU fusion][imu]. In the first, `Q` is how much you distrust the motion model and `R` is how much you distrust the measurement. Before running it, predict what the path looks like with `R` a hundred times bigger. Then a hundred times smaller.

### Predict

1. A gyro's bias is 0.01 rad/s. How wrong is its heading after one minute, in degrees?
2. Wheels are good when they grip, and terrible when they slip. A gyro is always slightly wrong. Which would you trust over one second? Over ten minutes?
3. The rover stands still and the gyro reads 0.01 rad/s. What have you just learned for free?
4. Can comparing the two tell you about slip that session 6 couldn't see?

<details>
<summary>Check your number</summary>

$0.01 \times 60 = 0.6$ rad, or about 34°.

</details>

### Build

1. Add a pretend gyro to the virtual board: the true turn rate, plus random noise of 0.01 rad/s, plus a constant bias of 0.01 rad/s. Your filter isn't allowed to read the bias.
2. Write a filter that tracks heading **and** the gyro's bias.
3. Decide what it does when the wheels and the gyro strongly disagree.

<details>
<summary>Hint 1: start smaller</summary>

Before any matrices, track one number: the bias. While the wheels grip, what does gyro minus wheel turn rate give you, on average?

</details>

<details>
<summary>Hint 2: a slip ruins the bias estimate</summary>

The filter knows roughly how big a normal disagreement is. What should it do with one that is ten times bigger?

</details>

### Finish line

Drive for 60 s with gentle turns. For 5 s in the middle, all three left wheels slip by 20%.

- [ ] The fused heading ends within 5° of the truth
- [ ] It beats wheels alone **and** gyro alone on the same run
- [ ] You can show the bias estimate settling near 0.01 rad/s

### Explain

1. What does the Kalman gain decide, in one sentence, with no math?
2. The rover slips the whole time, from the first second. What can your filter still get right?
3. Why doesn't a gyro help with a slip where all six wheels spin equally in a straight line? What sensor would?

<details>
<summary>Check your explanations</summary>

1. How far to move from the prediction toward the measurement, based on which one is less certain.
2. Not the bias: it never sees honest wheels to compare with. Its heading drifts like the gyro's. Standing still at the start fixes this.
3. The rover isn't turning, so the gyro correctly reads nothing. You need something that sees the world, such as a camera, lidar or GPS.

</details>

### Re-check

From memory: derive how you would estimate the bias using only a rover standing still. Then redo the session 5 equations for a wheel at (−0.3, 0.2).

---

## Session 8: real physics

**Skill:** testing against real physics

Your virtual board slips only when you tell it to. [Gazebo](../../ROS/osr_gazebo/README.md) simulates contact, so wheels slip on their own.

### Predict

1. List three things your virtual board leaves out. Which will hurt your estimator most?
2. Gazebo's wheels have a radius of 0.082 m, not 0.075 m. Your node still assumes 0.075 m. By what percentage is its distance wrong, and in which direction?
3. Will your session 6 threshold survive? Why?

<details>
<summary>Check your number</summary>

The wheels cover 0.082 m per radian, and you count 0.075 m. You read about 9% short.

</details>

### Build

The simulator isn't ready for your nodes yet. Read its guide and work out what is missing before you open this:

<details>
<summary>What's missing</summary>

- It doesn't publish `/drive_state` or `/corner_state`, and `/odom` is switched off in its launch file. Its guide lists the bridge as a follow-up.
- It has no IMU.
- It has an empty, flat world.
- Its wheels collide as simple shapes, which is fine on flat ground. Rough ground needs shapes for the legs too.

</details>

Take them in the order you can test them. Get flat ground working end to end before you add a single bump. Gazebo also needs to tell you the rover's true position, so find out how.

### Finish line

- [ ] Your estimator runs in Gazebo with no changes to its math, only its settings
- [ ] On flat ground, it finishes a square within 5% of the distance driven
- [ ] On one bump or ramp, you have a plot of estimate against truth, and a written reason for the biggest error

### Explain

1. Your math assumes flat ground. What breaks first on a slope?
2. Something fails here that worked in the playground. How do you find out whether the code or the simulator is wrong?
3. What would still surprise you on the real rover?

### Re-check

Without notes: name what each of sessions 4 to 7 added, and one failure each one **can't** handle.

---

## Session 9: plan a route

**Skill:** searching a grid

### Study first

Open [A*][astar] and run it. Each square's score is the cost so far plus a guess of the cost to go. Before each change, predict the effect on the squares searched **and** on the route: set the guess to zero, then multiply it by five.

### Predict

1. Why does A* need a guess at all? What does it do without one?
2. Your guess says 10 m when the truth is 6 m. What can go wrong?
3. The planner treats the rover as a dot. How would you stop a real rover from clipping corners, without changing the search?
4. Measure from the rover's dimensions: how wide a circle does it need to spin on the spot? A wheel is 52 mm wide with a radius of 75 mm.

<details>
<summary>Hint 1: the circle</summary>

Which corner of which wheel is farthest from the center? Add the wheel's own size to its axle position. Steering moves that corner a little, so leave some room.

</details>

<details>
<summary>Check your number</summary>

The outer back corner is $0.310 + 0.075 = 0.385$ m back and $0.177 + 0.026 = 0.203$ m out, with the wheels straight. That is 0.435 m from the center, so about 0.5 m is a sensible radius with room to spare.

</details>

### Build

Write your own A* on a map you draw in a text file. Then feed the route to your session 3 node as a list of points. Decide whether diagonal moves are allowed, what they cost, and how you thin out a route with a point in every square.

### Finish line

- [ ] The rover reaches the goal around at least three obstacles in the playground
- [ ] No part of the **rover**, not just its center, crosses an obstacle
- [ ] With no possible route, it says so and doesn't move
- [ ] A test compares your route's length with the same search using a guess of zero

### Explain

1. When is A* guaranteed to find the shortest route?
2. You halve the size of the squares. What happens to the search time, and why?
3. Your route has a sharp corner. What are two ways the rover can take it, and what does each cost?

<details>
<summary>Check your explanations</summary>

1. When the guess never claims more than the true remaining cost. A guess of zero qualifies, and is just slower.
2. There are four times as many squares, so expect at least about four times the work.
3. Stop and spin, which is exact but slow. Or round it with a curve of at least 0.45 m, which is smooth but leaves the planned line, so the clearance has to allow for it.

</details>

### Re-check

On paper, run A* on a 4 × 4 grid with two blocked squares, writing each score. Then explain what session 7's filter would do if the rover were lifted and turned by hand.

---

## Session 10: dodge what the map missed

**Skill:** choosing a safe speed and turn

### Study first

The [dynamic window approach][dwa] imagines many possible speed and turn pairs, plays each forward a few seconds, and scores them. Predict what happens if you remove each of its three scores in turn. Then try it.

### Predict

1. You're at 0.4 m/s and an obstacle appears. The simulated wheels can slow down at 18 rad/s². How far does the rover travel before stopping?
2. Your node runs 20 times a second. How much distance does that add in the worst case?
3. Why can't the rover pick just any speed and turn for the next moment? Name two limits.
4. The example's robot can turn while standing still. Which of its choices are impossible for your rover while driving?

<details>
<summary>Hint 1: from wheel to ground</summary>

Turn 18 rad/s² into m/s² with the wheel radius. Then, how far does something go while slowing steadily to zero?

</details>

<details>
<summary>Check your numbers</summary>

$18 \times 0.075 = 1.35$ m/s², so $0.4^2 / (2 \times 1.35) \approx 0.06$ m. One 0.05 s tick at 0.4 m/s adds 0.02 m. A real rover will need more, so measure it.

Turning tighter than 0.45 m is out, so at speed $v$ the turn rate can't be more than $v / 0.45$.

</details>

### Build

Follow your session 9 route, and avoid obstacles that aren't on its map. There is no distance sensor yet, so publish pretend obstacles. Write the "can I still stop?" check first, and test it alone, before any scoring.

### Finish line

- [ ] The rover avoids an obstacle placed on its route and then returns to the route
- [ ] Blocked completely, it stops and says so
- [ ] An obstacle that appears too close to dodge makes it brake, not swerve
- [ ] It never asks for a turn tighter than 0.45 m while driving

### Explain

1. Why do you need both a planner and a dodger? What does each do badly alone?
2. Describe a shape of obstacle that traps the dodger forever.
3. Playing each choice further into the future sounds safer. What does it cost?

<details>
<summary>Check your explanations</summary>

1. The planner sees the whole map but is slow, and trusts it. The dodger reacts quickly but sees only a few seconds ahead.
2. A U shape, open toward the rover. Every short move out of it looks like going the wrong way.
3. More computing for every choice, and it rejects paths that are fine for now because of trouble far ahead.

</details>

### Re-check

The finale, from memory: an obstacle appears while one wheel is slipping. Trace what each part of your system does, in order, from the sensors to the wheels. Which part would you trust least?

---

## Setting up PythonRobotics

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

Its README asks for Python 3.13, but the five examples linked here also ran on 3.12, the version in Ubuntu 24.04.

For each one: predict, change one number, run it, and explain the difference. Then close it and write your own. If you copy any code, keep its copyright and MIT license notice.

**Skip for now**

- **The car-style path trackers** (pure pursuit, Stanley, rear-wheel feedback, LQR, MPC). They assume only the front wheels steer, and this rover steers at all four corners.
- **Mapping and SLAM**, until the rover has a lidar or depth camera. See [the roadmap](../ROADMAP.md#after-that).
- **Arms, drones and walking robots.**

[mtp]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/PathTracking/move_to_pose
[ekf]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/Localization/extended_kalman_filter
[imu]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/Localization/gps_imu_fusion
[astar]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/PathPlanning/AStar
[dwa]: https://github.com/AtsushiSakai/PythonRobotics/tree/master/PathPlanning/DynamicWindowApproach
