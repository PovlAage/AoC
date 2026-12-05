import collections
import queue
from dataclasses import dataclass, field
import functools
import itertools
from collections import defaultdict
from itertools import permutations, pairwise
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

def parse_blocks(text: str):
    blocks = text.split('\n\n')
    return blocks[0].split('\n'), blocks[1].split('\n')

@dataclass(frozen=True, order=True)
class Item:
    name: str
    cost: int
    damage: int
    armor: int

    @staticmethod
    def parse_item(s):
        if " +" in s:
            name, plus, cost, damage, armor = s.split()
            name = name + " " + plus
        else:
            name, cost, damage, armor = s.split()
        return Item(name, int(cost), int(damage), int(armor))

    @staticmethod
    def weapons():
        weapons_str = """
Dagger        8     4       0
Shortsword   10     5       0
Warhammer    25     6       0
Longsword    40     7       0
Greataxe     74     8       0"""
        return [Item.parse_item(s) for s in weapons_str.strip().splitlines()]

    @staticmethod
    def armor():
        armor_str = """
Leather      13     0       1
Chainmail    31     0       2
Splintmail   53     0       3
Bandedmail   75     0       4
Platemail   102     0       5"""
        return [Item.parse_item(s) for s in armor_str.strip().splitlines()]

    @staticmethod
    def rings():
        rings_str = """
Damage +1    25     1       0
Damage +2    50     2       0
Damage +3   100     3       0
Defense +1   20     0       1
Defense +2   40     0       2
Defense +3   80     0       3"""
        return [Item.parse_item(s) for s in rings_str.strip().splitlines()]

@dataclass
class Player:
    damage: int
    armor: int
    cost: int = -1
    hp: int = 100

    @staticmethod
    def from_items(weapon: Item, armor: Item | None, rings: list[Item], hp: int):
        assert 0 <= len(rings) <= 2
        if armor:
            items = [weapon] + rings + [armor]
        else:
            items = [weapon] + rings
        damage_score = sum(i.damage for i in items)
        armor_score = sum(i.armor for i in items)
        cost = sum(i.cost for i in items)
        return Player(damage=damage_score, armor=armor_score, cost=cost, hp=hp)

def damage(attacker: Player, defender: Player):
    return max(1, attacker.damage - defender.armor)

def simulate(player, boss):
    while player.hp > 0:
        boss.hp -= damage(player, boss)
        if boss.hp <= 0:
            return True
        player.hp -= damage(boss, player)
    return False
assert simulate(Player(hp=8, damage=5, armor=5), Player(hp=12, damage=7, armor=2))

def options():
    weapon_options = [w for w in Item.weapons()]
    armor_options = [None] + [a for a in Item.armor()]
    no_rings = [[]]
    one_ring = [[r] for r in Item.rings()]
    two_rings = [[r1, r2] for r1 in Item.rings() for r2 in Item.rings() if r1 < r2]
    ring_options = no_rings + one_ring + two_rings
    best = 1e9
    for w in weapon_options:
        for a in armor_options:
            for r in ring_options:
                yield Player.from_items(weapon=w, armor=a, rings=r, hp=100)

def a():
    best = 1e9
    for p in options():
        boss = Player(hp=100, damage=8, armor=2)
        if p.cost < best and simulate(p, boss):
            best = p.cost
    return best

def b():
    best = -1
    for p in options():
        boss = Player(hp=100, damage=8, armor=2)
        if p.cost > best and not simulate(p, boss):
            best = p.cost
    return best

test_input = """
""".strip().splitlines()

verify(a(), 91)
verify(b(), 158)

print(f"Elapsed: {time() - start_time:.3f}s")
