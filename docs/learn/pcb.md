# PCB track: the motor board

Read [how the lessons work](../START_HERE.md#how-the-lessons-work) first. Write each answer down before you open a fold. The [design sheet](../../hardware/motor_board/README.md) is the specification. It also gives away some answers, so each session says when to open it.

Don't order anything until every box under "Before ordering" in the design sheet is ticked.

**Battery safety.** A LiPo can push hundreds of amps into a short circuit and start a fire. Power the board only from a current-limited bench supply until every "Pass mark" in the design sheet is ticked **and** the hardware list in [Phase 4 of the roadmap](../ROADMAP.md#phase-4-battery-and-first-drive) is done. It adds a fuse in the battery lead and a polarity check. From then on, unplug the battery before you work on the rover, charge or store it. The main switch is electronic, and a failed one usually stays **on**.

## Set up once

1. Clone the repo on Windows with GitHub Desktop, or `git clone https://github.com/fahmeddd/osr-redesign.git`.
2. Open `hardware/motor_board/kicad/osr_motor_board.kicad_pro` in KiCad 10.
3. Open JPL's schematic beside it: `hardware/jpl_reference/control_board/documentation/schematics.pdf`.

The board file already has JPL's outline, the mounting holes, and J21 in JPL's exact position. Leave it alone until session 6. Its design check shows 13 warnings about mounting holes not matching the library. They are expected.

---

## Session 1: the power path

**Skills:** MOSFETs as switches; heat, inrush and ratings

Everything the rover uses flows through this sheet. It takes the battery in and gives two supplies out: LOGIC for the electronics, and MOTOR for the wheels. Keep the design sheet closed until the finish line.

These are the main parts, in no particular order:

| Part | KiCad symbol | What it is |
|---|---|---|
| U1 | `JPL_Robotics_Lib:INA260` | Voltage and current sensor |
| Q1 | `Transistor_FET:Q_PMOS_GDS` | Blocks a battery connected backwards |
| F1 | `Device:Fuse` | 10 A |
| J1 | `Connector:Conn_01x02_Pin` | Battery in. Pin 1 is negative, as on JPL's board |
| Q2 | `Transistor_FET:Q_PMOS_GDS` | The main switch |
| D1 | `Device:D_Schottky` | Sits across F1 |

`GDS` means pin 1 is the gate, 2 the drain and 3 the source. That is usual for a TO-252 package. Once you've chosen the real part, check its datasheet and pick the symbol that matches. Don't use the plain `Device:Q_PMOS`: its pins are named D, G and S, so they won't connect to numbered pads.

### Predict: the order

1. Someone drops a screwdriver and shorts the board. Which parts do you want to be protected by the fuse? So where does it go?
2. Put the parts in order from the battery to the rover, with a reason for each position.
3. Braking motors push current **backwards**, toward the battery. What happens to that energy if the fuse has just blown? What is D1 for, and which way does it point?
4. MOTOR and LOGIC split at the end, with a removable link in MOTOR. Name two uses for the link.

<details>
<summary>Check your order</summary>

```
J1 ─► F1 ─► Q1 ─► Q2 ─► U1 ─┬─► LOGIC
     D1 across F1           └─► link ─► MOTOR
```

- **Fuse first,** nearest the battery, because it protects only what comes after it. The battery lead comes before it, so keep that lead short and well insulated.
- **D1** has its cathode on the battery side. It lets braking current get home if the fuse has blown. Backwards, it would feed the board around a blown fuse, and everything would seem to work.
- **The link** lets you test the electronics with no motor power, and lets an emergency stop cut the motors while the Pi stays on.

</details>

### Predict: the two MOSFETs

Two facts you can't work out from scratch:

- A P-channel MOSFET turns on when its **gate** is pulled well below its **source**.
- Inside, it also has an unavoidable diode, which conducts from **drain to source** even when the MOSFET is off.

Now reason it out. Sketch each case with voltages on every pin:

1. **Q2 is a switch.** When it is off, nothing may flow from the battery to the board. So which way must that diode point? Which pin faces the battery?
2. **Q1 blocks a reversed battery.** Try it the same way round as Q2, and connect the battery backwards. What does the diode do?
3. Turn Q1 round. With the battery the right way, how does it switch on, if its gate is simply tied to ground through a resistor?
4. Why not use one MOSFET for both jobs?

<details>
<summary>Hint 1: following the diode</summary>

Draw the diode as an arrow from drain to source, and forget about the rest of the MOSFET. An arrow pointing from the battery's positive side toward the board can't be switched off.

</details>

<details>
<summary>Hint 2: how Q1 gets started</summary>

At the first instant the MOSFET is off, but the diode isn't. What voltage does it put on the source? Compare that with the gate.

</details>

<details>
<summary>Check your reasoning</summary>

**Q2: source to the battery, drain to the board.** The diode points back toward the battery, so it blocks when Q2 is off. A small switch pulls the gate toward ground to turn Q2 on, and a resistor from gate to source turns it off.

**Q1: drain to the battery, source to the board.** The other way round.
- *Battery the right way:* the diode conducts first and lifts the source. The gate is at ground, far below the source, so Q1 turns fully on.
- *Battery backwards:* the diode blocks, and the gate can't go below the source. Q1 stays off.

**One MOSFET can't do both,** because its diode blocks in only one direction.

</details>

### Work out four numbers

Use a full 4-cell battery at 16.8 V, and 2000 µF in total on the board.

1. **Heat.** Each MOSFET has 5 mΩ of resistance and carries 10 A. How many watts is that? If you could only find a 10 mΩ part, would you still be comfortable?
2. **Gate protection.** Many MOSFETs allow 20 V between gate and source, and some only 16 V. Is 16.8 V safe? Think about the moment the battery is plugged in. What part would you add, and between which pins?
3. **Inrush.** Empty capacitors look like a short circuit. If Q2 takes 20 ms to turn on, what current fills them? What sets the current if Q2 turns on instantly?
4. **Can Q2 survive turning on?** Halfway through, Q2 has both voltage across it and current through it. How much energy ends up in it as heat? What average power is that over the 20 ms?

<details>
<summary>Hint 3: which formulas</summary>

Heat in a resistance: $P = I^2R$. Current into a capacitor: $I = C\,\Delta V/\Delta t$. Energy in a full capacitor: $E = \tfrac{1}{2}CV^2$, and about the same amount is lost in whatever filled it. For the gate, remember that the battery lead is also a coil. What does a coil do when it suddenly meets an empty capacitor?

</details>

<details>
<summary>Check your numbers</summary>

1. $10^2 \times 0.005 = 0.5$ W. A 10 mΩ part doubles it to 1 W, which needs real copper to stay cool.
2. 16.8 V is inside the limit, but plugging in can ring to roughly twice the battery voltage. A 12 V zener from gate to source, with a gate resistor to limit its current, keeps it safe.
3. $0.002 \times 16.8 / 0.020 = 1.7$ A. Turned on instantly, only the wiring limits it: tens of amps or more.
4. $\tfrac{1}{2} \times 0.002 \times 16.8^2 = 0.28$ J, or an average of 14 W for 20 ms.

</details>

### Build

1. Draw the **Power path** sheet from your own sketch. Use **global labels** (Place → Global Labels) for every net that leaves the sheet, such as LOGIC and MOTOR, and power symbols for ground and the supply rails. An ordinary label works only inside its own sheet, and the electrical check won't warn you.
2. Add the smaller parts, saying what each one is for as you place it: each MOSFET's gate resistor and zener, Q2's turn-on capacitor, the bulk capacitor, the TVS diodes, a battery light and a test point on every net. Where should the battery light go, so that it can't drain a parked rover?

   **Safety rule: connect no capacitor, TVS diode or other load from ground to any net before Q1.** Work out why: reverse the battery, and trace the current through a TVS placed there and then through D1. Does the fuse help? **Second rule: bulk capacitors go after Q2.** What would happen at the plug if they didn't?
3. Design Q2's gate circuit. Your capacitor makes it turn on slowly. Does it also turn **off** slowly, and what happens to Q2 if it does that while the rover is drawing 10 A? Does anything switch Q2 on by itself when the battery is plugged in?
4. Choose Q1 and Q2 in JLCPCB's parts library. From your four numbers, write down the ratings you need **before** you search. Then find the "safe operating area" graph in the datasheet. It uses volts, amps and time, not joules, so mark the worst moment: the full battery voltage across Q2 with your answer to number 3 flowing. Compare it with the curve for a pulse at least as long as your turn-on. Some graphs stop at 1 ms, which tells you nothing about a 15 ms turn-on. Then choose a part whose graph has a curve of 10 ms or longer.

<details>
<summary>Check your placement</summary>

- **Before Q1: nothing to ground.** With a reversed battery, D1 carries current around the fuse. A one-way TVS or an electrolytic capacitor there would short the battery with no fuse in the way.
- **Between Q1 and Q2: no bulk capacitor.** It would charge through the plug with a large spark, even with the switch off. A TVS is allowed here. With 40 V MOSFETs it is an extra, not a must.
- **After Q2:** the bulk capacitors, the battery light, and a TVS each on LOGIC and MOTOR. Put MOTOR's TVS on the rover side of the link, so it still works when the link is open.

</details>

<details>
<summary>Check Q2's gate circuit</summary>

- **Gate to drain, about 100 nF:** makes the output rise in a steady line.
- **Gate to source, about 2.2 µF, 220 kΩ and the 12 V zener:** the capacitor has to be at least twenty times the first one. Otherwise, plugging in the battery pulls the gate down and turns Q2 on by itself. Ceramic capacitors lose some of their value under voltage, so check the one you choose at 12 V. A MOSFET with a minimum threshold of 2 V is safer here than one with 1 V.
- **A changeover switch (SPDT), not a simple on/off one.** "On" joins the gate to ground through 100 kΩ. "Off" joins the gate to the source through 100 Ω. If the "off" wire breaks, Q2 turns off slowly and can burn out, so mount the switch on the board or use a locking plug. Stop the motors before you switch off.

With only the 220 kΩ to turn it off, Q2 takes half a second or more to turn off. In simulations at 5 A, that put 5 to 16 J into it, at least 15 times the heat of turning on. With the 100 Ω, it was under a thousandth of a joule at 10 A.

These are starting values, simulated with models fitted to real datasheets, not tested on hardware. They turn on in about 12 to 20 ms with a peak of 2 to 3 A. Keep loads off until the board is up, and never switch on into a suspected short: the fuse is too slow to save Q2. Redo number 3 for your part, and use capacitors rated for 50 V. For Q1, use a gate resistor of about 47 kΩ.

</details>

<details>
<summary>Check your shopping list</summary>

- P-channel, 40 V or more from drain to source, because of the plug-in spike
- 5 mΩ or less at a gate voltage of −10 V
- A large metal tab or pad for heat, such as TO-252 or PDFN 5×6
- Good stock, and a datasheet whose safe-operating-area graph has a curve of 10 ms or longer

If the graph doesn't allow your turn-on with room to spare, use less capacitance or a bigger MOSFET. The same part can do both jobs, which keeps the parts list short.

</details>

### Finish line

- [ ] Trace the current with your finger from J1 to LOGIC and back to J1 through ground, without lifting it
- [ ] Trace a **reversed** battery and find the part that stops it
- [ ] With Q2 off, nothing after it is powered, and only tiny gate-resistor currents flow (well under 1 mA)
- [ ] The electrical check (Inspect → Electrical Rules Checker) has no errors you can't explain. "Input Power pin not driven" on a net that really is powered needs one `PWR_FLAG` symbol, placed only after you've traced the supply yourself
- [ ] Now open the design sheet's "Power path" section and explain every difference from yours
- [ ] Commit, push, and get the sheet reviewed before starting the next one

### Explain

1. JPL's stock board has a resistor across its main switch. It charges the capacitors gently. What is the hidden cost?
2. Q2 is off and a wheel is being pushed by hand. Can its energy reach the battery? Should it?
3. A friend swaps drain and source on Q2. The board seems to work perfectly. When do they find out?
4. You switch off, pull the battery out, and at once plug it in backwards. Why might Q1 not protect you?

<details>
<summary>Check your explanations</summary>

1. The resistor never stops conducting, so "off" isn't off. With the battery light, the stock board draws an estimated 28 mA, which empties a 5 Ah battery in about a week.
2. Yes, through Q2's own diode, which points that way. Otherwise the voltage on the board could climb until something breaks.
3. When they switch it off and it stays on. Or sooner, if they notice the board come alive as soon as the battery is plugged in.
4. The board's capacitors are still charged, so they hold Q1 on. Always switch off and wait for the battery light to go out before you connect a battery.

</details>

### Re-check, two days later

On a blank page: draw Q1 and Q2 with pins labeled, and explain both diodes. Then, for a 3-cell battery at 12.6 V, 1000 µF and a 10 ms turn-on, find the inrush current and the energy.

<details>
<summary>Check your numbers</summary>

1.26 A and 0.079 J.

</details>

---

## Session 2: does the driver board fit?

**Skill:** fitting a mechanical space

Two driver boards take the RoboClaws' place later. The motor board stays in the rover for good, so if they don't fit, you need to know **now**. This session makes an outline, not a circuit.

### Predict

1. Each driver board has one Pico 2, three TI DRV8262 motor driver chips, connectors for three motors with encoders, two servo outputs, an XT30 power input, and a 6-pin plug for servo power and the stop signal. It must fit in about 95 × 85 mm. Before measuring, guess: easy, tight or impossible?
2. Which takes more room, the chips or the connectors?
3. Besides the parts, what needs space that a drawing easily forgets?
4. Which faces do the plugs need to come in from? One board sits on top of the motor board and one underneath.

<details>
<summary>Hint 1: the forgotten space</summary>

Picture your fingers unplugging a motor. Then picture the wires bending, the screws going in and the heat leaving.

</details>

<details>
<summary>Check your answers</summary>

1. Tight but possible. In a trial layout on 90 × 75 mm, the main parts alone covered about half the board, before small parts, wiring and heat.
2. The connectors. They also compete for the edges.
3. Plugs, fingers, bent wires, screw heads, the Pico's USB cable, and copper to carry heat away.
4. From the sides. Underneath, there is no height for upright plugs.

</details>

### Build

1. Cut a paper rectangle and lay out real parts, or printed footprints at full size.
2. Draw the outline in a **new** KiCad project, in `hardware/driver_board/kicad`: holes, connectors and the Pico's USB port. Aim for 90 × 75 mm or less, to leave a margin.
3. Add up the stack under the motor board: standoff, 1.6 mm driver board, and the tallest part **with its plug in and the wire bent**. It has to stay under 30 mm. JPL hangs its RoboClaws on 15 mm standoffs. What does that leave? On top, the brain board doesn't cover this area, so measure up to the rover's lid in JPL's CAD.

<details>
<summary>Check your stack</summary>

$30 - 15 - 1.6 = 13.4$ mm, or 18.4 mm on 10 mm standoffs. JPL's upright motor connector is already about 13 mm tall with no plug in it.

</details>

### Finish line

- [ ] Everything fits inside the outline, with room for plugs and screws
- [ ] The same board works on top and underneath, or you have written down why not
- [ ] The outline and holes are fixed, and the numbers are in the design sheet

### Explain

1. Why does this come before drawing the rest of the motor board?
2. What would you change first if it didn't fit?
3. Why are two identical boards better than a left one and a right one?

<details>
<summary>Check your explanations</summary>

1. The motor board is permanent and has to carry these. A wrong hole there means remaking the most expensive board.
2. There's no single answer. Good ones shrink connectors or use both sides. A weak one drops the emergency-stop wiring. If nothing works, [decision 1](../DECISIONS.md#1-the-phase-1-board-stays-in-the-rover-for-good) has to be rethought.
3. One design to test, one parts list, and one spare that fits either side.

</details>

### Re-check

Without notes: which part must the fuse be closest to, and why? Then list the three dimensions that limit a driver board.

---

## Session 3: the brain board connector

**Skill:** connectors and pin tables

J21 joins your board to JPL's brain board, whose design you aren't changing. Here you get no freedom at all, which is its own skill.

### Predict

1. Two boards plug together face to face. Pin 1 on one board meets which pin on the other? What is the classic mistake?
2. Pins 1 and 2 are both 5 V, and 5 and 6 are both ground. Give two reasons to double up.
3. You're leaving out the 12 V regulator. Three pins belong to it: 9, 10 and 15. Would you still wire them?
4. I2C has two signal lines that chips can only pull **low**. What makes them go high?

<details>
<summary>Check your answers</summary>

1. The one that physically touches it, which isn't always the one your footprint numbers suggest. Mirroring a connector is the classic mistake. Swap J21's two rows and every supply still looks right, but the signals are crossed. Flip it end to end and 5 V lands on the stop lines.
2. More current with less heating, and one bad contact doesn't cut the supply.
3. Yes. The socket stays, so you can add a 12 V module later without a new board.
4. Pull-up resistors. Neither of JPL's boards has them for I2C, because the Pi has its own on these two pins. So don't add more.

</details>

### Build

1. Draw the **Brain board connector** sheet using the pin table in the [design sheet](../../hardware/motor_board/README.md#connector-to-the-brain-board). Read only that section for now. Name the symbol exactly `J21`, so that it matches the one already on the board in session 6.
2. Check every pin twice, in two different ways: once against JPL's schematic PDF, and once in JPL's layout by clicking on the pads.
3. Add the Pi power connector (a locking 2-pin plug with the 5 V Pi rail and ground, for a short USB-C lead), the servo board socket, and a 4.7 kΩ pull-up to 3.3 V on each of the three stop lines. JPL's schematic shows pull-ups (R2–R4) **or** pull-downs (R12–R14). Fit only the pull-ups. Add one more 4.7 kΩ pull-up to 3.3 V, on RXD. JPL's brain board already has one there, R11. Find what voltage it goes to, and work out why you'll leave it off. Ignore the sheet note's line about STOP until session 5.

### Finish line

- [ ] All 20 pins match in both checks, written out as a list you ticked by hand
- [ ] Every net name says which way the signal goes, or a note does (who sends TXD?)
- [ ] Click each shared net with the net highlighter, and see it light up on every sheet that uses it
- [ ] The electrical check is clean

### Explain

1. Why check in two different ways, and not the same way twice?
2. The Pi's TXD should reach which pin on the device at the other end?
3. What happens if someone plugs a wall adapter into the Pi while this board is powered?

<details>
<summary>Check your explanations</summary>

1. Repeating a check repeats the same misreading. A different route makes different mistakes.
2. Its receive pin. One side's output is the other side's input.
3. Both supplies drive the same 5 V line, so they fight, and the adapter tries to power the whole rover.

And R11: it pulls RXD up to 5 V, but a Pi's pins are made for 3.3 V. The RoboClaws can only pull that line low, so it does need a pull-up. Yours goes to 3.3 V instead.

</details>

### Re-check

Explain from memory why the gate of Q1 can simply go to ground, but the gate of Q2 can't. Then: what would happen if J21's two rows were swapped? And if it were flipped end to end?

---

## Session 4: the regulators

**Skill:** buck regulators

The battery gives 12.8 to 16.8 V. The Pi and servos need about 5 V. Keep the design sheet's "Regulators" section closed until the finish line.

### Predict

1. You could drop the extra voltage in a resistor-like part, and it would work. At 5 A from a full battery, how much heat would that make?
2. Instead, a **buck** regulator connects and disconnects the battery very quickly. If it is connected a quarter of the time, what is the average output from 16 V?
3. Nobody wants a 5 V supply that is really a stream of 16 V pulses. What two kinds of part smooth it, and what does each one resist changing?
4. What fraction of the time is it on for 5.1 V from a full battery? From one at 12.8 V?
5. The Pi can need 5 A. Each side's two servos can need 4.2 A when they stall. One big regulator, two, or three?

<details>
<summary>Hint 1: the smoothing parts</summary>

One resists sudden changes in voltage. The other resists sudden changes in current.

</details>

<details>
<summary>Check your answers</summary>

1. $(16.8 - 5.1) \times 5 \approx 59$ W. That is a soldering iron.
2. A quarter of 16 V: 4 V.
3. A capacitor resists changes in voltage, and a coil resists changes in current.
4. $5.1/16.8 = 0.30$ and $5.1/12.8 = 0.40$.
5. The servos add up to about 8.4 A. Chips with the switch built in stop at around 6 A, and bigger ones are much harder to lay out. Three copies of one 6 A design means learning and debugging only one.

</details>

### Build

1. List the ratings you need before you search: input voltage including the plug-in spike, output current and package.
2. Pick one chip. Work through its datasheet example with **your** numbers, and compare with its recommended parts.
3. Draw one regulator and get it reviewed. Only then repeat it twice.
4. Add a solder jumper between each regulator and its rail, and a test point. Say what you'd use the jumper for on the first day.

<details>
<summary>Hint 2: the input rating</summary>

What did you decide the battery can spike to when it is plugged in? Would you trust a 24 V part?

</details>

### Finish line

- [ ] Each part value on the sheet has a one-line reason or a datasheet page next to it
- [ ] The worst case is checked at **both** ends of the battery range
- [ ] The design sheet's "Regulators" section matches yours, or you can defend the difference
- [ ] The electrical check is clean

### Explain

1. The Pi rail is set to 5.1 V, not 5.0 V. Why?
2. Why keep the servos off the Pi's regulator, even if it could supply both?
3. About how much current does a 5 A, 5.1 V load draw from a 12.8 V battery, if 5% is lost? Why is it less than 5 A?

<details>
<summary>Check your explanations</summary>

1. The lead and connectors lose a little voltage at 5 A, and what matters is the voltage **at the Pi**.
2. A servo that stalls makes the voltage dip. The Pi restarts when that happens, in the middle of a drive.
3. $5.1 \times 5 / 0.95 / 12.8 \approx 2.1$ A. Power is what carries over, and the input voltage is higher.

</details>

### Re-check

Derive the on-time for 3.3 V from 12 V. Then, from session 1: what is Q2's turn-on capacitor for, and what goes wrong if you leave it out?

<details>
<summary>Check your number</summary>

$3.3/12 = 0.275$, so it is on 27.5% of the time.

</details>

---

## Session 5: RoboClaws and driver boards

**Skill:** fail-safe signals

Two sheets: sockets for the RoboClaws you start with, and connectors for your own driver boards later. The drawing is easy. The stop signal is the hard part.

### Predict

1. The emergency stop could be a USB message from the Pi: "stop now". When would you most need it, and would it arrive?
2. So where does the STOP wire have to end, on a driver board with a Pico and three driver chips?
3. JPL has three stop lines. STOP must go low if **any** of them goes low. How could you combine them with simple parts?
4. The cable to a driver board falls out while driving. What should the wheels do? What voltage must STOP have with nothing connected, and what sets it?

<details>
<summary>Hint 1: combining the lines</summary>

Give STOP a pull-up resistor, so that it rests high. Now each of the three lines has to be able to pull it down, without pushing it up. What part conducts in only one direction?

</details>

<details>
<summary>Hint 2: the loose cable</summary>

The pull-up is on the motor board, so it leaves with the cable. What could you put on the **driver** board? Now both resistors are connected in normal use. Which has to be stronger?

</details>

<details>
<summary>Check your answers</summary>

1. When the software has gone wrong, which is exactly when the message won't be sent.
2. At the driver chips' own shut-off pins. On the DRV8262 that is **nSLEEP**. Not at the Pico, which may have crashed. If the Pico also uses nSLEEP, it may only pull it low, never drive it high.
3. Three diodes, with each cathode on a stop line and the anodes joined at STOP, plus the pull-up. A logic gate also works. Use **Schottky** diodes, such as the BAT54. With diodes, "low" is the diode's own voltage, and the DRV8262 needs 0.6 V or less. A Schottky gives about 0.3 V. An ordinary 1N4148 sits close to that limit, and goes over it in the cold.
4. Stop. A weak pull-down on the driver board holds STOP low when nothing is connected. With a 4.7 kΩ pull-up to 3.3 V and one 100 kΩ pull-down, the normal level is $3.3 \times 100/104.7 = 3.15$ V. Now count everything on the line: two boards, and six chips that each draw about as much as another 100 kΩ. That makes 12.5 kΩ to ground, so the level is $3.3 \times 12.5/17.2 = 2.4$ V. The chip needs at least 1.5 V. With a 10 kΩ pull-up it would be only 1.8 V.

</details>

### Build

1. Go back to the **Brain board connector** sheet, and add the circuit that combines the three stop lines into STOP.
2. Draw the **RoboClaws** sheet. Copy the pinout from JPL's schematic, and check it in two ways, as in session 3.
3. Draw the **Driver boards** sheet: two identical connector sets, each with an XT30 and a 6-pin locking plug. The six pins are 5 V servo twice, ground twice, STOP and OE (servo enable). Choose their order yourself. Which two would you never put next to each other? **Safety rule: a motor plug must not fit this socket, and the XT30s that supply the drivers are female.** What could go wrong otherwise?
4. Make a table with one row per failure: Pi crashed, Pico crashed, cable out, STOP wire broken, emergency-stop button's wire broken, brain board unplugged, battery low. Add one more: STOP pressed, then released. Write what the wheels do in each.

<details>
<summary>Check your connector and the last row</summary>

- **Never side by side:** 5 V and STOP. A stray strand of wire between them would hold STOP high, so the stop would do nothing.
- **If plugs can be swapped:** a motor cable in this socket puts servo power or motor voltage on STOP. A battery plugged into a driver output gets past the fuse, Q1 and Q2.
- **STOP released:** nSLEEP goes high, and about 1 ms later a Pico that is still sending a speed drives the wheels again. So the Pico has to read STOP too, and wait for a fresh command.
- **While STOP is low,** the wheels coast. They don't brake, so the rover may roll on a slope.

</details>

### Finish line

- [ ] STOP reaches the driver connector without passing through anything that runs software
- [ ] Every row in your failure table ends with the wheels stopped, or a written reason why not
- [ ] STOP and the supply nets light up on every sheet that uses them, with the net highlighter
- [ ] Now open the design sheet's "Connector to each driver board" section and explain every difference from yours
- [ ] The electrical check is clean for the whole project

### Explain

1. "Fail-safe" and "reliable" are different things. What is the difference?
2. If you removed the RoboClaws and did nothing else, what would JPL's three stop lines do?
3. Motor power and the 5 V servo supply share a ground. Why does the driver connector still need its own ground pins next to the signals?
4. JPL's stop buttons pull a line **low** when pressed. What does a broken button wire do?

<details>
<summary>Check your explanations</summary>

1. Reliable means it rarely fails. Fail-safe means that when it does, it ends up in the harmless state.
2. Nothing. On the stock board they end at the RoboClaws, so the emergency stop would be gone without any warning.
3. Current returns along the path of its own signal when it can. Without a ground nearby, it takes a long way round, and motor current shifts what "zero volts" means for the signals.
4. Nothing, and nobody notices. JPL's switch SW1 can also tie a stop line straight to 3.3 V, which disables its button just as silently. That half isn't fail-safe, so **test the button before every drive.** The Phase 4 button opens the motor power line instead, so a broken wire there stops the rover.

</details>

### Re-check

Design a stop signal from scratch where "high" means stop. What happens when the cable falls out? Then name the three main parts of a buck regulator, and what each one does.

---

## Session 6: layout

**Skill:** power layout

The schematic says what connects. The layout decides whether it works.

### Predict

1. A trace is a resistor. One is 1 mm wide and another is 5 mm, with the same length. Which gets hotter at 10 A, and by roughly how much?
2. In a buck regulator, one loop has its current switched on and off extremely fast. Which parts are in it? Why should that loop be tiny?
3. You have to place the connectors, the fuse, the regulators, the small resistors and the holes. In what order, and why?
4. Why fill a whole layer with ground, when one thick trace would carry the current?

<details>
<summary>Hint 1: the fast loop</summary>

Find the path that carries current while the switch is on but not while it is off. A wire whose current changes suddenly makes a voltage. What does making the loop smaller reduce?

</details>

<details>
<summary>Check your answers</summary>

1. The narrow one has five times the resistance, so it makes five times the heat, and has less surface to lose it from.
2. The input capacitor, the switch, and the low-side switch or diode back to the capacitor. A small loop has little inductance, so it makes smaller voltage spikes and less interference.
3. What can't move comes first: holes, outline and J21. Then the power path in the order the current flows, then each regulator with its fast loop, and small parts last.
4. Every signal's return current gets a short path right underneath it, and the layer spreads heat as well.

</details>

### Build

1. Give every symbol a footprint. J21 uses `JPL_Robotics:PPTC102LFBN-RC`. Then open Tools → Update PCB from Schematic. **The first time only,** tick "Re-link footprints to schematic symbols based on their reference designators", and leave "Delete footprints with no symbols" unticked. Check that there is still only one J21, in JPL's position, before you go on.
2. Place everything before you route anything. Ask for a review of the placement alone.
3. Use filled areas for everything in the power path. By default, KiCad joins them to pads with thin spokes, which can be the narrowest copper in the path. Use solid connections for the 10 A pads. They take more heat to solder by hand. For 10 A, plan on about 5 mm of width per layer, for 1 oz copper on an outer layer with a 20 °C rise. Confirm it with KiCad's calculator, for your copper and temperature.
4. Copy the regulator layout from its datasheet. If you have to change something, write down why.
5. Print it at full size, and lay the real parts on top.

### Finish line

- [ ] The design rule check is clean, apart from the mounting-hole warnings you can explain
- [ ] You can point to each regulator's fast loop and trace its return path
- [ ] The narrowest copper in the 10 A path is found, measured and wide enough
- [ ] D1's printed arrow matches the schematic. On JPL's board it points the wrong way
- [ ] Every box under ["Before ordering"](../../hardware/motor_board/README.md#before-ordering) is ticked

### Explain

1. Where will this board get hottest? How will you find out safely on the first day?
2. A design rule check passes. Name three serious mistakes that it can't see.
3. You have time to fix one thing: a long trace on the gate of Q2, or a long trace at a regulator's input capacitor. Which, and why?

<details>
<summary>Check your explanations</summary>

1. Likely places are the regulators, then Q1, Q2 and the narrowest power copper. Use a bench supply with a low current limit and raise it in steps, as the design sheet's pass marks describe.
2. For example: a mirrored connector, a part too tall for its space, a wrong part value, a regulator with a huge fast loop, or D1 drawn backwards.
3. The input capacitor. Q2's gate is slow on purpose, so a little extra inductance hardly matters. The regulator's loop switches very fast.

</details>

### Re-check

The finale, from memory: draw the whole board as blocks, from the battery to one wheel. For each block, say what fails if you leave it out, and what the rover does then.
