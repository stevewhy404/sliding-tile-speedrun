[![make.fun · u-anhtan7d123-sliding-tile-speedrun-ea9797c2](https://make.fun/badge/u-anhtan7d123-sliding-tile-speedrun-ea9797c2.svg)](https://make.fun/bounty/u-anhtan7d123-sliding-tile-speedrun-ea9797c2?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-sliding-tile-speedrun-ea9797c2)
[![rank](https://make.fun/badge/u-anhtan7d123-sliding-tile-speedrun-ea9797c2/stevewhy404/sliding-tile-speedrun/rank.svg)](https://make.fun/bounty/u-anhtan7d123-sliding-tile-speedrun-ea9797c2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-sliding-tile-speedrun-ea9797c2)
[![reward](https://make.fun/badge/u-anhtan7d123-sliding-tile-speedrun-ea9797c2/stevewhy404/sliding-tile-speedrun/reward.svg)](https://make.fun/bounty/u-anhtan7d123-sliding-tile-speedrun-ea9797c2?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-sliding-tile-speedrun-ea9797c2)

# Sliding Tile Speedrun

`main.py` (Python 3.13, standard library only) reads the single test file in `/input/<id>.in` — `T` (1 to 256), then `T` boards of four lines of four integers, a permutation of 0 through 15 with 0 as the blank — and writes one integer per board to `/output/<id>.out`: the exact minimum number of blank moves to the goal (1 through 15 in row-major order, then the blank). Input/output directories can be overridden with `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`. Every board is at most 16 moves from the goal.

The solver is a meet in the middle tuned to that bound. It breadth-first searches outward from the goal to a depth chosen by batch size (11 for a 256-board batch, shallower for small batches where building the table would dominate), giving every board within that depth its exact answer by lookup. For a board outside the table, the blank's colour fixes the parity of its answer, so only the same-parity depths below the maximum (16 even, 15 odd) need testing: the board is at one of those depths exactly when a board that many moves closer to the goal sits in the table, and if no tested depth reaches the table the answer is the maximum itself. At depth 11 that means an even board checks its 1-move neighbours (depth 12) and then its 3-move neighbourhood (14, else 16), while an odd board checks its 2-move neighbourhood (13, else 15) — no heuristic search, and boards whose Manhattan estimate falls far short of their true depth cost the same as any others. Boards are packed four bits per tile into one integer with the blank nibble zero, so a move is two XORs, and input tokens pack through a per-cell contribution table with one C-level `map`/`sum` per board.

Verified against both public examples (the brief's two boards and the 256-board practice file, byte-identical answers) and exhaustively against a complete breadth-first search: all 241,707 boards within 16 moves of the goal get their exact depth, for every table depth the program can pick (7 through 11). A 256-board practice run takes about 40 ms wall locally including interpreter start, well inside the 1.5 s cap.

## Run it

```sh
mkdir -p /tmp/in /tmp/out
printf '2\n1 2 3 4\n5 6 7 8\n9 10 11 12\n13 14 15 0\n1 2 3 4\n5 6 7 8\n9 10 11 12\n13 0 14 15\n' > /tmp/in/ex1-brief.in
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
cat /tmp/out/ex1-brief.out
```
