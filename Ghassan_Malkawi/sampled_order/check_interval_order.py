"""Conditional order of first transitions on a common sampling grid, synthetic examples.
Assume faithful binary snapshots, no hidden earlier transitions, known consecutive brackets,
and an explicitly hypothetical nonnegative total relative offset bound B. Not clock calibration.
"""
from fractions import Fraction as F

def conditional_order(d,h,B=0):
    d,h,B=map(F,(d,h,B))
    if h<=0 or B<0:raise ValueError('h must be positive, B nonnegative')
    lo,hi=d-h-B,d+h+B
    # Difference lies in the OPEN interval (lo,hi).
    return 'after' if lo>=0 else 'before' if hi<=0 else 'unresolved'

if __name__=='__main__':
    checks=[((0,60,0),'unresolved'),((60,60,0),'after'),((-60,60,0),'before'),((60,60,1),'unresolved'),((-120,60,1),'before'),((-120,60,61),'unresolved')]
    for args,want in checks:assert conditional_order(*args)==want
    print('PASS: 6 constructed conditional-order checks. No source or physical order certification.')
