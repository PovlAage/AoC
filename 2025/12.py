import collections
import queue
from dataclasses import dataclass, field
import functools
import itertools
from collections import defaultdict
from itertools import permutations, pairwise, count
from math import *
from time import time

import numpy as np
import re
from enum import StrEnum

day = int(__file__.rstrip('.py').split('/')[-1])
print("day", day)
start_time = time()

def verify(actual, expected):
    if actual == expected:
        print("OK", actual)
    else:
        print(f"FAIL {actual}!={expected}")

def read_input() -> str:
    return open(f'input/{day:02}').read().strip()

def read_input_lines() -> str:
    return open(f'input/{day:02}').read().strip().splitlines()

def parse_2_blocks(text: str):
    blocks = text.split('\n\n')
    return blocks[0].split('\n'), blocks[1].split('\n')

def parse_n_blocks(text: str):
    return text.split('\n\n')

ShapeLine = int
ShapeForm = tuple[ShapeLine, ShapeLine, ShapeLine]

def parse_shape_lines(shape_lines) -> ShapeForm:
    def parse_line(s) -> ShapeLine:
        if len(s) != 3:
            assert(len(s) == 3)
        bits = tuple(map(lambda c: c == '#',s))
        return bits[2] + 2*bits[1] + 4*bits[0]
    assert parse_line("##.") == 6
    return tuple(map(parse_line, shape_lines))
assert parse_shape_lines(["#..", "..#", "###"]) == (4, 1, 7)

def transformations(shape_grid):
    def flip_vert(sg):
        return tuple(reversed(sg))
    def rot(sg):
        def l2b(sl):
            return 1 if sl & 4 else 0, 1 if sl & 2 else 0, 1 if sl & 1 else 0
        assert l2b(3) == (0, 1, 1)
        assert l2b(6) == (1, 1, 0)
        def b2l(bl):
            return bl[2] + 2*bl[1] + 4 * bl[0]
        assert b2l((0, 1, 1)) == 3
        assert b2l((1, 1, 0)) == 6
        def r(bls):
            d = len(bls)
            assert(len(bls[0]) == d)
            return ((bls[2][0], bls[1][0], bls[0][0]),
                    (bls[2][1], bls[1][1], bls[0][1]),
                    (bls[2][2], bls[1][2], bls[0][2]))
        assert r(((1, 1, 0), (0, 0, 0), (0, 0, 0))) == ((0, 0, 1), (0, 0, 1), (0, 0, 0)), r(((1, 1, 0), (0, 0, 0), (0, 0, 0)))
        return tuple(map(b2l, r(tuple(map(l2b, sg)))))
    x = (1, 0, 0)
    assert rot(x) != x
    assert rot(rot(x)) != x
    assert rot(rot(rot(x))) != x
    assert rot(rot(rot(rot(x)))) == x

    even = [shape_grid, rot(shape_grid), rot(rot(shape_grid)), rot(rot(rot(shape_grid)))]
    odd = list(map(flip_vert, even))
    return set(even + odd)
assert transformations((0, 0, 0)) == {(0, 0, 0)}, transformations((0, 0, 0))
assert transformations((1, 0, 0)) == {(1, 0, 0), (4, 0, 0), (0, 0, 1), (0, 0, 4)}, transformations((1, 0, 0))
assert transformations((3, 0, 0)) == {(3, 0, 0), (0, 1, 1), (0, 0, 6), (4, 4, 0), (6, 0, 0), (1, 1, 0), (0, 0, 3), (0, 4, 4)}, transformations((3, 0, 0))

def parse_shape_block(block) -> tuple[int, int, set]:
    [num_line, *shape_lines] = block.splitlines()
    num = int(num_line[0])
    def line_area(l):
        return len([c for c in l if c == '#'])
    area = sum(map(line_area, shape_lines))
    return num, area, transformations(parse_shape_lines(shape_lines))
r = (parse_shape_block(("""
0:
.#.
.#.
.#.
""".strip())))
assert r == (0, 3, {(2, 2, 2), (0, 7, 0)}), r

def parse_problem_line(s) -> tuple[tuple[int, int], list[int]]:
    # 46x47: 56 62 53 42 59 62
    grid, blocks = s.split(': ')
    dims: tuple[int, int] = tuple(map(int, grid.split('x', maxsplit=1)))
    blocknums = list(map(int, blocks.split()))
    return dims, blocknums
assert parse_problem_line("46x47: 56 62 53 42 59 62") == ((46, 47), [56, 62, 53, 42, 59, 62])

Pos = tuple[int, int]


def place_shape_x(s: ShapeForm, x, xdim):
    if not (0 <= x <= xdim - 3):
        raise ValueError(f"Invalid x: {x} for xdim {xdim}")
    def shift_line(l):
        return l << xdim - x - 3
    return tuple(map(shift_line, s))
assert place_shape_x((1, 2, 0), 0, 3) == (1, 2, 0), place_shape_x((1, 2, 0), 0, 3)
assert place_shape_x((1, 2, 0), 0, 4) == (2, 4, 0)
assert place_shape_x((1, 2, 0), 1, 4) == (1, 2, 0)
assert place_shape_x((1, 2, 0), 0, 5) == (4, 8, 0)
assert place_shape_x((1, 2, 0), 1, 5) == (2, 4, 0)
assert place_shape_x((1, 2, 0), 2, 5) == (1, 2, 0)

class Grid:
    def __init__(self, dims):
        self.xdim, self.ydim = dims
        self.grid = tuple([0] * self.ydim)

    def can_place(self, shape: ShapeForm, pos: Pos):
        return self._calc_place(shape, pos) is not None

    def place(self, shape: ShapeForm, pos: Pos):
        shape_placed = self._calc_place(shape, pos)
        if shape_placed is None:
            raise ValueError(f"Invalid placement attempted")
        xpos, ypos = pos
        for y in range(3):
            self.grid[ypos + y] |= shape_placed[y]

    def _calc_place(self, shape: ShapeForm, pos: Pos):
        xpos, ypos = pos
        if not (0 <= xpos <= self.xdim - 3) and (0 <= ypos <= self.ydim - 3):
            raise ValueError(f"Invalid position: {pos} for grid {self.xdim, self.ydim}")
        shape_placed = place_shape_x(shape, xpos, self.xdim)
        def can_place_y(y):
            return self.grid[ypos + y] & shape_placed[y] == 0
        can_place = all(can_place_y(y) for y in range(3))
        if can_place:
            return shape_placed
        else:
            return None


@dataclass
class Problem:
    shape_forms: dict[int, list[ShapeForm]]
    shape_area: dict[int, int]
    dims: tuple[int, int]
    required_shapes: list[int]

def parse(input) -> list[Problem]:
    blocks = parse_n_blocks(input)
    shape_blocks = blocks[:-1]
    problem_block = blocks[-1]
    shapes = [parse_shape_block(sb) for sb in shape_blocks]
    shape_dict = {n: list(shape_forms) for n, _, shape_forms in shapes}
    return [Problem(
        shape_forms=shape_dict,
        shape_area={n: area for n, area, _ in shapes},
        dims=parse_problem_line(l)[0],
        required_shapes=parse_problem_line(l)[1])
        for l in problem_block.splitlines()
    ]

def one_from_each(d: dict[int, int]):
    keys = list(d.keys())
    def loop(n, acc):
        if n == len(keys):
            yield acc
            return
        k = keys[n]
        for j in range(d[k]):
            yield from loop(n + 1, acc + (j,))
    return loop(0, ())
assert list(one_from_each({1: 1})) == [(0,)], list(one_from_each({1: 1}))
assert list(one_from_each({1: 2})) == [(0,), (1,)]
assert list(one_from_each({1: 1, 3: 1})) == [(0, 0)]
assert list(one_from_each({1: 1, 3: 2})) == [(0, 0), (0, 1)]

def try_solve(problem: Problem):
    required_area = sum(c * problem.shape_area[k] for k, c in enumerate(problem.required_shapes))
    grid_area = problem.dims[0] * problem.dims[1]
    if required_area > grid_area:
        print(required_area / grid_area, "INFEASIBLE")
        return False
    else:
        print (required_area / grid_area)
        return True
    required_dict = {n: c for n, c in enumerate(problem.required_shapes) if c > 0}
#    possibilities_by_n = {n: list(itertools.combinations_with_replacement(range(len(problem.shape_forms[n])), c)) for n, c in required_dict.items()}
#    all_shape_possibilities = one_from_each({k: len(v) for k, v in possibilities_by_n.items()})
#    for p in all_shape_possibilities:
#        pass
        # represents one way of transforming each required shape, now we need to fit them

def a(input):
    problems = parse(input)
    return len([p for p in problems if try_solve(p)])

test_input = """
0:
###
##.
##.

1:
###
##.
.##

2:
.##
###
##.

3:
##.
###
##.

4:
###
#..
###

5:
###
.#.
###

4x4: 0 0 0 0 2 0
12x5: 1 0 1 0 2 2
12x5: 1 0 1 0 3 2
""".strip()

test_problems = parse(test_input)

#assert try_solve(test_problems[0]) == True
#assert try_solve(test_problems[1]) == True
#assert try_solve(test_problems[2]) == False

verify(a(read_input()), -1)

print(f"Elapsed: {time() - start_time:.3f}s")
