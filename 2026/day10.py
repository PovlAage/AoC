from sympy.physics.units import dm
import math
import queue
import re
import sys
from collections import defaultdict
from itertools import permutations, product
from math import perm
from pathlib import Path

import numpy as np

with open(Path("2026") / Path("input") / Path("10.txt")) as f:
    input_lines = f.read()

UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)
directions = [UP, DOWN, LEFT, RIGHT]

class Region:
    def __init__(self, lines: list[str]):
        self.X = len(lines[0])
        self.Y = len(lines)
        self.robots = [] 
        self.shelters = [] 
        for m in range(self.Y):
            for n in range(self.X):
                if lines[m][n] == "@":
                    self.robots.append((m, n))
                elif lines[m][n] == "S":
                    self.shelters.append((m, n))
        self.lines = [l.replace("@", ".").replace("S", ".") for l in lines]

    def is_path(self, m, n):
        return self.lines[m][n] == "."

def parse_region(lines):
    return Region(lines)

def solve_region(region: Region, partb: bool):
    state = region.robots

    def one_robot(source):
        _priorityqueue2 = queue.PriorityQueue()

        def add_task_2(task, priority):
            item = (priority, task)
            _priorityqueue2.put(item)

        def pop_task_2():
            _, task = _priorityqueue2.get()
            return task

        def add_task(task, priority):
            return add_task_2(task, priority)

        def pop_task():
            return pop_task_2()

        def is_target(node):
            return node in region.shelters

        def get_neighbours(node):
            y, x = node
            return [(y+dy, x+dx) for (dy, dx) in directions if region.is_path(y+dy, x+dx)]

        add_task(task=source, priority=0)
        dists = {source: 0}
        visited = set()
        while True:
            node = pop_task()
            if node in visited:
                continue
            visited.add(node)
            node_dist = dists[node]
            if is_target(node):
                return node_dist
            neighbours = get_neighbours(node)
            for n in neighbours:
                if n in visited:
                    continue
                n_dist = node_dist + 1 if n not in dists else min(dists[n], node_dist + 1)
                add_task(task=n, priority=n_dist)
                dists[n] = n_dist

    def is_target(state):
        return all(r in region.shelters for r in state)

    return sum([one_robot(r) for r in region.robots])

def parse(lines: str):
    regions = lines.split("\n\n")
    return [Region(regionstr.splitlines()) for regionstr in regions]

def parta(regions):
    result = 1
    for r in regions:
        result *= solve_region(r, partb=False)
    return result

def partb(regions):
    result = 1
    for r in regions:
        result *= solve_region(r, partb=True)
    return result

test_region = parse("""###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################""")
assert 28 == parta(regions=test_region), parta(test_region)

test_regions = parse("""###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""")
assert 48384 == parta(regions=test_regions), parta(test_regions)
assert 42378592256 == parta(parse(input_lines))

assert 21 == partb(regions=test_region), partb(regions=test_region)