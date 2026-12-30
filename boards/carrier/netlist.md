# carrier: what connects to what

Made by `tools/boards.py`. Compare it with each chip's datasheet before ordering.

## By part

**J1** ESP32-S3-DevKitC-1 left row (HDR22): 22-way 2.54 mm socket

1 +3V3, 2 +3V3, 3 not connected, 4 CS_X, 5 CS_Y, 6 CS_Z, 7 CS_BIAS, 8 CS_SLD, 9 STOP, 10 not connected, 11 not connected, 12 not connected, 13 not connected, 14 not connected, 15 not connected, 16 CS_ADC, 17 MOSI_E, 18 SCK_E, 19 MISO, 20 not connected, 21 not connected, 22 GND

**J2** ESP32-S3-DevKitC-1 right row (HDR22): 22-way 2.54 mm socket

1 GND, 2 not connected, 3 not connected, 4 not connected, 5 not connected, 6 not connected, 7 not connected, 8 not connected, 9 not connected, 10 not connected, 11 not connected, 12 not connected, 13 not connected, 14 not connected, 15 not connected, 16 not connected, 17 not connected, 18 not connected, 19 not connected, 20 not connected, 21 GND, 22 GND

**R1** 33R (0805): 1%

1 SCK_E, 2 SCK

**R2** 33R (0805): 1%

1 MOSI_E, 2 MOSI

**U1** AD5761RBRUZ (TSSOP16): BIAS output, internal reference

1 not connected, 2 +3V3, 3 +3V3, 4 REF_BIAS, 5 GND, 6 -15V, 7 DAC_BIAS, 8 +15V, 9 not connected, 10 not connected, 11 GND, 12 MOSI, 13 CS_BIAS, 14 SCK, 15 +3V3, 16 GND

**C50** 100n 50V (0805): X7R

1 +15V, 2 GND

**C51** 100n 50V (0805): X7R

1 -15V, 2 GND

**C52** 10n 50V (0805): C0G or X7R

1 REF_BIAS, 2 GND

**C53** 100n 50V (0805): X7R

1 +3V3, 2 GND

**R10** 10k (0805): 1%

1 +3V3, 2 CS_BIAS

**U2** AD5761RBRUZ (TSSOP16): X output, internal reference

1 not connected, 2 +3V3, 3 +3V3, 4 REF_X, 5 GND, 6 -15V, 7 DAC_X, 8 +15V, 9 not connected, 10 not connected, 11 GND, 12 MOSI, 13 CS_X, 14 SCK, 15 +3V3, 16 GND

**C55** 100n 50V (0805): X7R

1 +15V, 2 GND

**C56** 100n 50V (0805): X7R

1 -15V, 2 GND

**C57** 10n 50V (0805): C0G or X7R

1 REF_X, 2 GND

**C58** 100n 50V (0805): X7R

1 +3V3, 2 GND

**R11** 10k (0805): 1%

1 +3V3, 2 CS_X

**U3** AD5761RBRUZ (TSSOP16): Y output, internal reference

1 not connected, 2 +3V3, 3 +3V3, 4 REF_Y, 5 GND, 6 -15V, 7 DAC_Y, 8 +15V, 9 not connected, 10 not connected, 11 GND, 12 MOSI, 13 CS_Y, 14 SCK, 15 +3V3, 16 GND

**C60** 100n 50V (0805): X7R

1 +15V, 2 GND

**C61** 100n 50V (0805): X7R

1 -15V, 2 GND

**C62** 10n 50V (0805): C0G or X7R

1 REF_Y, 2 GND

**C63** 100n 50V (0805): X7R

1 +3V3, 2 GND

**R12** 10k (0805): 1%

1 +3V3, 2 CS_Y

**U4** AD5761RBRUZ (TSSOP16): Z output, internal reference

1 not connected, 2 +3V3, 3 +3V3, 4 REF_Z, 5 GND, 6 -15V, 7 DAC_Z, 8 +15V, 9 not connected, 10 not connected, 11 GND, 12 MOSI, 13 CS_Z, 14 SCK, 15 +3V3, 16 GND

**C65** 100n 50V (0805): X7R

1 +15V, 2 GND

**C66** 100n 50V (0805): X7R

1 -15V, 2 GND

**C67** 10n 50V (0805): C0G or X7R

1 REF_Z, 2 GND

**C68** 100n 50V (0805): X7R

1 +3V3, 2 GND

**R13** 10k (0805): 1%

1 +3V3, 2 CS_Z

**U5** AD5761RBRUZ (TSSOP16): SLD output, internal reference

1 not connected, 2 +3V3, 3 +3V3, 4 REF_SLD, 5 GND, 6 -15V, 7 DAC_SLD, 8 +15V, 9 not connected, 10 not connected, 11 GND, 12 MOSI, 13 CS_SLD, 14 SCK, 15 +3V3, 16 GND

**C70** 100n 50V (0805): X7R

1 +15V, 2 GND

**C71** 100n 50V (0805): X7R

1 -15V, 2 GND

**C72** 10n 50V (0805): C0G or X7R

1 REF_SLD, 2 GND

**C73** 100n 50V (0805): X7R

1 +3V3, 2 GND

**R14** 10k (0805): 1%

1 +3V3, 2 CS_SLD

**U6** ADS8685IPWR (TSSOP16): tunnel current, +-2.56 V

1 GND, 2 +5V, 3 GND, 4 REFIO, 5 GND, 6 REFCAP, 7 AIN, 8 GND, 9 RST_ADC, 10 MOSI, 11 CS_ADC, 12 SCK, 13 MISO_A, 14 not connected, 15 not connected, 16 +3V3

**C1** 1u 25V (0805): X7R

1 GND, 2 +5V

**C2** 10u 10V (0805): X5R

1 +5V, 2 GND

**C3** 4.7u 10V (0805): X5R

1 GND, 2 REFIO

**C4** 1u 25V (0805): X7R

1 GND, 2 REFCAP

**C5** 10u 10V (0805): X5R

1 REFCAP, 2 GND

**C6** 4.7n 50V C0G (0805): low-pass with R3

1 GND, 2 AIN

**R3** 1k (0805): 0.1%

1 SIG, 2 AIN

**C7** 1u 25V (0805): X7R

1 +3V3, 2 GND

**C8** 10u 10V (0805): X5R

1 +3V3, 2 GND

**R4** 33R (0805): 1%

1 MISO, 2 MISO_A

**R5** 10k (0805): 1%

1 +3V3, 2 CS_ADC

**R6** 10k (0805): 1%

1 +3V3, 2 RST_ADC

**U7** MC78L05ABDG (SOIC8): 5 V, 100 mA linear regulator, SOIC-8

1 +5V, 2 GND, 3 GND, 4 not connected, 5 not connected, 6 GND, 7 GND, 8 +15V

**C30** 1u 25V (0805): X7R

1 +15V, 2 GND

**C31** 10u 10V (0805): X5R

1 GND, 2 +5V

**U8** OPA4277UA (SOIC14): X and Y inverters, two spare

1 X_INV, 2 XN, 3 GND, 4 +15V, 5 GND, 6 YN, 7 Y_INV, 8 SP1, 9 SP1, 10 GND, 11 -15V, 12 GND, 13 SP2, 14 SP2

**R20** 10k 0.1% (0805): 0.1%, 25 ppm

1 DAC_X, 2 XN

**R21** 10k 0.1% (0805): 0.1%, 25 ppm

1 X_INV, 2 XN

**C32** 100n 50V (0805): X7R

1 GND, 2 +15V

**R22** 10k 0.1% (0805): 0.1%, 25 ppm

1 DAC_Y, 2 YN

**R23** 10k 0.1% (0805): 0.1%, 25 ppm

1 Y_INV, 2 YN

**C33** 100n 50V (0805): X7R

1 -15V, 2 GND

**U9** OPA4277UA (SOIC14): four mixers

1 Q1, 2 S1, 3 GND, 4 +15V, 5 GND, 6 S2, 7 Q2, 8 Q3, 9 S3, 10 GND, 11 -15V, 12 GND, 13 S4, 14 Q4

**R24** 10k 0.1% (0805): 0.1%, 25 ppm

1 DAC_Z, 2 S1

**R25** 10k 0.1% (0805): 0.1%, 25 ppm

1 DAC_X, 2 S1

**R26** 10k 0.1% (0805): 0.1%, 25 ppm

1 Q1, 2 S1

**C34** 3.3n 50V C0G (0805): 5%

1 Q1, 2 S1

**R27** 10k 0.1% (0805): 0.1%, 25 ppm

1 DAC_Z, 2 S2

**R28** 10k 0.1% (0805): 0.1%, 25 ppm

1 X_INV, 2 S2

**R29** 10k 0.1% (0805): 0.1%, 25 ppm

1 Q2, 2 S2

**C35** 3.3n 50V C0G (0805): 5%

1 Q2, 2 S2

**R30** 10k 0.1% (0805): 0.1%, 25 ppm

1 DAC_Z, 2 S3

**R31** 10k 0.1% (0805): 0.1%, 25 ppm

1 DAC_Y, 2 S3

**R32** 10k 0.1% (0805): 0.1%, 25 ppm

1 Q3, 2 S3

**C36** 3.3n 50V C0G (0805): 5%

1 Q3, 2 S3

**R33** 10k 0.1% (0805): 0.1%, 25 ppm

1 DAC_Z, 2 S4

**R34** 10k 0.1% (0805): 0.1%, 25 ppm

1 Y_INV, 2 S4

**R35** 10k 0.1% (0805): 0.1%, 25 ppm

1 Q4, 2 S4

**C37** 3.3n 50V C0G (0805): 5%

1 Q4, 2 S4

**C38** 100n 50V (0805): X7R

1 GND, 2 +15V

**C39** 100n 50V (0805): X7R

1 -15V, 2 GND

**R36** 100R (0805): 1%

1 Q1, 2 QUAD1

**R37** 100R (0805): 1%

1 Q2, 2 QUAD2

**R38** 100R (0805): 1%

1 Q3, 2 QUAD3

**R39** 100R (0805): 1%

1 Q4, 2 QUAD4

**U10** BUF634AIDR (SOIC8): slider driver; BW pin left open: low-current mode

1 not connected, 2 not connected, 3 DAC_SLD, 4 -15V, 5 not connected, 6 SLD_B, 7 +15V, 8 not connected

**C40** 100n 50V (0805): X7R

1 GND, 2 -15V

**C41** 10u 25V (1206): X5R

1 GND, 2 -15V

**C42** 100n 50V (0805): X7R

1 +15V, 2 GND

**C43** 10u 25V (1206): X5R

1 +15V, 2 GND

**R40** 10R 1/4W (1206): 1%, 1206

1 SLD_B, 2 SLD_OUT

**R41** 1k (0805): 1%

1 BIAS_OUT, 2 DAC_BIAS

**C44** 10n 50V (0805): C0G

1 BIAS_OUT, 2 GND

**J3** screw terminal 5.08 (TERM3): +15 V, 0 V, -15 V in

1 P_IN, 2 GND, 3 N_IN

**F1** 0.2 A hold, 30 V (1812): resettable fuse

1 P_IN, 2 P_F

**F2** 0.2 A hold, 30 V (1812): resettable fuse

1 N_IN, 2 N_F

**D1** SS14 (SMA): pin 1 = cathode band

1 +15V, 2 P_F

**D2** SS14 (SMA): pin 1 = cathode band

1 N_F, 2 -15V

**C45** 10u 25V (1206): X5R

1 +15V, 2 GND

**C46** 10u 25V (1206): X5R

1 -15V, 2 GND

**J4** pins to BNC 1 (HDR2): tunnel signal in

1 SIG, 2 GND

**J5** pins to BNC 2 (HDR2): bias out

1 BIAS_OUT, 2 GND

**J6** pins to 9-way D (HDR9): scanner and slider

1 QUAD1, 2 QUAD2, 3 QUAD3, 4 QUAD4, 5 GND, 6 SLD_OUT, 7 GND, 8 GND, 9 GND

**J7** pins to preamp socket (HDR3): preamp power

1 +15V, 2 GND, 3 -15V

**J8** pins to STOP (HDR2)

1 STOP, 2 GND

**J9** chassis tag (HDR1): to the box's ground stud

1 GND

**R42** 10k (0805): 1%

1 +3V3, 2 STOP

**C47** 100n 50V (0805): X7R

1 STOP, 2 GND

## By net

| Net | Pins |
|---|---|
| +3V3 | J1.1, J1.2, U1.2, U1.3, U1.15, C53.1, R10.1, U2.2, U2.3, U2.15, C58.1, R11.1, U3.2, U3.3, U3.15, C63.1, R12.1, U4.2, U4.3, U4.15, C68.1, R13.1, U5.2, U5.3, U5.15, C73.1, R14.1, U6.16, C7.1, C8.1, R5.1, R6.1, R42.1 |
| CS_X | J1.4, U2.13, R11.2 |
| CS_Y | J1.5, U3.13, R12.2 |
| CS_Z | J1.6, U4.13, R13.2 |
| CS_BIAS | J1.7, U1.13, R10.2 |
| CS_SLD | J1.8, U5.13, R14.2 |
| STOP | J1.9, J8.1, R42.2, C47.1 |
| CS_ADC | J1.16, U6.11, R5.2 |
| MOSI_E | J1.17, R2.1 |
| SCK_E | J1.18, R1.1 |
| MISO | J1.19, R4.1 |
| GND | J1.22, J2.1, J2.21, J2.22, U1.5, U1.11, U1.16, C50.2, C51.2, C52.2, C53.2, U2.5, U2.11, U2.16, C55.2, C56.2, C57.2, C58.2, U3.5, U3.11, U3.16, C60.2, C61.2, C62.2, C63.2, U4.5, U4.11, U4.16, C65.2, C66.2, C67.2, C68.2, U5.5, U5.11, U5.16, C70.2, C71.2, C72.2, C73.2, U6.1, U6.3, U6.5, U6.8, C1.1, C2.2, C3.1, C4.1, C5.2, C6.1, C7.2, C8.2, U7.2, U7.3, U7.6, U7.7, C30.2, C31.1, U8.3, U8.5, U8.10, U8.12, C32.1, C33.2, U9.3, U9.5, U9.10, U9.12, C38.1, C39.2, C40.1, C41.1, C42.2, C43.2, C44.2, J3.2, C45.2, C46.2, J4.2, J5.2, J6.5, J6.7, J6.8, J6.9, J7.2, J8.2, J9.1, C47.2 |
| SCK | R1.2, U1.14, U2.14, U3.14, U4.14, U5.14, U6.12 |
| MOSI | R2.2, U1.12, U2.12, U3.12, U4.12, U5.12, U6.10 |
| REF_BIAS | U1.4, C52.1 |
| -15V | U1.6, C51.1, U2.6, C56.1, U3.6, C61.1, U4.6, C66.1, U5.6, C71.1, U8.11, C33.1, U9.11, C39.1, U10.4, C40.2, C41.2, D2.2, C46.1, J7.3 |
| DAC_BIAS | U1.7, R41.2 |
| +15V | U1.8, C50.1, U2.8, C55.1, U3.8, C60.1, U4.8, C65.1, U5.8, C70.1, U7.8, C30.1, U8.4, C32.2, U9.4, C38.2, U10.7, C42.1, C43.1, D1.1, C45.1, J7.1 |
| REF_X | U2.4, C57.1 |
| DAC_X | U2.7, R20.1, R25.1 |
| REF_Y | U3.4, C62.1 |
| DAC_Y | U3.7, R22.1, R31.1 |
| REF_Z | U4.4, C67.1 |
| DAC_Z | U4.7, R24.1, R27.1, R30.1, R33.1 |
| REF_SLD | U5.4, C72.1 |
| DAC_SLD | U5.7, U10.3 |
| +5V | U6.2, C1.2, C2.1, U7.1, C31.2 |
| REFIO | U6.4, C3.2 |
| REFCAP | U6.6, C4.2, C5.1 |
| AIN | U6.7, C6.2, R3.2 |
| RST_ADC | U6.9, R6.2 |
| MISO_A | U6.13, R4.2 |
| SIG | R3.1, J4.1 |
| X_INV | U8.1, R21.1, R28.1 |
| XN | U8.2, R20.2, R21.2 |
| YN | U8.6, R22.2, R23.2 |
| Y_INV | U8.7, R23.1, R34.1 |
| SP1 | U8.8, U8.9 |
| SP2 | U8.13, U8.14 |
| Q1 | U9.1, R26.1, C34.1, R36.1 |
| S1 | U9.2, R24.2, R25.2, R26.2, C34.2 |
| S2 | U9.6, R27.2, R28.2, R29.2, C35.2 |
| Q2 | U9.7, R29.1, C35.1, R37.1 |
| Q3 | U9.8, R32.1, C36.1, R38.1 |
| S3 | U9.9, R30.2, R31.2, R32.2, C36.2 |
| S4 | U9.13, R33.2, R34.2, R35.2, C37.2 |
| Q4 | U9.14, R35.1, C37.1, R39.1 |
| QUAD1 | R36.2, J6.1 |
| QUAD2 | R37.2, J6.2 |
| QUAD3 | R38.2, J6.3 |
| QUAD4 | R39.2, J6.4 |
| SLD_B | U10.6, R40.1 |
| SLD_OUT | R40.2, J6.6 |
| BIAS_OUT | R41.1, C44.1, J5.1 |
| P_IN | J3.1, F1.1 |
| N_IN | J3.3, F2.1 |
| P_F | F1.2, D1.2 |
| N_F | F2.2, D2.1 |
