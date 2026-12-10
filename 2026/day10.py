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
        assert len(self.robots) == len(self.shelters)

        def find_vlines():
            vlines = [] 
            for x in range(self.X - 1):
                if all(self.lines[y][x] == "#" for y in range(self.Y)):
                    vlines.append(x)
            assert len(vlines) == len(self.robots) == len(self.shelters)
            return vlines

        vlines = find_vlines()    

        def vline_index(x):
            return max(xx for xx in vlines if xx < x)

        for k in range(len(self.robots)):
            assert vline_index(self.robots[k][1]) == vline_index(self.shelters[k][1])                

    def is_path(self, m, n):
        return self.lines[m][n] == "."

    def is_crystal(self, m, n):
        return self.lines[m][n] == "#"

def parse_region(lines):
    return Region(lines)

def shortest_path_dijkstra(region: Region, source, target):
    _queue = queue.PriorityQueue()

    def add_task(task, priority):
        item = (priority, task)
        _queue.put(item)

    def pop_task():
        _, task = _queue.get(block=False)
        return task

    def get_neighbours(node):
        neighbours = []
        for (dy, dx) in directions:
            neighbour = (node[0]+dy, node[1]+dx) if region.is_path(node[0]+dy, node[1]+dx) else node
            if neighbour != node:
                neighbours.append(neighbour)

        return neighbours

    add_task(task=source, priority=0)
    dists = {source: 0}
    visited = set()
    while True:
        try:
            node = pop_task()
        except Empty:
            assert target is None
            return dists
        if node in visited:
            continue
        visited.add(node)
        node_dist = dists[node]
        if node == target:
            return node_dist
        neighbours = get_neighbours(node)
        for n in neighbours:
            if n in visited:
                continue
            n_dist = node_dist + 1 if n not in dists else min(dists[n], node_dist + 1)
            add_task(task=n, priority=n_dist )
            dists[n] = n_dist

def solve_region_a(region: Region):
    return sum([shortest_path_dijkstra(region, r, target=region.shelters[k]) for k, r in enumerate(region.robots)])

def solve_region_b(region: Region):
    def shortest_path_astar(source):
        _queue = queue.PriorityQueue()

        def add_task(task, priority):
            item = (priority, task)
            _queue.put(item)

        def pop_task():
            _, task = _queue.get()
            return task

        tup_shelters = tuple(region.shelters)

        def get_neighbours(node):
            for (dy, dx) in directions:
                neighbour = tuple((r[0]+dy, r[1]+dx) if region.is_path(r[0]+dy, r[1]+dx) else r for r in node)
                if neighbour != node:
                    yield neighbour

        single_dists = [shortest_path_dijkstra(region, region.shelters[k], target=None) for k in range(len(region.robots))]
        
        def h(node):
            def manhattan(p1, p2):
                y1, x1 = p1
                y2, x2 = p2
                return abs(y2-y1) + abs(x2-x1)

            result = sum(single_dists[k][r] for k, r in enumerate(node))
            return result / len(region.robots)

        assert h(region.shelters) == 0

        def MAX_INT():
            return 1000000

        g_score = defaultdict(MAX_INT)
        g_score[source] = 0
        f_score = defaultdict(MAX_INT)
        f_score[source] = h(source)

        add_task(task=source, priority=h(source))
        came_from = {}

        while True:
            node = pop_task()
            if node == tup_shelters:
                c = node
                while c in came_from:
                    #print(came_from[c])
                    c = came_from[c]
                return g_score[node]
            for n in get_neighbours(node):
                tentative_g_score = g_score[node] + 1
                if tentative_g_score < g_score[n]:
                    came_from[n] = node
                    g_score[n] = tentative_g_score
                    f_score[n] = tentative_g_score + h(n)
                    add_task(task=n, priority=f_score[n])

    result = shortest_path_astar(tuple(region.robots))
    print(result)
    return result


def parse(lines: str):
    regions = lines.split("\n\n")
    return [Region(regionstr.splitlines()) for regionstr in regions]

def parta(regions):
    result = 1
    for r in regions:
        result *= solve_region_a(r)
    return result

def partb(regions):
    result = 1
    for r in regions:
        result *= solve_region_b(r)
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
assert 48384 == parta(regions=test_regions)
assert 42378592256 == parta(parse(input_lines))

assert 21 == partb(regions=test_region), partb(regions=test_region)
assert 21*16*34 == partb(regions=test_regions)

assert 901710108 == partb(parse(input_lines)) # 1m1s
