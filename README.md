# Home-built scanning tunneling microscope

A microscope meant to show single atoms on graphite, and a display model of a molecular assembler. **The microscope is a design that has not been built. The assembler is a model to look at; nobody can build a working one ([why](docs/ASSEMBLER.md)).**

| Folder or file | What it is |
|---|---|
| `stm-complete.sc` | the whole microscope with every screw, bracket and the electronics box |
| `stm-assembly.sc`, `stm-core.sc` | the earlier versions, without screws |
| `claude3d/` | parts made in 3D Builds: screws, brackets, saddles, catch blocks, box. `source/` holds the design files and the scripts that wrote them |
| `boards/` | two circuit boards: files to order them, parts lists, connection lists |
| `machining/`, `printing/` | files to send out, and files for the resin printer |
| `firmware/`, `software/` | controller code, and the PC program with a simulator (`python stm_app.py sim`) |
| `assembler/` | display model files |
| `docs/` | [build guide](docs/BUILD.md), [wiring](docs/WIRING.md), [parts](docs/PARTS.md) |

The new parts in 3D Builds: https://claude.ai/artifact/H9GJq3zLVNcyTWGG3BsAfm

## Checked
- SolidCraft, complete assembly, 264 solids, with the real board layouts: all sound, no clashes. The 29 thread overlaps match the volume each screw should give. In an earlier run, three faults planted on purpose were all found.
- Sample travel at gaps 0, 3.5 and 7.5 mm, without the frame: no clashes.
- The table meets its new end stop between gaps 7.75 and 7.9 mm. The slider's travel ends at 8.0.
- Circuit boards: my own checker redrew the copper from the order files. No shorts, breaks or gaps under 0.15 mm, and it found faults I planted.
- The circuit, solved from the boards' connection lists with ideal amplifiers: all 21 voltages come out right.
- Chip pins and limits against the makers' datasheets, and the slider against IKO's catalog.
- Strength and spring failure, by hand calculation (`scripts/strength.py`).
- Control logic in the simulator: all tests pass. Firmware compiles.
- All 14 print files are closed and fit a Sonic Mega 8K V2.

## Not checked
- Nothing has run on hardware, and no board has been made.
- The boards have not been through a standard tool such as KiCad, or a noise or stability simulation. Upload the files to the maker's viewer and look before paying.
- The AD5761R's control-register codes, which come from the maker's driver.
- The piezo stack's data. No piece has been chosen or priced.
- The electronics box, its sockets and the frame brackets are typical sizes. Measure yours.
- The drive strip and magnet differ from the published design and are untested.
- Prices for machining, boards, frame, springs and the piezo stack.

Have someone qualified check the design before you build or use it.

## Rebuild (in `scripts/`)
`calc.py` sizes; `build.py` original parts; `drawings.py`; `assembler.py`; `verify.py` (5 minutes) imports `claude3d/` and checks everything; `check_stl.py`; `strength.py`. Boards (in `boards/tools/`): `boards.py`, `check.py carrier`, `check.py preamp`, `circuit_test.py`. Software test: `software/test_sim.py`.

## About this copy

The claude.ai design link above is private to the owner. Its files are in `claude3d/source/project/`. Results of the scripts (`scripts/out/`), test programs and backups are left out.

## Licence

No licence has been chosen yet. You can view this, but copying or reusing it needs the owner's permission.
