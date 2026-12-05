from collections import defaultdict
from pathlib import Path

test_input = """
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""
lines = test_input.split()

with open(Path("input") / Path("01.txt")) as f:
    lines = f.readlines()

items = defaultdict(int)
for s in lines:
    i = int(s)
    items[i] += 1

snd = lambda kv: kv[1]
ts = sorted(items.items(), key=snd, reverse=True)
a, b, c = [k for k, v in ts][:3]
print(a*b*c)

a, b, c = [k for k, v in ts][-3:]
print(a*b*c)
