# My motor board

JPL's control board is really two boards. The **brain board** holds the Raspberry Pi connection, status lights and emergency-stop inputs. It stays stock, except that one resistor, R11, is left off and it sits on taller standoffs (see [Before ordering](#before-ordering)). The **motor board** takes the battery and makes the supply voltages. This folder is for my redesign of the motor board.

Nothing is drawn yet. This is the design sheet to draw from, and [`kicad/`](kicad) is the KiCad 10 project to draw in. The [PCB lessons](../../docs/learn/pcb.md) lead you through it sheet by sheet. They ask questions that this page answers, so each lesson says when to open it. The reasons behind each choice are in [DECISIONS.md](../../docs/DECISIONS.md). Net and pin data was read from JPL's layout file ([v2.0.3](../jpl_reference/control_board)), so confirm it against the schematic PDF as you draw.

**This board stays in the rover for good.** It is the power and Pi board. It carries RoboClaws in Phase 2. In Phase 3, two driver boards take their place.

## Power path

Each block passes the full rover current, in this order:

```
battery ─► fuse ─► reverse-battery ─► main switch ─► current ─┬─► LOGIC: regulators
 (J1)    (+ D1)    protection        (soft start)    sensor   │
                                                              └─► MOTOR: stop link ─► RoboClaws,
                                                                                      later drivers
```

| Block | Requirement | What it fixes |
|---|---|---|
| Ground | Battery negative joins the ground plane in copper. **No J4 or J5** | Stock connects battery negative to ground only through an external power meter. Without the meter, the board is dead |
| Fuse, D1 | Fuse first, nearest the battery, with a stated **DC** rating of 32 V or more and a breaking capacity near 1000 A, as on automotive blade fuses. JPL's glass fuse is listed for AC. D1 stays across it, cathode to the battery side | D1 lets braking current return to the battery if the fuse blows |
| Reverse protection | P-channel MOSFET, 40 V or more, 5 mΩ or less, with a gate zener | With a reversed battery, current can flow through D1 even after the fuse blows |
| Main switch | A small changeover switch drives the gate of a second P-channel MOSFET. It turns on slowly and **off quickly** | Replaces R1, which leaks current around the switch when it is "off" |
| Battery light (R6) | Moved after the main switch | It drains the battery whenever it is plugged in |
| Current sensor | INA260 always fitted, with R30 as bypass for bring-up | The current budget and battery monitor depend on it |
| MOTOR line | Separate from LOGIC, through a removable link | An emergency stop can cut the motors and leave the Pi running. Closing the link onto empty driver capacitors has no soft start, so **close it only with the main switch off** |
| Cutoff | Unpopulated footprints that can join the main switch's gate to its source, so it turns off quickly | Phase 4 adds the cutoff without a new board |

<details>
<summary>Which way round the main switch goes (the answer to part of PCB session 1)</summary>

When both MOSFETs are placed correctly, the main switch's own body diode still lets braking current back to the battery while it is off. Check this in the schematic: source toward the battery, drain toward the rover.

</details>

**Plugging in a battery causes a voltage spike.** The cable's inductance and the board's ceramic capacitors ring like a bell, to about twice the supply or more. For 16.8 V, plan on 34–40 V. So:

- **Nothing from ground to any net before Q1.** With a reversed battery, D1 would feed it around the fuse.
- A 470–1000 µF, 35 V or higher electrolytic capacitor **after the main switch**, so the soft start charges it. Before the switch, it would spark at the plug.
- A TVS diode with about 18 V standoff on LOGIC, and one on MOTOR for braking energy, on the rover side of the link.

## Regulators

A buck regulator switches the battery on and off very quickly, then smooths the result with a coil and capacitors. The fraction of time it is on sets the output:

$$D = \frac{V_\text{out}}{V_\text{in}}$$

From a full battery to 5.1 V, that is $D = 5.1/16.8 = 0.30$, which any buck chip handles easily.

**Build the same 6 A regulator three times:**

| Rail | Feeds | Worst-case load |
|---|---|---|
| 5.1 V, Pi | Pi 5, the 3.3 V regulator, and encoders through a 0.5 A resettable fuse | 5 A |
| 5 V, servos left | Two steering servos | 4.2 A stalled |
| 5 V, servos right | Two steering servos | 4.2 A stalled |

Four stalled servos draw about 8.3 A at 5 V, which is why one 5–6 A regulator is not enough.

- Regulator chips that operate to 36 V or more and survive at least 40 V.
- Set each chip's undervoltage lockout so it starts only above about 11 V. Otherwise it starts while the main switch is still turning on, and adds to that MOSFET's heat.
- At least 1000 µF across the servo connectors, split between the two sides.
- Copy the datasheet's layout exactly. The loop from input capacitor to switch to ground must be as small as possible.
- A solder jumper between each regulator and its rail, so each can be tested alone.
- Fallback sockets for two modules: one for the Pi rail, one feeding both servo rails. Check the module's drawing against the footprint. Newer Pololu parts may not match the stock pinout.
- **No 12 V regulator.** It feeds only a light, a test point and spare connectors. Keep the socket, and keep J21 pins 9, 10 and 15 wired.

**Pi power:** a locking 2-pin connector and a ready-made USB-C power lead, 18–20 AWG and short. The Pi 5 can't tell that this supply is good for 5 A, so once the rail is proven, set `PSU_MAX_CURRENT=5000` on the Pi. Never plug in a wall adapter while the board is connected: both share one 5 V net, so the adapter would feed the whole board.

## Connector to the brain board

This 20-pin connector (J21) is fixed. All 20 pins were checked against its mate on the brain board.

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | +5 V (Pi rail) | 2 | +5 V (Pi rail) |
| 3 | TXD (Pi to RoboClaws) | 4 | RXD |
| 5 | GND | 6 | GND |
| 7 | I2C SCL | 8 | I2C SDA |
| 9 | +12 V | 10 | +12 V |
| 11 | not connected | 12 | not connected |
| 13 | +3.3 V | 14 | +3.3 V |
| 15 | 12V_EN | 16 | E_STOP3 |
| 17 | ALERT (INA260) | 18 | OE (servo enable) |
| 19 | E_STOP | 20 | E_STOP2 |

## Connector to each driver board

Two of these, one per side of the rover. They are unused until Phase 3, but have to be on the board from the start.

| Connector | Pins |
|---|---|
| Power (XT30, **female** here) | MOTOR+, GND |
| 6-pin locking, **a different family from the motor plugs**, so they can't be swapped | 5 V servo ×2, GND ×2, STOP, OE |

Only the battery input, J1, is a male XT30 on this board, so a battery can't be plugged in past the fuse. A driver board's own male input would still accept one, so label it "not for battery".

**STOP** goes low if any of the three stock stop lines goes low: three Schottky diodes and a 4.7 kΩ pull-up to 3.3 V, with a 100 kΩ pull-down on each driver board. On the driver board it must reach the DRV8262's nSLEEP pins directly, so the wheels stop even if the Pico has crashed. They coast, not brake. Releasing STOP must not restart them: the Pico reads STOP too, and waits for a fresh command. Today those lines end at the RoboClaws and would do nothing without them. Data goes to each Pico over USB.

## Space

- Keep JPL's outline, mounting holes and reference designators (J21, U1 and so on).
- The brain board covers part of the top on 12 mm standoffs (JPL uses 10 mm, which is too short for J21). Put tall parts underneath, where there is 30 mm.
- The RoboClaws occupy about 95 × 85 mm, on both faces. **Each driver board has to fit that area,** one on top and one underneath. Draw that outline and its mounting holes before ordering this board.
- Correct the PCA9685 and INA260 footprints, which don't line up on the stock board.
- D1's printed arrow on the stock board points the opposite way from the schematic. Follow the schematic and draw a clear cathode bar.
- Copper width for 10 A is about 5 mm per layer (1 oz, outer layer, 20 °C rise). Use filled areas for everything in the power path.

## Before ordering

- [ ] Driver board outline, holes and connectors settled, and shown to fit
- [ ] Schematic redrawn, and every connector compared with JPL's pin by pin
- [ ] Continuity traced on paper: battery to every regulator, and every ground back to the battery
- [ ] A labeled test point on every rail
- [ ] The main switch's gate circuit simulated with the chosen MOSFET: plugging in while off, turning on, and turning off at 10 A. Each stays inside its safe-operating-area graph
- [ ] ERC and DRC pass with zero errors, and heights checked in the 3D view
- [ ] Layout printed at full size with the real parts laid on it
- [ ] RXD (J21 pin 4) has a 4.7 kΩ pull-up to **3.3 V** on this board, and R11 is left off the brain board when you solder it. The RoboClaws need a pull-up there, but R11 goes to 5 V and a Pi's pins are made for 3.3 V. If your brain board already has R11, cut it out
- [ ] Brain board mounted on **12 mm** M2.5 standoffs, not JPL's 10 mm. J21 and its mate bottom out with the boards about 11.4 mm apart, so 10 mm would bend them. Plug the two connectors together and measure before you solder J21

## Pass marks

First power-up is always from a bench supply at 14.8 V with a 1 A limit, never the battery. Raise the limit for each load test: about 2.5 A for the Pi rail, 5 A for both servo rails together. You need power resistors as test loads.

- [ ] Fuse removed, supply the right way round, 0.1 A limit, main switch **on**: the board stays dead. If it comes alive, D1 is backwards
- [ ] Reversed supply, 0.1 A limit: almost no current flows
- [ ] Main switch off: under 1 mA drawn at the battery lead
- [ ] Each regulator holds within 5% from no load to full load, before its jumper is closed
- [ ] The Pi rail measures 5.0–5.2 V **at the Pi** under full load
- [ ] Every rail is still in range with the supply at 12.8 V
- [ ] The Pi rail stays in range while an 8–9 A load switches on and off on the servo rails
- [ ] A Pi 5 runs a stress test with USB devices attached and no under-voltage warning
- [ ] Pulling the MOTOR link kills the motor supply and leaves the Pi running
- [ ] The board bolts to the stock holes, with no cut headers or spliced cables
