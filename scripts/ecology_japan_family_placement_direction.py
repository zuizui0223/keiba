#!/usr/bin/env python3
"""Exact residual geometry of unchanged PR151 allocations; no new inference."""
import argparse
import hashlib
import itertools
import json
import math
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load, representation, SEED
from ecology_japan_neutral_transmission import design, profiles
from ecology_japan_selection_speed_stability import read_new, join_candidates, download_new, SOURCE_SHA, CSV
from ecology_japan_selection_coverage import aggregate, coverage
import ecology_japan_lineage_entry_assessment as prior
import ecology_japan_relative_speed_offspring as h2
import ecology_family_placement_geometric_bound as bound

ROOT=Path(__file__).resolve().parents[1]
BOUND=ROOT/"docs/evidence/family-placement-geometric-bound-20261211.json"
BOUND_BLOB="445ba43ecbadc74f9ae8ea3f6446bd8d62a85112"
EPS=1e-15
ATOL=1e-10

def receipts():
    refs=h2.receipts()
    raw=BOUND.read_bytes()
    if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()!=BOUND_BLOB:
        raise ValueError("HOLD_PR174_BLOB")
    b=json.loads(raw)
    rows,err=bound.calculate()
    bound.check(rows,b["results"]);bound.check(err,b["max_expectation_identity_error"])
    index={(x["lane"],x["sex"],x["partition"],x["role"]):x for x in rows}
    if len(index)!=84:raise ValueError("HOLD_PR174_INDEX")
    return refs,index

def parity(a,b,path,atol=ATOL):
    if isinstance(b,dict):
        if not isinstance(a,dict) or set(a)!=set(b):raise ValueError("HOLD_KEYS:"+path)
        for k in b:parity(a[k],b[k],path+"/"+k,atol)
    elif isinstance(b,list):
        if not isinstance(a,list) or len(a)!=len(b):raise ValueError("HOLD_LENGTH:"+path)
        for i,(x,y) in enumerate(zip(a,b)):parity(x,y,path+"/"+str(i),atol)
    elif isinstance(b,float):
        if not isinstance(a,(int,float,np.number)) or not math.isclose(a,b,rel_tol=0,abs_tol=atol):
            raise ValueError("HOLD_VALUE:"+path)
    elif a!=b:raise ValueError("HOLD_VALUE:"+path)

def ratio(a,b):
    return float(a/b) if b>EPS else None

def parts(a,cells,quoted):
    out={"base":cells}
    for n in ([100,50] if quoted else [100,50,20]):
        p=prior.split(a,cells,"perf",lambda size:math.ceil(size/n))
        out[f"rank{n}"]=p
        if quoted:out[f"rank{n}_assessment3"]=prior.split(a,p,"evaluation",3)
    return out

def vec(values,groups):
    return np.concatenate([np.bincount(g,weights=values,minlength=int(g.max())+1) for g in groups])

def dot(a,b):
    return float(np.dot(a,b))

def stratum_projection_variance(h,e,part,M):
    ans=0.
    for ix in part:
        n=len(ix);m=int(e[ix].sum())
        if n<=1 or m==0 or m==n:continue
        z=h[ix]-h[ix].mean()
        ans+=m*(n-m)/(n*(n-1)*M*M)*dot(z,z)
    return ans

def geometry(e,r,part,groups,V):
    """V is original analytic conditional residual energy expectation."""
    M=int(e.sum())
    if M<=0 or not np.isclose(r.sum(),1.,atol=1e-12,rtol=0):
        raise ValueError("HOLD_WEIGHTS")
    if not np.array_equal(np.sort(np.concatenate(part)),np.arange(len(e))):
        raise ValueError("HOLD_PARTITION")
    p=np.zeros(len(e),dtype=float)
    for ix in part:p[ix]=e[ix].mean()
    mu=p/M-r;delta=(e-p)/M
    if abs(mu.sum())>1e-12 or abs(delta.sum())>1e-12:
        raise ValueError("HOLD_CENTERING")
    av=vec(mu,groups);ev=vec(delta,groups);gv=vec(e/M-r,groups)
    if not np.allclose(gv,av+ev,rtol=0,atol=1e-12):
        raise ValueError("HOLD_VECTOR_IDENTITY")
    B=dot(av,av);T=dot(ev,ev);G=dot(gv,gv);J=dot(av,ev)
    L,U=bound.bounds(G,B)
    if abs(G-B-2*J-T)>1e-12 or not L-1e-12<=T<=U+1e-12 or V<-1e-12:
        raise ValueError("HOLD_GEOMETRY")
    out={"G_observed":G,"B_mean_vector_square":B,"V_null_residual_expectation":float(V),
         "T_observed_residual_square":T,"J_signed_inner_product":J,
         "twice_J":2*J,"T_over_V":ratio(T,V),"lower_bound":L,"upper_bound":U,
         "directional":None,"status":"HOLD_NEAR_ZERO_MEAN_AXIS" if B<=EPS else "DESCRIPTIVE_EXACT_GEOMETRY"}
    if B<=EPS:return out
    u=av/math.sqrt(B)
    s=dot(u,ev);P=s*s;O=dot(ev-s*u,ev-s*u)
    # H^T u from each role's group incidence, without storing the incidence matrix.
    h=np.zeros(len(e));start=0
    for g in groups:
        width=int(g.max())+1
        h+=u[start:start+width][g];start+=width
    if start!=len(u):raise ValueError("HOLD_INCIDENCE")
    VP=stratum_projection_variance(h,e,part,M)
    VO=V-VP
    if VO<-1e-12 or VP<-1e-12 or abs(T-P-O)>1e-12 or abs(G-(math.sqrt(B)+s)**2-O)>1e-12:
        raise ValueError("HOLD_PROJECTION_IDENTITY")
    VO=max(0.,float(VO))
    out["directional"]={"signed_projection":s,"amplification_coefficient":J/B,
      "cosine":float(s/math.sqrt(T)) if T>EPS else None,
      "parallel_square":P,"orthogonal_square":O,
      "orthogonal_fraction_of_residual":ratio(O,T),
      "observed_parallel_square":(math.sqrt(B)+s)**2,
      "null_parallel_expectation":VP,"null_orthogonal_expectation":VO,
      "parallel_over_null":ratio(P,VP),"orthogonal_over_null":ratio(O,VO)}
    return out

def exact_role(a,prof,quoted,seed,ref,index,lane,sex):
    # Full original permutation replay; no extra inference from the new geometry.
    replay=prior.role(a,prof,quoted,seed)
    parity(replay,ref,f"PR151/{lane}/{sex}")
    q=a.copy();q["W"]=q.W.gt(0).astype(int)
    q,e,r,_,cells=design(q)
    groups=tuple(pd.factorize(q.horse.map(prof[k]),sort=True)[0] for k in ("sire","dam"))
    if any(g.min()<0 for g in groups):raise ValueError("HOLD_FAMILY")
    results=[]
    for name,part in parts(q,cells,quoted).items():
        original=ref["nulls"][name]
        for role,gg in (("combined",groups),("sire",groups[:1]),("dam",groups[1:])):
            roles=("sire","dam") if role=="combined" else (role,)
            V=sum(original["analytic_group_components"][k]["within_stratum_randomization"] for k in roles)
            B=sum(original["analytic_group_components"][k]["mean_placement"] for k in roles)
            value=geometry(e,r,part,gg,V)
            key=(lane,sex,name,role);b=index[key]
            parity(value["G_observed"],b["G_observed"],"PR174_G")
            parity(value["B_mean_vector_square"],B,"PR151_B")
            parity(value["B_mean_vector_square"],b["mean_vector_square"],"PR174_B")
            parity(V,b["null_residual_square_expectation"],"PR174_V")
            parity(value["lower_bound"],b["observed_residual_square_lower"],"PR174_L")
            parity(value["upper_bound"],b["observed_residual_square_upper"],"PR174_U")
            if V>EPS:
                parity(value["lower_bound"]/V,b["lower_over_null_residual_expectation"],"PR174_RATIO",1e-8)
            results.append({"lane":lane,"sex":sex,"partition":name,"role":role,
                "candidates":len(q),"positive":int(e.sum()),"original_status":original["status"],
                "original_G_ratio":original["metrics"][role]["observed_to_expected"],
                "original_G_upper_tail":original["metrics"][role]["upper_tail"],**value})
    return results

def analyze(archive,newzip):
    refs,index=receipts()
    old=load(archive);cap={}
    p=representation(old,candidate_hook=lambda c:cap.update(c=c))
    r=refs["143"]["representation"]
    parity(p["status"],r["status"],"PR143_STATUS")
    parity(p["qa"],r["qa"],"PR143_QA")
    for sex in ("male","female"):
        for k in ("qa","status","standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            parity(p["results"][sex][k],r["results"][sex][k],"PR143_"+k)
    c=cap["c"];prof,qa=profiles(old,c)
    if prof is None or qa!=refs["151"]["source_group_audit"]:raise ValueError("HOLD_PR151_PROFILES")
    ref=refs["151"];out=[]
    for i,sex in enumerate(("male","female")):
        out+=exact_role(c.loc[c.sex.eq(sex)],prof,False,SEED+20*i,
                        ref["all_candidates"][sex],index,"all",sex)
    s,sa=read_new(newzip);x,jqa=join_candidates(old,c,archive,s)
    if sa!=refs["145"]["reference_audit"] or jqa!=refs["145"]["join_audit"] or jqa!=ref["join_audit"]:
        raise ValueError("HOLD_PR145_JOIN")
    for j,full in enumerate((True,False)):
        lane="full" if full else "partial80";a,keep=aggregate(x,c,None,full)
        for i,sex in enumerate(("male","female")):
            ix=a.sex.eq(sex);rr=ref["quote_coverage"][lane][sex]
            parity(coverage(a.loc[ix],keep.loc[ix]),rr["coverage"],"PR151_COVERAGE")
            out+=exact_role(a.loc[ix&keep],prof,True,SEED+10000+1000*j+20*i,
                            rr["entry_alignment"],index,lane,sex)
    keys={(q["lane"],q["sex"],q["partition"],q["role"]) for q in out}
    if len(out)!=84 or keys!=set(index):raise ValueError("HOLD_ALL_LANES")
    return {"status":"EXACT_RESIDUAL_FAMILY_GEOMETRY","prior_replay":"PASS_PR143_PR145_PR151_PR174",
        "source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,"rows":len(out),
        "undefined_axes":sum(q["directional"] is None for q in out),"results":out,
        "limits":["Deterministic same-source decomposition, no new tests or confidence intervals.",
                  "Axis is the original conditional-null mean, not a causal selection gradient.",
                  "Recorded family coordinates and observed racing offspring, not biological independence, genetics or reproductive fitness."]}

def self_test():
    receipts()
    e=np.array([1,0,0,1,1,0]);r=np.full(6,1/6)
    part=[np.arange(3),np.arange(3,6)]
    sire=np.array([0,0,1,1,2,2]);dam=np.array([0,1,2,0,1,2])
    groups=(sire,dam)
    # Enumerate all 3 x 3 fixed-count selections in crossed families.
    z=[]
    for a in itertools.combinations(part[0],1):
        for b in itertools.combinations(part[1],2):
            x=np.zeros(6,dtype=int);x[list(a+b)]=1;z.append(x)
    assert len(z)==9
    M=int(e.sum());p=np.mean(z,axis=0)
    av=vec(p/M-r,groups);u=av/np.linalg.norm(av)
    residuals=np.array([vec((x-p)/M,groups) for x in z])
    E=np.mean(np.sum(residuals**2,axis=1))
    P=np.mean((residuals@u)**2)
    v=geometry(e,r,part,groups,float(E))
    assert v["directional"] is not None
    assert np.isclose(v["directional"]["null_parallel_expectation"],P,rtol=0,atol=1e-12)
    assert np.isclose(v["directional"]["null_orthogonal_expectation"],E-P,rtol=0,atol=1e-12)
    for x in z:
        g=geometry(x,r,part,groups,float(E))
        assert np.isclose(g["T_observed_residual_square"],np.sum(vec((x-p)/M,groups)**2))
    # Coarse-cell mean equals reference, so no direction exists.
    q=geometry(e,r,[np.arange(6)],groups,.1)
    assert q["directional"] is None and q["status"]=="HOLD_NEAR_ZERO_MEAN_AXIS"
    print("Pinned aggregate, exhaustive crossed-family projection variance, vector geometry and zero-axis oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test();return
    if not a.archive or not a.output:p.error("archive/output required")
    with tempfile.TemporaryDirectory() as td:
        q=Path(td)/"source.zip";download_new(q);out=analyze(a.archive,q)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,allow_nan=False))
if __name__=="__main__":main()
