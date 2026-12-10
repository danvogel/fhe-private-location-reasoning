"""Synthetic conference experiment. One row represents one simulated phone.
Each phone has four cells (X early, Y early, X late, Y late).
Each cell holds (registration seen, bridge seen, table seen, allow left, allow right).
Permissions explicitly cover this indirect query. The plaintext oracle is test-only.
"""
from itertools import product

CASES = ("aligned", "staggered", "alternate", "withheld")

def phone(w, case, witnesses=8):
    if case not in CASES or witnesses not in (8,80) or not 0 <= w < witnesses:
        raise ValueError((w, case))
    left = w < witnesses // 2
    flip = (case == "alternate") or (case == "staggered" and not left)
    cell = ((0 if w % 4 < 2 else 3) ^ int(flip))
    rows = []
    for k in range(4):
        # The endpoint bit is shared across both bridge candidates in its time bin.
        here = int(k // 2 == cell // 2)
        rows.append((here * left, int(k == cell), here * (not left),
                     int(left), int(not left and case != "withheld")))
    return rows

def fixture(case, witnesses=8):
    if witnesses not in (8,80): raise ValueError("expected 8 or 80 witnesses")
    return [phone(w, case, witnesses) for w in range(witnesses)]

def oracle(phones):
    # Ordered roles. Distinct phone handles, matching bridge AND time.
    return sum(1 for i, j, k in product(range(len(phones)),range(len(phones)),range(4))
               if i != j and all(phones[i][k][x] for x in (0,1,3))
               and all(phones[j][k][x] for x in (1,2,4)))

def pack(rows):
    a,b,c,p,q = map(list,zip(*rows))
    return a+c, b+b, p+q

def rotate(x,k):
    return x[k:]+x[:k]

def add(a,b):
    return [x+y for x,y in zip(a,b)]

def mul(a,b):
    return [x*y for x,y in zip(a,b)]

def packed(phones):
    # Exactly one period of a repeating 8-slot layout. No per-phone output.
    prefix = [0]*8
    paths = [0]*8
    for row in phones:
        endpoint, bridge, permission = pack(row)
        legs = mul(mul(endpoint,bridge),permission)
        paths = add(paths,mul(legs,rotate(prefix,4)))
        prefix = add(prefix,legs)
    for stride in (1,2,4):
        paths = add(paths,rotate(paths,stride))
    return paths

if __name__ == '__main__':
    for case in CASES:
        rows=fixture(case)
        expected=oracle(rows)
        assert packed(rows)==[expected]*8
        print(case,expected)
