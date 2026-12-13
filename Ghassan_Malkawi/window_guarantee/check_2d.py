"""Independent small finite-domain proof check: 2D age/one scalar and zero radius.
No physical results, no DEV1 imports. General cover oracle enumerates subsets;
second oracle enumerates every monotone labeling of the distinct observed centers.
"""
import itertools as I, random, json, hashlib
from pathlib import Path
rng=random.Random(20261208)

def le(x,y): return all(a<=b for a,b in zip(x,y))
def maximal(seq):
 s=set(seq); return sorted(x for x in s if not any(x!=y and le(x,y) for y in s))
def minimal(seq):
 s=set(seq); return sorted(x for x in s if not any(x!=y and le(y,x) for y in s))
def calc(train, target, W):
 p0={x for x,y in train if y}; n0={x for x,y in train if not y}
 pos={c[-1] for c in target}; neg={x for c in target for x in c[:-1]}
 bp=[x for x in minimal(pos|p0) if x not in p0]; bn=[x for x in maximal(neg|n0) if x not in n0]
 U=maximal(x for c in target for x in c[:-1] if c[-1][0]-x[0]>W and not any(le(x,n) for n in n0))
 # Distinct maximal points ordered by increasing age have strictly decreasing scalar coordinate.
 assert all(U[i][0]<U[i+1][0] and U[i][1]>U[i+1][1] for i in range(len(U)-1))
 ints=[]
 for b in bn:
  ids=[j for j,x in enumerate(U) if le(x,b)]
  if ids:
   assert ids==list(range(min(ids),max(ids)+1)); ints.append((min(ids),max(ids),b))
 j=0;sel=[];pack=[]
 while j<len(U):
  cand=[q for q in ints if q[0]<=j<=q[1]]
  assert cand; best=max(cand,key=lambda z:(z[1],z[2])); sel.append(best[2]);pack.append(j);j=best[1]+1
 assert all(sum(a<=x<=b for x in pack)<=1 for a,b,_ in ints)
 assert all(any(le(x,b) for b in sel) for x in U)
 return len(bp)+len(sel),bp,sel,pack

def oracle(train, cycles, W):
 # Explicit all monotone maps on the finite centers, no use of extreme formulas.
 labels={x:0 for c in cycles for x in c[:-1]}; labels.update({c[-1]:1 for c in cycles})
 assert all(labels[x]==y for x,y in train)
 pts=sorted(labels); n=len(pts); idx={x:i for i,x in enumerate(pts)}
 known=dict(train); pairs=[(i,j) for i,x in enumerate(pts) for j,y in enumerate(pts) if i!=j and le(x,y)]
 bad=[]; maps=0
 for bits in range(1<<n):
  if any(((bits>>i)&1)>((bits>>j)&1) for i,j in pairs):continue
  if any(((bits>>idx[x])&1)!=y for x,y in known.items()):continue
  maps+=1
  ok=True
  for c in cycles:
   t=next((x[0] for x in c if bits>>idx[x]&1),None)
   if t is None or t<c[-1][0]-W:ok=False;break
  if not ok:
   err=sum(1<<i for i,x in enumerate(pts) if (bits>>i&1)!=labels[x]);assert err;bad.append(err)
 eligible=[1<<i for i,x in enumerate(pts) if x not in known]
 for k in range(len(eligible)+1):
  for sub in I.combinations(eligible,k):
   z=sum(sub)
   if all(z&e for e in bad):return k,maps,len(bad)
 raise AssertionError('full labels must suffice')

count=0;maps=0;bad=0;nontriv=0;two=0;strict_reductions=0;max_cost=0
for test in range(600):
 # random monotone rule on age+scalar: f(a,T)=1 iff a+T>=6.
 cycles=[]
 for c in range(rng.choice([1,2])):
  stop=rng.randint(2,5); pts=[]
  for a in range(1,stop):pts.append((a,rng.randint(-2,5-a)))
  pts.append((stop,rng.randint(6-stop,8)));cycles.append(pts)
 lab={(x,0) for c in cycles for x in c[:-1]}|{(c[-1],1) for c in cycles}
 train=[(x,y) for x,y in sorted(lab) if rng.random()<.35]
 if len(cycles)==2:two+=1
 vals=[]
 for W in sorted({0,1,2,3,5}):
  opt,p,n,pack=calc(train,cycles,W);ref,nm,nb=oracle(train,cycles,W)
  assert opt==ref,(cycles,train,W,opt,ref);count+=1;maps+=nm;bad+=nb;nontriv+=bool(pack);max_cost=max(max_cost,opt);vals.append(opt)
 assert all(a>=b for a,b in zip(vals,vals[1:]));strict_reductions+=vals[-1]<vals[0]
result={'status':'PASS','seed':20261208,'synthetic_cases':600,'two_cycle_cases':two,'windows_per_case':5,'independent_exact_optimum_comparisons':count,'enumerated_training_compatible_map_instances_across_windows':maps,'violating_map_instances_across_windows':bad,'nonempty_negative_packing_cases':nontriv,'cases_with_strict_relaxation_reduction':strict_reductions,'max_label_count':max_cost,'scope':'constructed finite zero-radius, exact age + one current scalar; repeated map counts across windows, not physical tests'}
Path(__file__).with_name('check_2d_results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
