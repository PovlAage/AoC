from collections import defaultdict
from pathlib import Path

rainbow = "roygbv"
indices = { rainbow[i]: i for i in range(len(rainbow))}

with open(Path("input") / Path("02.txt")) as f:
    input = f.readline().strip()

def dist1(c1, c2):
    d = (c2 - c1 + len(rainbow)) % len(rainbow)
    if d == 0:
        d = len(rainbow)
    return d

def dist(program):
    d = 0
    pos = 0
    for c in program:
        ind = indices[c]
        d += dist1(pos, ind)
        pos = ind
    return d

def partb(program):
    table = defaultdict(int)
    for c in program:
        table[indices[c]] += 1
    colors_in_program = len(table)
    pos = 0
    d = 0
    for k in range(colors_in_program):
        found = -1
        # this many times: find best color, use it up
        for dc in range(len(indices), 0, -1):
            proposed = (pos + dc) % 6
            if proposed in table:
                d += dist1(pos, proposed)
                pos = proposed
                table[proposed] -= 1
                d += len(rainbow) * table.pop(proposed)
                found = proposed
                break
        if found == -1:
            print("not found")
    return d

assert dist("obbvb") == 16
assert dist("roygbv") == 11
assert dist("vbgyor") == 30
assert dist("vvvvvv") == 35
assert dist(input) == 3411

assert partb("rybryb") == 32
assert partb("vrvbvg") == 33
assert partb("groovyyoyo") == 55
assert partb("roygbvroygbvroygbv") == 103
assert partb(input) == 5623
