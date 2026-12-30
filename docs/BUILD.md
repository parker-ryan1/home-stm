# Building the microscope

This is a design with calculations and a software simulator behind it, not a proven kit. Expect to adjust it.
Have someone who works with electronics and machining look it over before you spend money. Make the parts in the order below: each stage has a test, and a failed test costs least there.

## Before you start: what can hurt you

| Hazard | What to do |
|---|---|
| **Lead in the piezo disc.** The white ceramic is lead zirconate titanate | Score it wet, never grind or sand it dry. Gloves and an FFP2 or N95 mask. Wipe up with a damp towel, bag the waste, wash your hands. No children or food nearby |
| **The hanging stone, about 14 kg with its plates.** Springs can let go, and one stretched spring holds 1.4 J, enough to injure an eye | Fit the four catch blocks first. **Never hang the stone without them:** if one spring failed, the next would stretch past its rating. Run a slack steel wire (rated for 20 kg or more) through each spring, from crossbar to tray. Keep fingers out from under the tray, and wear eye protection while hooking springs. Screw the frame to the bench |
| **Mains** | Use a finished, enclosed ±15 V supply. Nothing in this project needs its case opened |
| **Tip etching with lye,** only if you go beyond cut wire | Goggles, gloves, ventilation. Add lye to water, never water to lye. Low-voltage supply only |
| **Small strong magnets** | Keep them away from children: two swallowed magnets are an emergency |
| **Resin printing** | Gloves and ventilation, and wash and cure parts fully |

## Stage 1: parts

- `machining/`: five aluminum parts, a STEP and a two-page drawing each.
- `printing/`: four resin parts. Print the two jigs first.
- `claude3d/`: screws, frame brackets, catch blocks, cable saddles and the electronics box.
- `boards/`: two circuit boards. Order both as 4 layers: carrier 1.6 mm thick, preamp 1.0 mm.
- [PARTS.md](PARTS.md): what to buy.

**Check on arrival:** the bought slider's length, width, height and screw pattern. IKO's catalog gives M2 holes 5 mm apart, and the slots in the base and table fit that. Tighten to 0.065 N·m at most. The two table screws must not touch the slider's lower rail, and the two base screws must not touch its carriage: slide it end to end by hand after tightening.

## Stage 2: scanner

1. Set the disc in the cutting jig, ceramic up. Put the lid on. Score along both slots with a wet scalpel until the silver is cut into four quarters.
2. **Test:** over 10 MΩ between neighboring quarters, and between each quarter and the brass.
3. Glue the 5 mm glass-board washer to the **brass** side with the glue jig. Then glue the tip socket to the washer, using a thin layer of rigid epoxy.
4. Solder one hair-thin wire to each quarter. Keep each joint under two seconds: heat takes the piezo effect away.
5. Glue the disc's rim into the seat of the scanner carrier with epoxy, evenly all round. Uneven glue makes side motion crooked.
6. **Test again:** the same resistances. Each quarter to the brass should read about 2 nF (a quarter of the disc's 8 nF).

## Stage 3: electronics on the bench, no piezo connected

First, on the bare boards, check with a meter that +15 V, -15 V, +5 V, 3.3 V and 0 V are not joined to each other. Solder everything except the converters, power up, and check the voltages at their pads. Then fit the converters.
Plug USB (the socket marked UART) in before the ±15 V supply.

Load the firmware with `pio run -t upload` in `firmware/`. Open a serial monitor at 921600 baud and send commands as lines.

| # | Do this | Expect |
|---|---|---|
| 1 | Power the supply alone | +15 V and -15 V within 0.5 V |
| 2 | Power the box with no chips' outputs loaded | Less than 100 mA per rail, nothing warm after a minute |
| 3 | Watch all five DAC outputs on a scope while switching on and off | Write down any jump. If one passes 12 V, stop and fix that first |
| 4 | Send `status` | `idle`, Z near -10 V. "ADC did not answer" means wiring |
| 5 | Send `bias 1`, then `bias -1` | Bias output 1.00 V, then -1.00 V |
| 6 | Send `slide 100` | Slider output ramps and snaps back over a 10 V span |
| 7 | Put 50 MΩ from the bias output to the preamp input. Send `bias 0.05`, `status` | Current 1 nA. If it is negative, change `SIGN_I` |
| 8 | Send `approach` | Goes to `hold` with no slider steps |
| 9 | Send `size 4`, `scan`, and watch the four quarter outputs | X quarters move in opposite directions fast, Y quarters slowly |
| 10 | Send `endscan`, then press STOP | Z returns to about -10 V |
| 11 | Send `approach` again, then add 2 MΩ across the 50 MΩ | `fault`, Z about -10 V at once |
| 12 | Remove both resistors, close the lid | Current noise under 5 pA. The resistor alone gives about 0.4 pA in 1 kHz |

Z drifts slowly in checks 8 and 9, because a resistor's current does not depend on Z. That is normal.

## Stage 4: put the microscope together

1. Screw the preamp board into the scanner block, then the scanner carrier onto its front.
2. Screw the block to the base from below.
3. Fit the slider with its washers. Fit the table, stack and drive magnet.
4. Route the tip wire through the 2 mm hole, clear of the metal. Solder it to the preamp input.
5. Close the preamp lid. Fit the terminal board on its spacers, and the ground wire on the stud.
6. **Test:** slide the table end to end. Nothing rubs. The slider has no end stop of its own. The wall at the rear of the base is meant to stop the table 0.2 mm before the slider's travel ends. **Check that the table touches that wall before the slider runs out;** if not, shim it, or the balls can come out.

## Stage 5: find the piezo directions

Use a scrap tip and a scrap piece of gold-plated board as the sample. Expect to ruin both.

1. **Slider.** Start with the tip 3 mm away. Send `slide 200`. The table must move toward the tip. If it moves away, change `SIGN_SLIDER`. If it only buzzes, clean the drive strip, then raise `slider` in steps of 2 up to 16.
2. **Touch.** Move closer with `slide 50`, then `slide 5`, then `slide 1`, reading `status` each time, until the current jumps to its limit. Then send `slide -1` until it drops to zero.
3. **Z.** Send `steps 1`, then `approach`. Watch the step count.
   - Current found with 0 steps: Z is right.
   - The step count reaches 1 with no current: press STOP, change `SIGN_Z`, load again, and repeat from step 2.
4. X and Y directions only mirror the picture. Leave them.

## Stage 6: isolation

1. Put slot nuts in the profile, or use the drop-in kind, which can go in later. Bolt the frame together, square, but **leave the two crossbars off**: the tray does not fit between them.
2. Screw the frame to the bench. Put the four catch blocks, pads up, where the tray will hang.
3. Tap the two M3 holes in the top plate (`claude3d/top_plate.step`). Screw one cable saddle there and the other to the left bottom rail.
4. Lower the tray onto the blocks from above. Then add the stone, then the plates on their rubber pads. Lift the stone alone: plates and tray come separately.
5. Fit both crossbars, with a bracket on each side of each end. Hook the four springs and thread the slack safety wires through them.
6. Tighten the hooks evenly, a turn at a time, until the tray floats free.
7. **Test:** a gap of about 5 mm between tray and pads. A gentle push should bob a little under twice a second (1.7 Hz calculated). If the tray sits on the pads, the springs are too soft.
8. Stand the microscope in the middle of the top plate, fix the cables in both saddles, and put on the dust cover and the shield box.

Calculated, not tested: the frame and brackets carry the load many times over. If one spring fails, that corner should drop about 10 mm, and the tray should come to rest on the blocks tilted by about 3°. The stone could slide, so keep feet and fingers clear. If all four fail, the drop is about 5 mm.

## Stage 7: first atoms

1. Cut a tip from platinum-iridium wire: pull with pliers while cutting at an angle. The sharp end is the one that tore.
2. Peel the graphite with tape to get a fresh face. Do not touch it afterwards.
3. Bring the table by hand to about 1 mm. **Do not aim for less.** Approaching takes about 2,300 steps, or several minutes.
4. Run `python stm_app.py COM5` in `software/`, with your own port. Press Approach.
5. Wait an hour with the box closed. Calculated drift is about 130 nm for each °C, and could be double, so scan at night with the heating off.
6. Scan 100 nm first and find a flat area. Then scan 3 nm at 10 to 20 lines a second.
7. **How you know they are atoms:** the pattern on the right shows spacings near 0.213 nm in three directions, 60° apart. It must turn when you turn the scan or the sample, and grow when you scan a smaller width. Mains hum also makes neat stripes, but keeps the same frequency, not the same size.
8. Correct the XY calibration until the spacing reads 0.213 nm. Mine (32.8 nm/V) is read off one figure in a paper.

| Trouble | Likely cause |
|---|---|
| Approach never finds current | Slider stuck, `SIGN_Z` wrong, no bias on the sample |
| Current jumps between zero and maximum | Blunt or loose tip, dirty sample. Cut a new tip first |
| Regular ripple | Mains hum (check grounds) or vibration (check for a cable pulled tight) |
| Picture stretched or sheared | Drift. Wait longer, scan faster |
