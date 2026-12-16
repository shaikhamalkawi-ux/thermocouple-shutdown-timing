"""Exact discrete designs, full witness masks, fixed training selection and retrospective transfer."""
from pathlib import Path
import csv,gzip,json,itertools as it
from fractions import Fraction as F
from collections import Counter
import numpy as np
O=Path(__file__).resolve().parents[1]/'results'; D=10**15; E=35*D//100
J=['base','near','mid','deep']; H=['latest','last3','full']; R=[int(F(x)*D) for x in ['.35','.25','.20','.15','.10','.099','.075','.05','.025','0']]; Q=[(None,E)]+list(it.product(H,R)); A=[(int(h!=None),int(h!=None and r<E),{None:0,'latest':1,'last3':3,'full':12}[h],r) for h,r in Q]
def write(n,rows):
 with (O/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def key(r):return '|'.join(r[k] for k in ['site','branch','threshold','prefix','positive','negative'])
def desc(c):return '|'.join(j+':'+(str(Q[i][0])+'@'+str(F(Q[i][1],D)) if i else 'absent') for j,i in zip(J,c))
with gzip.open(O/'all_strict_pairs_ref0.csv.gz','rt') as f: rows=[r for r in csv.DictReader(f) if min(int(r[x]) for x in ['pm','nm','im'])>E]
N=len(rows);X=np.array([[int(r[j+'_'+h]) for j in J for h in H] for r in rows],dtype=np.int64).reshape(-1,4,3);S=np.array([r['site'] for r in rows]);B=np.array([r['branch'] for r in rows]);T=S=='HT2024'; nt=int(T.sum());assert (N,nt)==(25693,9337)
def bits(v):return int.from_bytes(np.packbits(v,bitorder='little').tobytes(),'little')
M=[];MT=[]
for j in range(4):
 a=[np.zeros(N,bool)]+[X[:,j,H.index(h)]>2*r for h,r in Q[1:]];M.append([bits(x) for x in a]);MT.append([bits(x[T]) for x in a])
sites={s:S==s for s in sorted(set(S))};sb={s:bits(v) for s,v in sites.items()}
def mask(c):return M[0][c[0]]|M[1][c[1]]|M[2][c[2]]|M[3][c[3]]
def row(c,p,**kw):
 m=mask(c);return dict(design=desc(c),options=','.join(map(str,c)),roles=p[0],upgrades=p[1],max_samples=p[2],min_radius_K=str(F(p[3],D)),**kw,**{s+'_unresolved':int(sites[s].sum())-(m&v).bit_count() for s,v in sb.items()},pooled_unresolved=N-m.bit_count())
def profile(c):return (sum(A[i][0] for i in c),sum(A[i][1] for i in c),sum(A[i][2] for i in c),min(A[i][3] for i in c))
# Exhaustive enumeration; tied profiles keep first option tuple. Test data never break training ties.
res={(c,b):{} for c in ['train','pooled'] for b in ['base_required','unrestricted']};counts=Counter();n=0
for a,b in it.product(range(31),repeat=2):
 m=M[0][a]|M[1][b];t=MT[0][a]|MT[1][b];u,v=A[a],A[b];p0=(u[0]+v[0],u[1]+v[1],u[2]+v[2],min(u[3],v[3]))
 for c,d in it.product(range(31),repeat=2):
  if not(a or b or c or d):continue
  u,v=A[c],A[d];p=(p0[0]+u[0]+v[0],p0[1]+u[1]+v[1],p0[2]+u[2]+v[2],min(p0[3],u[3],v[3]));z=(a,b,c,d);n+=1
  l=nt-(t|MT[2][c]|MT[3][d]).bit_count();g=N-(m|M[2][c]|M[3][d]).bit_count()
  for cohort,loss in [('train',l),('pooled',g)]:
   for rule in (['base_required','unrestricted'] if a else ['unrestricted']):
    k=cohort,rule;old=res[k].get(p)
    if old is None or loss<old[0]:res[k][p]=(loss,z)
    if loss==0:counts[k]+=1
assert n==31**4-1
out=[];front=[]
for (cohort,rule),tab in res.items():
 zero=[p for p,(l,c) in tab.items() if l==0];fr={p for p in zero if not any(q!=p and all(q[i]<=p[i] for i in range(3)) and q[3]>=p[3] for q in zero)}
 for p,(l,c) in sorted(tab.items()):
  r=row(c,p,cohort=cohort,rule=rule,objective_unresolved=l,pareto=p in fr);out.append(r)
  if p in fr:front.append(r)
write('design_profile_optima.csv',out);write('zero_conflict_pareto.csv',front)
opt=lambda h,r:Q.index((h,int(F(r)*D)))
ceil=[];retro=[];comp=[]
for scope,v in [('HT2024',T),('known_other',~T),('pooled',np.ones(N,bool))]:
 residual=v&(X[:,:,2].max(axis=1)<=2*E)
 for k in range(1,5):
  for js in it.combinations(range(4),k):
   for h in H:
    g=X[v][:,js,H.index(h)].max(axis=1);z=int(g.min());ii=np.flatnonzero(v)[g==z];ceil.append(dict(cohort=scope,roles='+'.join(J[j] for j in js),history=h,total=int(v.sum()),strict_supremum_K=str(F(z,2*D)),endpoint_conflicts=len(ii),positive_radius_possible=z>0,critical_witness=key(rows[int(ii[0])])) )
   g=X[residual][:,js,2].max(axis=1);z=int(g.min()) if len(g) else 2*E+1
   for r in ['.35','.1','.099','.075','.05','.025','0']:
    c=tuple(opt('full',r if j in js else '.35') for j in range(4));m=mask(c);retro.append(dict(cohort=scope,upgraded_roles='+'.join(J[j] for j in js),radius_K=r,total=int(v.sum()),nominal_residual=int(residual.sum()),strict_supremum_K=str(F(z,2*D)) if z<=2*E else 'at_least_.35',unresolved=int(v.sum())-(m&bits(v)).bit_count()))
write('uniform_menu_suprema.csv',ceil);write('retrofit_subsets.csv',retro)
rmse={(r['branch'],r['role']):float(r['RMSE_K']) for r in csv.DictReader((O/'rmse_HT2024.csv').open())}
for b in ['top','bottom']:
 cand=[]
 for j in range(1,4):
  c=tuple(opt('full','.35') if k in [0,j] else 0 for k in range(4));m=mask(c);v=T&(B==b);cand.append((j,int(v.sum())-(m&bits(v)).bit_count(),c))
 jr=min(range(1,4),key=lambda j:(rmse[b,J[j]],j));jc=min(cand,key=lambda t:(t[1],t[0]))[0]
 for j,n,c in cand:
  m=mask(c);r=dict(branch=b,role=J[j],rmse=rmse[b,J[j]],training_unresolved=n,rmse_selected=j==jr,separation_selected=j==jc,design=desc(c))
  for s in sites:
   v=sites[s]&(B==b);r[s+'_total']=int(v.sum());r[s+'_unresolved']=int(v.sum())-(m&bits(v)).bit_count()
  comp.append(r)
write('matched_two_role_comparison.csv',comp)
# Minima of all-four/full residual orthants; exact universal feasibility, not count compression.
idx=np.flatnonzero(X[:,:,2].max(axis=1)<=2*E);V=X[idx,:,2];sky=[];seen=set()
for i in sorted(range(len(V)),key=lambda i:tuple(V[i])):
 p=tuple(map(int,V[i]));
 if p in seen:continue
 seen.add(p)
 if any(all(a<=b for a,b in zip(q,p)) for q,k in sky):continue
 sky=[(q,k) for q,k in sky if not all(a<=b for a,b in zip(p,q))];sky.append((p,int(idx[i])))
assert all(any(all(a<=b for a,b in zip(q,v)) for q,k in sky) for v in V)
write('expanded_minimal_obstructions.csv',[dict(witness=key(rows[k]),**{j+'_half_gap_K':str(F(p[i],2*D)) for i,j in enumerate(J)},covered_residuals_including_self=int(np.all(V>=np.array(p),axis=1).sum())) for p,k in sky])
summary=dict(enumerated_nonempty_designs=31**4-1,cohort_pair_counts={s:int(v.sum()) for s,v in sites.items()},zero_conflict_design_counts={'/'.join(k):counts[k] for k in res},profile_counts={'/'.join(k):len(t) for k,t in res.items()},pareto_counts=dict(Counter(r['cohort']+'/'+r['rule'] for r in front)),expanded_residuals=len(idx),unique_residual_vectors=len(seen),minimal_vectors=len(sky))
(O/'design_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
