# Start here

Two tracks that don't block each other:

| | ROS | PCB |
|---|---|---|
| **Lessons** | [ros.md](learn/ros.md) | [pcb.md](learn/pcb.md) |
| **First session** | Find out why the back wheels scrape, and fix it | Draw one schematic sheet: the power path |
| **Needs** | Ubuntu in WSL | KiCad 10 on Windows |

Keep two copies of the repo, one in each place, and sync them through GitHub:

- **Ubuntu:** `~/osr_ws/src/osr-rover-code`, for ROS
- **Windows:** any normal folder, for KiCad

Commit and push in one before you pull in the other.

## How the lessons work

The lessons ask before they explain. Every session has the same five parts:

1. **Predict.** Answer on paper before you run or open anything. A wrong prediction is the useful kind: it shows you exactly what to fix in your thinking.
2. **Build.** You write it. The lesson gives the goal and the rules, not the method.
3. **Finish line.** Something you can run or measure.
4. **Explain.** Passing isn't the same as understanding. Answer these without looking anything up.
5. **Re-check.** Questions to answer at least two days later, from memory.

Hints and answers are folded. Open one at a time, and only after you have written an attempt. If you need the answer, take it, then come back to that question another day. Some questions have no answer on the page. Send those to Claude to be marked.

### Work through it with Claude

A page can't react to a wrong answer, but a tutor can. In this project's chat, say **"teach me ROS session 1"**, or whichever session you're on. Send your real prediction, code or screenshot. Ask for "just tell me" whenever you want a straight answer.

These files hold answers, so open them after the session that needs them: [DECISIONS.md](DECISIONS.md), the [roadmap](ROADMAP.md), the [motor board design sheet](../hardware/motor_board/README.md) and the folded parts of the [playground guide](../ROS/osr_playground/README.md).

## Before session 1: find your level

Answer from memory, a few sentences each. "No idea" is a good answer. There is no key here on purpose: send your answers to Claude, which can use them to decide what to skip and what to slow down on.

**ROS track**

1. A rover has wheels on its left and right. It curves left. Which side's wheels turn faster, and why?
2. What do you think happens between a program saying "go forward" and a wheel turning? Name the pieces you would expect.
3. In Python, what is a class for, and what does `self` mean?
4. A robot counts wheel turns to work out where it is. Name two ways that goes wrong.
5. You want a rover to stop exactly 1 m ahead. Why is "drive at 0.4 m/s for 2.5 s" a poor plan, and what would you do instead?

**PCB track**

1. A 10 A current flows through 5 mΩ. How much heat does that make? What if the current doubles?
2. How do you think a transistor works as a switch? What does it need in order to turn on?
3. What does a fuse protect, and what does it not protect?
4. Why would anyone put a large capacitor next to a power input?
5. In a schematic, what is a net?

Record the result in [progress.md](learn/progress.md).

## The sessions

| ROS | You build | PCB | You draw |
|---|---|---|---|
| [1](learn/ros.md#session-1-why-do-the-back-wheels-scrape) | The back-wheel fix | [1](learn/pcb.md#session-1-the-power-path) | The power path |
| [2](learn/ros.md#session-2-how-far-have-we-driven) | A distance counter | [2](learn/pcb.md#session-2-does-the-driver-board-fit) | A driver board outline that fits |
| [3](learn/ros.md#session-3-drive-to-a-point) | Driving to a point | [3](learn/pcb.md#session-3-the-brain-board-connector) | The brain board connector |
| [4](learn/ros.md#session-4-make-a-wheel-slip) | A wheel that slips | [4](learn/pcb.md#session-4-the-regulators) | The regulators |
| [5](learn/ros.md#session-5-use-all-six-wheels) | A six-wheel estimator | [5](learn/pcb.md#session-5-roboclaws-and-driver-boards) | RoboClaws and driver boards |
| [6](learn/ros.md#session-6-name-the-slipping-wheel) | A slip detector | [6](learn/pcb.md#session-6-layout) | The layout |
| [7](learn/ros.md#session-7-add-a-motion-sensor) | Sensor fusion | | |
| [8](learn/ros.md#session-8-real-physics) | The same code in Gazebo | | |
| [9](learn/ros.md#session-9-plan-a-route) | A route planner | | |
| [10](learn/ros.md#session-10-dodge-what-the-map-missed) | Obstacle dodging | | |

The full plan for the rover is in the [roadmap](ROADMAP.md). It gives away some PCB answers, so read it after PCB session 5.
