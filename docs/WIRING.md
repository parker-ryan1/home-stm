# Wiring

Nothing here has been built. The firmware compiles and passes its simulator test, but has never run on hardware.
The circuit is on two boards, in `boards/`. Each has a `netlist.md` listing every connection.
Do the bench checks in [BUILD.md](BUILD.md) before a piezo is connected.

**Keep mains out of the electronics box.** Buy a finished, enclosed, certified linear supply with isolated +15 V, 0 V and -15 V outputs (0.3 A or more on each rail). Do not open it.

## Processor pins (ESP32-S3)

| Pin | Goes to |
|---|---|
| 12 | SCK of the ADC and all five DACs |
| 11 | MOSI (SDI) of the ADC and all five DACs |
| 13 | MISO, from the **ADC only**. Leave each DAC's SDO unconnected |
| 10 | ADC chip select |
| 4, 5, 6 | X, Y, Z DAC chip selects |
| 7 | Bias DAC chip select |
| 15 | Slider DAC chip select |
| 16 | STOP button, other side to ground |

The carrier board has 10 k pull-ups on all six chip selects, so nothing listens while the processor starts, and 33 Ω in series with each bus line. The bus runs at 20 MHz.
**Use the USB socket marked UART.** Plug USB in before you switch on the ±15 V supply, and switch that supply off first at the end.
The STOP button closes to ground. A broken wire would leave it dead, so test it at the start of each session. The switch on the ±15 V supply is the real emergency stop.

## Power

| Rail | From | Feeds |
|---|---|---|
| +15 V, -15 V | enclosed linear supply | DACs, op-amps, slider buffer, preamp |
| +5 V | small linear regulator from +15 V | ADC analog supply |
| 3.3 V | the ESP32-S3 board, on USB | digital side of the ADC and DACs |

The board has one unbroken ground layer. The ±15 V terminal (J3) reads +15 V, 0 V, -15 V, as printed. Each rail passes a resettable fuse and a diode meant to protect the board if the plug is reversed. My estimate is 45 mA from +15 V.
At 20 mA, a 5 V regulator fed from +15 V gives off 0.2 W. Do not feed the ESP32 board from it.

## Chips

| Job | Part | Setting used by the firmware |
|---|---|---|
| X, Y, Z, bias, slider | 5 × AD5761R | internal reference, ±10 V, SPI mode 1 |
| Current reading | 1 × ADS8685 | ±2.56 V range, SPI mode 0 |
| Mixing X, Y and Z | 2 × OPA4277 (quad), ±15 V | |
| Slider drive | BUF634A-type buffer | 10 Ω in series with the stack |
| Preamp | OPA627 or OPA828 type, 100 MΩ feedback | 0.1 V per nA |

I checked pins, supply limits and SPI modes against the makers' datasheets. The AD5761R holds its output at 0 V after power-up until the firmware sets it up. The page listing its control-register codes was missing from my copy, so those codes still come from Analog Devices' own driver.

## Scanner mixing

The buzzer disc's silver is cut into four quarters. Each gets Z plus or minus one side direction. The brass goes to 0 V.

1. Two op-amps invert X and Y (10 k in, 10 k feedback).
2. Four op-amps add two signals each (10 k from each input, 10 k feedback, 3.3 nF across the feedback, 100 Ω at the output).

| Quarter | Inputs | Output |
|---|---|---|
| +X | Z and X | -(Z + X) |
| -X | Z and inverted X | -(Z - X) |
| +Y | Z and Y | -(Z + Y) |
| -Y | Z and inverted Y | -(Z - Y) |

All four outputs are inverted. `SIGN_X`, `SIGN_Y` and `SIGN_Z` in `firmware/src/main.cpp` correct for that and for the disc's polarity. The bench checks find them.
The firmware keeps |Z| + max(|X|, |Y|) at or below 12 V, inside what the op-amps can deliver on ±15 V. Two of the eight op-amps are spare, and the board ties them off.
The 3.3 nF capacitors cut off at about 4.8 kHz, near the scanner's calculated 4.9 kHz resonance.

## Board connectors

| Carrier | Pins, in order | Goes to |
|---|---|---|
| J3 | +15 V, 0 V, -15 V | DIN power socket |
| J4, J5 | see `netlist.md` | BNC 1 (current signal), BNC 2 (bias) |
| J6 | +X, -X, +Y, -Y, 0 V, slider, 0 V, 0 V, 0 V | 9-way D |
| J7 | +15 V, 0 V, -15 V | 4-pin round socket |
| J8 | see `netlist.md` | STOP button |
| J9 | 0 V | ground stud of the box |

The preamp's five wire pads are printed -15, 0V, +15, SIG, 0V. **The order differs from J7, so follow the printing, not the position.**

## Signals between the box and the microscope

| Connector | Carries | Cable |
|---|---|---|
| BNC 1 | Preamp output to the ADC | thin coax |
| BNC 2 | Bias to the sample | thin coax |
| 9-way D | four quarters, scanner ground, slider drive and its return | thin loose wires, slider pair twisted together and kept off the coax |
| 4-pin | +15 V, 0 V, -15 V for the preamp | three thin wires |

- The bias pad is glass board, so the sample is insulated from the table. Check that with a meter: over 100 MΩ from the sample magnet to the base.
- The wire from the tip to the preamp input is the most sensitive in the machine. Keep it under 30 mm, in air, touching nothing. Clean the preamp board around it with alcohol.
- Ground the base, the shield box and the electronics box, all to the same point in the electronics box. The ground stud on the base is for this.
- Fix the cables at the saddle on the top plate **and** at the one on the frame. Leave a slack loop between them, or the cables carry vibration past the springs.
