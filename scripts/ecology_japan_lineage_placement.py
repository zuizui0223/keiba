#!/usr/bin/env python3
"""Conditional lineage-placement nulls, using real observed counts and simulated-allele variance."""
import argparse,itertools,json
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,representation,SEED
from ecology_japan_neutral_transmission import design,profiles,exact,permutation,P
from ecology_japan_archive_forward import SOURCE_SHA
DRAWS=1999

def same(x,y,label):
    if not np.allclose(x,y,rtol=0,atol=1e-10):raise ValueError("HOLD_"+label)

def subpart(a,cells,w,mode):
    out=[]
    for ix in cells:
        g=a.iloc[ix]
        q=np.minimum((5*g.perf.rank(method="average",pct=True).to_numpy()).astype(int),4)
        en=(w[ix]>0).astype(int)
        key=np.zeros(len(ix),dtype=int)
        if mode in ("performance","performance_entry"):key=q
        if mode in ("entry","performance_entry"):key=2*key+en
        for k in np.unique(key):out.append(ix[key==k])
    if not np.array_equal(np.sort(np.concatenate(out)),np.arange(len(a))):
        raise ValueError("HOLD_PARTITION")
    return out

def expected(w,r,part,groups):
    M=w.sum();mu=np.zeros(len(w),float)
    random={k:0. for k in ("sire","dam")}
    for ix in part:
        v=w[ix].astype(float);n=len(ix)
        mu[ix]=v.mean()/M-r[ix]
        if n<=1:continue
        factor=v.var()/M**2/(n-1)
        for name,g in zip(("sire","dam"),groups):
            _,counts=np.unique(g[ix],return_counts=True)
            random[name]+=factor*float(np.sum(counts*(n-counts)))
    if not np.isclose(mu.sum(),0.,atol=1e-12):raise ValueError("HOLD_MEAN_WEIGHT")
    out={}
    for name,g in zip(("sire","dam"),groups):
        fixed=float(np.sum(np.bincount(g,weights=mu)**2))
        out[name]={"mean_placement":fixed,"within_stratum_randomization":random[name],
                   "expected_group_square":fixed+random[name]}
    h=float(np.sum((w/M-r)**2))
    out["individual_square"]=h
    out["representation_variance"]=P*(1-P)/8*(2*h+sum(out[n]["expected_group_square"] for n in ("sire","dam")))
    out["total_variance"]=out["representation_variance"]+P*(1-P)/(2*M)
    return out

def selection_coeff(a,w,cells):
    # Same standardized supported-cell differential as PR143 (count-weighted cells).
    z=np.zeros(len(w));n=0
    for ix in cells:
        v=a.perf.iloc[ix].to_numpy(float)
        if len(ix)<20 or w[ix].sum()==0 or v.std()==0:continue
        z[ix]=(v-v.mean())/v.std()*len(ix)/w[ix].sum();n+=len(ix)
    if n==0:raise ValueError("HOLD_SELECTION_SUPPORT")
    return z/n

def evaluate(a,w,r,part,groups,coeff,seed):
    rng=np.random.default_rng(seed)
    obs=exact(w,r,groups);ex=expected(w,r,part,groups)
    mov=[ix for ix in part if len(ix)>1 and np.ptp(w[ix])>0]
    support={"strata":len(part),"movable_strata":len(mov),
             "movable_candidates":sum(len(ix) for ix in mov),
             "movable_observed_positive":sum(int((w[ix]>0).sum()) for ix in mov)}
    M=w.sum()
    vals=np.empty((DRAWS,4))
    for j in range(DRAWS):
        v=w.copy()
        for ix in mov:v[ix]=rng.permutation(w[ix])
        e=exact(v,r,groups)
        same(e["candidate_delta_square"],obs["candidate_delta_square"],"CONCENTRATION")
        vals[j]=[e["representation_variance"],e["sire_group_delta_square"],e["dam_group_delta_square"],coeff@v]
    names=["representation_variance","sire_group_square","dam_group_square","selection_differential"]
    o=[obs["representation_variance"],obs["sire_group_delta_square"],obs["dam_group_delta_square"],float(coeff@w)]
    target=[ex["representation_variance"],ex["sire"]["expected_group_square"],ex["dam"]["expected_group_square"]]
    out={}
    for i,name in enumerate(names):
        v=vals[:,i];mu=float(v.mean());se=float(v.std(ddof=1)/np.sqrt(DRAWS))
        if i<3 and abs(mu-target[i])>5*se+1e-11:raise ValueError("HOLD_ANALYTIC_MC_MEAN_"+name)
        tol=1e-14
        out[name]={"observed":float(o[i]),"null_mean":mu,"null_central95":np.quantile(v,[.025,.975]).tolist(),
                   "mc_se_mean":se,"upper_tail":float((1+(v>=o[i]-tol).sum())/(DRAWS+1))}
    return {"status":"CONDITIONAL_PERMUTATION" if mov else "DEGENERATE_NULL",
            "support":support,"analytic_expectation":ex,
            "observed_to_expected_total_variance":float(obs["total_variance"]/ex["total_variance"]),
            "metrics":out}

def role(a,prof,ref,seed):
    a,w,r,bal,cells=design(a)
    s,_=pd.factorize(a.horse.map(prof["sire"]),sort=True)
    m,_=pd.factorize(a.horse.map(prof["dam"]),sort=True)
    if (s<0).any() or (m<0).any():raise ValueError("HOLD_GROUP_JOIN")
    groups=(s,m);orig=ref["models"]["one_level_source_groups"]
    if len(a)!=ref["candidates"] or int(w.sum())!=ref["observed_child_links"] or int((w>0).sum())!=ref["observed_positive"]:
        raise ValueError("HOLD_PR149_DENOMINATOR")
    for k,v in (("observed",w),("fixed_balanced",bal)):
        e=exact(v,r,groups)
        for name,value in e.items():same(value,orig[k][name],"PR149_EXACT")
    replay=permutation(w,bal,r,cells,groups,seed+3)
    for k,v in replay.items():same(v,orig["conditional_allocation_null"][k],"PR149_PERMUTATION")
    coeff=selection_coeff(a,w,cells)
    out={"candidates":len(a),"observed_positive":int((w>0).sum()),"observed_child_links":int(w.sum()),
         "selection_differential":float(coeff@w),"nulls":{}}
    for j,mode in enumerate(("base","performance","entry","performance_entry")):
        part=subpart(a,cells,w,mode)
        out["nulls"][mode]=evaluate(a,w,r,part,groups,coeff,seed+1000+101*j)
    return out

def analyze(old,r143,r149):
    cap={}
    def hook(c):cap["c"]=c
    p=representation(old,candidate_hook=hook)
    q=json.loads(r143.read_text())["result"]["representation"]
    if p["status"]!=q["status"] or p["qa"]!=q["qa"]:raise ValueError("HOLD_PR143_QA")
    for sex in ("male","female"):
        a=p["results"][sex];b=q["results"][sex]
        if a["qa"]!=b["qa"] or a["status"]!=b["status"]:raise ValueError("HOLD_PR143_SUPPORT")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):same(a[k],b[k],"PR143")
    c=cap["c"];prof,qa=profiles(old,c)
    ref=json.loads(r149.read_text())["result"]
    if prof is None or qa!=ref["source_group_audit"]:raise ValueError("HOLD_PR149_PROFILE")
    out={}
    for i,sex in enumerate(("male","female")):
        out[sex]=role(c.loc[c.sex.eq(sex)],prof,ref["results"][sex],SEED+20*i)
        same(out[sex]["selection_differential"],q["results"][sex]["standardized_differential"],"SELECTION")
    return {"status":"CONDITIONAL_LINEAGE_PLACEMENT","source_sha256":SOURCE_SHA,
       "PR143_PR149_parity":True,"source_group_audit":qa,"results":out,
       "limits":["Coarse phenotype sorting and observed positive-set conditioning, not causal attribution.",
                 "Synthetic neutral p=.5 model with one-level source ancestry only; no measured drift or genetic response.",
                 "Observed racing offspring counts are not actual fertility; same already-inspected archive."]}

def self_test():
    a=pd.DataFrame({"horse":["a","b","c","d"],"birth":[2008]*4,"bin":["3-5"]*4,
                    "W":[4,0,3,1],"perf":[.1,.4,.4,.9]})
    a,w,r,b,c=design(a);groups=(np.array([0,0,1,1]),np.array([0,1,0,1]))
    e=expected(w,r,c,groups)
    v=[exact(np.asarray(z),r,groups)["representation_variance"] for z in itertools.permutations(w)]
    same(np.mean(v),e["representation_variance"],"ENUMERATION")
    e=expected(w,r,[np.array([i]) for i in range(4)],groups)
    same(e["representation_variance"],exact(w,r,groups)["representation_variance"],"SINGLETON")
    q=subpart(a,c,w,"performance")
    assert any(1 in ix and 2 in ix for ix in q)
    q=subpart(a,c,w,"entry")
    assert all(len(np.unique(w[ix]>0))==1 for ix in q)
    print("Exact permutation expectation, singleton and tied-performance partition oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for k in ("archive","receipt143","receipt149","output"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt143,a.receipt149,a.output)):p.error("required inputs missing")
    r=analyze(load(a.archive),a.receipt143,a.receipt149)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
