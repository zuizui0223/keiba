#!/usr/bin/env python3
"""Pair opportunity and deterministic residual headroom under original binary allocations."""
import argparse, hashlib, itertools, json, math
from pathlib import Path
import numpy as np
import pandas as pd
import ecology_great_tit_family_recruitment as bird
import ecology_japan_context_representation as horse
from ecology_japan_neutral_transmission import design,profiles
import ecology_japan_lineage_entry_assessment as prior

ROOT=Path(__file__).resolve().parents[1]
R143=("context-directional-representation-20261201.json","d348afd599f7319601f4df0c06f1edbdf5e19ff3")
R151=("lineage-entry-assessment-20261202.json","a136fbb3fdc42cd8f26286c29eb0df31c141d9bb")
R175=("family-placement-direction-20261211.json","c3df81500b3ba44e0da15f4fcf2eef17dfa969b5")
R179=("great-tit-family-recruitment-20261213.json","32ff2a774d06b462294465c7bd04c7f920f8a5bd")
TOL=1e-10

def require(ok,msg):
    if not ok:raise ValueError("HOLD_"+msg)

def near(a,b,msg):
    require(math.isclose(float(a),float(b),abs_tol=TOL,rel_tol=0),msg)

def same(a,b,msg):
    if isinstance(b,dict):
        require(isinstance(a,dict) and set(a)==set(b),msg+"_KEYS")
        for k,v in b.items():same(a[k],v,msg)
    elif isinstance(b,list):
        require(isinstance(a,list) and len(a)==len(b),msg+"_LENGTH")
        for x,y in zip(a,b):same(x,y,msg)
    elif isinstance(b,float):near(a,b,msg)
    else:require(a==b,msg)

def receipt(x):
    path=ROOT/"docs/evidence"/x[0];raw=path.read_bytes()
    require(hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==x[1],"RECEIPT_BLOB")
    return json.loads(raw)

def sq(v):return float(np.dot(v,v))

def vec(v,g):return np.bincount(g,weights=v,minlength=int(g.max())+1)

def paircount(s):return int(np.sum(s*(s-1)//2))

def role_stats(e,part,g):
    N=len(e);M=int(e.sum());width=int(g.max())+1
    p=np.zeros(N);sig=np.zeros(N)
    low=np.zeros(width);high=np.zeros(width)
    pair_null=0.;v_formula=0.
    for s in part:
        n=len(s);m=int(e[s].sum());q=m/n;p[s]=q;sig[s]=math.sqrt(q*(1-q))
        ids,k=np.unique(g[s],return_counts=True)
        low[ids]+=np.maximum(0,m-(n-k))-k*q
        high[ids]+=np.minimum(k,m)-k*q
        if n>1:
            pair_null-=paircount(k)*q*(1-q)/(n-1)
            c=k/n
            v_formula+=m*(n-m)/(n-1)*float(np.sum(c*(1-c)))/M**2
    u=e-p;D=sq(u)/M**2
    near(D,sq(sig)/M**2,"DIAGONAL")
    T=sq(vec(u,g))/M**2
    V=D+2*pair_null/M**2
    near(V,v_formula,"EXPECTED_PAIR")
    sz=np.bincount(g);active=np.bincount(g[sig>0],minlength=width)
    W=.5*(sq(vec(sig,g))-sq(sig))
    require(W>=-TOL,"OPPORTUNITY_NEGATIVE");W=max(0.,W)
    excess=T-V
    K=excess*M**2/(2*W) if W>1e-15 else None
    # Coordinate upper bound and weighted Cauchy bound.
    coord=float(np.sum(np.maximum(low**2,high**2)))/M**2
    weights=sz[g].astype(float)
    cw=cauchy(e,part,weights)/M**2
    upper=min(coord,cw)
    require(T<=upper+TOL and V<=upper+TOL,"ROLE_BOUND")
    pair_obs=(T-D)*M**2/2
    if K is not None:near(excess,2*W*K/M**2,"PAIR_IDENTITY")
    else:near(excess,0.,"NO_PAIR")
    return {"groups":width,"singleton_groups":int(np.sum(sz==1)),
            "repeated_candidate_fraction":float(np.sum(sz[sz>1])/N),
            "largest_group":int(sz.max()),"same_label_pairs":paircount(sz),
            "movable_same_label_pairs":paircount(active),"W_pair":W,
            "D":D,"T":T,"V":V,"T_over_V":T/V if V>1e-15 else None,
            "excess_T":excess,"pair_product_sum":pair_obs,"null_pair_product_sum":pair_null,
            "K":K,"opportunity_multiplier":2*W/(M*M*V) if V>1e-15 else None,
            "coordinate_upper":coord,"cauchy_upper":cw,"T_upper_bound":upper,
            "upper_over_V":upper/V if V>1e-15 else None},weights

def cauchy(e,part,weights):
    total=0.
    for s in part:
        n=len(s);m=int(e[s].sum());p=m/n;w=weights[s]
        inc=np.sort(w*(1-2*p))
        total+=float(w.sum())*p*p+(float(inc[-m:].sum()) if m else 0.)
    return total

def audit(e,part,groups,ref):
    e=np.asarray(e,dtype=float);N=len(e);M=int(e.sum())
    require(M>0 and np.all(np.isin(e,[0,1])),"BINARY")
    require(np.array_equal(np.sort(np.concatenate(part)),np.arange(N)),"PARTITION")
    q=[role_stats(e,part,g) for g in groups]
    rr=[a[0] for a in q]
    T=sum(x["T"] for x in rr);V=sum(x["V"] for x in rr);W=sum(x["W_pair"] for x in rr)
    upper=min(sum(x["T_upper_bound"] for x in rr),cauchy(e,part,q[0][1]+q[1][1])/M**2)
    require(T<=upper+TOL and V<=upper+TOL,"COMBINED_BOUND")
    near(T,ref["T"],"PRIOR_T");near(V,ref["V"],"PRIOR_V")
    K=(T-V)*M*M/(2*W) if W>1e-15 else None
    L=2*W/(M*M*V) if V>1e-15 else None
    if K is not None and L is not None:near(T/V,1+K*L,"COMBINED_IDENTITY")
    return {"candidates":N,"positives":M,"roles":rr,
            "combined":{"T":T,"V":V,"T_over_V":T/V if V>1e-15 else None,
                        "excess_T":T-V,"W_pair":W,"K":K,"opportunity_multiplier":L,
                        "T_upper_bound":upper,"upper_over_V":upper/V if V>1e-15 else None,
                        "movable_same_label_pairs":sum(x["movable_same_label_pairs"] for x in rr)}}

def horse_panel(path):
    refs=receipt(R143)["result"]["representation"]
    r=receipt(R151)["result"];geo=receipt(R175)["aggregate"]["results"]
    data=horse.load(path);cap={}
    p=horse.representation(data,candidate_hook=lambda c:cap.update(c=c))
    same(p["status"],refs["status"],"PR143_STATUS")
    same(p["qa"],refs["qa"],"PR143_QA")
    for sex in ("male","female"):
        for k in ("qa","status","standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            same(p["results"][sex][k],refs["results"][sex][k],"PR143")
    c=cap["c"];prof,qa=profiles(data,c)
    require(prof is not None and qa==r["source_group_audit"],"PR151_PROFILE")
    a=c.loc[c.sex.eq("female")].copy();a["W"]=a.W.gt(0).astype(int)
    a,e,ref,_,cells=design(a)
    groups=tuple(pd.factorize(a.horse.map(prof[k]),sort=True)[0] for k in ("sire","dam"))
    require(all(g.min()>=0 for g in groups),"HORSE_LABELS")
    part=prior.split(a,cells,"perf",lambda size:math.ceil(size/20))
    v=np.zeros(len(e))
    for s in part:v[s]=e[s].mean()
    original=r["all_candidates"]["female"]["nulls"]["rank20"]
    same({"strata":len(part),"movable_strata":sum(0<e[s].sum()<len(s) for s in part),
          "movable_candidates":sum(len(s) for s in part if 0<e[s].sum()<len(s)),
          "movable_positives":int(sum(e[s].sum() for s in part if 0<e[s].sum()<len(s)))},original["support"],"PR151_SUPPORT")
    require(len(e)==r["all_candidates"]["female"]["candidates"] and int(e.sum())==r["all_candidates"]["female"]["positive"],"PR151_COUNTS")
    for key,g in zip(("sire","dam"),groups):
        near(sq(vec(e/e.sum()-ref,g)),original["metrics"][key]["observed"],"PR151_G")
        near(sq(vec(v/e.sum()-ref,g)),original["analytic_group_components"][key]["mean_placement"],"PR151_B")
    hit=[x for x in geo if x["lane"]=="all" and x["sex"]=="female" and x["partition"]=="rank20"]
    require(len(hit)==3,"PR175_LANE")
    h={x["role"]:x for x in hit}
    out=audit(e,part,groups,{"T":h["combined"]["T_observed_residual_square"],"V":h["combined"]["V_null_residual_expectation"]})
    for key,x in zip(("sire","dam"),out["roles"]):
        near(x["T"],h[key]["T_observed_residual_square"],"PR175_ROLE_T")
        near(x["V"],h[key]["V_null_residual_expectation"],"PR175_ROLE_V")
    return out

def bird_panels(root):
    old=receipt(R179)["result"]
    a,x=bird.load("descale.csv",root);p,y=bird.load("ped_data.csv",root)
    same({"descale.csv":x,"ped_data.csv":y},old["inputs"],"PR179_SOURCE")
    rows,qa=bird.candidates(a,p);same(qa,old["candidate_audit"],"PR179_CANDIDATE")
    h=[x for x in rows if x["hatch"] is not None]
    out={}
    for name,z,hatch,seed,primary in (("primary_exact_clutch",rows,False,bird.SEED,True),
            ("hatch_subset_exact_clutch_hatch_tertiles",h,True,bird.SEED+2,False),
            ("hatch_subset_exact_clutch",h,False,bird.SEED+4,False)):
        replay=bird.panel(z,hatch,seed,primary)
        same(replay,old["panels"][name],"PR179_PANEL")
        _,part=bird.partitions(z,hatch);g=bird.groupcodes(z)
        e=np.array([x["R"]>0 for x in z],dtype=float)
        prior=replay["binary_entry"]
        out[name]=audit(e,part,g,{"T":prior["residual_square"],"V":prior["V"]})
        # Anonymous order by total groups, no father/mother claim.
        out[name]["roles"].sort(key=lambda x:x["groups"])
    return out

def self_test():
    g=[np.array([0,0,0,1,1,2]),np.array([0,1,0,1,2,2])]
    part=[np.arange(3),np.arange(3,6)]
    all_e=[]
    for a in itertools.combinations(part[0],1):
        for b in itertools.combinations(part[1],2):
            x=np.zeros(6);x[list(a+b)]=1;all_e.append(x)
    for group in g+[np.arange(6)]:
        ss=[role_stats(e,part,group)[0] for e in all_e]
        near(np.mean([s["T"] for s in ss]),ss[0]["V"],"TOY_EXACT")
        near(np.mean([s["pair_product_sum"] for s in ss]),ss[0]["null_pair_product_sum"],"TOY_PAIR")
        near(np.mean([s["excess_T"] for s in ss]),0.,"TOY_EXCESS")
        for s in ss:require(s["T"]<=s["T_upper_bound"]+TOL,"TOY_BOUND")
        if np.array_equal(group,np.arange(6)):
            require(all(s["K"] is None and abs(s["T"]-s["V"])<TOL for s in ss),"SINGLETON")
    for e in all_e:
        s=[role_stats(e,part,z)[0] for z in g]
        audit(e,part,g,{"T":sum(z["T"] for z in s),"V":sum(z["V"] for z in s)})
    print("Exhaustive 9 crossed-family allocations, singleton oracle, pair identity and upper bounds passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--horse-archive",type=Path);p.add_argument("--bird-local",type=Path,default=Path("tmp/private"))
    p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test();return
    require(a.horse_archive is not None and a.output is not None,"ARGS")
    out={"status":"ORIGINAL_SUPPORT_STRUCTURAL_COMPARISON","horse_female_rank20":horse_panel(a.horse_archive),
         "great_tit":bird_panels(a.bird_local),"source_sha256":horse.SOURCE_SHA,
         "code_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         "limits":["Deterministic post-result diagnostic, no new significance tests or fitted effects.",
                   "K is not a correlation or causal effect; headroom bounds may be unattainable.",
                   "Different candidate domains and social/recorded labels; no direct species or management comparison."]}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,allow_nan=False))

if __name__=="__main__":main()
