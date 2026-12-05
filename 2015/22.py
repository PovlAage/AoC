import collections
import queue
from dataclasses import dataclass, field
import functools
import itertools
from collections import defaultdict
from itertools import permutations, pairwise
from math import *
from time import time
from typing import Tuple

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

class EffectType(StrEnum):
    ARMOR = "armor"
    DAMAGE = "damage"
    MANA = "mana"

@dataclass(frozen=True, order=True)
class Effect:
    name: str
    cost: int
    instant_damage: int = 0
    instant_heal: int = 0
    effect_type: EffectType = "None"
    effect_amount: int = 0
    effect_duration: int = 0


@dataclass
class Player:
    damage: int = 0
    armor: int = 0
    hp: int = 100
    mana: int = 500
    mana_spend: int = 0


@dataclass
class Boss:
    damage: int
    hp: int = 100


class Result(StrEnum):
    Ongoing = "Ongoing"
    PlayerWin = "PlayerWin"
    PlayerLoss = "PlayerLoss"

@dataclass
class Game:
    player: Player
    boss: Boss
    effects: dict[str, Effect] = field(default_factory=dict)
    effects_duration: dict[str, int] = field(default_factory=dict)
    verbose: bool = False

    def player_cast_spell(self, spell: Effect | None):
        if spell is None:
            return Result.PlayerLoss
        if self.player.mana < spell.cost:
            raise ValueError(f"cannot afford {spell}")
        if spell.name in self.effects:
            raise ValueError(f"spell {spell} already active")
        if self.verbose:
            if spell.instant_damage: print(f"Player casts {spell.name}, dealing {spell.instant_damage} damage")
            elif spell.instant_heal: print(f"Player casts {spell.name}, healing {spell.instant_heal}")
            elif spell.effect_type == EffectType.ARMOR: print(f"Player casts {spell.name}, increasing armor by {spell.effect_amount}")
            else: print(f"Player casts {spell.name}")
        self.player.mana -= spell.cost
        self.player.mana_spend += spell.cost
        self.player.hp += spell.instant_heal
        self.boss.hp -= spell.instant_damage
        if spell.effect_duration > 0:
            self.effects[spell.name] = spell
            self.effects_duration[spell.name] = spell.effect_duration
            if spell.effect_type == EffectType.ARMOR:
                self.player.armor += spell.effect_amount
                if self.verbose: print(f"Armor increases by {spell.effect_amount} and is now {self.player.armor}")

        if self.boss.hp <= 0:
            if self.verbose: print(f"This kills the boss, player wins")
            return Result.PlayerWin
        return Result.Ongoing

    def boss_attack(self):
        damage = max(1, self.boss.damage - self.player.armor)
        if self.verbose: print(f"Boss attacks for {damage} damage")
        self.player.hp -= damage

        if self.player.hp <= 0:
            if self.verbose: print(f"This kills the player, player loses")
            return Result.PlayerLoss
        return Result.Ongoing

    def play_effects(self):
        active_effects = list(self.effects.keys())
        for effect_name in active_effects:
            effect = self.effects[effect_name]
            self.effects_duration[effect_name] -= 1
            duration = self.effects_duration[effect_name]
            if effect.effect_type == EffectType.ARMOR:
                if self.verbose: print(f"{effect.name} gives {effect.effect_amount} armor. Its timer is now {duration}")
                if duration == 0:
                    self.player.armor -= effect.effect_amount
                    if self.verbose: print(f"Armor decreases by {effect.effect_amount} and is now {self.player.armor}")
            elif effect.effect_type == EffectType.DAMAGE:
                if self.verbose: print(f"{effect.name} deals {effect.effect_amount} damage. Its timer is now {duration}")
                self.boss.hp -= effect.effect_amount
                if self.boss.hp <= 0:
                    if self.verbose: print(f"This kills the boss, player wins")
                    return Result.PlayerWin
            elif effect.effect_type == EffectType.MANA:
                if self.verbose: print(f"{effect.name} gives {effect.effect_amount} mana. Its timer is now {duration}")
                self.player.mana += effect.effect_amount
            else:
                raise ValueError(f"effect type {effect.effect_type} not supported")
            if duration == 0:
                if self.verbose: print(f"{effect.name} wears off")
                self.effects.pop(effect_name)
                self.effects_duration.pop(effect_name)
        return Result.Ongoing

    def print_status(self, verbose: bool):
        if verbose:
            print(f"-Player has {self.player.hp} hit points, {self.player.armor} armor, {self.player.mana} mana")
            print(f"-Boss has {self.boss.hp} hit points")

    def simulate(self, spells: list[Effect]):
        result = Result.Ongoing
        player_turn_no = 0
        while result == Result.Ongoing:
            if self.verbose: print(f"--Player turn {player_turn_no}--")
            self.print_status(self.verbose)
            result = self.play_effects()
            if result != Result.Ongoing:
                break
            result = self.player_cast_spell(spells[player_turn_no])
            if result != Result.Ongoing:
                break
            player_turn_no += 1

            if self.verbose: print(f"--Boss turn--")
            self.print_status(self.verbose)
            result = self.play_effects()
            if result != Result.Ongoing:
                break
            result = self.boss_attack()
            if result != Result.Ongoing:
                break

        return result

mm = Effect(name="Magic Missile", cost=53, instant_damage=4)
drain = Effect(name="Drain", cost=73, instant_damage=2, instant_heal=2)
shield = Effect(name="Shield", cost=113, effect_duration=6, effect_type=EffectType.ARMOR, effect_amount=7)
poison = Effect(name="Poison", cost=173, effect_duration=6, effect_type=EffectType.DAMAGE, effect_amount=3)
recharge = Effect(name="Recharge", cost=229, effect_duration=5, effect_type=EffectType.MANA, effect_amount=101)

result = Game(player=Player(hp=10, mana=250), boss=Boss(hp=13, damage=8), verbose=True).simulate([poison, mm])
assert result == Result.PlayerWin, result

result = Game(player=Player(hp=10, mana=250), boss=Boss(hp=14, damage=8), verbose=True).simulate([recharge, shield, drain, poison, mm])
assert result == Result.PlayerWin, result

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
