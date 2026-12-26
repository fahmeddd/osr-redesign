# My motor board

JPL's control board is really two boards. The **brain board** holds the Raspberry Pi connection, status lights and emergency-stop inputs. The **motor board** takes the battery, makes the supply voltages, and drives the wheels and steering. This folder is for a redesigned motor board. The brain board stays stock.

Nothing is drawn yet. This page is the design sheet to draw from. Pin and net data below was read from JPL's layout file ([v2.0.3, KiCad](../jpl_reference/control_board)), so confirm it against the schematic PDF as you go.

## What changes

| # | Change | Why |
|---|---|---|
| 1 | Correct the PCA9685 and INA260 footprints | Servo-driver power pins don't line up, and one INA260 header has to be cut by hand |
| 2 | Separate 5 V rails for the Pi and the servos | They share one rail today, so a straining servo can dip it and reset the Pi |
| 3 | A real 5 A power path to the Pi 5 | The ribbon cable can't carry it, so builders solder on a cut USB-C cable |
| 4 | Two or three locking connector families | Stock uses five, and loose plugs shake free |
| 5 | Regulators built onto the board | Replaces plug-in modules. Keep module sockets beside them as a fallback |

Hardware battery cutoff waits for Phase 4. The RoboClaw sockets stay until Phase 3.

## What must not change

The board has to plug into JPL's brain board, so this 20-pin connector (J21) is fixed:

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | +5 V | 2 | +5 V |
| 3 | TXD (Pi to RoboClaws) | 4 | RXD |
| 5 | GND | 6 | GND |
| 7 | I2C SCL | 8 | I2C SDA |
| 9 | +12 V | 10 | +12 V |
| 11 | not connected | 12 | not connected |
| 13 | +3.3 V | 14 | +3.3 V |
| 15 | 12V_EN | 16 | E_STOP3 |
| 17 | ALERT (INA260) | 18 | OE (servo enable) |
| 19 | E_STOP | 20 | E_STOP2 |

Also fixed: the board outline, the mounting holes, and JPL's reference designators (J21, U1 and so on), because every OSR guide and forum post uses them.

One consequence of change 2: pins 1 and 2 feed the Pi through the ribbon cable, so they belong on the **Pi's** 5 V rail, not the servos'.

## Findings from the review so far

**The 12 V rail isn't needed to drive.** On the stock boards it reaches only an indicator light (through R8), a test point, a spare screw terminal (J6), an Arduino header (J24) and two test headers (J20, J30). No motor, servo, sensor or computer uses it. Leaving it out saves the hardest regulator on the board: at low battery its input is barely above 12 V.

*Suggestion:* leave the 12 V regulator unpopulated, but keep its socket and pins 9, 10 and 15 wired. A future add-on can then have 12 V for the price of a module.

**D1 is a return path, not battery protection.** D1 sits across the fuse, pointing back toward the battery. In normal driving no current flows through it. When a wheel slows down, its motor acts as a generator, and D1 lets that current return to the battery even if the fuse has blown.

Two things follow:

- Swapping D1 for a MOSFET "ideal diode" would gain nothing, so drop that idea from the plan.
- I found no part that protects against a battery connected backwards. Only the keyed XT30 plug prevents it. Decide whether your board should add that protection.

## Regulators to design

A buck regulator switches the battery on and off very quickly, then smooths the result with a coil and capacitors. The fraction of time it is on sets the output:

$$D = \frac{V_\text{out}}{V_\text{in}}$$

From a full battery (16.8 V) to 5.1 V, that is $D = 5.1/16.8 = 0.30$, a comfortable 30%. For 12 V from a 13.2 V battery, $D = 0.91$, which many chips can't do. That is why the 12 V rail is hard.

| Rail | Feeds | Size it for |
|---|---|---|
| 5.1 V, Pi | Raspberry Pi 5 and the 3.3 V regulator | 5 A |
| 5 V, servos | Four steering servos | Four times one servo's stall current, from its datasheet |

- Use a chip with the switch built in, rated for 30 V input or more.
- Copy the datasheet's layout exactly. The loop from input capacitor to switch to ground must be as small as possible.
- Put a solder jumper between each regulator and its rail, so you can test it alone.
- Encoders take 3.3–5 V. Stock feeds them 5 V from the shared rail, so choose which new rail they belong to.

## Before ordering

- [ ] Schematic redrawn, and every connector compared with JPL's pin by pin
- [ ] A labeled test point on every rail
- [ ] Every power trace sized for its real current
- [ ] ERC and DRC pass with zero errors
- [ ] Layout printed at full size with the real parts laid on it

## Pass marks

- [ ] Each regulator holds within 5%, from no load to full load, before its jumper is closed
- [ ] Every rail is still within 5% with the supply at 13.2 V
- [ ] The Pi's rail stays above 4.75 V while a 3–5 A load switches on and off on the servo rail
- [ ] A Pi 5 boots and runs a stress test from this board with no under-voltage warning
- [ ] The board bolts to the stock holes, with no cut headers or spliced cables

First power-up is always from a bench supply set to 14.8 V with a 1 A limit, never the battery.
