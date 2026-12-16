"""Direct vector inequality verification of profile outputs and independent constraint-search
certificates for nondominance. Coverage search uses each uncovered witness as a branching
constraint, not the Cartesian assignment enumeration of design.py. No numerical optimizer.
"""
from pathlib import Path
import csv,gzip,json
from fractions import Fraction as F
from functools import lru_cache
import numpy as np
P=Path(__file__).resolve().parents[1];O=P/'results';D=10**15;E=35*D//100;J=['base','near','mid','deep'];H=['latest','last3','full'];R=[F(x) for x in ['.35','.25','.20','.15','.10','.099','.075','.05','.025','0']];Q=[(None,F('.35'))]+[(h,r) for h in H for r in R]; A=[(int(h is not None),int(h is not None and r<F('.35')),{None:0,'latest':1,'last3':3,'full':12}[h],int(r*D)) for h,r in Q]
with gzip.open(O/'all_strict_pairs_ref0.csv.gz','rt') as f:rs=[r for r in csv.DictReader(f) if min(int(r[q]) for q in ['pm','nm','im'])>E]
S=np.array([r['site'] for r in rs]);N=len(rs);X=np.array([[int(r[j+'_'+h]) for j in J for h in H] for r in rs],np.int64).reshape(-1,4,3);C=np.zeros((N,124),bool)
for j in range(4):
 for i,(h,r) in enumerate(Q):
  if h is not None:C[:,31*j+i]=X[:,j,H.index(h)]>2*int(r*D)
# Reduce duplicate selected assignment columns, verify all reported objective and per-site counts.
prof=list(csv.DictReader((O/'design_profile_optima.csv').open())); cache={};sites={s:S==s for s in sorted(set(S))}
for r in prof:
 c=tuple(int(x) for x in r['options'].split(','))
 if c not in cache:
  m=C[:,[j*31+i for j,i in enumerate(c)]].any(1);cache[c]=(int((~m).sum()),{s:int(((~m)&v).sum()) for s,v in sites.items()})
 total,by=cache[c];assert total==int(r['pooled_unresolved']);assert all(n==int(r[s+'_unresolved']) for s,n in by.items());assert (by['HT2024'] if r['cohort']=='train' else total)==int(r['objective_unresolved']);a=[A[i] for i in c];assert [sum(x[0] for x in a),sum(x[1] for x in a),sum(x[2] for x in a),min(x[3] for x in a)]==[int(r['roles']),int(r['upgrades']),int(r['max_samples']),int(F(r['min_radius_K'])*D)]
print('direct design counts verified',len(prof),flush=True)
# Feasibility with resource caps and radius floor: independent branch-on-uncovered-constraint solver.
# Duplicate coverage constraint rows removed, and implied constraints dropped. This is exact
# only for universal coverage, never used for unresolved counts.
front=list(csv.DictReader((O/'zero_conflict_pareto.csv').open()));checks=[]
for cohort in ['train','pooled']:
 cc=np.unique(C[S=='HT2024'] if cohort=='train' else C,axis=0)
 def tobits(x):return int.from_bytes(np.packbits(x,bitorder='little').tobytes(),'little')
 for r in [x for x in front if x['cohort']==cohort]:
  lim=tuple(int(r[x]) for x in ['roles','upgrades','max_samples']);floor=int(F(r['min_radius_K'])*D);base=(r['rule']=='base_required');higher=next((int(v*D) for v in sorted(R) if int(v*D)>floor),None)
  def search(caps,minr):
   allowed=[i for i in range(124) if i%31 and A[i%31][3]>=minr and all(A[i%31][k]<=caps[k] for k in range(3))]
   if not allowed:return False,0
   # Constraint masks: each row must include at least one of its allowed options.
   cs=set(tobits(z[allowed]) for z in cc)
   if 0 in cs:return False,0
   minimal=[]
   for z in sorted(cs,key=lambda x:(x.bit_count(),x)):
    if not any(x&z==x for x in minimal):minimal.append(z)
   rolemask=[sum(1<<k for k,i in enumerate(allowed) if i//31==j) for j in range(4)]; calls=0
   @lru_cache(None)
   def dfs(uncovered,used,cap):
    nonlocal calls;calls+=1
    valid=0
    for k,i in enumerate(allowed):
     if not ((used>> (i//31))&1) and all(A[i%31][t]<=cap[t] for t in range(3)):valid|=1<<k
    if not uncovered:return not base or bool(used&1) or bool(valid&rolemask[0])
    z=min((x&valid for x in uncovered),key=lambda x:x.bit_count())
    if not z:return False
    while z:
     bit=z&-z;z-=bit;k=bit.bit_length()-1;i=allowed[k];a=A[i%31];
     if dfs(tuple(x for x in uncovered if not x&bit),used|(1<<(i//31)),tuple(cap[t]-a[t] for t in range(3))):return True
    return False
   ok=dfs(tuple(minimal),0,caps);return ok,calls
  ok,n=search(lim,floor);assert ok,(r,'feasible');ntest=0;calls=n
  for j in range(3):
   if lim[j]==0:continue
   q=list(lim);q[j]-=1;ok,n=search(tuple(q),floor);assert not ok,(r,j);ntest+=1;calls+=n
  if higher is not None:ok,n=search(lim,higher);assert not ok,(r,'floor');ntest+=1;calls+=n
  checks.append(dict(cohort=cohort,rule=r['rule'],design=r['design'],feasible=True,strict_improvement_infeasible=ntest,search_nodes=calls));print(cohort,r['rule'],ntest,flush=True)
with (O/'constraint_frontier_checks.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(checks[0]));w.writeheader();w.writerows(checks)
summary=dict(profile_rows_verified=len(prof),distinct_assignments_checked=len(cache),frontier_profiles_verified=len(checks),strict_improvement_infeasible_checks=sum(r['strict_improvement_infeasible'] for r in checks),solver='Exact branch on uncovered coverage constraint, independent of full Cartesian enumeration. No MILP needed; no infeasibility claims from a time-limited solver.')
(O/'independent_design_verification.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
