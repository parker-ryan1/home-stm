# What stands between this and a molecular assembler

**No one can build a self-replicating molecular assembler today, and nothing in this folder is one.** `assembler/` holds scale display models, for looking at. They do nothing.

What this project gives you is the first real instrument on that road: a microscope meant to show single atoms on graphite.

| Step | State of the art, as far as I found | This project |
|---|---|---|
| See atoms | Routine since the 1980s, and possible at home | The goal of this build |
| Push single atoms about | Done in labs, usually in ultra-high vacuum near -269 °C | Out of reach: this works in room air |
| Remove or place chosen atoms on silicon | Done in vacuum labs, slowly | Out of reach |
| Tools that place carbon to build diamond | Studied by calculation (Freitas and Merkle) | Display model only. The dimer tool's cage is simplified, not copied from the paper |
| A stiff nanoscale robot arm | Designed on paper (Drexler, *Nanosystems*): about 100 nm long, some 4 million atoms | Display model only, from secondary sources |
| An arm that builds another arm | Never shown | None |

The missing pieces are a way to make the first arm, tools shown to work repeatedly by experiment, a supply of clean feedstock, error rates low enough for millions of steps, and control of all of it. I have not read *Nanosystems* or the Freitas and Merkle paper in full.

Next real steps after this microscope: map a surface's electronic behavior with current-voltage curves, then join a university lab or a surface-science group with a vacuum STM. That is where atoms get moved.
