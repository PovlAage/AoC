import queue
import re
from collections import defaultdict
from itertools import permutations
from math import perm
from pathlib import Path
import numpy as np

with open(Path("input") / Path("07.txt")) as f:
    input_lines = f.readlines()

AT, FROM, BETWEEN = 1, 2, 3

def parse1(line: str):
    if m := re.match(r"^([A-Z]+) is at (\d+),(\d+)$", line):
        return m.group(1), AT, int(m.group(2)), int(m.group(3))
    elif m := re.match(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$", line):
        return m.group(1), FROM, m.group(4), int(m.group(2)), int(m.group(3))
    elif m := re.match(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$", line):
        return m.group(1), BETWEEN, m.group(2), m.group(3)
    else:
        raise ValueError(line)

assert ("A", AT, 10606, 13707) == parse1("A is at 10606,13707")
assert ("B", FROM, "A", 17, -161) == parse1("B is +17,-161 from A")
assert ("D", BETWEEN, "E", "B") == parse1("D is between E and B")

def parse(input_lines: list):
    instructions = (parse1(line) for line in input_lines)
    return {k: i for k, i in enumerate(instructions)}

def sources(instr, include_key=False):
    key = instr[0]
    if instr[1] == AT:
        return [key] if include_key else []
    elif instr[1] == FROM:
        return [key, instr[2]] if include_key else [instr[2]]
    elif instr[1] == BETWEEN:
        return [key, instr[2], instr[3]] if include_key else [instr[2], instr[3]]
    else:
        raise ValueError(instr)

def closure(seed: str, sets: list[set]):
    print("closure input", seed, len(sets))

    needed = set(seed)
    sets_copy = {k: s for k, s in enumerate(sets)}
    while True:
        # loop thru all instructions and add any new symbols
        # break if no progress from that, else repeat
        processed = set()
        for k, symbols in sets_copy.items():
            if not needed.isdisjoint(symbols):
                processed.add(k)
                needed.update(symbols)
        if len(processed) > 0:
            for k in processed:
                sets_copy.pop(k)
        else:
            break

    return needed

#assert {"A", "B", "C", "D"} == closure("A", [{"A", "B"}, {"B", "C"}, {"C", "D"}, {"E", "F"}]), closure("A", [{"A", "B"}, {"B", "C"}, {"D", "F"}])
#assert {"A"} == closure("A", [{"E", "F"}]), closure("A", [{"E", "F"}])
#assert {"HFMTW", "X", "CM", "RDJ"} == closure(seed="X", sets=[{"HFMTW", "X", "CM"}, {"HFMTW", "RDJ", "CM"}, {"Y"}]), closure(seed="X", sets=[{"HFMTW", "X", "CM"}, {"HFMTW", "RDJ", "CM"}])
#assert ["HFMTW", "X", "CM"] == sources(parse1("HFMTW is between X and CM"), include_key=True), sources(parse1("HFMTW is between X and CM"), include_key=True)
#assert ["HFMTW", "RDJ", "CM"] == sources(parse1("HFMTW is between RDJ and CM"), include_key=True), sources(parse1("HFMTW is between RDJ and CM"), include_key=True)


def linalg_solve(instructions: dict, target):
    print("len instructions", len(instructions))
    symbols_needed = closure(target, [set(sources(instr, include_key=True)) for instr in instructions.values()])
    
    print("symbols_needed", len(symbols_needed))
    instr_needed = [i for i in instructions.values() if not symbols_needed.isdisjoint(sources(i, include_key=True))]

    symbols_list: list[str] = list(symbols_needed)
    symbol_index = {s: n for n, s in enumerate(symbols_list)}
    print(f"{target} index: {symbol_index[target]}")
    A = np.zeros(shape=(len(instr_needed), len(symbols_list)), dtype=int)
    B = np.zeros(shape=(len(instr_needed), 2), dtype=int)
    for m, instr in enumerate(instr_needed):
        if instr[1] == AT:
            A[m, symbol_index[instr[0]]] = 1
            B[m, 0] = instr[2]
            B[m, 1] = instr[3]
        elif instr[1] == FROM:
            A[m, symbol_index[instr[0]]] = 1
            A[m, symbol_index[instr[2]]] = -1
            B[m, 0] = instr[3]
            B[m, 1] = instr[4]
        elif instr[1] == BETWEEN:
            A[m, symbol_index[instr[0]]] = 2
            A[m, symbol_index[instr[2]]] = -1
            A[m, symbol_index[instr[3]]] = -1
        else:
            raise ValueError(instr)
    print("A", A.shape)
    print("B", B.shape)

    def echelon(A: np.ndarray, B: np.ndarray):
        M, N = A.shape
        current_row = -1
        for n in range(N):
            if np.all(A[current_row+1:, n] == 0):
                # skip columns zero below
                continue
            current_row += 1
            pivot_row = -1
            for m in range(current_row, M):
                # find pivot_row we can normalize to 1
                if (pivot := A[m, n]) != 0:
                    if pivot == 1:
                        pivot_row = m
                        break
                    elif pivot == -1:
                        A[m, :] *= pivot
                        B[m, :] *= pivot
                        pivot_row = m
                        break
                    elif np.all(np.mod(A[m, :], abs(pivot)) == 0) and np.all(np.mod(B[m, :], abs(pivot)) == 0):
                        A[m, :] //= pivot
                        B[m, :] //= pivot
                        pivot_row = m
                        break

            if pivot_row == -1:
                # have to accept another pivot row, which we must leave
                for m in range(current_row, M):
                    if A[m, n] != 0:
                        assert A[m, n] != 1
                        if A[m, n] < 0:
                            A[m, :] *= -1
                            B[m, :] *= -1
                        pivot_row = m

            if not pivot_row >= current_row:
                assert pivot_row >= current_row

            if pivot_row > current_row:
                # swap pivot row with next_row
                for nn in range(N):
                    Atemp = A[pivot_row, nn]
                    A[pivot_row, nn] = A[current_row, nn]
                    A[current_row, nn] = Atemp
                for nn in range(2):
                    Btemp = B[pivot_row, nn]
                    B[pivot_row, nn] = B[current_row, nn]
                    B[current_row, nn] = Btemp
            for m in range(M):
                # zero out other elements in column
                if m != current_row and A[m, n] != 0 and A[m, n] % A[current_row, n] == 0:
                    mult = A[m, n] // A[current_row, n]
                    A[m, :] -= mult * A[current_row, :]
                    B[m, :] -= mult * B[current_row, :]

        # one pass to normalize any rows with leading non-1
        for m in range(M):
            for n in range(N):
                if A[m, n] != 0:
                    # pivot element, normalize row if needed and possible
                    if A[m, n] != 1:
                        gcd = np.gcd.reduce(A[m, :])
                        if np.all(np.mod(B[m, :], gcd) == 0):
                            A[m, :] //= gcd
                            B[m, :] //= gcd
                    break

        values = {}
        solved_rows = set({})

        target_index = symbol_index[target]

        for iterations in range(10):
            if target_index in values:
                break

            print("iter", iterations, "vals", len(values))
            relations = {}
            indeterminates = {}

            # solve what we can directly
            for m in range(M-1, -1, -1):
                if m in solved_rows:
                    continue

                nonzero = [n for n in range(N) if A[m, n] != 0]
                rhs1, rhs2 = B[m, 0], B[m, 1]
                determinate = [n for n in nonzero if n in values]
                for n in determinate:
                    c = A[m, n]
                    v1, v2 = values[n]
                    rhs1 -= c * v1
                    rhs2 -= c * v2

                all_indeterminate = [(n, A[m, n]) for n in nonzero if n not in values]

                # try to find relations between indeterminates
                for rel, rel_val in relations.items():
                    our_keys = [nn for (nn, _) in all_indeterminate]
                    rel_keys = [nn for (nn, _) in rel]
                    common = [nn for nn in our_keys if nn in rel_keys]
                    if len(common) == len(rel_keys) < len(our_keys):
                        our_coefficients = [c for (nn, c) in all_indeterminate if
                            nn in common]
                        rel_coefficients = [c for (nn, c) in rel if nn in common]
                        factor = our_coefficients[0] / rel_coefficients[0]
                        rel_val_1, rel_val_2 = rel_val
                        if abs(factor) == 1:
                            rel_val_1 *= factor
                            rel_val_2 *= factor
                        else:
                            if rel_val_1 % factor == 0:
                                rel_val_1 //= factor
                            else:
                                print("need to divide by factor :-/")
                                rel_val_1 /= factor
                            if rel_val_2 % factor == 0:
                                rel_val_2 //= factor
                            else:
                                print("need to divide by factor :-/")
                                rel_val_2 /= factor

                        rhs1 -= rel_val_1
                        rhs2 -= rel_val_2

                        all_indeterminate = [x for x in all_indeterminate if x[0] not in common]

                if len(all_indeterminate) == 1:
                    [(n, c)] = all_indeterminate
                    if rhs1 % c == 0 and rhs2 % c == 0:
                        v1, v2 = rhs1 // c, rhs2 // c
                    else:
                        v1, v2 = rhs1 / c, rhs2 / c
                    values[n] = (v1, v2)
                    solved_rows.add(m)
                else:
                    print(f"row {m} could not be solved, recording relation ...")
                    relations[tuple(all_indeterminate)] = (rhs1, rhs2)

        i = symbol_index[target]
        v = values[i]
        return int(v[0]), int(v[1])

    return echelon(A, B)

def parta(instructions):
    return linalg_solve(instructions, "SHOVEL")
#    return find(instructions, "SHOVEL")

def partb_1(instructions: dict):
    return linalg_solve(instructions, "X")

def partb(instructions):
    return partb_1(instructions)

test_lines = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""".splitlines()
test_input = parse(test_lines)
assert (10185,13797) == parta(test_input), parta(test_input)

input = parse(input_lines)
assert (12663, 19080) == parta(input), parta(input)

assert (17132, 18989) == partb(input), partb(input)