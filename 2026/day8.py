import math
import queue
import re
from collections import defaultdict
from itertools import permutations
from math import perm
from pathlib import Path

import numpy as np

with open(Path("input") / Path("08.txt")) as f:
    input_lines = f.readlines()

def parse(lines):
    assert len(lines) == 3
    seed = lines[0].split(": ")[1].strip()
    start = int(lines[1].split(": ")[1])
    length = int(lines[2].split(": ")[1])
    return seed, start, length

def parta(seed: str, start: int, length: int):
    l = len(seed)
    step = 1
    write_pos = len(seed)
    result = [c for c in seed] + ((start+length-len(seed)) * [" "])
    while l < start+length:
        if len(result) < write_pos + step:
            result += step * [" "]
        for k in range(step):
            result[write_pos] = result[step-1+(step-1)-k]
            write_pos += 1
        l += step
        step += 1

    return "".join(result[start-1:start-1+length])

def partb(seed: str, start: int, length: int, big_N=100000000000000):
    n0 = len(seed)

    def loop(N, rev):
        # 1-based interval [N;N+length[ comes from [n0+n*(n+1)/2 + 1;n0+n*(n+1)/2 + 1 + n[ where n is root of n0 + n*(n+1)/2 - N + 1
        # N comes from pos -(N - (n0 + n*(n+1)/2)) from end, and length places leftwards
        # end is n0 + n*(n+1)/2 + n = n0 + n*(n+3)/2
        def root(M):
            if M <= n0:
                return None
            d = 1 + 8 * (M - n0 - 1)
            n = int((-1 + math.sqrt(d))/2) # the positive root, rounded down
            return n

        n, n1 = root(N), root(N + length - 1)
        if N <= n0 or n != n1:
            # our interval is not completely contained in image of [n,2n[,
            # so recursion can't go any further, and we need to forward-evaluate now
            args = seed, N, length
            return "".join(reversed(parta(*args))) if rev else parta(*args)

        # find new interval for recursion
        k = N - (n0 + int(n*(n+1)/2) + 1)
        Nnext = 2*n - k - length + 2  # start point of the new interval we need
        return loop(N=Nnext, rev=not rev)

    return loop(big_N + start, rev=False)

test_lines = """Seed: abcde
Password start: 60
Password length: 8""".splitlines()
test_input = parse(test_lines)
assert "dceacbed" == parta(*test_input), parta(*test_input)

input = parse(input_lines)
assert "shjgrcqwhjqcshqc" == parta(*input), parta(*input)

for k in range(10, 1000):
    i = ("abcde", k, 8)
    a = parta(*i)
    b = partb(*i, big_N=0)
    assert b == a, f"{i}: b={b} != a={a}"

assert partb(*test_input, big_N=0) == parta(*test_input)

assert "csjhwqgrccjgrcsh" == partb(*input)