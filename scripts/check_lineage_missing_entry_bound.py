#!/usr/bin/env python3
"""Aggregate-only sufficient bound on missing binary entry, no raw data."""
import argparse,itertools,json,math,hashlib
from pathlib import Path
import numpy as np

def compute(g,expect,m,c):
    if min(g,expect)<0 or m<=0 or c<=0:raise ValueError("bad inputs")
    t=m*(math.sqrt(g)-math.sqrt(expect))/(2*c)
    return t,max(0,math.ceil(t)-1) if t>0 else None

def oracle():
    # Six candidates, two fixed base cells and finer partitions.
    # Exhaustive uniform within-cell permutations, all feasible hidden-positive sets.
    sire=np.array([0,0,0,1,1,2]);dam=np.array([0,1,0,1,2,2])
    raw=[np.eye(3)[sire],np.eye(3)[dam]]
    b=np.column_stack(raw)
    cells=[[0,1,2],[3,4,5]]
    for c in cells:b[c]-=b[c].mean(axis=0)
    assert np.linalg.norm(b,axis=1).max()<=2+1e-12
    # A deliberately concentrated observed entry configuration.
    e=np.array([1,1,0,0,0,0])
    def evalg(v):
        return float(np.linalg.norm(v@b)**2/v.sum()**2)
    def expectation(v,parts):
        vv=[]
        for perm in itertools.product(*(itertools.permutations(v[c]) for c in parts)):
            x=np.zeros(len(v),int)
            for c,p in zip(parts,perm):x[c]=p
            vv.append(evalg(x))
        return float(np.mean(vv))
    for eidx in itertools.combinations(range(6),2):
        e=np.zeros(6,int);e[list(eidx)]=1
        for parts in (cells,[[0,1],[2],[3,4],[5]]):
            m=e.sum();g=evalg(e);q=expectation(e,parts)
            t,h=compute(g,q,m,2)
            for n in range(5):
                for ix in itertools.combinations(np.flatnonzero(e==0),n):
                    x=e.copy();x[list(ix)]=1
                    # Directly validate lower/upper norm envelopes.
                    lo=max(0,m*math.sqrt(g)-2*n)/(m+n)
                    hi=(m*math.sqrt(q)+2*n)/(m+n)
                    assert math.sqrt(evalg(x))+1e-12>=lo
                    assert math.sqrt(expectation(x,parts))<=hi+1e-12
                    if n<t-1e-12:assert evalg(x)>expectation(x,parts)
    print("Exhaustive small-allocation triangle/Minkowski checks passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");a=p.parse_args()
    oracle()
    src=Path("docs/evidence/lineage-entry-assessment-20261202.json")
    b=src.read_bytes();sha=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
    d=json.loads(b)["result"];r=json.loads(Path("docs/evidence/lineage-missing-entry-bound-20261202.json").read_text())
    assert sha==r["source_blob_sha"]
    for row in r["rows"]:
        v=d["all_candidates"][row["sex"]];q=v["nulls"][row["partition"]]["metrics"][row["component"]]
        c=2. if row["component"]=="combined" else math.sqrt(2)
        t,h=compute(q["observed"],q["exact_expected"],v["positive"],c)
        assert row["observed_positives"]==v["positive"] and row["C"]==c
        assert math.isclose(row["observed_G"],q["observed"],rel_tol=0,abs_tol=1e-14)
        assert math.isclose(row["expected_G"],q["exact_expected"],rel_tol=0,abs_tol=1e-14)
        assert math.isclose(row["strict_threshold"],t,rel_tol=0,abs_tol=1e-12)
        assert row["guaranteed_max_H"]==h
    assert len(r["rows"])==12
    print("Twelve receipt-derived bound rows verified")
if __name__=="__main__":main()
