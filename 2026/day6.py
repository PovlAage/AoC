import queue
import re
from collections import defaultdict
from itertools import permutations
from math import perm
from pathlib import Path

with open(Path("2026") / Path("input") / Path("06.txt")) as f:
    input_lines = f.readlines()

def parse(input_lines: list):
    conns = defaultdict(set)
    for c in input_lines:
        source, dests = c.split("-")
        source = int(source)
        dests = dests.split(",")
        for d in dests:
            d = int(d)
            conns[source].add(d)
            conns[d].add(source)
    return conns

def parta(conns_input: dict[int,set]):
    conns = {k: set(v) for k, v in conns_input.items()}
    while len(conns) > 1:
        edges = [c for c in conns if len(conns[c]) < 4]
        if len(edges) == 0:
            raise Exception("no edges found")
        for e in edges:
            ds = conns.pop(e)
            for d in ds:
                if e in conns[d]:
                    conns[d].remove(e)
    assert len(conns) == 1
    for c in conns:
        return c

EDGE = -1

def shortest_paths(conns: dict[int,set], source, targets):
    _priorityqueue1 = defaultdict(list)
    _priorityqueue2 = queue.PriorityQueue()

    def add_task_2(task, priority):
        item = (priority, task)
        _priorityqueue2.put(item)

    def add_task_1(task, priority):
        item = (priority, task)
        _priorityqueue1[priority].append(item)

    def pop_task_2():
        _, task = _priorityqueue2.get()
        return task

    def pop_task_1():
        for k in sorted(_priorityqueue1.keys()):
            l = _priorityqueue1[k]
            if len(l) > 0:
                _, task = l.pop()
                if len(l) == 0:
                    _ = _priorityqueue1.pop(k)
                return task
        raise KeyError("queue is empty")

    def add_task(task, priority):
        return add_task_2(task, priority)

    def pop_task():
        return pop_task_2()

    targets_mut = list(targets)
    add_task(task=source, priority=0)
    dists = {source: 0}
    visited = set()
    while len(targets_mut) > 0:
        node = pop_task()
        if node in visited:
            continue
        visited.add(node)
        node_dist = dists[node]
        if node in targets_mut:
            targets_mut.remove(node)
        neighbours = conns[node]
        if len(neighbours) < 4 and EDGE in targets_mut:
            dists[EDGE] = node_dist
            targets_mut.remove(EDGE)
        for n in neighbours:
            if n in visited:
                continue
            n_dist = node_dist + 1 if n not in dists else min(dists[n], node_dist + 1)
            add_task(task=n, priority=n_dist)
            dists[n] = n_dist
    
    assert len(targets_mut) == 0
#    print("dijkstra done")
    return {k: dists[k] for k in targets}

def circle(x, y, r):
#    print(f"circle {x},{y} r={r}")
    for dy in range(-r, r+1):
        dx1, dx2 = (r-abs(dy), -(r-abs(dy)))
        yield (x + dx1, y + dy)
        if dx2 != dx1:
            yield (x + dx2, y + dy)

def partb(conns: dict[int,set], *, source, light1, light2, light3, test_only=False):
    dists = shortest_paths(conns, source, [1, 2, 3, EDGE])
    dists_2_EDGE = shortest_paths(conns, 2, targets=[EDGE])

    circl1 = set(circle(*light1, r=dists[1]))
    circl2 = circle(*light2, r=dists[2])
    circl3 = circle(*light3, r=dists[3])
    intersect = circl1.intersection(circl2, circl3)

    # several points on a diagonal match, find dist to edge for point 2
    y2 = light2[1]
    y = y2 + dists_2_EDGE[EDGE] - dists[EDGE]

    if test_only:
        [p] = intersect
    else:
        [p] = [p for p in intersect if p[1] == y]
    return p

def dump123(d: dict):
    print({k: d[k] for k in d if k in {1, 2, 3}})

test_lines = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""".splitlines()
test_input = parse(test_lines)
assert 6 == parta(test_input), parta(test_input)

input = parse(input_lines)
assert 1330 == parta(input), parta(input)

assert (12,22) == partb(test_input, source=7, light1=(11,20), light2=(10,22), light3=(12,20), test_only=True)
assert (35,54) == partb(input, source=2026, light1=(47,30), light2=(29,59), light3=(56,35))