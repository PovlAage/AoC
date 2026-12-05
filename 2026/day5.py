from aifc import Error
from math import perm
from itertools import permutations
from collections import defaultdict
from pathlib import Path
import re

rainbow = "roygbv"
indices = { rainbow[i]: i for i in range(len(rainbow))}

with open(Path("input") / Path("05.txt")) as f:
    input = f.readline().strip()

DIG, MUL, DIV, REPL, OCT, BKSP = "DIG", "MUL", "DIV", "REPL", "OCT", "BKSP,"

def parse(button: str):
    button = button.strip(" []")
    if m := re.match(r"^(\d+)$", button):
        return DIG, int(m.string)
    elif m := re.match(r"^\*(\d+)$", button):
        return MUL, int(m.group(1))
    elif m := re.match(r"^/(\d+)$", button):
        return DIV, int(m.group(1))
    elif m := re.match(r"^(\d+)->(\d+)$", button):
        return REPL, int(m.group(1)), int(m.group(2))
    elif m := re.match(r"^oct$", button):
        return (OCT,)
    elif m := re.match(r"^bksp$", button):
        return (BKSP,)
    else:
        raise Error(f"invalid button {button}")

def parse_all(instructions: str):
    return [parse(i) for i in instructions.split()]

def eval1(butt, display, max_digits=-1):
    orig = display
    def inner():
        if butt[0] == DIG:
            s = str(butt[1])
            return s if display == "0" else display + s
        elif butt[0] == MUL:
            return str(int(display) * butt[1])
        elif butt[0] == DIV:
            return str(int(display) // butt[1])
        elif butt[0] == REPL:
            return display.replace(str(butt[1]), str(butt[2]))
        elif butt[0] == OCT:
            return oct(int(display))[2:]
        elif butt[0] == BKSP:
            return "0" if len(display) == 1 else display[:-1]
        else:
            raise Error(f"Unknown button {butt}")
    result = inner()
    if max_digits == -1:
        return result
    else:
        return orig if len(result) > max_digits else result

def eval(buttons):
    display = "0"
    for butt in buttons:
        display = eval1(butt, display)
    return int(display),buttons

def choices_with_replacement(n, k):
    if n == 0 or k == 0:
        return [[]]
    return [[l] + pr for l in range(n) for pr in choices_with_replacement(n,k-1)]

def choices_with_replacement_max(n, max_k):
    c = []
    for k in range(max_k + 1):
        c = c + choices_with_replacement(n, k)
    return c

assert [[]] == choices_with_replacement(2,0)
assert [[0], [1]] == choices_with_replacement(2,1)
assert [[0,0], [0,1], [1,0], [1,1]] == choices_with_replacement(2,2)

def parta(buttons, max_presses):
    distincts = set()
    for indices in choices_with_replacement_max(len(buttons), max_k=max_presses):
        presses = [buttons[i] for i in indices]
        result, _ = eval(buttons=presses)
        distincts.add(result)
    return sum(distincts)

def partb(buttons):
    visited = set()
    queue = ["0"]
    while True:
        try:
            display = queue.pop()
        except IndexError:
            break
        if display in visited:
            continue
        visited.add(display)
        for butt in buttons:
            ds = [eval1(butt, display, max_digits=4) for butt in buttons]
            ds = [d for d in ds if d not in visited]
            queue += ds
    return sum(int(v) for v in visited)

assert parse("[3]") == (DIG, 3)
assert parse("[*4]") == (MUL, 4)
assert parse("[/5]") == (DIV, 5)
assert parse("[1->8]") == (REPL, 1, 8)
assert parse("[oct]") == (OCT,)
assert parse("[bksp]") == (BKSP,)

test_buttons = parse_all("[9] [*9] [/2] [1->9] [oct] [bksp]")
input_buttons = parse_all(input)
assert 4268 == parta(test_buttons, 3)
assert 19034 == parta(input_buttons, max_presses=3)

assert 35332647 == partb(test_buttons)
assert 41401153 == partb(input_buttons)
