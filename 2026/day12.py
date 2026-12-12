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

with open(Path("2026") / Path("input") / Path("12.txt")) as f:
    input_raw = f.read()


class Door(StrEnum):
    N = "N"
    S = "S"
    E = "E"
    W = "W"

assert "N" == Door.N

@dataclass
class Room:
    name: str
    recursive: list[str]
    mundane: list[str]

    def get_dims(self):
        assert len(self.recursive) == len(self.mundane)
        assert len(self.recursive[0]) == len(self.mundane[0])
        return len(self.recursive), len(self.recursive[0])

    @staticmethod
    def parse(input: str):
        header, recursive, mundane = input.strip().split("\n\n")
        return Room(name=header[-3], recursive=recursive.strip().splitlines(), mundane=mundane.strip().splitlines())

# key: node id
# value: list of connections (id, dist)
Graph = dict[str, list[tuple[str, int]]]

class Schematic:
    def __init__(self, rooms: list[Room], total_levels):
        assert total_levels >= 0
        self.rooms = {r.name: r for r in rooms}
        self.graphs_by_level: dict[int, dict[str, Graph]] = defaultdict(dict)
        self.tiles_by_level: dict[int, dict[str, Graph]] = defaultdict(dict)
        self.total_levels = total_levels

    def calculate_shortest_west_east(self):
        room = self.rooms["T"]
        M, N = room.get_dims()
        graph = self.graphs_by_level[self.total_levels][room.name]
        sources = [k for k in (self.node_key("T", m, 0, Door.W) for m in range(M)) if len(graph[k]) > 0]
        targets = [k for k in (self.node_key("T", m, N-1, Door.E) for m in range(M)) if len(graph[k]) > 0]
        shortest = None
        for source in sources:
            print("shortest_path_dijkstra", source)
            dists = {k: v for k, v in shortest_path_dijkstra(graph, source=source, targets=targets, first_target_only=True).items() if k in targets}
            if len(dists) > 0:
                min_dist = min(dists.values())
                shortest = min(shortest, min_dist) if shortest is not None else min_dist

        return shortest

    def build(self):
        for level in range(self.total_levels + 1):
            print("build level", level)
            self.tiles_by_level[level] = self._build_tiles_by_level(level)
            for room_name in self.rooms:
                self.graphs_by_level[level][room_name] = self._build_graph(room_name, level)

    def _build_tiles_by_level(self, level):
        if level == 0:
            room0edges: dict[str, Graph] = {source: [(dest, 1) for dest in Door if dest != source] for source in Door} # ty: ignore[invalid-assignment]
            return {"#": {}, ".": room0edges} # ty: ignore[invalid-assignment]
        else:
            tiles = {}
            for room_name in self.rooms:
                graph = self.graphs_by_level[level-1][room_name]
                doors = list(Door)
                room_tile = defaultdict(list)
                for k, source in enumerate(Door):
                    if k < len(Door) - 1:
                        source = doors[k]
                        targets = [doors[kk] for kk in range(k+1, len(Door))]
                        dists = shortest_path_dijkstra(graph, source, targets, first_target_only=False)
                        for t in targets:
                            if t in dists:
                                room_tile[source].append((t, dists[t]))
                                room_tile[t].append((source, dists[t]))
                tiles[room_name] = room_tile
            return tiles

    def node_key(self, room_name, m, n, door: str) -> str:
        M, N = self.rooms[room_name].get_dims()
        midM  = (M-1) / 2
        midN = (N-1) / 2
        assert 0 <= m <= M-1 and 0 <= n <= N-1
        if door == Door.N:
            return f"{m},{n},{Door.N}" if (m, n) != (0, midN) else Door.N
        elif door == Door.S:
            return f"{m+1},{n},{Door.N}" if (m, n) != (M-1, midN) else Door.S
        elif door == Door.W:
            return f"{m},{n},{Door.W}" if (m, n) != (midM, 0) else Door.W
        elif door == Door.E:
            return f"{m},{n+1},{Door.W}" if (m, n) != (midM, N-1) else Door.E
        else:
            raise ValueError(f"{m},{n},{door}")

    def _build_graph(self, room_name, level) -> Graph:
        room = self.rooms[room_name]
        M, N = room.get_dims()
        assert M % 2 == 1 and N % 2 == 1

        room_def = room.mundane if level == 0 else room.recursive
        tile_defs = self.tiles_by_level[level]

        def node_key(m, n, door: str) -> str:
            return self.node_key(room_name, m, n, door)

        graph: Graph = defaultdict(list)
        for m in range(M):
            for n in range(N):
                tile = tile_defs[room_def[m][n]]
                for conns in tile.items():
                    door, neighbours = conns
                    for nb in neighbours:
                        other_door, dist = nb
                        source_node = node_key(m, n, door)
                        dest_node = node_key(m, n, other_door)
                        graph[source_node].append((dest_node, dist))

        return graph

def parse(input_raw: str) -> list[Room]:
    return [Room.parse(r) for r in input_raw.strip().split("\n\n\n")]

def shortest_path_dijkstra(graph: Graph, source, targets, first_target_only):
    _queue = queue.PriorityQueue()

    def add_task(task, priority):
        item = (priority, task)
        _queue.put(item)

    def pop_task():
        _, task = _queue.get(block=False)
        return task

    def get_neighbours(node):
        return graph[node]

    add_task(task=source, priority=0)
    dists = {source: 0}
    visited = set()
    targets_remaining = len(targets)
    while True:
        try:
            node = pop_task()
        except Empty:
            return dists
        if node in visited:
            continue
        visited.add(node)
        node_dist = dists[node]
        if node in targets:
            targets_remaining -= 1
            if first_target_only:
                return dists
        neighbours = get_neighbours(node)
        for n, d in neighbours:
            if n in visited:
                continue
            n_dist = node_dist + d if n not in dists else min(dists[n], node_dist + d)
            add_task(task=n, priority=n_dist)
            dists[n] = n_dist

def parta(rooms, total_levels):
    schematic = Schematic(rooms, total_levels)
    schematic.build()
    return schematic.calculate_shortest_west_east() - 1 # don't count leftmost square

test_input = parse("""Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##""")

test_dict = {room.name: room for room in test_input}
assert ["2", "9", "T", "t"] == sorted(test_dict.keys()), sorted(test_dict.keys())
assert "#..##" == test_dict["2"].mundane[1], test_dict["2"].mundane[1]
assert test_dict["2"].recursive[4] == "29229"
assert test_dict["2"].get_dims() == (5, 5)

assert 6 == parta(test_input, 0)
assert 40 == parta(test_input, 1)
assert 19472200 == parta(test_input, 9)

input = parse(input_raw)
assert 856517188256424 == parta(input, 9)

