"""Fastest Python maze shortest-path solver.

Reads the single test file from the input directory (MAKEFUN_INPUT_DIR,
default /input), which holds one or more mazes separated by one empty
line, and writes one answer per maze to the output directory
(MAKEFUN_OUTPUT_DIR, default /output): the number of moves in a shortest
path from S to E, or -1 when E cannot be reached.

Method, per maze:
  The maze bytes are translated to a byte grid (wall/newline -> 0,
  open -> 1) padded with a wall row above and below, so neighbour
  offsets are +-1 and +-stride with no bounds checks; the newline at
  each row end is itself a wall, which stops moves wrapping between
  rows. A short breadth-first probe runs outward from E first (marking
  its region 3): if E sits in a small pocket the probe either reaches
  S or exhausts E's component and answers -1 without scanning the
  whole grid. Otherwise a level-by-level BFS from S (visited marked 0)
  runs until it steps into the probed region; because the probe and
  the BFS expand whole levels, that first contact is exactly a
  shortest path, of length da + db.
"""

import os

# Translation table: '#' and '\n' become 0 (wall), everything else 1.
TABLE = bytes(0 if i in (10, 35) else 1 for i in range(256))

# Node budget for the probe outward from E. Local benchmarks put the
# sweet spot near 2500: large enough to exhaust a shut-in E's pocket,
# small enough that the wasted probe work stays near 1% on open grids.
PROBE_BUDGET = 2500


def solve(chunk):
    """Shortest S->E move count for one maze chunk, or -1."""
    stride = chunk.find(10)
    if stride < 0:
        stride = len(chunk)
    stride += 1
    s = chunk.find(83)  # 'S'
    e = chunk.find(69)  # 'E'

    # Direct answers: adjacent S/E is one move, and on a wall-free grid
    # the Manhattan distance is the shortest path. The wall scan is a
    # single C memchr, far cheaper than searching an open grid.
    s_row, s_col = divmod(s, stride)
    e_row, e_col = divmod(e, stride)
    manhattan = abs(s_row - e_row) + abs(s_col - e_col)
    if manhattan == 1:
        return 1
    if 35 not in chunk:  # no '#'
        return manhattan

    grid = bytearray(bytes(stride) + chunk.translate(TABLE) + bytes(stride))
    s += stride
    e += stride
    grid[s] = 2
    grid[e] = 3

    # Probe outward from E, one level at a time.
    frontier = [e]
    db = 0
    explored = 0
    while frontier and explored < PROBE_BUDGET:
        explored += len(frontier)
        db += 1
        nxt = []
        append = nxt.append
        for p in frontier:
            q = p + 1
            v = grid[q]
            if v == 1:
                grid[q] = 3
                append(q)
            elif v == 2:
                return db
            q = p - 1
            v = grid[q]
            if v == 1:
                grid[q] = 3
                append(q)
            elif v == 2:
                return db
            q = p + stride
            v = grid[q]
            if v == 1:
                grid[q] = 3
                append(q)
            elif v == 2:
                return db
            q = p - stride
            v = grid[q]
            if v == 1:
                grid[q] = 3
                append(q)
            elif v == 2:
                return db
        frontier = nxt
    if not frontier:
        return -1

    # Level-by-level BFS from S until it reaches the probed region.
    grid[s] = 0
    frontier = [s]
    nxt = []
    da = 0
    while frontier:
        da += 1
        append = nxt.append
        for p in frontier:
            q = p + 1
            v = grid[q]
            if v:
                if v == 1:
                    grid[q] = 0
                    append(q)
                else:
                    return da + db
            q = p - 1
            v = grid[q]
            if v:
                if v == 1:
                    grid[q] = 0
                    append(q)
                else:
                    return da + db
            q = p + stride
            v = grid[q]
            if v:
                if v == 1:
                    grid[q] = 0
                    append(q)
                else:
                    return da + db
            q = p - stride
            v = grid[q]
            if v:
                if v == 1:
                    grid[q] = 0
                    append(q)
                else:
                    return da + db
        frontier, nxt = nxt, frontier
        nxt.clear()
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        name = os.listdir(in_dir)[0]
    except (OSError, IndexError):
        import sys

        data = sys.stdin.buffer.read()
        answers = [str(solve(chunk)) for chunk in data.split(b"\n\n") if chunk]
        sys.stdout.write("\n".join(answers) + "\n")
        return
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(chunk)) for chunk in data.split(b"\n\n") if chunk]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
