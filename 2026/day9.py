from sympy.physics.units import dm
import math
import queue
import re
import sys
from collections import defaultdict
from itertools import permutations
from math import perm
from pathlib import Path

import numpy as np

with open(Path("2026") / Path("input") / Path("09.txt")) as f:
    input_lines = f.readlines()

UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)
directions = [UP, DOWN, LEFT, RIGHT]

tile_defs = {
    "|": [UP, DOWN],
    "-": [LEFT, RIGHT],
    "F": [DOWN, RIGHT],
    "7": [DOWN, LEFT],
    "L": [UP, RIGHT],
    "J": [UP, LEFT],
}

tile_times = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

def pos_factor(m, n):
    return 1 + m + n*1000

assert 1 == pos_factor(0, 0), pos_factor(0, 0)
assert 2026 == pos_factor(25, 2), pos_factor(25, 3)

class Board:
    def __init__(self, board):
        self.board = [l.copy() for l in board]
        self.M, self.N = len(board), len(board[0])
        size = self.M * self.N
        if size > 1000:
            sys.setrecursionlimit(size)
        print("board", self.M*self.N)
        self.changed = False
        self.coords = [(m, n) for m in range(self.M) for n in range(self.N)]

    def clone(self):
        return Board(self.board)

    def count_char(self, c):
        count = 0
        for l in self.board:
            for cc in l:
                if cc == c:
                    count += 1
        return count

    def count_damaged(self):
        return self.count_char(".")

    def match_exact(self, m, n):
        for k, v in tile_defs.items():
            if all(self.is_tile(m, n, dm=dm, dn=dn, allow_damaged=False) for (dm, dn) in v):
                return k

    def match_wildcard_unique(self, m, n):
        # allow wildcard matches and see if we get unique?
        compatible = None
        for k, v in tile_defs.items():
            if all(self.is_tile(m, n, dm=dm, dn=dn, allow_damaged=True) for (dm, dn) in v):
                if compatible is None:
                    compatible = k
                else:
                    return None
        return compatible

    def get_repair_matches(self, m, n):
        # all wildcard matches
        if m == 1 and n == 1:
            pass
        compatible = []
        for k, v in tile_defs.items():
            is_ok = True
            for d in directions:
                dm, dn = d
                if d in v and not self.is_tile(m, n, dm=dm, dn=dn, allow_damaged=True):
                    is_ok = False
                    break
                if d not in v and self.is_tile(m, n, dm=dm, dn=dn, allow_damaged=False):
                    is_ok = False
                    break
            if is_ok:
                compatible.append(k)
        return compatible

    def traverse(self, m, n):
        dm, dn = tile_defs[self.read(m, n)][0]
        loop_len = 1
        m0, n0 = m, n

        while True:
            m += dm
            n += dn
            if m == m0 and n == n0:
                return loop_len
            if self.read(m, n) not in tile_defs:
                return -1
            neighbours = tile_defs[self.read(m, n)]
            if (-dm, -dn) not in neighbours:
                return -1 # not valid tracing
            dm, dn = neighbours[0] if neighbours[0] != (-dm, -dn) else neighbours[1]
            loop_len += 1

    def is_sub_loop(self, m, n):
        trace_count = self.M * self.N - self.count_char("#")
        loop_len = self.traverse(m, n)
        if loop_len == -1:
            return False
        #print(loop_len, trace_count)
        if not loop_len <= trace_count:
#            self.dump()
            assert loop_len <= trace_count
        return loop_len < trace_count

    def read(self, m, n):
        if not (0 <= m < self.M and 0 <= n < self.N):
            return '#'
        return self.board[m][n]

    def write(self, m, n, c):
        self.changed = True
        self.board[m][n] = c

    def is_tile(self, m, n, dm, dn, allow_damaged) -> bool:
        c = self.read(m + dm, n + dn)
        if c == "#":
            return False
        elif c == ".":
            return allow_damaged
        else:
            return (-dm, -dn) in tile_defs[c]

    def print_time(self):
        total = 0
        for m, l in enumerate(self.board):
            for n, c in enumerate(l):
                if c in tile_times:
                    total += tile_times[c] * pos_factor(m, n)

        return total

    def dump(self):
        for l in self.board:
            print("".join(l))


def parse(lines: list):
    return Board([[c for c in l.strip()] for l in lines])

def deduce(board: Board, paranoid=False):
    board.changed = True
    while board.changed:
        board.changed = False
        for (m, n) in board.coords:
            if board.read(m, n) == ".":
                compatible = board.match_exact(m, n) or board.match_wildcard_unique(m, n)
                if compatible is not None:
                    board.write(m, n, compatible)
    return board

def repair(board: Board) -> Board:

    def loop(board: Board, damaged, index):
        if index == len(damaged):
            board.dump()
            assert 0 == board.count_damaged()
            if len(damaged) == 0:
                assert False
            assert not board.is_sub_loop(damaged[0][0], damaged[0][1])
            return board
        (m, n) = damaged[index]
        compatible = board.get_repair_matches(m, n)
        for c in compatible:
            board.write(m, n, c)
            if (not board.is_sub_loop(m, n)) and (success := loop(board, damaged, index + 1)):
                return success
        board.write(m, n, ".")
        return None

    board.dump()
    return loop(board, damaged=[(m, n) for m, n in board.coords if board.read(m, n) == "."], index=0)




test_board = parse("""F-7
|#|
L-J""".splitlines())
assert 50104 == test_board.print_time()

def parta(board):
    return deduce(board).print_time()

def partb(board):
    r = repair(board)
    r.dump()
    return r.print_time()

test_lines = """
...#..
......
F...F.
L..7..
......
...#..
""".strip().splitlines()
test_input = parse(test_lines)
lines = deduce(test_input)
assert 662985 == partb(test_input)

test_2 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""".strip().splitlines()
assert 1853455 == parta(parse(test_2))
assert 2663193 == partb(parse(test_2))

input = parse(input_lines)
assert 8008943636 == parta(input)
assert 8781517763 == partb(input)  # 1m23s
