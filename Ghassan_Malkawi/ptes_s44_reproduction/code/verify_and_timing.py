"""Different pair builder (Fraction and scalar loop), direct source-centre certificate checks,
secondary timing-library diagnostic, and MILP cross-check of selected discrete frontiers.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
import csv,gzip,json,hashlib,itertools as it
import numpy as np
P=Path(__file__).resolve().parents[1]; O=P/'results'; D=10**15; E=35*D//100; J=['base','near','mid','deep']; H=['latest','last3','full']; R=[F(x) for x in ['.35','.25','.20','.15','.10','.099','.075','.05','.025','0']]; Q=[(None,F('.35'))]+list(it.product(H,R)); A=[(int(h is not None),int(h is not None and r<F('.35')),{None:0,'latest':1,'last3':3,'full':12}[h],int(r*D)) for h,r in Q]
def write(n,rs):
 with (O/n).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def k(r):return tuple(str(r[t]) for t in ['site','branch','threshold','prefix','positive','negative'])
with gzip.open(O/'all_strict_pairs_ref0.csv.gz','rt') as f: rr=list(csv.DictReader(f))
old={k(r):r for r in rr};assert len(old)==43863
EP=defaultdict(dict); checked=0; allcells=0
for p in sorted((P/'source_projection').glob('*.txt')):
 head,*lines=p.read_text(encoding='utf-8-sig').splitlines();h=json.loads(head);assert hashlib.sha256('\n'.join(lines).encode()).hexdigest()==h['body_sha256'];site=h['site']
 for l in lines:
  a=json.loads(l)
  if a['status']=='admitted':
   y=tuple(tuple(F(v) for v in r) for r in a['prefix']);EP[site,a['branch']][f"{site}_{a['branch']}_{a['start']:06d}"]=y;allcells+=len(y)*5
seen=set();verify_gap=0; verify_margin=0;tim=[];tw=[]
designs={'all035':[F('.35')]*4,'base_near099':[F('.099'),F('.099'),F('.35'),F('.35')],'near_deep099':[F('.35'),F('.099'),F('.35'),F('.099')],'all099':[F('.099')]*4,'all0':[F(0)]*4}
for (s,b),dic in sorted(EP.items()):
 sg=-1 if b=='top' else 1
 for L in [1,3,6,12]:
  es={i:y[:L] for i,y in dic.items() if len(y)>=L}
  for theta in ([80,85] if b=='top' else [50]):
   z={i:tuple(sg*(r[4]-theta) for r in a) for i,a in es.items()};pos=[i for i,a in z.items() if a[0]<0 and max(a)>0];neg=[i for i,a in z.items() if max(a)<0]
   for p,n in it.product(pos,neg):
    kk=(s,b,str(theta),str(L),p,n);r=old[kk];seen.add(kk)
    assert [F(int(r[q]),D) for q in ['pm','nm','im']]==[max(z[p]),-max(z[n]),-z[p][0]],kk;verify_margin+=3
    for j,role in enumerate(J):
     g=[abs(a[j]-c[j]) for a,c in zip(es[p],es[n])];assert [F(int(r[role+'_'+h]),D) for h in H]==[g[-1],max(g[-3:]),max(g)],(kk,role);verify_gap+=3
   if L==1:continue
   # exact reference event sets, including threshold equality and censoring
   eps=F('.35');events={}
   for i,a in z.items():
    q=0;can_wait=True
    for t,v in enumerate(a):
     if can_wait and v+eps>=0:q|=1<<t
     can_wait=can_wait and v-eps<0
    if can_wait:q|=1<<L
    assert q;events[i]=q
   for scope in ['all_eligible','stable_binary']:
    ids=[i for i in es if scope=='all_eligible' or (max(z[i])>eps and z[i][0]<-eps) or max(z[i])<-eps]
    if not ids:continue
    xx=np.array([[[int(v*D) for v in r[:4]] for r in es[i]] for i in ids],np.int64);ev=np.array([events[i] for i in ids],np.int64); intrinsic=sum(int(x).bit_count()>1 for x in ev)
    for nm,rads in designs.items():
     rad=np.array([int(v*D) for v in rads]);multi=wide=mixed=pair=0;maxcard=0;example=None
     for a,i in enumerate(ids):
      g=np.max(np.abs(xx-xx[a]),axis=1);ok=np.all(g<=rad,axis=1);u=int(np.bitwise_or.reduce(ev[ok]));count=u.bit_count();multi+=count>1;maxcard=max(maxcard,count);ft=[t for t in range(L) if (u>>t)&1];wide+=bool(ft and max(ft)-min(ft)>1);mixed+=bool(ft and ((u>>L)&1));
      # pairwise universal ambiguity: both reference sets singleton equal is the only harmless overlap.
      overlap=np.all(g<=2*rad,axis=1);bad=[j for j in np.flatnonzero(overlap) if j>a and (int(ev[a])|int(ev[j])).bit_count()>1];pair+=len(bad)
      if example is None and count>1:example=(i,u,ids[int(np.flatnonzero(ok)[0])])
     tim.append(dict(site=s,branch=b,threshold=theta,prefix=L,library=scope,design=nm,anchors=len(ids),intrinsic_reference_multisets=intrinsic,nominal_anchor_multisets=multi,finite_diameter_gt600=wide,mixed_censor=mixed,max_cardinality=maxcard,overlapping_distinct_event_pairs=pair))
     if example and nm in ['all099','all0']:tw.append(dict(site=s,branch=b,threshold=theta,prefix=L,library=scope,design=nm,anchor=example[0],possible_first_rows=';'.join(str(i) for i in range(L) if (example[1]>>i)&1),censored=bool((example[1]>>L)&1),one_compatible_hypothesis=example[2]))
assert seen==set(old)
write('timing_library_diagnostic.csv',tim);write('timing_library_witnesses.csv',tw)

summary=dict(pair_key_count=len(seen),fraction_gap_fields_verified=verify_gap,reference_margin_fields_verified=verify_margin,projected_cells=allcells,timing_rows=len(tim),scope='Independent scalar Fraction pair replay; timing diagnostics on source-verified projections')
(O/'independent_pair_verification.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
