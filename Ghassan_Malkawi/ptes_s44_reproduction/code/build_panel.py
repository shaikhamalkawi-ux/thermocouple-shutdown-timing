"""Deterministic exact decimal source-projection reconstruction and exhaustive pair scan.
Run from any directory. No data downloaded, rounded or imputed.
Source projections are admitted against the published byte/row/hash register. Historical individual-ledger attestations remain in the controlled archive.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict, Counter
import csv, gzip, hashlib, io, json, zipfile, itertools
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
D=10**15; R=35*D//100; ROLES=['base','near','mid','deep']; MODES=['latest','last3','full']; H=[1,3,6,12]; REF=[0,10,35,50,70,100]
def sha(b):return hashlib.sha256(b).hexdigest()
def scale(x):
 a=F(x)*D;assert a.denominator==1,(x,a);return int(a)
def exact(v):return str(F(int(v),D))
def eid(site,b,a):return f'{site}_{b}_{a:06d}'
def key(r):return (r['site'],r['branch'],int(r['threshold']),int(r['prefix']),r['positive'],r['negative'])
def writecsv(path,rows,fields=None):
 if fields is None:fields=list(rows[0])
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
expected={a['site']:a for a in json.loads((ROOT/'sources.json').read_text())}; seen_sites=set()
source=[]; ep=defaultdict(list); epmatch=set(); excluded=[]; data_records=0
for p in sorted((ROOT/'source_projection').glob('*.txt')):
 s=p.read_text(encoding='utf-8-sig').strip('\n');h,*lines=s.splitlines();meta=json.loads(h);site=meta['site'];assert sha('\n'.join(lines).encode())==meta['body_sha256']; iv=expected[site]; assert site not in seen_sites and all(meta[k]==iv[k] for k in ['sha256','rows','bytes','body_sha256']); seen_sites.add(site); source.append(meta)
 for l in lines:
  a=json.loads(l); b=a['branch']; i=eid(site,b,a['start']); assert i not in epmatch; epmatch.add(i)
  if a['status']!='admitted':continue
  x=np.array([[scale(v) for v in row] for row in a['prefix']],dtype=np.int64);assert x.shape==(min(a['n'],12),5) and ((x>=0)&(x<=100*D)).all(); ep[site,b].append((i,x)); data_records+=len(x)
assert len(epmatch)==2935 and seen_sites==set(expected) and sum(x['rows'] for x in source)==209232
(OUT/'source_receipt.json').write_text(json.dumps({'sources':source,'total_raw_rows':sum(x['rows'] for x in source),'episode_count':len(epmatch),'projected_prefix_rows':data_records},indent=2)+'\n')
# Primary source reconstruction: integer broadcast over all eligible opposite pairs.
# Store only stable strict pairs at reference radius zero as a reusable sensitivity superset.
# columns gap = full distance (not half), expressed in units of 1e-15 K.
fields=['site','branch','threshold','prefix','positive','negative','pm','nm','im']+[f'{role}_{mode}' for role in ROLES for mode in MODES]
allgroups=[]; reff=[]; historical=set(); strict=set(); residual=set(); strictinterior=0; exactboundary=0; strictnew=0; r1rows=[]; unmatched_old=[]; all_count=0; primary_count=0; rmse=[]
# deterministic gzip: no embedded timestamps
with (OUT/'all_strict_pairs_ref0.csv.gz').open('wb') as fh,gzip.GzipFile(fileobj=fh,mode='wb',filename='',mtime=0) as g,io.TextIOWrapper(g,encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for (site,b),items in sorted(ep.items()):
  sg=-1 if b=='top' else 1
  for L in H:
   arr=[(i,x[:L]) for i,x in items if len(x)>=L]; ids=np.array([i for i,x in arr]); X=np.array([x for i,x in arr]); assert X.shape[1:]==(L,5)
   for theta in ([80,85] if b=='top' else [50]):
    h=sg*theta*D; y=X[:,:,4]*sg; pm=y.max(axis=1)-h; nm=-pm; im=h-y[:,0]
    for eps in REF:
     e=eps*D//100;pos=np.flatnonzero((pm>e)&(im>e));neg=np.flatnonzero(nm>e);posall=np.flatnonzero(pm>e)
     reff.append(dict(site=site,branch=b,threshold=theta,prefix=L,reference_radius_K=eps/100,eligible=len(ids),positive=len(pos),negative=len(neg),initial_or_ambiguous=len(ids)-len(pos)-len(neg),opposite_pairs=len(pos)*len(neg),positive_without_initial_gate=len(posall)))
    # historical reconstruction and full strict scan in same exhaustive pair loop
    oldpos=np.flatnonzero(pm>R); oldneg=np.flatnonzero(nm>R)
    oldset=set(oldpos) if site!='HT2024' else set();oldnset=set(oldneg)
    pos=np.flatnonzero(pm>0);neg=np.flatnonzero(nm>0); negids=ids[neg]
    nnew=nres=nold=nbound=0; nfullsep=0; ncursep=0; extra_boundary=0
    for ia in pos:
     delta=np.abs(X[neg,:,:4]-X[ia,:,:4]); gf=delta.max(axis=1); gc=delta[:,-1,:]; g3=delta[:,-min(L,3):,:].max(axis=1)
     for z,ib in enumerate(neg):
      k=(site,b,theta,L,str(ids[ia]),str(ids[ib])); p0=int(pm[ia]);n0=int(nm[ib]);i0=int(im[ia]); oldq=site!='HT2024' and ia in oldset and ib in oldnset and gf[z,0]<2*R
      if oldq:
       historical.add(k);nold+=1
       if i0>R:
        strict.add(k)
        if gf[z].max()<=2*R:residual.add(k);strictinterior+=int(gf[z].max()<2*R)
      if i0<=0:continue
      all_count+=1
      if min(p0,n0,i0)>R:
       primary_count+=1;nnew+=1;nres+=int(gf[z].max()<=2*R);nfullsep+=int(gf[z].max()>2*R);ncursep+=int(gc[z].max()>2*R);nbound+=int(gf[z,0]==2*R);extra_boundary+=int(gf[z,0]==2*R and gf[z].max()<=2*R)
      row=dict(zip(fields[:6],k));row.update(pm=p0,nm=n0,im=i0)
      for j,role in enumerate(ROLES):row.update({role+'_latest':int(gc[z,j]),role+'_last3':int(g3[z,j]),role+'_full':int(gf[z,j])})
      w.writerow(row)
    allgroups.append(dict(site=site,branch=b,threshold=theta,prefix=L,strict_pairs_ref035=nnew,historical_base_strict_gap_candidates_including_initial=nold,base_gap_eq070=nbound,base_equality_full_overlap=extra_boundary,all_current_separated=ncursep,all_full_separated=nfullsep,all_full_overlap=nres))
   # RMSE comparison later uses each unique admitted episode prefix once, not repeated pair rows.
  if site=='HT2024':
   vals=np.concatenate([x for i,x in items]);
   for j,role in enumerate(ROLES):rmse.append(dict(site=site,branch=b,role=role,rows=len(vals),RMSE_K=float(np.sqrt(np.mean(((vals[:,j]-vals[:,4])/D)**2)))))
assert len(historical)==22327 and len(strict)==982 and len(residual)==72 and strictinterior==69
writecsv(OUT/'expanded_by_stratum.csv',allgroups);writecsv(OUT/'reference_cohorts.csv',reff);writecsv(OUT/'rmse_HT2024.csv',rmse)
summary={'historical_key_count':len(historical),'strict_key_count':len(strict),'historical_full_overlap':len(residual),'strict_interior':strictinterior,'ref0_full_pairs':all_count,'ref035_full_pairs':primary_count,'rows_per_site':{s:sum(r['strict_pairs_ref035'] for r in allgroups if r['site']==s) for s in sorted({r['site'] for r in allgroups})},'ref035_all_roles_full_overlap':sum(r['all_full_overlap'] for r in allgroups),'ref035_base_eq070':sum(r['base_gap_eq070'] for r in allgroups),'ref035_base_eq070_full_overlap':sum(r['base_equality_full_overlap'] for r in allgroups),'scale':D,'historical_source_episode_count':len(epmatch)}
(OUT/'panel_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
