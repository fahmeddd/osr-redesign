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

It shows a left turn of radius 1 m at 0.4 m/s, both measured at the center of the rover. Scrape is how much a wheel is dragged instead of rolling:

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
3. Open `ROS/osr_control/osr_control/kinematics.py`. Find out what JPL's code does instead, and say in one sentence why that is wrong. Stop reading when you reach `calculate_rotate_in_place_cmd`, because the rest answers sessions 2 and 4.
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

<details>
<summary>Check your predictions</summary>

1. It drags sideways. To roll cleanly, it has to point the way that its own spot on the trolley is moving.
2. Level with the middle wheels, 1 m to the left of the center.
3. At a right angle to it.
4. The turning point is on the line through their axles, so they already point the right way. They only need the right speeds.
5. Their angles copy the front wheels exactly, but the back axle is farther from the center than the front one.

</details>

### Finish line

- [ ] `scrape`, `scrape 0.45` and `scrape -1.0` all show 0% on every wheel
- [ ] `cd ~/osr_ws/src/osr-rover-code/ROS/osr_playground && python3 -m pytest test` says `1 xpassed` instead of `1 xfailed`. Then delete the `@pytest.mark.xfail(...)` line above `test_back_wheels_roll_cleanly`, so the test guards your fix
- [ ] One of JPL's own tests in `ROS/osr_control` now fails. Work out whether your fix or the test is wrong, then change the right one
- [ ] Committed. This is your first real improvement to JPL's rover. If Git asks who you are, run `git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"` once, then commit again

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

<details>
<summary>Check your numbers</summary>

Right: $\arctan(0.40 / 1.80) = 12.5°$. Left: $\arctan(0.40 / 2.20) = 10.3°$. The right wheel is on the inside of the turn, so it is steeper.

</details>

---

## Session 2: how far have we driven?

**Skill:** writing a node

You'll write a node from an empty file. It listens to `/drive_state` and reports the distance the center of the rover has driven.

### Predict

Start the playground with `mission:=none`, and in a second window drive it forward with the keyboard ([how](../../ROS/osr_playground/README.md#4-look-inside-while-it-runs)). Before you look at anything:

1. What would you need to know about a wheel to turn "it has rotated this far" into meters?
2. All six wheels are rolling forward at the same speed. You average their six reported speeds. What do you get?

Now stop the keyboard with `Ctrl+C`, and drive steadily from that window instead:

```bash
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.2}}'
```

In a **third** window, run `ros2 topic echo /drive_state --once` and compare. If every speed is 0, the rover wasn't moving, so try again. Press `Ctrl+C` in the second window when you're done.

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

<details>
<summary>Check your predictions</summary>

1. The wheel's radius, 0.075 m.
2. Zero. The right-hand motors are mounted mirrored, so they report negative speeds.
3. About 6 m. The spins add nothing.
4. Anything that uses `abs()`, and a plain average of the raw speeds. In a spin, all six raw speeds have the same sign.

</details>

### Finish line

Start things in this order, or your node misses the beginning of the first side: launch with `mission:=none`, start your node, then run `ros2 run osr_playground drive_square` in a third window.

- [ ] After one full square, your node reads between 5.9 m and 6.1 m
- [ ] Spinning on the spot changes it by less than 1 cm. The keyboard can't spin the rover, so use `ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist '{angular: {y: -0.8}}'`, and check that the wheels really turn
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

<details>
<summary>Check your explanations</summary>

1. The distance from the start is a straight line. After a full square it is almost zero, but you drove 6 m.
2. The real board publishes the same topic, so your node works without a change.
3. Too much, if it is a wheel that you use. With two wheels averaged, half of the false distance gets through. If it is a wheel that you ignore, nothing changes.

</details>

### Re-check

From an empty file and without opening `distance.py`: write a node that prints a warning whenever `/drive_state` goes quiet for half a second. Then, separately, redo the session 1 re-check with a left turn.

<details>
<summary>Check your numbers</summary>

For the left turn, the two angles swap sides: left 12.5°, right 10.3°.

</details>

---

## Session 3: drive to a point

**Skill:** steering by feedback

### Study first

[Set up PythonRobotics](#setting-up-pythonrobotics), then open [move to pose][mtp]. Its robot chases a target using three gains. **Before** running it, say what each gain seems to do. The example picks random starts and goals, so replace everything inside `main()` with one fixed run: `move_to_pose(2, 2, 0, 12, 8, 0)`. Then change one gain at a time in the `PathFinderController(9, 15, 3)` line, and predict the path before each run.

### Predict

1. Your rover is at (0, 0) facing along x. The target is (2, 1). Sketch the path you expect.
2. If the speed is proportional to the distance left, what does the rover do as it arrives? What could stop it from ever finishing?
3. The example allows 15 m/s. What goes wrong if you copy its gains to a rover capped at 0.4 m/s?
4. While driving, the rover can't turn tighter than a 0.45 m radius. Can it reach (0, 1), directly to its left, **still facing forward**? Sketch it.

### Build

Subscribe to `/odom`, publish `/cmd_vel`, and start from `drive_square.py`. Launch with `mission:=none`, so that only your node is driving. Keep its two safety stops: find them and say what each one guards against. Cap the speed at 0.4 m/s, and choose a stopping distance that the rover can really hit.

<details>
<summary>Hint 1: it circles the target</summary>

What turning radius is your node asking for near the target? What does JPL's code do with a request below 0.45 m? Print both.

</details>

<details>
<summary>Hint 2: it gets to (0, 1) facing the wrong way</summary>

Driving and steering isn't the rover's only way to move. What does `drive_square` do at a corner?

</details>

<details>
<summary>Hint 3: it gives up while turning</summary>

`drive_square` measures "getting closer" one way when it drives and another way when it turns. What should count as progress while you spin?

</details>

<details>
<summary>Check your predictions</summary>

1. If it only aims at the target, it curves left and arrives facing about 35° left of where it started.
2. It gets slower and slower, and never quite arrives. It needs a stopping distance, and a minimum speed helps.
3. Almost every command hits the speed limit, and it asks for turns far tighter than 0.45 m.
4. Not in one sweep. A half circle to the left gets there facing backward. Driving forward only, it has to loop right around. Spinning on the spot is simpler.

</details>

### Finish line

- [ ] From the start, the rover stops within 5 cm of (2, 1), facing within 15° of the direction it started in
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

<details>
<summary>Check after you've tested</summary>

It depends on what you built, so explain what you saw. A node that only steers swings around in a half circle. One that can spin turns first, then drives straight. Either may trip the "not getting closer" stop, because a half turn takes longer than 3 seconds.

The right-hand speeds are negative going forward, so they cancel the left-hand ones and you get zero. In a spin they don't cancel.

</details>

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
2. Publish `/true_pose`, where the rover really is, next to the estimate. Include its speed and turn rate, because sessions 5 and 7 need them.

Decide first: what does the encoder on a slipping wheel report? What does the ground see? Write down your slip model and one way it differs from real sand.

<details>
<summary>Hint 2: where the truth comes from</summary>

Use the speeds that the simulated motors have actually **reached** (`drive_speed`), before you add any slip. Don't use the commands, because motors need time to speed up. Keep these true speeds separate from what the encoders report.

Two wheels are enough to work out the body's motion. Which two stay honest while the steering is still swinging into place?

</details>

### Finish line

- [ ] With no slip, `/true_pose` and `/odom` agree within 1 cm after a full square
- [ ] With the 20% slip above, drive straight at 0.4 m/s. When `/true_pose` reaches x = 4.0 m, the heading error in `/odom` is within 5° of the one you calculated. Go by distance, not time: the rover drives on for 2 seconds after the last command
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

<details>
<summary>Check your number</summary>

To the left. The right wheel reads 0.33 m/s, so the turn rate is $0.03 / 0.506 = 0.059$ rad/s, or about 3.4° every second.

</details>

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

<details>
<summary>Check your predictions</summary>

1. Forward, sideways and turning.
2. Twelve: two for each wheel.
3. If they agree, every wheel is rolling cleanly. If they don't, a wheel is slipping, or one of your settings is wrong.
4. The average is 103 cm. Without the 108 it would be 100.5, so one bad reading pulls the answer by 2.5 cm.
5. Compare with the numbers you measure at the finish line.

</details>

<details>
<summary>If `lstsq` is new to you</summary>

This is the table from question 4. Each row of `A` is one fact, and each column is one unknown:

```python
import numpy as np
A = np.array([[1.0], [1.0], [1.0]])
b = np.array([100.0, 101.0, 108.0])
answer = np.linalg.lstsq(A, b, rcond=None)[0]
```

Your rover has three unknowns, so its `A` has three columns. How many rows?

</details>

### Build

Write the estimator as a plain function with no ROS in it, and test it. Then wrap it in a node that publishes its own odometry. Wheel speeds and steering angles arrive in two separate messages, so check that their time stamps match before you combine them. Use `numpy.linalg.lstsq`, but first solve a two-wheel case by hand, so you know what it should say.

Your session 1 fix has to be in place. Why would this estimator notice if it weren't?

### Finish line

- [ ] With no slip, its speed and turn rate match the true ones on a steady straight line, curve and spin, once the wheels have finished steering and speeding up
- [ ] With no slip, drive a full square. Expect to end roughly 12 cm and 6° away from `/true_pose`. Find the moments when the error appears, and say why
- [ ] With the left middle wheel slipping by 20%, you have measured its turn rate error and `/odom`'s, and compared both with your prediction
- [ ] A test feeds it made-up wheel speeds from a known motion and gets that motion back

<details>
<summary>Check your numbers</summary>

Driving straight at 0.4 m/s with that slip, two wheels say −0.158 rad/s. Six wheels say about −0.034 rad/s. That is nearly five times better, and still wrong.

In the square with no slip, the error appears each time the steering swings. For up to 0.3 s the wheels point the wrong way for the motion they are making, so they fight each other. Expect 1° to 3° each time.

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

Write one wheel's two equations from memory, and test them on a pure spin. Then: in session 3, why couldn't the rover reach (0, 1) in one sweep, still facing forward?

<details>
<summary>Check your answer</summary>

In a pure spin, $v_x = v_y = 0$, so $-\omega y = s\cos\delta$ and $\omega x = s\sin\delta$.

The target is directly to the side. One sweep to the left gets there, but the rover has turned half a circle by then.

</details>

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

The steering takes up to 0.3 s to swing and the wheels take time to speed up, so they disagree briefly in every turn. How long should a wheel misbehave before you believe it? What does waiting cost you?

</details>

<details>
<summary>Check your predictions</summary>

1. The one that disagrees most is a good first guess.
2. Yes. When all three left wheels slip by 20%, the front and back wheels on the healthy right side disagree just as much as the guilty ones.
3. The five that are left agree almost perfectly.
4. There are none. Six wheels that are all wrong by the same 20% agree with each other.

</details>

### Finish line

- [ ] Any single wheel slipping by 20% is named correctly
- [ ] Start the slip when the rover is already rolling steadily. Over the next 10 s, the heading picks up less than 2° of error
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
3. Two wheels at different places already give four facts for three unknowns, so there is one spare to check with. One wheel gives two facts, which isn't enough to solve. In practice you want more spares than that: driving straight, a slip in a left and right pair looks exactly like a turn, so the spare shows nothing.

</details>

### Re-check

Three thermometers read 20.1, 20.3 and 26.0. A fourth reads 20.2. Explain how your method from this session handles them. Then predict the same for 20, 20, 26 and 26.

<details>
<summary>Check your answer</summary>

Drop 26.0 and the other three agree to within 0.2, so it is the odd one out. With 20, 20, 26 and 26, no single reading can be dropped to make the rest agree. The honest answer is "not sure".

</details>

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
<summary>Check your predictions</summary>

1. $0.01 \times 60 = 0.6$ rad, or about 34°.
2. Over one second, the gyro: it can be wrong by only about 0.6°, even if a wheel slips. Over ten minutes its bias adds up to nearly a full turn, so the wheels are better, as long as they mostly grip.
3. The bias. The true turn rate is zero, so whatever the gyro reads is its own error.
4. Yes. When all three left wheels slip together, the wheels report a turn that the gyro doesn't feel.

</details>

### Build

1. Add a pretend gyro to the virtual board: the true turn rate, plus random noise of 0.01 rad/s, plus a constant bias of 0.01 rad/s. Your filter isn't allowed to read the bias.
2. Write a filter that tracks heading **and** the gyro's bias. Compare the gyro with session 6's turn rate, which leaves out a wheel it has caught slipping, not session 5's.
3. Decide what it does when the wheels and the gyro strongly disagree.

<details>
<summary>Hint 1: start smaller</summary>

Before any matrices, track one number: the bias. While the wheels grip, what does gyro minus wheel turn rate give you, on average? Tracking that one number well can be enough to pass the finish line. The full Kalman filter is the next step up.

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
- [ ] Repeat with only the left middle wheel slipping by 20%. The fused heading still ends within 5°

### Explain

1. What does the Kalman gain decide, in one sentence, with no math?
2. The rover slips the whole time, from the first second. What can your filter still get right?
3. Why doesn't a gyro help with a slip where all six wheels spin equally in a straight line? What sensor would?

<details>
<summary>Check your explanations</summary>

1. How far to move from the prediction toward the measurement, based on which one is less certain.
2. Short turns: over a few seconds, the gyro is still good. Not the bias, because it never sees honest wheels to compare with. If it throws the wheels out from the start, its heading drifts like the gyro's. If it trusts them at first, it learns the slip as if it were bias and does far worse. Standing still at the start gives it a good bias first. Then it can recognize the slip, if its limit for "strongly disagree" is strict enough.
3. The rover isn't turning, so the gyro correctly reads nothing. You need something that sees the world, such as a camera, lidar or GPS.

</details>

### Re-check

From memory: derive how you would estimate the bias using only a rover standing still. Then redo the session 5 equations for a wheel at (−0.3, 0.2).

<details>
<summary>Check your answers</summary>

Standing still, the true turn rate is zero, so the bias is the average of the gyro readings. A longer average removes more of the noise.

For the wheel: $v_x - 0.2\,\omega = s\cos\delta$ and $v_y - 0.3\,\omega = s\sin\delta$.

</details>

---

## Session 8: real physics

**Skill:** testing against real physics

Your virtual board slips only when you tell it to. [Gazebo](../../ROS/osr_gazebo/README.md) simulates contact, so wheels slip on their own.

### Predict

1. List three things your virtual board leaves out. Which will hurt your estimator most?
2. Gazebo's wheels have a radius of 0.082 m, not 0.075 m. Your node still assumes 0.075 m. By what percentage is its distance wrong, and in which direction?
3. Will your session 6 threshold survive? Why?

<details>
<summary>Check your predictions</summary>

1. Some good ones: wheels that always slip a little, weight that shifts between wheels, and legs that move on bumps. The constant slip hurts an estimator most, because every turn adds to the heading error.
2. The wheels cover 0.082 m per radian, and you count 0.075 m. You read about 9% short.
3. Probably not. You chose it with wheels that gripped perfectly, and here they never quite agree. Measure again on flat ground before you trust it.

</details>

### Build

The simulator isn't ready for your nodes yet. Read its guide and work out what is missing before you open this:

<details>
<summary>What's missing</summary>

- It doesn't publish `/drive_state` or `/corner_state`, and `/odom` is switched off in its launch file. Its guide lists the bridge as a follow-up.
- It has no IMU.
- Its wheels aren't where `osr_params.yaml` says. The middle ones touch the ground about 0.274 m from the center line, not 0.253 m, and 2 cm ahead of center. Work out all six from the URDF, or you'll mistake a wrong setting for slip.
- It has an empty, flat world.
- Only its wheels and body can touch anything. That is fine for flat ground, a ramp, or a bump up to 4 cm high across both sides. For a bump under one side, or a higher one, launch with `collision:=mesh`. It is slower, but with the simple shapes a back wheel can sink into the bump.
- Only the front half of each leg pivots. The back wheels are fixed to the body, unlike on the real rover.

</details>

Take them in the order you can test them. Get flat ground working end to end before you add a single bump. Start with one 4 cm high and 10 cm long that runs across the rover's whole path, and drive straight at it. Gazebo also needs to tell you the rover's true position, so find out how.

<details>
<summary>Hint: the true position</summary>

Look up Gazebo's `OdometryPublisher` system plugin. It goes in the rover's URDF, and `ros_gz_bridge` carries its topic over to ROS. Use it only to check your estimator, and never feed it in.

</details>

<details>
<summary>Hint: adding a bump</summary>

You don't need a new world. Save this as `bump.sdf`:

```xml
<?xml version="1.0"?>
<sdf version="1.9">
  <model name="bump">
    <static>true</static>
    <link name="link">
      <pose>1.0 0 0.02 0 0 0</pose>
      <collision name="c"><geometry><box><size>0.1 1.5 0.04</size></box></geometry></collision>
      <visual name="v"><geometry><box><size>0.1 1.5 0.04</size></box></geometry></visual>
    </link>
  </model>
</sdf>
```

Then, while Gazebo runs, drop it in 1 m ahead of the start. Use the file's full path:

```bash
ros2 run ros_gz_sim create -file /full/path/to/bump.sdf -name bump
```

</details>

### Finish line

- [ ] Your estimator runs in Gazebo with no changes to its math, only its settings
- [ ] On flat ground, after one 1.5 m square, its position is within 0.4 m of the true one, and much closer than `/odom`. The wheels are enough for this. You don't need an IMU
- [ ] On one bump or ramp, you have a plot of estimate minus truth over time, and a written reason for the biggest error

### Explain

1. Your math assumes flat ground. What breaks first on a slope?
2. Something fails here that worked in the playground. How do you find out whether the code or the simulator is wrong?
3. What would still surprise you on the real rover?

<details>
<summary>Check your explanations</summary>

1. The distance. The wheels measure along the slope, which is longer than the same trip on a flat map. If you drive straight at a bump, some wheels need to travel farther than others, but Gazebo's motors hold them all at the same speed. So the tires scrape while the encoders still agree, and your session 6 detector sees nothing. If the rover gets stuck with its wheels turning, your estimate drives on without it.
2. Make the case smaller until you can work out the answer by hand, such as one second straight ahead. Check what goes into your code before you check what comes out.
3. Some examples: parts that bend, loose gears, a sagging battery, late messages, and ground that is never the same twice.

</details>

### Re-check

Without notes: name what each of sessions 4 to 7 added, and one failure each one **can't** handle.

---

## Session 9: plan a route

**Skill:** searching a grid

### Study first

Open [A*][astar] and run it. Each square's score is the cost so far plus a guess of the cost to go. Before each change, predict the effect on the squares searched **and** on the route: set the guess to zero, then multiply it by five.

<details>
<summary>After you've run all three</summary>

On the example's map, the route comes out the same length every time, even with the guess multiplied by five. Was that luck? Predict 2 asks the same thing.

</details>

### Predict

1. Why does A* need a guess at all? What does it do without one?
2. Your guess says 10 m when the truth is 6 m. What can go wrong?
3. The planner treats the rover as a dot. How would you stop a real rover from clipping corners, without changing the search?
4. Work it out from the rover's dimensions: what is the radius of the circle it needs to spin on the spot? A wheel is 52 mm wide with a radius of 75 mm.

<details>
<summary>Hint 1: the circle</summary>

Which corner of which wheel is farthest from the center? Add the wheel's own size to its axle position. Steering moves that corner a little, so leave some room.

</details>

<details>
<summary>Check your predictions</summary>

1. The guess pulls the search toward the goal. Without it, A* spreads out evenly in all directions. It still finds the shortest route, but more slowly.
2. It can settle for a longer route, because the best one looked too expensive to try.
3. Grow every obstacle by the radius of the rover, then plan for a dot.
4. See below.

The outer back corner is $0.310 + 0.075 = 0.385$ m back and $0.177 + 0.026 = 0.203$ m out, with the wheels straight. That is 0.435 m from the center, so about 0.5 m is a sensible radius with room to spare.

</details>

### Build

Write your own A* on a map you draw in a text file. Then feed the route to your session 3 node as a list of points. If planning and driving are separate nodes, a route sent once at startup can get lost before the other node is listening. How will you make sure it arrives? Decide whether diagonal moves are allowed, what they cost, and how you thin out a route with a point in every square. Get it working on `/odom` first. Then steer by your session 7 estimate instead, make a wheel slip, and compare.

<details>
<summary>Hint 2: it circles one of the points forever</summary>

How far apart are your points, compared with the tightest turn? Either spin to face the next point, or drop every point that you can skip in a straight line without getting too close to an obstacle.

</details>

<details>
<summary>Hint 3: the map and the rover disagree</summary>

`/odom` starts at (0, 0) facing along x. Rows in a text file count downward, but y counts upward. Write the conversion both ways and test it.

</details>

<details>
<summary>Hint 4: it finds no route</summary>

How wide is the grown rover? About 1 m, so draw your gaps at least 1.2 m wide.

</details>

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
2. There are four times as many squares, so with obstacles to get around, expect about four times the work. With a clear run to the goal, a good guess keeps it nearer double.
3. Stop and spin, which is exact but slow. Or round it with a curve of at least 0.45 m, which is smooth but leaves the planned line, so the clearance has to allow for it.

</details>

### Re-check

On paper, run A* on a 4 × 4 grid with two blocked squares, writing each score. Then explain what session 7's filter would do if the rover were lifted and turned by hand.

<details>
<summary>Check your answer</summary>

Have Claude mark the grid. As for the filter: the gyro feels the turn and the wheels don't. That is a big disagreement, so the filter should ignore the wheels and follow the gyro. The heading comes out right.

</details>

---

## Session 10: dodge what the map missed

**Skill:** choosing a safe speed and turn

### Study first

The [dynamic window approach][dwa] imagines many possible speed and turn pairs, plays each forward a few seconds, and scores them. Predict what happens if you remove each of its three scores in turn. Then try it, by setting each `..._cost_gain` to zero.

<details>
<summary>After you've tried it</summary>

Without the goal score or the speed score, it never arrives. Without the obstacle score it arrives sooner and passes closer, but it still doesn't hit anything. Find the lines that explain why.

</details>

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
<summary>Check your predictions</summary>

$18 \times 0.075 = 1.35$ m/s², so $0.4^2 / (2 \times 1.35) \approx 0.06$ m. One 0.05 s tick at 0.4 m/s adds 0.02 m. Every other wait adds too: obstacles published 10 times a second can be 0.1 s late, which is another 0.04 m. A real rover will need more, so measure it.

Turning tighter than 0.45 m is out, so at speed $v$ the turn rate can't be more than $v / 0.45$. The wheels can only change speed so fast, and the steering needs time to swing. Those are limits on the next moment too.

</details>

### Build

Follow your session 9 route, and avoid obstacles that aren't on its map. There is no distance sensor yet, so publish pretend obstacles. A real sensor would see everything nearby, so publish the mapped obstacles as well as the surprises. A `MarkerArray` message works well, because RViz can also draw it once you add it as a display. Write the "can I still stop?" check first, and test it alone, before any scoring.

<details>
<summary>Hint 2: it wanders instead of giving up</summary>

There may always be one more safe move. What would tell you that none of them is helping?

</details>

### Finish line

- [ ] Where there is more than 1 m of room beside it, the rover avoids an obstacle placed on its route and then returns to the route
- [ ] While it deals with a surprise, it never touches an obstacle that was on the map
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
