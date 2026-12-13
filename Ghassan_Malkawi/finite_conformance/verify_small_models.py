"""Finite synthetic conformance checks for DGIG R10.
Not a proof over infinite domains, physical experiment, or empirical replay.
Standard library only; deterministic seed. Counts are cases within each family.
"""
import itertools as I, json, random, math
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
R=random.Random(20261213)
C=Counter(); INFO=Counter()
def check(ok,key):
    assert ok,key
    C[key]+=1
# P1: exact expansion of quadratic under diagonal PSD H, nonnegative lambda,s, active h.a*=theta.
for _ in range(250):
    h=[F(R.randint(1,5)) for _ in range(3)]; k=R.randrange(3); theta=F(R.randint(1,4)); a0=[F(0)]*3; a0[k]=theta/h[k]
    H=[F(R.randint(0,4)) for _ in h]; lam=F(R.randint(0,4)); s=[F(R.randint(0,4)) for _ in h]; s[k]=0
    c=[H[i]*a0[i]-lam*h[i]-s[i] for i in range(3)]; a=[F(R.randint(0,5),2) for _ in h];
    if sum(x*y for x,y in zip(a,h))<theta: continue
    q=lambda a:sum(H[i]*a[i]**2-2*c[i]*a[i] for i in range(3))
    rhs=sum(H[i]*(a[i]-a0[i])**2 for i in range(3))+2*lam*(sum(x*y for x,y in zip(a,h))-theta)+2*sum(x*y for x,y in zip(s,a))
    check(q(a)-q(a0)==rhs and rhs>=0,'P1_quadratic_identity')
# P2: rational weak duality using feasible simplex witnesses and random slack.
for _ in range(250):
    u=[R.randint(0,9) for _ in range(4)];u[0]+=1; w=[F(v,sum(u)) for v in u];d=[F(R.randint(0,12)) for _ in w];A=[[F(R.randint(-5,5)) for _ in w] for _ in range(3)]; b=[sum(x*y for x,y in zip(row,w))+F(R.randint(0,5),2) for row in A];l=[F(R.randint(0,5),3) for _ in b];
    bound=min(d[i]+sum(l[m]*A[m][i] for m in range(3)) for i in range(4))-sum(x*y for x,y in zip(l,b));check(sum(x*y for x,y in zip(d,w))>=bound,'P2_weak_duality')
# P3: enumerate samplewise range-preserving sequences on a finite integer grid.
for _ in range(100):
    xx=[R.randint(-2,2) for _ in range(4)]; q=R.randint(-1,3); b=[min(xx[:i+1]) for i in range(4)]; B=[max(xx[:i+1]) for i in range(4)]
    if B[0]>=q:continue
    event=lambda z:next((i for i,v in enumerate(z) if v>=q),len(z)); events=[event(z) for z in I.product(*(range(l,u+1) for l,u in zip(b,B)))];check(min(events)==event(B),'P3_sample_envelope')
# P4: independent row-interval projection oracle; enumerate all eligible witness rows,
# retain strict-cap feasibility separately. Exact rational arithmetic; common native grid.
def dist2(y,l,u):return (max(l-y,F(0),y-u))**2
for _ in range(1500):
    n=5; q=F(1); d=F(R.randrange(3),2); y=[F(R.randrange(-4,7),2) for _ in range(n)];
    if y[0]+d>=q:continue
    em=next((i for i,v in enumerate(y) if v>=q-d),None); ep=next((i for i,v in enumerate(y) if v>=q+d),None)
    if em is None or ep is None:continue
    W=R.randrange(n+1); L=max(0,ep-W); x=[F(R.randrange(-4,7),2) for _ in range(n)]; b=[min(x[:i+1]) for i in range(n)];B=[max(x[:i+1]) for i in range(n)];
    # initial arming is required even when L=0
    early=set(range(L))|{0}; costs=[]
    for k in range(max(1,L),em+1):
        loss=F(0); feasible=True
        for i in range(n):
            lo,hi=b[i],B[i]
            if i in early:
                if lo>=q-d:feasible=False;break
                hi=min(hi,q-d)
            if i==k:lo=max(lo,q+d)
            if lo>hi:feasible=False;break
            loss+=dist2(y[i],lo,hi)
        if feasible:costs.append(loss)
    pred=ep-em<=W and b[0]<q-d and B[em]>=q+d
    check(bool(costs)==pred,'P4_feasibility')
    if pred:
        formula=sum(dist2(v,l,u) for v,l,u in zip(y,b,B))+max(q+d-y[em],F(0))**2
        check(min(costs)==formula,'P4_projection_cost')
        z=[min(max(v,l),u) for v,l,u in zip(y,b,B)];z[em]=max(z[em],q+d)
        check(all(z[i]<q-d for i in early) and z[em]>=q+d,'P4_attainment')
# P5: discrete epsilon approach to strict bound; independently enumerate witness rows
# and project on a tightened closed early cap q-d-eps. Difference tends to zero.
for _ in range(200):
    n=5;L=R.randint(1,4);U=R.randint(L,4);q=F(1);d=F(R.randrange(3),2);y=[F(R.randrange(-3,7),2) for _ in range(n)]
    formula=sum(max(v-q+d,F(0))**2 for v in y[:L])+min(max(q+d-y[k],F(0))**2 for k in range(L,U+1)); losses=[]
    for eps in (F(1,2),F(1,10),F(1,100)):
        losses.append(min(sum((y[i]-min(y[i],q-d-eps))**2 for i in range(L))+(y[k]-max(y[k],q+d))**2 for k in range(L,U+1)))
    check(losses[0]>=losses[1]>=losses[2]>=formula,'P5_infimum_approach')
    if all(v<=q-d-F(1,100) for v in y[:L]):check(losses[-1]==formula,'P5_attained_grid_case')
    if any(v>=q-d for v in y[:L]):check(losses[-1]>formula,'P5_nonattained_grid_case')
# P6-P10: enumerate every monotone binary map on the age/temperature lattice.
# Exact ages 0,1,2; temperatures -1..3; thresholds decrease with age.
MAPS=[tuple(reversed(t)) for t in I.combinations_with_replacement(range(-1,5),3)]
def pts(row,r):a,x=row; return [(a,v) for v in range(x-r,x+r+1)]
def value(m,p):return int(p[1]>=m[p[0]])
def lo(row,r):return (row[0],row[1]-r)
def hi(row,r):return (row[0],row[1]+r)
def le(a,b):return all(x<=y for x,y in zip(a,b))
def order_gate(rows,r):return all(not le(lo(p,r),hi(n,r)) for p,l in rows if l for n,k in rows if not k)
def fit(rows,r):return [m for m in MAPS if all(all(value(m,p)==l for p in pts(row,r)) for row,l in rows)]
def event_set(maps,cycle,r,strong):
    out=set(); n=len(cycle)
    for m in maps:
        labels=[{value(m,p) for p in pts(row,r)} for row in cycle]
        for k in range(n+1):
            desired=[0]*k+([1] if k<n else [])
            if all((s=={v} if strong else v in s) for s,v in zip(labels,desired)):out.add(k)
    return out
def prefix_labels(cyc,k):return [(row,int(i==k)) for i,row in enumerate(cyc[:k+1])]
def event_pred(train,cyc,r,strong):
    neg=[x for x,l in train if not l];pos=[x for x,l in train if l]
    stop=[all(not le(lo(row,r) if strong else hi(row,r),hi(n,r)) for n in neg) for row in cyc]
    cont=[all(not le(lo(p,r),hi(row,r) if strong else lo(row,r)) for p in pos) for row in cyc]
    return {k for k in range(len(cyc)) if stop[k] and all(cont[:k])}|({len(cyc)} if all(cont) else set())
for _ in range(350):
    train=[((R.randrange(3),R.randrange(3)),R.randrange(2)) for _ in range(R.randrange(5))];cycs=[[(i,R.randrange(3)) for i in range(R.randint(1,3))] for c in range(2)]
    weak={}; forced={}; jointweak={}; jointstrong={}
    for r in (0,1):
        maps=fit(train,r);check(bool(maps)==order_gate(train,r),'P6_box_compatibility')
        if not maps:continue
        for cy in cycs:
            for strong in (False,True):check(event_set(maps,cy,r,strong)==event_pred(train,cy,r,strong),'P7_event_sets')
        weak[r]=[event_set(maps,cy,r,False) for cy in cycs]
        forced[r]=[set(value(m,p) for m in maps for p in pts(row,r)) for cy in cycs for row in cy]
        # Enumerate all finite event tuples using maps, independently of the deletion algorithm.
        def valid_tuple(ks):
            labels=sum([prefix_labels(cy,k) for cy,k in zip(cycs,ks)],[])
            return any(all(all(value(m,p)==l for p in pts(row,r)) for row,l in labels) for m in maps)
        lists=[sorted(event_pred(train,cy,r,True)-{len(cy)}) for cy in cycs]
        valid=[ks for ks in I.product(*lists) if valid_tuple(ks)]; jointstrong[r]=set(valid)
        jointweak[r]={ks for ks in I.product(*(range(len(c)) for c in cycs)) if any(all(l in {value(m,p) for p in pts(row,r)} for row,l in sum([prefix_labels(cy,k) for cy,k in zip(cycs,ks)],[])) for m in maps)}
        INFO['P8_feasible' if valid else 'P8_infeasible']+=1
        while all(lists):
            ks=[l[0] for l in lists];bad=next((i for i,(cy,k) in enumerate(zip(cycs,ks)) if any(le(lo(cy[k],r),hi(row,r)) for j,other in enumerate(cycs) if j!=i for row in other[:ks[j]])),None)
            if bad is None:break
            lists[bad].pop(0)
        result=tuple(l[0] for l in lists) if all(lists) else None
        expect=tuple(min(v[i] for v in valid) for i in range(len(cycs))) if valid else None
        check(result==expect and (result is None or result in valid),'P8_joint_earliest')
        # P9 bottleneck uses all native tuples and includes training pairs.
        def margin(p,n):return math.inf if p[0]>n[0] else p[1]-n[1]
        def bottleneck(ks):
            rows=train+sum([prefix_labels(cy,k) for cy,k in zip(cycs,ks)],[])
            return min((margin(p,n) for p,l in rows if l for n,k in rows if not k),default=math.inf)
        B=max(bottleneck(ks) for ks in I.product(*(range(len(c)) for c in cycs)))
        check((B>2*r)==bool(valid),'P9_bottleneck')
        # P10: choose a compatible target by selecting labels via one map, including duplicates.
        tgt=[]
        for cy in cycs:
            for k in range(len(cy)):
                ls=prefix_labels(cy,k)
                if any(all(all(value(m,p)==l for p in pts(row,r)) for row,l in ls) for m in maps):tgt+=ls;break
        if not tgt or not fit(train+tgt,r):continue
        comb=train+tgt
        pos=set(x for x,l in comb if l);neg=set(x for x,l in comb if not l); known=set(train)
        d=sum((p,1) not in known for p in pos if not any(q!=p and le(q,p) for q in pos))+sum((n,0) not in known for n in neg if not any(q!=n and le(n,q) for q in neg))
        brute=None
        for k in range(len(tgt)+1):
            for subset in I.combinations(tgt,k):
                mm=fit(train+list(subset),r)
                if mm and all(all(all(value(m,p)==l for p in pts(row,r)) for row,l in tgt) for m in mm):brute=k;break
            if brute is not None:break
        check(d==brute,'P10_relative_label_evidence');INFO['P10_positive_deficit' if d else 'P10_zero_deficit']+=1
    if len(weak)==2:
        check(weak[0]==weak[1] and forced[0]==forced[1],'P9_weak_invariance')
        check(jointweak[0]<=jointweak[1] and jointstrong[1]<=jointstrong[0],'P9_joint_nesting')
# P11: enumerate all coordinate subsets, compare exact pair separation with covering predicates.
for _ in range(250):
    rows=[((R.randrange(3),R.randrange(3),R.randrange(3),R.randrange(3)),R.randrange(2)) for j in range(6)]; r=R.randrange(2)
    pairs=[(p,n) for p,l in rows if l for n,k in rows if not k]
    unresolved=[(p,n) for p,n in pairs if p[0]<=n[0] and p[1]-n[1]<=2*r];sets=[{j for j in (2,3) if p[j]-n[j]>2*r} for p,n in unresolved]
    feasible=[]
    for k in range(3):
        for s in I.combinations((2,3),k):
            cov=all(set(s)&x for x in sets); sep=all(p[0]>n[0] or any(p[j]-n[j]>2*r for j in (1,)+s) for p,n in pairs);check(cov==sep,'P11_cover_equivalence')
            if sep:feasible.append(s)
    if feasible:
        h=min((max((j-1 for j in s),default=0) for s in feasible));
        if h:check(not any(max((j-1 for j in s),default=0)<=h and h+1 not in s for s in feasible),'P11_extreme_lag')
# P12: independent monotone truth-table enumeration with every Hamming perturbation.
for K in (2,3):
    N=1<<K; maps=[tuple((m>>i)&1 for i in range(N)) for m in range(1<<N) if all(not ((m>>i)&1) or ((m>>j)&1) for i in range(N) for j in range(N) if i&j==i)]
    for E,G in I.product(range(N),repeat=2):
        for f in (0,1,K):
            early=[x for x in range(N) if (x^E).bit_count()<=f];late=[x for x in range(N) if (x^G).bit_count()<=f];
            oracle=any(all(m[x]==0 for x in early) and all(m[x]==1 for x in late) for m in maps)
            check(oracle==((G&~E).bit_count()>=2*f+1),'P12_fault_separation')
# Continuous offset representative dominance checked on every endpoint and open cell.
for _ in range(200):
    b=F(R.randrange(4)); E=[F(R.randrange(-8,9),2) for _ in range(3)]; G=[F(R.randrange(-8,9),2) for _ in range(3)]; points=sorted({-b,b}|{x for x in E+G if -b<=x<=b}); test=points+[(x+y)/2 for x,y in zip(points,points[1:])]; reps={b}|{g for g in G if -b<=g<=b}
    def cover(a):return {(i,j) for i,e in enumerate(E) for j,g in enumerate(G) if e<a<=g}
    check(all(any(cover(a)<=cover(v) for v in reps) for a in test),'P12_offset_representatives')
# Explicit marginal-vs-joint counterexample: fixed monotone threshold f(x)=x on binary inputs.
# Independent paths include (0,1), but tied inputs forbid first event at row 2.
old={(a,b) for a,b in I.product((0,1),repeat=2)};new={(0,0),(1,1)}
ev=lambda x:next((i for i,v in enumerate(x) if v==1),2)
check(all({x[i] for x in old}=={x[i] for x in new} for i in range(2)) and {ev(x) for x in old}=={0,1,2} and {ev(x) for x in new}=={0,2},'joint_projection_counterexample')
result={'seed':20261213,'scope':'Deterministic finite synthetic conformance cases; not measured thermal data, not a proof of unrestricted claims or a full source replay.','monotone_maps_on_3x5_lattice':len(MAPS),'case_counts':dict(C),'strata':dict(INFO),'all_pass':True}
print(json.dumps(result,indent=2,sort_keys=True))
