from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import csv,json,hashlib,sys,gzip,io
import numpy as np
P=Path(__file__).resolve().parent; R2=Path(sys.argv[1]); O=Path(sys.argv[2]) if len(sys.argv)>2 else P/'results';O.mkdir(exist_ok=True)
D=10**15; eps=35*D//100; sha=lambda b:hashlib.sha256(b).hexdigest()
# Source-only replay: verify the four regenerated projection bodies against the public source register.
expected={a['site']:a for a in json.loads((R2/'sources.json').read_text())}; seen=set()
EP=defaultdict(list)
for f in sorted((R2/'source_projection').glob('*.txt')):
 head,*body=f.read_text(encoding='utf-8-sig').splitlines();h=json.loads(head);site=h['site'];assert site not in seen and all(h[k]==expected[site][k] for k in ['sha256','bytes','rows','body_sha256']) and sha('\n'.join(body).encode())==h['body_sha256'];seen.add(site)
 for l in body:
  a=json.loads(l)
  if a['status']!='admitted':continue
  vals=[[F(v)*D for v in r] for r in a['prefix']];assert all(v.denominator==1 and 0<=v<=100*D for r in vals for v in r)
  x=np.array([[int(v) for v in r] for r in vals],np.int64)
  EP[h['site'],a['branch']].append((f"{h['site']}_{a['branch']}_{a['start']:06d}",x))
assert seen==set(expected)
bases={'all035':[350]*4,'base_near099':[99,99,350,350],'near_deep099':[350,99,350,99],'all099':[99]*4,'all0':[0]*4}
designs={f'{k}_{m}':(tuple(range(4)),m,tuple(v)) for k,v in bases.items() for m in ['latest','last3','full']}
for nm,js in [('base',(0,)),('near',(1,)),('base_near',(0,1)),('base_mid',(0,2)),('base_deep',(0,3))]:
 for r in [350,99]:designs[f'{nm}_only{r}_full']=(js,'full',(r,)*len(js))
# L is incompatible C/finite mixture (larger than any finite width); C alone is zero.
def width(mask,L):
 ft=mask&((1<<L)-1)
 if not ft:return 0
 if mask>>L:return L
 return ft.bit_length()-1-((ft&-ft).bit_length()-1)
def bits(row):return int.from_bytes(np.packbits(row,bitorder='little').tobytes(),'little')
def iterbits(b):
 while b:
  q=b&-b;yield q.bit_length()-1;b^=q
assert width(1<<3,3)==0 and width(1|(1<<3),3)==3 and width(5,3)==2
assert width(2|1,3)==1 and width(2|4,3)==1 and width(1|4,3)==2
assert max(0,1,1)<=min(1,2,3) and max(0,2)>min(1,3)
old={}
with (R2/'results/timing_library_diagnostic.csv').open() as f:
 for r in csv.DictReader(f):old[tuple(r[k] for k in ['site','branch','threshold','prefix','library','design'])]=r
rows=[];ledger=[];checked=0;parity=0;triples=[];wc=0
for (site,branch),records in sorted(EP.items()):
 sg=-1 if branch=='top' else 1
 for L in [3,6,12]:
  avail=[(i,x[:L]) for i,x in records if len(x)>=L]
  X=np.stack([x for i,x in avail]);ids=np.array([i for i,x in avail]);assert X.shape[1:]==(L,5)
  for theta in ([80,85] if branch=='top' else [50]):
   z=sg*(X[:,:,4]-theta*D);masks=[]
   for a in z:
    q=0;wait=True
    for t,v in enumerate(a):
     if wait and v+eps>=0:q|=1<<t
     wait=wait and v-eps<0
    if wait:q|=1<<L
    assert q;masks.append(q)
   masks=np.array(masks,np.int64)
   for scope in ['all_eligible','stable_binary']:
    inc=np.ones(len(ids),bool) if scope=='all_eligible' else ((z.max(1)>eps)&(z[:,0]<-eps))|(z.max(1)<-eps)
    if not inc.any():continue
    xs=X[inc,:,:4];ix=ids[inc];ev=masks[inc];n=len(ix)
    gaps={m:np.empty((n,n,4),np.int64) for m in ['latest','last3','full']}
    for a in range(n):
     v=np.abs(xs-xs[a]);gaps['latest'][a]=v[:,-1];gaps['last3'][a]=v[:,-min(3,L):].max(1);gaps['full'][a]=v.max(1)
    widths=np.array([width(int(e),L) for e in ev],np.int8)
    uw=np.array([width(i,L) for i in range(1<<(L+1))],np.int8);pw=uw[ev[:,None]|ev[None,:]]
    for name,(js,mode,rs) in designs.items():
     rad=np.array(rs,dtype=np.int64)*(D//1000);g=gaps[mode][:,:,js];adj=(g<=2*rad).all(2);near=(g<=rad).all(2)
     assert adj.diagonal().all() and np.array_equal(adj,adj.T)
     ab=[bits(a) for a in adj];exact=[0]*n;cert=[(i,i) for i in range(n)];unassigned=(1<<n)-1
     for w in range(L,0,-1):
      aa,bb=np.where(np.triu(adj&(pw==w)))
      for a,b in zip(aa.tolist(),bb.tolist()):
       affected=ab[a]&ab[b]&unassigned
       for i in iterbits(affected):exact[i]=w;cert[i]=(a,b)
       unassigned&=~affected
      if not unassigned:break
     exact=np.array(exact,np.int8);oracle=np.empty(n,np.int8);nominal=np.empty(n,np.int8);direct=np.empty(n,np.int8)
     for i in range(n):
      nn=np.flatnonzero(adj[i]);idx=np.ix_(nn,nn);oracle[i]=pw[idx][adj[idx]].max();direct[i]=pw[i,nn].max();nominal[i]=width(int(np.bitwise_or.reduce(ev[near[i]])),L)
     assert np.array_equal(exact,oracle),(site,branch,L,theta,scope,name);assert (exact>=nominal).all() and (exact>=widths).all() and (exact>=direct).all();checked+=n
     if mode=='full' and name.removesuffix('_full') in bases:
      r=old[(site,branch,str(theta),str(L),scope,name.removesuffix('_full'))];assert int(r['anchors'])==n and int(r['nominal_anchor_multisets'])==int((nominal>0).sum()) and int(r['intrinsic_reference_multisets'])==int((widths>0).sum());parity+=1
     for w in range(L):rows.append(dict(site=site,branch=branch,threshold=theta,prefix=L,library=scope,design=name,W_s=600*w,n=n,intrinsic_bad=int((widths>w).sum()),nominal_accept=int((nominal<=w).sum()),whole_box_accept=int((exact<=w).sum()),additional_reject=int(((widths<=w)&(exact>w)).sum()),triple_beyond_direct=int(((direct<=w)&(exact>w)).sum())))
     for i in range(n):
      a,b=cert[i];e=int(exact[i]);row=dict(site=site,branch=branch,threshold=theta,prefix=L,library=scope,design=name,anchor=str(ix[i]),intrinsic_width_code=int(widths[i]),nominal_width_code=int(nominal[i]),universal_width_code=e,direct_width_code=int(direct[i]),witness_a=str(ix[a]),witness_b=str(ix[b]));ledger.append(row)
      if e>0:
       sl={'latest':slice(-1,None),'last3':slice(-min(3,L),None),'full':slice(None)}[mode];x=xs[[i,a,b],sl,:][:,:,js];low=(x-rad).max(0);hi=(x+rad).min(0)
       assert (low<=hi).all() and width(int(ev[a]|ev[b]),L)==e;wc+=1
       if exact[i]>direct[i] and len(triples)<20:triples.append({**row,'event_sets':[int(ev[k]) for k in [i,a,b]],'point_scaled':low.tolist(),'rad_scaled':rad.tolist(),'scale':D})
    print(site,branch,L,theta,scope,n,flush=True)
assert parity==len(old),(parity,len(old))
def write(name,rs):
 p=O/name
 if name.endswith('.gz'):
  with p.open('wb') as fh,gzip.GzipFile(fileobj=fh,mode='wb',filename='',mtime=0) as g,io.TextIOWrapper(g,encoding='utf-8',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
 else:
  with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
write('stratum_results.csv',rows);write('hypothesis_certificate_ledger.csv.gz',ledger);(O/'triple_examples.json').write_text(json.dumps(triples,indent=2)+'\n')
agg=defaultdict(lambda:defaultdict(int))
for r in rows:
 for s in [r['site'],'ALL']:
  for p in [r['prefix'],'ALL']:
   if p=='ALL' and r['W_s']>1200:continue
   k=(s,r['library'],r['design'],p,r['W_s'])
   for v in ['n','intrinsic_bad','nominal_accept','whole_box_accept','additional_reject','triple_beyond_direct']:agg[k][v]+=r[v]
write('aggregate_results.csv',[dict(zip(['site','library','design','prefix','W_s'],k),**v) for k,v in agg.items()]);transfer=[]
for scope in ['stable_binary','all_eligible']:
 for r in [350,99]:
  for w in [0,600,1200]:
   choices=[f'base_{k}_only{r}_full' for k in ['near','mid','deep']];picked=min(choices,key=lambda d:(-agg['HT2024',scope,d,'ALL',w]['whole_box_accept'],d))
   for d in choices:
    a=agg['HT2024',scope,d,'ALL',w];b=agg['ALL',scope,d,'ALL',w];transfer.append(dict(library=scope,radius_mK=r,W_s=w,design=d,selected=d==picked,train_accept=a['whole_box_accept'],train_n=a['n'],other_accept=b['whole_box_accept']-a['whole_box_accept'],other_n=b['n']-a['n']))
write('known_cohort_transfer.csv',transfer)
qa={'source_register_sites':len(seen),'projection_body_hashes':4,'R2_nominal_full_design_stratum_matches':parity,'independent_induced_subgraph_hypothesis_checks':checked,'positive_worst_case_point_checks':wc,'designs':len(designs),'stratum_window_rows':len(rows),'hypothesis_ledger_rows':len(ledger),'width_code':'integer sample span; L denotes mixture with C; no imputation','triple_examples_saved':len(triples),'scope':'Source-registered projections; see separate raw intake receipt; computational checks not human review'};(O/'QA.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa)
