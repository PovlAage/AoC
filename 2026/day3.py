from collections import defaultdict
from pathlib import Path

with open(Path("input") / Path("03.txt")) as f:
    input = [l.strip() for l in f]

def p(lines, allow_rot=False, verbose=False):
    X, Y = len(lines[0]), len(lines)
    assert X == Y
    flat = [1 if c == '#' else 0 for c in "".join(lines)]
    def i(x, y):
        if 0 <= x < X and 0 <= y < Y:
            return y * X + x
        return -1
    count = 0
    for s in range(2, 2 * X):
        #print("s", s)
        any_valid = False
        for kink in range(s-1 if allow_rot else 1):
            #print("kink", kink)
            dx, dy = (s-kink-1), kink
            deltas = ((0, 0), (dx, dy), (dx - dy, dy + dx), (-dy, dx))

            for ux in range(dy, X-dx):
                for uy in range(Y-dy):
                    #print("ux, uy", ux, uy)
                    if not ux + dx < X and 0 <= ux - dy:
                        continue
                    if not uy + dy < Y:
                        continue
                    corners = ((ux+ddx, uy+ddy) for (ddx, ddy) in deltas)
                    #print(corners)
                    indices = [i(*p) for p in corners]
                    if all(i >= 0 for i in indices):
                        any_valid = True
                        if all(flat[i] for i in indices):
                            count += 1
                            #print("match")
                            #print(corners)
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
assert p(test1) == 1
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

assert p(lines="""
#..#
.##.
.##.
#..#""".strip().splitlines()) == 2

assert p(lines="""
#.#.#
.....
#.#.#
.....
#.#.#""".strip().splitlines()) == 5

assert p(lines="""
###
###
###""".strip().splitlines()) == 5

assert p(lines="""
#####
#####
#####
#####
#####""".strip().splitlines()) == 30
assert p(input) == 349

assert p(lines="""
#.###
.##.#
##.##
.#.#.
.##.#""".strip().splitlines(), allow_rot=True) == 5

assert p(input, allow_rot=True) == 1862