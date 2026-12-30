# preamp: what connects to what

Made by `tools/boards.py`. Compare it with each chip's datasheet before ordering.

## By part

**U1** OPA828ID (SOIC8): or OPA627AU, same pins

1 not connected, 2 IN, 3 GND, 4 -V, 5 not connected, 6 OUT, 7 +V, 8 not connected

**J1** tip wire (WIRE): wire from the tip, under 30 mm

1 IN

**R1** 100M 1% (1206): 1206, thick film, low noise

1 OUT, 2 IN

**C1** 100n 50V (0805): X7R

1 GND, 2 -V

**C2** 10u 25V (1206): X5R

1 GND, 2 -V

**R2** 10R (0805): 1%

1 -15V, 2 -V

**C3** 100n 50V (0805): X7R

1 +V, 2 GND

**C4** 10u 25V (1206): X5R

1 +V, 2 GND

**R3** 10R (0805): 1%

1 +15V, 2 +V

**R4** 100R (0805): 1%

1 OUT, 2 SIG

**W1** wire -15 (WIRE): to the 4-pin plug

1 -15V

**W2** wire 0V (WIRE): to the 4-pin plug

1 GND

**W3** wire +15 (WIRE): to the 4-pin plug

1 +15V

**W4** wire SIG (WIRE): to the signal coax

1 SIG

**W5** wire 0V (WIRE): to the signal coax

1 GND

## By net

| Net | Pins |
|---|---|
| IN | U1.2, J1.1, R1.2 |
| GND | U1.3, C1.1, C2.1, C3.2, C4.2, W2.1, W5.1 |
| -V | U1.4, C1.2, C2.2, R2.2 |
| OUT | U1.6, R1.1, R4.1 |
| +V | U1.7, C3.1, C4.1, R3.2 |
| -15V | R2.1, W1.1 |
| +15V | R3.1, W3.1 |
| SIG | R4.2, W4.1 |
