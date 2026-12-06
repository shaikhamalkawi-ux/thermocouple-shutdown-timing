"""Independent exact-arithmetic checks of the two synthetic DGIG examples."""
import csv
from pathlib import Path
from fractions import Fraction as F
from itertools import product

with Path(__file__).with_name("example_inputs.csv").open(newline="") as stream:
    rows = list(csv.DictReader(stream))

def trace(case, key):
    return [F(r[key]) for r in rows if r["scenario"] == case]

def first_set(x, q, e):
    # Direct exhaustive enumeration of the feasible binary labels per sample.
    options = [[v for v, ok in [(0, t-e < q), (1, t+e >= q)] if ok] for t in x]
    return {next((i for i, v in enumerate(labels) if v), "C") for labels in product(*options)}

def verify(case, menu, q, d, e):
    a, b = trace(case, "base_A_C"), trace(case, "base_B_C")
    if menu != "base":
        xa, xb = trace(case, "extra_A_C"), trace(case, "extra_B_C")
        a += xa[-1:] if menu == "current" else xa
        b += xb[-1:] if menu == "current" else xb
    overlap = all(max(v-d, w-d) <= min(v+d, w+d) for v, w in zip(a,b))
    x, y = trace(case, "reference_A_C"), trace(case, "reference_B_C")
    stable = x[0]+e < q and max(x)-e > q and max(y)+e < q
    return overlap, stable and overlap, first_set(x,q,e), first_set(y,q,e)

if __name__ == "__main__":
    cases = [
        ("history","base","0.35","0.35",True,True),
        ("history","current","0.35","0.35",True,True),
        ("history","history","0.35","0.35",False,False),
        ("history","history","0.50","0.35",True,True),
        ("overlap","history","0.35","0.35",True,True),
        ("overlap","history","0.35","0.80",True,False),
        ("history","base","0.15","0.35",True,True),
        ("history","base","0.14","0.35",False,False),
    ]
    for c,m,d,e,o,s in cases:
        assert verify(c,m,F(80),F(d),F(e))[:2] == (o,s), (c,m,d,e)
    assert verify("history","base",F(80),F("0.35"),F("0.35"))[2:] == ({2},{"C"})
    print("PASS: 8 pair tests and 2 event-set checks; synthetic examples only.")
