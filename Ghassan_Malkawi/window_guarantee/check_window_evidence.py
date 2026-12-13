"""Constructed finite tests only: no project measurements, no historical analysis rerun.
Exact integer/rational comparison of (1) disclosure-cover certificate vs (2) independent
enumeration of monotone functions on all observed box corners and subsets of labels.
"""
import itertools as it, random, json, hashlib
from pathlib import Path

rng = random.Random(20261208)
def le(x,y): return all(a<=b for a,b in zip(x,y))
def corner(x,d,sign): return (x[0],)+tuple(v+sign*d for v in x[1:])
def full_compatible(rows,d):
    return all(not le(corner(p,d,-1),corner(n,d,1)) for p,y in rows if y==1 for n,z in rows if z==0)
def masks(n): return range(1<<n)
def cover_formula(train,cycles,L):
    # Same-label comparisons on centres (the shared box radius cancels).
    P0={x for x,y in train if y};N0={x for x,y in train if not y}
    P=P0|{c[-1] for c in cycles}; N=N0|{x for c in cycles for x in c[:-1]}
    Bp={p for p in P if not any(q!=p and le(q,p) for q in P)}-P0
    Bn={n for n in N if not any(q!=n and le(n,q) for q in N)}-N0
    early={x for c,l in zip(cycles,L) for x in c[:l]}
    U={x for x in early if not any(le(x,n) for n in N0)}
    U=sorted(U); C=[sum(1<<i for i,x in enumerate(U) if le(x,n)) for n in sorted(Bn)]
    # Exact set cover DP; each class costs one.
    dp={0:0}
    for c in C:
        for a,k in list(dp.items()):
            b=a|c; dp[b]=min(dp.get(b,10**9),k+1)
    return len(Bp)+dp[(1<<len(U))-1],len(Bp),len(Bn)

def oracle_models(train,cycles,d):
    """No use of extremal-map formulas. Enumerate all monotone Boolean assignments
    on the finite set of actual corners (every such assignment has a monotone extension).
    For each assignment, directly compute possible first events from corner labels.
    """
    allrows=list(train)+[(x,int(i==len(c)-1)) for c in cycles for i,x in enumerate(c)]
    pts=sorted({corner(x,d,k) for x,y in allrows for k in (-1,1)})
    ids={p:i for i,p in enumerate(pts)}
    upp=[sum(1<<j for j,q in enumerate(pts) if le(p,q)) for p in pts]
    # All monotone assignments exactly once, using topological lexicographic ordering.
    def gen(i,ones):
        if i==len(pts): yield ones;return
        if ones>>i&1:
            yield from gen(i+1,ones)
        else:
            yield from gen(i+1,ones)
            yield from gen(i+1,ones|upp[i])
    def val(m,x,sgn): return (m>>ids[corner(x,d,sgn)])&1
    tgt=[(x,int(i==len(c)-1)) for c in cycles for i,x in enumerate(c)]
    models=[]
    for m in gen(0,0):
        if not all(val(m,x,-1 if y else 1)==y for x,y in train): continue
        sat=sum(1<<j for j,(x,y) in enumerate(tgt) if val(m,x,-1 if y else 1)==y)
        # For an individual monotone function, every corner is an admissible point.
        # Independent boxes allow combining choices. Enumerate all admissible bit words.
        outcomes=[]
        for c in cycles:
            choices=[sorted({val(m,x,-1),val(m,x,1)}) for x in c]
            ev={next((j for j,v in enumerate(bits) if v),len(c)) for bits in it.product(*choices)}
            outcomes.append(ev)
        models.append((sat,outcomes))
    return models,len(tgt)

def brute_min(models,n,L,cycles):
    bad=[]
    for sat,out in models:
        if any(any(j<l or j>=len(c) for j in e) for e,l,c in zip(out,L,cycles)):
            bad.append(sat)
    # Any bad model consistent with disclosed labels defeats the certificate.
    for k in range(n+1):
        for comb in it.combinations(range(n),k):
            chosen=sum(1<<j for j in comb)
            if not any(s&chosen==chosen for s in bad):return k
    raise AssertionError('full disclosed compatible data must certify window')

trials=0; window_checks=0; models_total=0; extrema_checks=0; monotone_checks=0; positive_radius=0; training_cases=0; two_cycle=0; max_models=0; counter=0; max_savings=0; example=None
while trials<400:
    d=rng.choice([0,1]); cycles=[]
    for _ in range(rng.randint(1,2)):
        m=rng.randint(2,3)
        cycles.append(tuple((a,rng.randrange(0,5),rng.randrange(0,5)) for a in range(m)))
    train=[((rng.randrange(0,4),rng.randrange(0,5),rng.randrange(0,5)),rng.randrange(2)) for _ in range(rng.randrange(0,3))]
    allrows=train+[(x,int(i==len(c)-1)) for c in cycles for i,x in enumerate(c)]
    if not full_compatible(allrows,d): continue
    trials+=1;positive_radius+=d>0;training_cases+=bool(train);two_cycle+=len(cycles)==2
    models,n=oracle_models(train,cycles,d); assert models
    models_total+=len(models);max_models=max(max_models,len(models))
    exact,bp,bn=cover_formula(train,cycles,[len(c)-1 for c in cycles]);assert exact==bp+bn;extrema_checks+=1
    vals={}
    for L in it.product(*(range(len(c)) for c in cycles)):
        got,_,_=cover_formula(train,cycles,L); expected=brute_min(models,n,L,cycles)
        assert got==expected,(train,cycles,L,d,got,expected)
        vals[L]=got;window_checks+=1
        if got<exact and exact-got>max_savings:
            max_savings=exact-got;example={'train':train,'cycles':cycles,'radius':d,'L':L,'exact':exact,'window':got}
    for a,b in it.product(vals,vals):
        if le(a,b):assert vals[a]<=vals[b];monotone_checks+=1

# Independently compare set-cover instances and the one-cycle age-ordered reduction.
reduction_checks=0
for _ in range(300):
    n=rng.randint(1,6);m=rng.randint(1,7);U=(1<<n)-1
    sets=[rng.randint(1,U) for _ in range(m)]
    union=0
    for s in sets:union|=s
    if union!=U: continue
    def brute_cover(S):
        for k in range(len(S)+1):
            for C in it.combinations(S,k):
                u=0
                for v in C:u|=v
                if u==U:return k
    V=lambda s:tuple((s>>i)&1 for i in range(n))
    rows=tuple([(i+1,)+V(1<<i) for i in range(n)]+[(n+j+1,)+V(s) for j,s in enumerate(sets)]+[(n+m+1,)+(0,)*n])
    train=[(rows[-1],1)];d=0
    assert full_compatible(train+[(x,int(i==len(rows)-1)) for i,x in enumerate(rows)],d)
    got,_,_=cover_formula(train,[rows],[n]);assert got==brute_cover(sets)
    reduction_checks+=1

result={'status':'PASS','seed':20261208,'synthetic_compatible_cases':trials,'positive_radius_cases':positive_radius,'nonempty_training_cases':training_cases,'two_cycle_cases':two_cycle,'enumerated_training_compatible_monotone_corner_models_total':models_total,'max_models_one_case':max_models,'window_optimum_oracle_comparisons':window_checks,'exact_P10_endpoint_checks':extrema_checks,'nested_window_monotonicity_checks':monotone_checks,'set_cover_reduction_comparisons':reduction_checks,'max_observed_synthetic_label_savings':max_savings,'synthetic_example':example,'scope':'Constructed checks only; not historical EWH or field data; not proof of priority or replacement of proof.'}
print(json.dumps(result,indent=2));Path(__file__).with_name('window_evidence_test_results.json').write_text(json.dumps(result,indent=2)+'\n')
