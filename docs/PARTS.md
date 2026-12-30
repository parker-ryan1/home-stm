# Parts list

**Expect well over $1,000.** My earlier guess of $600 to $1,100 was too low. The items priced below come to about $780 to $1,000 before machining, frame, springs, circuit boards, piezo stack and box.
Prices are from web listings seen in December 2026, some of them cached. Check each one before you buy.

| Item | Price seen |
|---|---|
| Enclosed dual ±15 V linear supply (Acopian) | $325 to $425 |
| Platinum-iridium wire, 0.25 mm (Fisher) | $188 to $246. Phywe sells a 30 cm piece for STM tips, price not shown |
| 5 × AD5761RBRUZ | about $81 |
| HOPG graphite, 10 × 10 mm, ZYH grade | $77 to $123 (ZYB: $114 to $272) |
| BSP715SL slider (eBay) | $61 to $78 |
| ESP32-S3-DevKitC-1 | about $32 |
| OPA828ID, ADS8685IPWR, BUF634AIDR | about $9, $7 and $4 |

The supply is the biggest single cost. A cheaper one must still be enclosed, certified, regulated and isolated. Plug-in transformers such as the Triad WDU15 are unregulated and will not do.

Buy in this order. If an early group disappoints, stop there.

## 1. Microscope

| Qty | Item | Notes |
|---|---|---|
| 1 each | Base, scanner block, preamp lid, scanner carrier, sample table | aluminum, files in `machining/` |
| 1 | IKO BSP715SL ball slide, 7 × 4 × 15 mm, 9 mm travel | IKO's catalog: M2 holes 5 mm apart, thread 1 mm deep in the moving part and 2 mm in the rail. **Buy this first and measure it:** copies may differ |
| 1 | Piezo stack, 1.65 × 1.65 × 5 mm | |
| 5 | 7BB-12-9 piezo buzzer, 12 mm | you will spoil some. One supplier lists it as discontinued; any 12 mm disc with a 9 mm ceramic should do, but its movement will differ |
| 300 mm | Platinum-iridium wire, 0.25 to 0.3 mm (80/20 or 90/10) | tips |
| 1 | HOPG graphite, 10 × 10 mm, grade ZYB or ZYH | the test sample |
| 2 | Block magnet 10 × 10 × 2 mm | sample holder |
| 1 | Disc magnet 3 × 2 mm | slider drive |
| 1 | Hardened steel or tungsten-carbide strip, 15 × 2.5 × 0.5 mm | drive surface. Must attract a magnet |
| 1 | Glass-board washer 5 × 0.8 mm, and a 0.35 mm bore gold socket pin | tip holder |
| 1 set | Printed jigs, dust cover, terminal spacers, cable saddles | `printing/`, about 65 ml of resin |

## 2. Electronics

| Qty | Item |
|---|---|
| 1 | Carrier board, 160 × 88 × 1.6 mm, 4 layers: `boards/carrier/carrier-gerbers.zip` |
| 1 | Preamp board, 28 × 17 × 1.0 mm, 4 layers: `boards/preamp/preamp-gerbers.zip` |
| | Every part on them: `boards/carrier/parts.csv` and `boards/preamp/parts.csv` |
| 1 | ESP32-S3-DevKitC-1, version 1.1. Other boards have different pins or widths |
| 1 | **Enclosed, certified, regulated ±15 V linear supply, 0.3 A or more** |
| 1 | Diecast aluminum box, 188 × 120 × 56 mm. Measure it before drilling |
| 2 / 1 / 1 / 1 | BNC sockets / 9-way D-sub / 4-pin round socket / DIN power socket |
| 1 | Push button, normally open |
| 3 m | Thin coax, about 3 mm or less |
| 1 each | 50 MΩ and 2 MΩ resistors, for the bench checks |

Buy the OPA4277 from Texas Instruments' own dealers: the cheap one I found is a copy. The converters have pins 0.65 mm apart. If you have not soldered that before, let the board maker fit them, using `placement.csv`.

## 3. Frame and isolation

| Qty | Item |
|---|---|
| 10 | 30 × 30 slot-8 aluminum profile, 400 mm |
| 4 | Same, 385 mm |
| 24 | 28 mm corner bracket |
| 48 | M6 × 12 screw and M6 slot-8 nut |
| 4 | Extension spring, 16 mm outside, about 0.41 N/mm, rated to stretch 120 mm or more |
| 4 | Slack steel safety wire with ends, rated 20 kg or more |
| 4 | M6 eyebolt and nut, and 4 spring hooks for the slot |
| 1 | Paving stone, 240 × 240 × 60 mm |
| 1 | Plywood tray 300 × 300 × 12 mm |
| 3 | Aluminum plate 200 × 200 × 10 mm (one with two M3 tapped holes) |
| 12 | Viton cylinder, 10 mm across, 5 mm high |
| 4 | Catch block, 18 mm plywood, with a 5 mm rubber pad |
| 1 | Steel or aluminum shield box, 120 × 120 × 90 mm, open below |

## Small screws (steel, socket head)

| Qty | Screw | Where |
|---|---|---|
| 4 | M3 × 8 | base to scanner block, from below |
| 2 | M2 × 4, each with a small 4.5 mm washer | base to slider. **No longer than 4 mm:** the gap to the moving part is only 0.3 mm |
| 2 | M2 × 3 | table to slider. **No longer.** Only 1 mm of thread. IKO's limit is 0.065 N·m, about finger-tight with a short key |
| 4 | M2 × 5 | preamp board |
| 8 | M2 × 6 | scanner carrier, preamp lid |
| 2 | M2 × 8 | terminal board |
| 1 | M2 × 4 | ground stud |
| 4 | M3 × 12, two with slot-8 nuts | cable saddles |
| 4 / 4 / 4 / 2 | M3 × 12 / × 6 / × 5 / × 10 | electronics box: lid / standoffs below / board / power socket |
| 4 | M3 standoff | under the circuit board |
