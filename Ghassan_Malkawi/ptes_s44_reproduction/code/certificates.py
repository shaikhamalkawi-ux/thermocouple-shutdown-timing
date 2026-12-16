"""Construct explicit conditional box witnesses and strict separation margins; sensitivity and
calibration examples, with exact rational arithmetic for all reported witness values."""
from pathlib import Path
from fractions import Fraction as F
import csv,gzip,json,itertools as it
from collections import defaultdict
import numpy as np
P=Path(__file__).resolve().parents[1];O=P/'results';D=10**15;J=['base','near','mid','deep'];H=['latest','last3','full'];R=[F(x) for x in ['.35','.25','.20','.15','.10','.099','.075','.05','.025','0']];Q=[(None,F('.35'))]+list(it.product(H,R));eps=int(F('.35')*D)
def write(name,rows):
 with (O/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with gzip.open(O/'all_strict_pairs_ref0.csv.gz','rt') as f: allrows=list(csv.DictReader(f))
rows=[r for r in allrows if min(int(r[x]) for x in ['pm','nm','im'])>eps];X=np.array([[int(r[j+'_'+h]) for j in J for h in H] for r in rows],np.int64).reshape(-1,4,3);S=np.array([r['site'] for r in rows]);T=S=='HT2024';N=len(rows)
EP={}
for p in sorted((P/'source_projection').glob('*.txt')):
 head,*ls=p.read_text(encoding='utf-8-sig').splitlines();site=json.loads(head)['site']
 for l in ls:
  a=json.loads(l)
  if a['status']=='admitted':EP[f"{site}_{a['branch']}_{a['start']:06d}"]=a['prefix']
def full(rad):return tuple(Q.index(('full',F(r))) for r in rad)
designs=[('all035',full(['.35']*4)),('base_near099',full(['.099','.099','.35','.35'])),('near_deep099',full(['.35','.099','.35','.099'])),('all099',full(['.099']*4))]
for i,r in enumerate(csv.DictReader((O/'zero_conflict_pareto.csv').open())):designs.append((r['cohort']+'_'+r['rule']+'_'+str(i),tuple(map(int,r['options'].split(',')))))
# margin = maximum positive coordinate separation in a pair, smallest over panel.
def margins(c):
 return np.max(np.stack([X[:,j,H.index(Q[o][0])]-2*int(Q[o][1]*D) for j,o in enumerate(c) if o]),axis=0)
def ids(r):return '|'.join(r[x] for x in ['site','branch','threshold','prefix','positive','negative'])
def construct(i,c):
 r=rows[i];L=int(r['prefix']);p=EP[r['positive']][:L];n=EP[r['negative']][:L];coords=[]
 for j,o in enumerate(c):
  if not o:continue
  h,rad=Q[o];first={'latest':L-1,'last3':max(0,L-3),'full':0}[h]
  for k in range(first,L):
   a,b=F(p[k][j]),F(n[k][j]);lo=max(a-rad,b-rad);hi=min(a+rad,b+rad);coords.append(dict(role=J[j],row=k,positive_center=str(a),negative_center=str(b),radius=str(rad),gap=str(abs(a-b)),separation_margin=str(abs(a-b)-2*rad),overlap_interval=[str(lo),str(hi)] if lo<=hi else None,intersection_witness=str((lo+hi)/2) if lo<=hi else None))
 overlap=all(x['overlap_interval'] is not None for x in coords);return dict(witness=ids(r),prefix=L,reference_margins_K={q:str(F(int(r[q]),D)) for q in ['pm','nm','im']},box_overlap=overlap,options=[(j,Q[o][0],str(Q[o][1])) for j,o in zip(J,c) if o],coordinates=coords)
certs={};mr=[];by=[]
for nm,c in designs:
 m=margins(c)
 for scope,v in [('train',T),('known_other',~T),('pooled',np.ones(N,bool))]:
  ii=np.flatnonzero(v);i=int(ii[np.argmin(m[v])]);mr.append(dict(design=nm,scope=scope,total=int(v.sum()),unresolved=int((v&(m<=0)).sum()),minimum_pair_separation_margin_K=str(F(int(m[i]),D)),critical_witness=ids(rows[i])));certs[nm+'/'+scope]=construct(i,c)
 for s,b,t,L in sorted(set((r['site'],r['branch'],r['threshold'],r['prefix']) for r in rows)):
  ii=[i for i,r in enumerate(rows) if (r['site'],r['branch'],r['threshold'],r['prefix'])==(s,b,t,L)];by.append(dict(design=nm,site=s,branch=b,threshold=t,prefix=L,total=len(ii),unresolved=int((m[ii]<=0).sum())))
assert not certs['base_near099/pooled']['box_overlap'] and certs['near_deep099/pooled']['box_overlap'];write('separation_margins.csv',mr);write('design_failures_by_stratum.csv',by);(O/'box_witnesses.json').write_text(json.dumps(certs,indent=2)+'\n')
# Separate reference gate sensitivity, with fixed observation menu/radii.
sens=[]
for e in ['0','.10','.35','.50','.70','1']:
 v=[r for r in allrows if min(int(r[x]) for x in ['pm','nm','im'])>F(e)*D]
 for rad in ['.35','.099']:
  u=sum(max(int(r[j+'_full']) for j in J)<=2*F(rad)*D for r in v);sens.append(dict(reference_radius_K=e,all_four_full_input_radius_K=rad,strict_pairs=len(v),unresolved=u,separated=len(v)-u))
write('reference_vs_input_sensitivity.csv',sens)
# Synthetic fixed-centre/latent/new-instrument challenge; independent interval reachability.
a,b,e,r=F(0),F('.2'),F('.35'),F('.099'); assert b-a>2*r and b-a<=2*(e+r);z=F('.1');assert abs(z-a)<=e and abs(z-b)<=e
# Common fixed bias cancels when comparing two trajectories in the same world; with different
# admissible biases, uncertainty does not cancel across hypotheses. No calibration assumption for PTES.
# Universal timing failure with identical observation histories and two different reference first indices.
refA=[F(-1),F(1),F(1)];refB=[F(-1),F(-1),F(1)];assert next(i for i,x in enumerate(refA) if x>=0)==1 and next(i for i,x in enumerate(refB) if x>=0)==2
s=dict(fixed_center_overlap=False,old_centers=['0','1/5'],old_radius='7/20',new_radius='99/1000',latent_shared_value='1/10',fixed_center_gap_minus_sum_radii=str(b-a-2*r),new_observation_union_gap_minus_sum_radii=str(b-a-2*(e+r)),latent_union_overlap=True,timing_synthetic={'same_observed_history':['0','0','0'],'reference_trace_A':list(map(str,refA)),'reference_trace_B':list(map(str,refB)),'first_indices':[1,2],'binary_event_both':True},scope='Constructed examples; not PTES calibration or actuator evidence')
(O/'synthetic_claim_checks.json').write_text(json.dumps(s,indent=2)+'\n');print('certificate and sensitivity checks PASS');print(json.dumps(certs['near_deep099/pooled'],indent=2));print([x for x in mr if x['scope']=='pooled' and x['design'] in ['base_near099','near_deep099','all099']])
