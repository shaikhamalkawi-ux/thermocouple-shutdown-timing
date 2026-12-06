"""Exact arithmetic for fixed-panel event-label overlap (S41 specialization).
This source-only tool does not acquire or authenticate plant measurements.
"""
import argparse
import csv
import json
from fractions import Fraction as F
from itertools import combinations

ROLES = ('near', 'mid', 'deep')
MENUS = tuple(s for k in range(4) for s in combinations(ROLES, k))


def classify(base_gap, history_gaps, margins, d, e, menu=ROLES):
    """Gaps and margins must be exact nonnegative/positive decimal or rational inputs.
    The three margins refer to the positive peak, negative peak, and initial label,
    after orienting the threshold. Closed observation boxes overlap at equality;
    the sufficient strict reference margin excludes equality.
    """
    d, e = F(d), F(e)
    if d < 0 or e < 0 or set(history_gaps) != set(ROLES):
        raise ValueError('Invalid radii or channel set')
    if len(margins) != 3 or not set(menu).issubset(ROLES):
        raise ValueError('Invalid margins or menu')
    gaps = [F(base_gap)] + [F(history_gaps[k]) for k in ROLES]
    if min(gaps) < 0:
        raise ValueError('Negative gap')
    lower = max([gaps[0]] + [F(history_gaps[k]) for k in menu]) / 2
    upper = min(map(F, margins))
    return lower, upper, lower <= d and e < upper


def summarize(rows, d='0.35', e='0.35'):
    """Count conflicts on a supplied, already admitted fixed panel, not a new search."""
    result = {}
    for z in rows:
        if z.get('history_missing', '').strip().lower() not in ('', 'false', '0'):
            raise ValueError('Incomplete history: do not silently admit')
        gaps = json.loads(z['history_gaps'])
        margins = [z[k] for k in ('positive_margin_exact', 'negative_margin_exact', 'initial_margin_exact')]
        values = [classify(z['base_gap_exact'], gaps, margins, d, e, s)[2] for s in MENUS]
        for site in (z['site'], 'ALL'):
            if z['site'] == 'ALL':
                raise ValueError('Expected individual site rows')
            entry = result.setdefault(site, {'witnesses': 0, **{'+'.join(s) or 'base': 0 for s in MENUS}})
            entry['witnesses'] += 1
            for s, ok in zip(MENUS, values):
                entry['+'.join(s) or 'base'] += int(ok)
    return result


def self_test():
    g = {'near': '1', 'mid': '0.2', 'deep': '0.4'}
    m = ['1', '0.8', '3']
    assert classify('0.3', g, m, '0.35', '0.35', ()) == (F(3,20), F(4,5), True)
    assert not classify('0.3', g, m, '0.35', '0.35')[2]
    assert classify('0.3', g, m, '0.5', '0.35')[2]
    assert not classify('0.3', g, m, '0.5', '0.8')[2]
    assert not classify('0.3', g, m, '0.149', '0.35', ())[2]
    assert classify('0.3', g, m, '0.15', '0.35', ())[2]
    for k in range(101):
        d = F(k,100)
        for s in MENUS:
            for t in MENUS:
                if set(s).issubset(t):
                    assert not classify('0.3', g, m, d, '0.35', t)[2] or classify('0.3', g, m, d, '0.35', s)[2]
    print('PASS: 6 boundary tests and 2727 synthetic nested-menu implications')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ledger', help='Authorized S41 fixed-panel CSV (not distributed here)')
    p.add_argument('--input-radius', default='0.35')
    p.add_argument('--reference-radius', default='0.35')
    p.add_argument('--self-test', action='store_true')
    a = p.parse_args()
    if a.self_test or not a.ledger:
        self_test()
    if a.ledger:
        with open(a.ledger, newline='', encoding='utf-8') as f:
            print(json.dumps(summarize(csv.DictReader(f), a.input_radius, a.reference_radius), indent=2))
