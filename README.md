# Fastest Python 3.13 Maze Shortest-Path Solver

![make.fun competition](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)
![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/sudah-lah/maze-shortest-path/rank.svg)
![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/sudah-lah/maze-shortest-path/reward.svg)

Entry for the make.fun bounty
[Fastest Python 3.13 Maze Shortest-Path Solver](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447).

`main.py` reads the test file from `/input/<id>.in` (or
`$MAKEFUN_INPUT_DIR`), holding one or more grid mazes separated by one
empty line, and writes one answer per maze to `/output/<id>.out`: the
number of moves in a shortest path from `S` to `E`, or `-1` when `E`
cannot be reached.

How it stays fast:

- Each maze is translated in C to a byte grid (wall/newline -> 0, open
  -> 1) padded with a wall row above and below, so neighbour offsets
  are `+-1` and `+-stride` with no bounds checks, and the newline at
  each row end stops moves wrapping between rows.
- A short breadth-first probe runs outward from `E` first: if `E` sits
  in a small pocket, the probe reaches `S` or exhausts `E`'s component
  (answer `-1`) without scanning the whole grid.
- Otherwise a level-by-level BFS from `S` runs until it steps into the
  probed region; whole-level expansion makes that first contact
  exactly a shortest path.
- Adjacent `S`/`E` and wall-free grids are answered directly from the
  Manhattan distance.

Standard library only, no dependencies.
