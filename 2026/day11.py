from dataclasses import dataclass
from queue import Empty
from sympy.physics.units import dm
import math
import queue
import re
import sys
from collections import defaultdict
from itertools import permutations, product
from math import perm
from pathlib import Path
from enum import StrEnum

import numpy as np

with open(Path("2026") / Path("input") / Path("11.txt")) as f:
    input_lines = f.readlines()

class Op(StrEnum):
    ADD = "ADD"
    SUBTRACT = "SUBTRACT"
    ID = "ID"

class Cond(StrEnum):
    IF_LESS = "Cond.IF_LESS"
    IF_GREATER = "Cond.IF_GREATER"

def parse1(instr_line: str):
    action = None
    condition = None

    if m := re.match(r"^acc = acc \+ (-?\d+)( if acc ([<>]) (-?\d+))?$", instr_line):
        action = Op.ADD, int(m.group(1))
        if m.group(2) is not None:
            condition = (Cond.IF_LESS if m.group(3) == "<" else Cond.IF_GREATER, int(m.group(4)))
    elif m := re.match(r"^acc = (-?\d+) - acc( if acc ([<>]) (-?\d+))?$", instr_line):
        action = Op.SUBTRACT, int(m.group(1))
        if m.group(2) is not None:
            condition = (Cond.IF_LESS if m.group(3) == "<" else Cond.IF_GREATER, int(m.group(4)))
    else:
        raise(ValueError(instr_line))
    return action, condition
    
assert ((Op.SUBTRACT, 1538), None) == parse1("acc = 1538 - acc"), parse1("acc = 1538 - acc")
assert ((Op.ADD, 48), (Cond.IF_LESS, 460)) == parse1("acc = acc + 48 if acc < 460"), parse1("acc = acc + 48 if acc < 460")

def parse(lines):
    return [parse1(l) for l in lines]

def eval_cond(acc, condition):
    if condition is None:
        return True
    if condition[0] == Cond.IF_LESS:
        return acc < condition[1]
    elif condition[0] == Cond.IF_GREATER:
        return acc > condition[1]
    else:
        raise ValueError(condition)

def eval_action(acc, action):
    if action[0] == Op.ADD:
        return acc + action[1]
    elif action[0] == Op.SUBTRACT:
        return action[1] - acc
    else:
        raise ValueError(action)

def run(instructions, loc_id):
    acc = loc_id
    for instr in instructions:
        action, condition = instr
        if eval_cond(acc, condition):
            acc = eval_action(acc, action)
    
    return acc

def nonemin(xx, yy):
    if xx is None and yy is None:
        return None
    elif xx is None:
        return yy
    elif yy is None:
        return xx
    else:
        return min(xx, yy)

def nonemax(xx, yy):
    if xx is None and yy is None:
        return None
    elif xx is None:
        return yy
    elif yy is None:
        return xx
    else:
        return max(xx, yy)


@dataclass(frozen=True, order=True)
class Interval:
    lower: int | None
    upper: int | None

    @staticmethod
    def create(lower, upper):
        assert lower is None or upper is None or lower <= upper
        return Interval(lower=lower, upper=upper)

    @staticmethod
    def create_all():
        return Interval.create(lower=None, upper=None)

    @staticmethod
    def create_to(x):
        return Interval.create(lower=None, upper=x)

    @staticmethod
    def create_from(x):
        return Interval.create(lower=x, upper=None)

    @staticmethod
    def create_singleton(x):
        return Interval.create(lower=x, upper=x)

    def is_finite(self):
        return self.lower is not None and self.upper is not None

    def length(self):
        if not self.is_finite():
            raise ValueError(self)
        assert self.lower is not None and self.upper is not None
        return self.upper - self.lower + 1

    def enumerate(self):
        if not self.is_finite():
            raise ValueError(self)
        assert self.lower is not None and self.upper is not None
        return (x for x in range(self.lower, self.upper + 1))

    def shift(self, amount: int):
        return Interval.create(self.lower + amount if self.lower is not None else None, self.upper + amount if self.upper is not None else None)

    def neg(self):
        return Interval.create(-self.upper if self.upper is not None else None, -self.lower if self.lower is not None else None)

    def action(self, action):
        op, val = action
        if op == Op.ADD:
            return self.shift(val)
        elif op == Op.SUBTRACT:
            return self.neg().shift(val)
        elif op == Op.ID:
            return self
        else:
            raise ValueError(action)

    def __str__(self):
        return f"[{self.lower if self.lower is not None else '-∞'}; {self.upper if self.upper is not None else '∞'}]"

    def try_union(self, other):
        # return union if one interval, otherwise None
        i = self.intersect(other)
        if i is not None:
            if i == self:
                return other
            elif i == other:
                return self
            else:
                return Interval.create(nonemin(self.lower, other.lower), nonemax(self.upper, other.upper))
        elif self.upper == other.lower - 1:
            return Interval.create(self.lower, other.upper)
        else:
            return None

    def intersect(self, other):
        if other is None:
            return None
        if not (self.lower is None or other.lower is not None and self.lower <= other.lower):
            return other.intersect(self)
        # self starts <= other
        if self.upper is None:
            # other contained in self
            return other
        if other.lower is not None and self.upper < other.lower:
            return None
        # now there is a real intersection
        return Interval.create(nonemax(self.lower, other.lower), nonemin(self.upper, other.upper))


def inverse1(instruction):
    def inverse_action(action):
        op, val = action
        if op == Op.ADD:
            return (Op.ADD, -val)
        elif op == Op.SUBTRACT:
            return (Op.SUBTRACT, val)
        else:
            raise ValueError(action)

    action, condition = instruction
    if condition is None:
        return [(Interval.create_all(), inverse_action(action))]
    else:
        op, val = action
        cond, cond_val = condition
        id_op = (Op.ID, 0)
        if op == Op.ADD and cond == Cond.IF_LESS:
            return [
                (Interval.create_to(val + cond_val - 1), inverse_action(action)),
                (Interval.create_from(cond_val), id_op),
            ]
        elif op == Op.ADD and cond == Cond.IF_GREATER:
            return [
                (Interval.create_from(val + cond_val + 1), inverse_action(action)),
                (Interval.create_to(cond_val), id_op),
            ]
        elif op == Op.SUBTRACT and cond == Cond.IF_LESS:
            return [
                (Interval.create_from(val - cond_val + 1), inverse_action(action)),
                (Interval.create_from(cond_val), id_op),
            ]
        elif op == Op.SUBTRACT and cond == Cond.IF_GREATER:
            return [
                (Interval.create_to(val - cond_val - 1), inverse_action(action)),
                (Interval.create_to(cond_val), id_op),
            ]
        else:
            raise(ValueError(f"{op}, {cond}"))


def compact(ranges: list[Interval]):
    if len(ranges) <= 1:
        return ranges
    ranges = sorted(ranges)

    progress = True
    while progress:
        progress = False
        compacted = []
        k = 0
        while k < len(ranges):
            if k == len(ranges) - 1:
                compacted.append(ranges[k])
                break
            u = ranges[k].try_union(ranges[k+1])
            if u is not None:
                compacted.append(u)
                k += 1
                progress = True
            else:
                compacted.append(ranges[k])
            k += 1

        ranges = compacted
        if len(ranges) <= 1:
            break
    
    return ranges

def parta(instructions):
    return run(instructions, 2026)

def partb(instructions):
    ranges: list[Interval] = [Interval.create_singleton(2026)]
    for k, instr in enumerate(reversed(instructions)):
        new_ranges = []
        for i, action in inverse1(instr):
            for r in ranges:
                intersection: Interval = r.intersect(i)
                if intersection is not None:
                    new_range = intersection.action(action)
                    if new_range is not None:
                        new_ranges.append(new_range)
        assert len(new_ranges) > 0
        ranges = compact(new_ranges)

    for k in range(len(ranges)):
        assert ranges[k].is_finite()
        if k < len(ranges) - 1:
            assert ranges[k].intersect(ranges[k+1]) is None
            assert ranges[k].upper is not None and ranges[k+1].lower is not None
            assert int(ranges[k].upper) < int(ranges[k+1].lower)

    return sum(r.length() for r in ranges)

test_input = parse("""acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359""".splitlines())

assert 3545 == parta(test_input), parta(test_input)
input = parse(input_lines)
assert 7647170 == parta(input)

assert 2026 == run(test_input, 412), run(test_input, 412)

assert 40 == partb(test_input), partb(test_input)
assert 210288458120528 == partb(input)