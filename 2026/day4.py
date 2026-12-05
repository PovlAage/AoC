from collections import defaultdict
from pathlib import Path

rainbow = "roygbv"
indices = { rainbow[i]: i for i in range(len(rainbow))}

with open(Path("input") / Path("04.txt")) as f:
    input = [l.strip() for l in f]

def exists(barcode: str, k):
    instr = ["."] * k
    for i, c in enumerate(barcode):
        if c == '?':
            continue
        m = i % k 
        if instr[m] == '.':
            instr[m] = c
        else:
            if instr[m] != c:
                return False
    return True

def minlen(barcode):
    for k in range(1, len(barcode) + 1):
        if exists(barcode, k):
            return k
    raise Exception("err nothing found")

assert minlen('rgbrgbrgbr') == 3
assert minlen('?rv') == 2
assert minlen('o??v???y') == 5
assert minlen('??bg?v??') == 4
assert minlen('??b?????') == 1
assert minlen('???') == 1
assert sum(minlen(instr) for instr in input) == 7874

testlines = """
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r""".splitlines()

assert minlen("".join(testlines)) == 16
assert minlen("".join(input)) == 1772