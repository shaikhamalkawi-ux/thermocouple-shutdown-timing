"""Exact, source-defined four-atom example from extended Appendix S16.
No plant measurements; no solver dependency.
"""
from fractions import Fraction as F
from itertools import combinations
import csv
import sys

RESTRICTED = [(F(1,2),F(1)),(F(0),F(4))]
EXPANDED = RESTRICTED+[(F(1),F(0)),(F(0),F(2))]

def optimum(atoms, cap):
    """Enumerate feasible vertices of the unit-simplex intersected by one cap."""
    cap=F(cap)
    if not 0 <= cap <= 1:
        raise ValueError("The declared example uses 0 <= cap <= 1")
    candidates=[age for residual,age in atoms if residual<=cap]
    for (r,a),(s,b) in combinations(atoms,2):
        if min(r,s)<=cap<=max(r,s) and r!=s:
            w=(cap-s)/(r-s)
            candidates.append(w*a+(1-w)*b)
    return min(candidates)

def rows():
    for i in range(101):
        rho=F(i,100)
        vs,vf=optimum(RESTRICTED,rho),optimum(EXPANDED,rho)
        assert vs==(F(1) if rho>=F(1,2) else 4-6*rho)
        assert vf==2-2*rho
        yield [str(rho),str(vs),str(vf),str(vs-vf)]

if __name__=="__main__":
    data=list(rows())
    assert data[0]==["0","4","2","2"]
    assert data[50]==["1/2","1","1","0"]
    assert data[-1]==["1","1","0","1"]
    if "--csv" in sys.argv:
        w=csv.writer(sys.stdout,lineterminator="\n")
        w.writerow(["rho","restricted_minimum","expanded_minimum","spatial_value"])
        w.writerows(data)
    else:
        print("PASS: 101 exact simplex-vertex comparisons and 3 endpoint checks.")
