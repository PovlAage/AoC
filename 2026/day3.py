from collections import defaultdict
from pathlib import Path

with open(Path("input") / Path("03.txt")) as f:
    input = [l.strip() for l in f]

def p(grid, allow_rot=False, verbose=False):
    X, Y = len(grid[0]), len(grid)
    assert X == Y
    count = 0
    def is_valid(x, y):
        return 0 <= x <= X-1 and 0 <= y <= Y-1
    def is_set(x, y):
        return grid[y][x] == '#'
    for s in range(2, 2 * X):
        any_valid = False
        for kink in range(s-1 if allow_rot else 1):
            dx, dy = (s-kink-1), kink
            deltas = [(0, 0), (dx, dy), (dx - dy, dy + dx), (-dy, dx)]

            for ux in range(dy, X-dx):
                for uy in range(Y-dy):
                    if not is_set(ux, uy):
                        continue
                    if not ux + dx < X and 0 <= ux - dy:
                        continue
                    if not uy + dy < Y:
                        continue
                    corners = [(ux+ddx, uy+ddy) for (ddx, ddy) in deltas]
                    if all(is_valid(*p) for p in corners):
                        any_valid = True
                        if all(is_set(*p) for p in corners):
                            count += 1
        if not any_valid:
            break
#    print("count", count)
    return count

    
test1 = """
#...#
.....
.....
.....
#...#
""".strip().splitlines()
assert p(test1) == 1, p(test1)
assert p(test1, allow_rot=True) == 1
test2 = """
#..#
.##.
.##.
#..#
""".strip().splitlines()
#assert p(test2) == 2
test3 = """
.#...
....#
.....
#....
...#.
""".strip().splitlines()
assert p(test3, allow_rot=True) == 1

assert p(grid="""
#..#
.##.
.##.
#..#""".strip().splitlines()) == 2

assert p(grid="""
#.#.#
.....
#.#.#
.....
#.#.#""".strip().splitlines()) == 5

assert p(grid="""
###
###
###""".strip().splitlines()) == 5

assert p(grid="""
#####
#####
#####
#####
#####""".strip().splitlines()) == 30
assert p(input) == 349

assert p(grid="""
#.###
.##.#
##.##
.#.#.
.##.#""".strip().splitlines(), allow_rot=True) == 5

assert p(input, allow_rot=True) == 1862