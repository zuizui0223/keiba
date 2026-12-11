#!/usr/bin/env python3
"""Deterministic geometric bounds from the pinned PR151 aggregate, not a new test."""
import hashlib
import itertools
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"docs/evidence/lineage-entry-assessment-20261202.json"
EXPECTED_BLOB="a136fbb3fdc42cd8f26286c29eb0df31c141d9bb"
TARGET=ROOT/"docs/evidence/family-placement-geometric-bound-20261211.json"

def bounds(g,b):
    if min(g,b)<0 or not all(map(math.isfinite,(g,b))):
        raise ValueError("HOLD_NORM")
    return (math.sqrt(g)-math.sqrt(b))**2,(math.sqrt(g)+math.sqrt(b))**2

def calculate():
    raw=SOURCE.read_bytes()
    if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()!=EXPECTED_BLOB:
        raise ValueError("HOLD_SOURCE_BLOB")
    d=json.loads(raw)["result"];rows=[];maxerr=0.
    for lane,v in [("all",d["all_candidates"]),*d["quote_coverage"].items()]:
        for sex,q0 in v.items():
            q=q0 if lane=="all" else q0["entry_alignment"]
            for partition,t in q["nulls"].items():
                for role in ("combined","sire","dam"):
                    roles=("sire","dam") if role=="combined" else (role,)
                    B=sum(t["analytic_group_components"][k]["mean_placement"] for k in roles)
                    V=sum(t["analytic_group_components"][k]["within_stratum_randomization"] for k in roles)
                    g=t["metrics"][role]["observed"]
                    if min(B,V,g)<0:raise ValueError("HOLD_NEGATIVE")
                    maxerr=max(maxerr,abs(B+V-t["metrics"][role]["exact_expected"]))
                    L,U=bounds(g,B)
                    rows.append({"lane":lane,"sex":sex,"partition":partition,"role":role,
                        "candidates":q["candidates"],"positive":q["positive"],"status":t["status"],
                        "G_observed":g,"mean_vector_square":B,"null_residual_square_expectation":V,
                        "observed_residual_square_lower":L,"observed_residual_square_upper":U,
                        "lower_over_null_residual_expectation":L/V if V>1e-15 else None,
                        "original_G_ratio":t["metrics"][role]["observed_to_expected"],
                        "original_upper_tail":t["metrics"][role]["upper_tail"]})
    if len(rows)!=84 or maxerr>1e-12:raise ValueError("HOLD_COVERAGE_OR_IDENTITY")
    return rows,maxerr

def check(a,b,path="root"):
    if isinstance(b,dict):
        if set(a)!=set(b):raise ValueError("HOLD_KEYS_"+path)
        for k in b:check(a[k],b[k],path+"/"+k)
    elif isinstance(b,list):
        if len(a)!=len(b):raise ValueError("HOLD_LENGTH_"+path)
        for i,(x,y) in enumerate(zip(a,b)):check(x,y,path+"/"+str(i))
    elif isinstance(b,float):
        if not math.isclose(a,b,rel_tol=0,abs_tol=1e-12):raise ValueError("HOLD_VALUE_"+path)
    elif a!=b:raise ValueError("HOLD_VALUE_"+path)

def self_test():
    # Eight candidates: two families each with two high and two low trait values.
    # Fix exactly three high and one low entries: sixteen equally likely allocations.
    fam=[0]*4+[1]*4;z=[1,1,0,0,1,1,0,0]
    high=[i for i in range(8) if z[i]];low=[i for i in range(8) if not z[i]]
    allG=[]
    for h in itertools.combinations(high,3):
        for l in low:
            selected=set(h+(l,));d=[(0.25 if i in selected else 0)-.125 for i in range(8)]
            assert math.isclose(sum(x*y for x,y in zip(d,z)),.25)
            assert math.isclose(sum(x*x for x in d),.125)
            G=sum(sum(d[i] for i in range(8) if fam[i]==f)**2 for f in (0,1))
            allG.append(G)
    assert len(allG)==16 and allG.count(0.)==8 and allG.count(.125)==8
    assert sum(allG)/len(allG)==.0625
    # Geometric bounds hold for aligned, opposed and orthogonal residuals.
    for a in ((1.,0.),(2.,-1.),(0.,0.)):
        for e in ((1.,0.),(-1.,0.),(0.,2.),(-4.,3.)):
            G=sum((x+y)**2 for x,y in zip(a,e));B=sum(x*x for x in a);E=sum(y*y for y in e)
            L,U=bounds(G,B);assert L-1e-12<=E<=U+1e-12
    assert bounds(4.,1.)==(1.,9.)
    rows,maxerr=calculate();stored=json.loads(TARGET.read_text())
    check(rows,stored["results"]);check(maxerr,stored["max_expectation_identity_error"])
    print(json.dumps({"status":"PASS_AGGREGATE_REPLAY_AND_EXACT_TOY","rows":len(rows),
        "max_expectation_identity_error":maxerr,"toy_allocations":16,
        "toy_G_values":{"0":8,"0.125":8},"toy_G_mean":.0625}))

if __name__=="__main__":self_test()
