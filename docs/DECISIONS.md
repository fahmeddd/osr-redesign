# Decisions

Why the design is the way it is. Each entry gives the choice, the reason, what was rejected, and what would change it. If a decision turns out wrong, edit it here and say why.

**Learning as you go?** This file gives away answers. Do the matching [lesson](START_HERE.md) first, then compare your reasoning with this.

Checked against JPL's board files, datasheets and running code in December 2026. Nothing has been measured on hardware yet.

## Whole rover

### 1. The Phase 1 board stays in the rover for good
**Choice:** one permanent power and Pi board, with two identical driver boards added in Phase 3.
**Why:** the regulators, fuse and Pi connections are the hardest parts to get right. A single Phase 3 board would mean designing and testing them twice. Two copies of a proven Phase 2 board also mean a spare fits either side.
**Rejected:** one big board with everything on it. It has fewer cables, but one mistake scraps the lot.
**Would change it:** the driver boards don't fit the 95 × 85 mm the RoboClaws leave. That check comes before ordering the first board.

### 2. An emergency stop that needs no software
**Choice:** the stop signal reaches the driver chips' shut-off pins directly (nSLEEP on the DRV8262), and motor power has its own line that a button can cut. With nSLEEP low the wheels coast, and releasing it must not restart them.
**Why:** the time you need a stop most is when the software has gone wrong. On the stock board the stop lines only reach the RoboClaws, so removing those would silently remove the stop.
**Rejected:** a stop message over USB. It fails exactly when the Pi or Pico does.
**Would change it:** nothing. This one is a safety rule.

## Motor board

### 3. Fuse first, then reverse-battery protection
**Choice:** battery, fuse, protection MOSFET, in that order.
**Why:** the fuse protects everything after it, including the MOSFET. The MOSFET is in series, so it still blocks a reversed battery, including the path through D1.
**Rejected:** putting the MOSFET before the fuse, which leaves it unfused. Relying on the keyed plug, because you solder the battery adapter yourself. An ideal-diode controller, because it blocks braking current from returning to the battery.
**Would change it:** the MOSFET runs too hot. At 10 A and 5 mΩ it should make 0.5 W.

### 4. An electronic main switch in place of R1
**Choice:** a small changeover switch controls a MOSFET that turns on slowly and off quickly. A slow turn-off under load would heat it far more than turning on does.
**Why:** R1 sits across the stock switch. It pre-charges the board gently, but it never stops conducting. With the battery light (R6), "off" draws an estimated 28 mA and empties a 5 Ah pack in about a week.
**Rejected:** removing R1 and changing nothing else. The capacitors would then charge in one hard surge at the switch contacts.
**Would change it:** the MOSFET can't handle the turn-on. Check its safe-operating-area graph for the time you choose.

### 5. Three copies of one regulator
**Choice:** one 6 A design, built three times: Pi, left servos, right servos.
**Why:** four stalled servos draw 8.3 A. Chips with the switch built in stop at around 6 A, and larger ones need external MOSFETs and a harder layout. Three copies mean one design to learn, one parts list and one layout to debug.
**Rejected:** a single 10 A servo regulator, which is a second and harder design.
**Would change it:** the board runs out of room, or measured servo current is far lower.

### 6. No 12 V regulator
**Choice:** leave it out, and keep its socket.
**Why:** nothing that drives, steers, senses or computes uses 12 V. It is also the hardest rail, because a low battery sits barely above 12 V.
**Would change it:** an add-on that needs 12 V.

### 7. Parts that survive 40 V, plus damping
**Choice:** both.
**Why:** plugging in the battery can ring to 34–40 V. With the main switch off, that spike stops at the two MOSFETs. After it, the slow turn-on, the capacitor and the TVS diodes keep the board calm. The rating covers the day one of them fails or a longer cable is used.
**Rejected:** 24 V or 30 V parts with damping alone. They're cheaper, but leave no margin.

## Driver boards

### 8. TI DRV8262 motor driver
**Choice:** one per motor, in its single high-current mode.
**Why:** it runs to 60 V, handles 16 A peaks, reports motor current, and **limits current in hardware**. A blocked wheel pulls 12.9 A and a sudden reversal about 25 A, far faster than firmware reliably reacts.
**Rejected:** half-bridge pairs such as the BTN8982, which are easier to solder, but their built-in limit is fixed for much bigger motors and can't be set to 6 A. A gate driver with four MOSFETs, which costs less but has the hardest layout.
**The cost of this choice:** its cooling pad is underneath, so it needs JLCPCB's assembly service or hot air. A channel will cost about $10–15, not the $10 first planned. A RoboClaw channel is $40.
**Would change it:** the price or stock is bad when it is time to order.

### 9. Limit at 6 A, and give up after 1 second stalled
**Why:** a jammed wheel at 7.5 A makes 73 W of heat inside the motor. At 6 A it is 47 W, which is still too much to hold, so a stall has to end in a latched fault.
**Would change it:** 6 A isn't enough to climb. Raise the limit and shorten the time.

### 10. Measure speed by timing pulses
**Why:** counting pulses in a fixed 20 ms slice moves in steps of 4% at 100 RPM and 20% at 20 RPM. That can't meet a 5% target. Timing the gap between pulses is precise even when crawling, and the Pico's PIO does it in hardware.
**Rejected:** a longer slice, which makes the speed control sluggish.

## Software

### 11. Two safety timers, not one
**Choice:** the Pi's board node stops the wheels if commands are older than 0.5 s. The Pico stops them if the Pi goes silent for 0.2 s.
**Why:** a single timer in the Pico can be fooled. If the board node keeps resending the last command, the Pico never learns that the steering code died.
**Pass mark:** "braking starts within 0.5 s", because a 0.5 s wait plus gentle braking can't also finish in 0.5 s.

### 12. Budget the battery's current, not the motors'
**Choice:** keep the INA260's total under 7.5 A by lowering each Pico's current limit.
**Why:** a motor driver works like a transformer. Six motors at 2 A each and 30% power add up to 12 A in the motors, but only about 3.6 A from the battery. Adding up motor currents would slow the rover for no reason, and would miss the Pi and servos. 7.5 A is the usual 75% margin on a 10 A fuse.

### 13. Hardware cutoff at 12.8 V, not 13.2 V
**Choice:** 12.8 V (3.2 V per cell), with a 1–2 second delay.
**Why:** hard driving can pull the battery down about 0.5 V for a moment. At 13.2 V, the cutoff sat only 0.4 V below the Pi's clean shutdown at 13.6 V and could beat it, cutting power mid-write to the SD card. 12.8 V doubles that gap and is still above the usual 3.0 V per cell floor for a LiPo.
**Would change it:** the battery's own datasheet, or measured sag.

### 14. The back-wheel steering is left unfixed, on purpose
**Why:** the fix is known and checked. It is also the best first exercise in the code: small, visible and with a test waiting. The error is at most 8% scrape and harms nothing.
**Rejected:** moving the turning point to midway between the axles. It fixes the back wheels but makes the middle ones scrape, and those can't steer.

### 15. JPL's `duty_mode` default is left alone
**Why:** JPL chose it for smooth joystick driving, and changing it affects real rovers. It sends raw power instead of holding a speed, so set `duty_mode: false` for the Phase 2 comparison and for anything autonomous.

## Cost

The redesign saves roughly **$110–260** on a stock build of about $2,000, before any board has to be remade. A re-spin costs $20–50. The first plan said $160–280, but it counted the servo driver twice and left out a sensor.

Decisions 5 and 8 add cost that isn't in that figure, so expect the lower half of the range. The honest case for this project is what it teaches and that it can be repaired for a few dollars, not the money it saves.
