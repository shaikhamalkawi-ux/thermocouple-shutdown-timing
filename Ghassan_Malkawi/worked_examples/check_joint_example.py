"""Exact finite verification of the constructed two-cycle example only."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
j=json.loads(Path(__file__).with_name('joint_example.json').read_text(),parse_float=F)
cycles={k:[tuple(F(v) for v in x) for x in rows] for k,rows in j['cycles'].items()}
train=[(tuple(F(v) for v in x),y) for k,y in [('continue',0),('off',1)] for x in j['training'][k]]
pts=sorted(set(x for x,y in train)|{x for c in cycles.values() for x in c})
le=lambda x,y: all(a<=b for a,b in zip(x,y))
ix={x:i for i,x in enumerate(pts)}
models=[]
for m in product((0,1),repeat=len(pts)):
    if any(m[ix[x]]>m[ix[y]] for x in pts for y in pts if le(x,y)):continue
    if any(m[ix[x]]!=y for x,y in train):continue
    models.append(m)
def events(m):
    return {k:next((x[0] for x in rows if m[ix[x]]),None) for k,rows in cycles.items()}
possible=[events(m) for m in models]
choices={k:[x[0] for x in rows if j['recorded_off_age'][k]-j['allowance']<=x[0]<=j['recorded_off_age'][k]] for k,rows in cycles.items()}
rows=[]
for a,b in product(choices['A'],choices['B']):
    labels=train+[(x,int(x[0]==t)) for k,t in [('A',a),('B',b)] for x in cycles[k] if x[0]<=t]
    corner_ok=not any(le(p,n) for p,y in labels if y==1 for n,z in labels if z==0)
    enum_ok=any(e['A']==a and e['B']==b for e in possible)
    assert corner_ok==enum_ok
    rows.append({'A':int(a),'B':int(b),'compatible':enum_ok})
assert [(r['A'],r['B']) for r in rows if r['compatible']]==[(3,3),(3,4)]
print(json.dumps({'cases':rows,'scope':'constructed finite example only','all_pass':True},indent=2))
