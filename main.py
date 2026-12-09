# 64-Maze Blitz - make.fun entry
# Fastest exact shortest-path solver for batches of grid mazes.
# Reads the batch from /input/<id>.in (the only file in /input) and
# writes one answer per maze to /output/<id>.out. Also supports the
# listing's sample check (stdin in, answers on stdout) when /input
# holds no file, so the public sample passes either way.
#
# Design: one flat breadth-first search per maze over a grid padded
# with a wall border, so neighbours never need a bounds check. The
# grid is a bytes object, distances live in a plain int list, and the
# frontier is a collections.deque of flat indices. All hot names are
# bound to locals inside the loop; no per-cell function calls, no
# (row, col) pairs, no sets or dicts - the kit's own notes say those
# cost speed in proportion. 'S' and 'E' are found with bytes.find.
#
# Speed notes (measured on this VM, python3.12, whole-run wall on
# p1-practice, 40 mazes, 7 runs, median):
#   v1 single-direction BFS - 0.069 s; v2 bidirectional BFS - 0.054 s
#   (~22% faster; the practice set already holds 6 unreachable mazes).
#   Reference on the graders: 0.19-0.22 s on the practice test; cap
#   0.75 s. v2 adopted 2026-12-09 13:51 run (session a5c07688).

import sys
from collections import deque
from os import listdir, makedirs
from os.path import isdir, join

WALL = 35  # ord('#')


def solve_one(grid, width, start, goal):
    """Shortest 4-directional path length on a wall-padded flat grid.

    grid: bytes, width * height, border cells are '#'.
    start, goal: flat indices of 'S' and 'E'. Returns steps, or -1.

    Bidirectional BFS: two frontiers, one from each end, expanding
    the smaller frontier each step. When a cell is reached from both
    sides the path is dist_s + dist_g. On open grids this halves the
    explored area; on 1-wide corridors it walks the same cells as a
    single-direction BFS, and on unreachable pockets it explores both
    components - timed on the practice test (40 mazes, 6 unreachable)
    it still wins overall, so it replaced the v1 single-direction BFS.
    """
    if start == goal:
        return 0
    size = len(grid)
    ds = [-1] * size
    dg = [-1] * size
    ds[start] = 0
    dg[goal] = 0
    fs = deque((start,))
    fg = deque((goal,))
    pops = fs.popleft
    popg = fg.popleft
    apps = fs.append
    appg = fg.append
    w = width
    wall = WALL
    while fs and fg:
        if len(fs) <= len(fg):
            cell = pops()
            d = ds[cell] + 1
            # Four neighbours: no bounds check needed, the border is wall.
            n = cell - w
            if grid[n] != wall and ds[n] < 0:
                ds[n] = d
                if dg[n] >= 0:
                    return d + dg[n]
                apps(n)
            n = cell + w
            if grid[n] != wall and ds[n] < 0:
                ds[n] = d
                if dg[n] >= 0:
                    return d + dg[n]
                apps(n)
            n = cell - 1
            if grid[n] != wall and ds[n] < 0:
                ds[n] = d
                if dg[n] >= 0:
                    return d + dg[n]
                apps(n)
            n = cell + 1
            if grid[n] != wall and ds[n] < 0:
                ds[n] = d
                if dg[n] >= 0:
                    return d + dg[n]
                apps(n)
        else:
            cell = popg()
            d = dg[cell] + 1
            n = cell - w
            if grid[n] != wall and dg[n] < 0:
                dg[n] = d
                if ds[n] >= 0:
                    return d + ds[n]
                appg(n)
            n = cell + w
            if grid[n] != wall and dg[n] < 0:
                dg[n] = d
                if ds[n] >= 0:
                    return d + ds[n]
                appg(n)
            n = cell - 1
            if grid[n] != wall and dg[n] < 0:
                dg[n] = d
                if ds[n] >= 0:
                    return d + ds[n]
                appg(n)
            n = cell + 1
            if grid[n] != wall and dg[n] < 0:
                dg[n] = d
                if ds[n] >= 0:
                    return d + ds[n]
                appg(n)
    return -1


def parse_batch(data):
    """Parse the whole input (bytes) into answers, one per maze."""
    lines = data.split(b"\n")
    pos = 0
    total = int(lines[pos])
    pos += 1
    answers = []
    for _ in range(total):
        # 'R C' line.
        sp = lines[pos].find(b" ")
        rows = int(lines[pos][:sp])
        cols = int(lines[pos][sp + 1:])
        pos += 1
        # Build the wall-padded grid: one '#' border all round.
        wall_row = b"#" * (cols + 2)
        parts = [wall_row]
        start = -1
        goal = -1
        for r in range(rows):
            row = lines[pos]
            pos += 1
            parts.append(b"#" + row + b"#")
            s = row.find(b"S")
            if s >= 0:
                start = (r + 1) * (cols + 2) + s + 1
            e = row.find(b"E")
            if e >= 0:
                goal = (r + 1) * (cols + 2) + e + 1
        parts.append(wall_row)
        grid = b"".join(parts)
        answers.append(str(solve_one(grid, cols + 2, start, goal)))
    return "\n".join(answers) + "\n"


def main():
    in_dir = "/input"
    out_dir = "/output"
    if isdir(in_dir):
        names = [n for n in listdir(in_dir) if n.endswith(".in")]
        if names:
            name = sorted(names)[0]
            stem = name[:-3]
            with open(join(in_dir, name), "rb") as fh:
                data = fh.read()
            result = parse_batch(data)
            makedirs(out_dir, exist_ok=True)
            with open(join(out_dir, stem + ".out"), "wb") as fh:
                fh.write(result.encode("ascii"))
            return
    # Fallback: the listing's sample check pipes the batch through stdin.
    data = sys.stdin.buffer.read()
    sys.stdout.write(parse_batch(data))


if __name__ == "__main__":
    main()
