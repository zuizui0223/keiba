#!/usr/bin/env python3
"""Same-support source sire group transfer conditional on speed and class-associated shift."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,representation,SEED
from ecology_japan_selection_speed_stability import read_new,join_candidates,panel,KEY,download_new,SOURCE_SHA,CSV
from ecology_japan_selection_coverage import aggregate,coverage,pooled,add_class
from ecology_japan_neutral_transmission import profiles
from ecology_japan_lineage_cohort_transfer import baseline,offset,score_frame,metrics,boot,transfer,parity_binary
from ecology_japan_lineage_placement import same

MODES={"R":(False,False),"RQ":(True,False),"RSC":(False,True),"RQSC":(True,True)}
PENALTIES=(2.,10.)

def check_prior_transfer(v,r):
    for yr,f in v["folds"].items():
        a=f["roles"]["sire"];b=r["folds"][yr]["roles"]["sire"]
        if a["status"]!=b["status"] or a["support"]!=b["support"]:raise ValueError("HOLD_PR152_FOLD")
        for lam,q in a["penalties"].items():
            for k in ("log_loss_gain","brier_gain","base_log_loss"):
                if not np.isclose(q[k],b["penalties"][lam][k],atol=1e-8,rtol=0):
                    raise ValueError("HOLD_PR152_GAIN")

def influence(d):
    x=d.assign(gain=d.base_ll-d.alt_ll).groupby("sire",observed=True).agg(n=("y","size"),g=("gain","sum"))
    n=x.n.sum();g=x.g.sum()
    v=(g-x.g)/(n-x.n)
    return [float(v.min()),float(v.max())]

def paired_overlap(a,b,seed):
    for k in ("y","sire","dam","birth"):
        if not np.array_equal(a[k].to_numpy(),b[k].to_numpy()):raise ValueError("HOLD_COMMON_SUPPORT")
    z=a[["sire","dam"]].copy()
    z["delta"]=(a.base_ll-a.alt_ll)-(b.base_ll-b.alt_ll)
    rng=np.random.default_rng(seed);out={"mean":float(z.delta.mean())}
    for k in ("sire","dam"):
        q=z.groupby(k,observed=True).delta.agg(["sum","size"]).to_numpy()
        if len(q)<10:out[k]=None;continue
        v=np.array([q[rng.integers(len(q),size=len(q))].sum(0) for _ in range(999)])
        out[k]=np.quantile(v[:,0]/v[:,1],[.025,.975]).tolist()
    return out

def fit_compare(a,prof,ordered,seed):
    a=a.sort_values("horse",kind="mergesort").reset_index(drop=True).copy()
    if a.horse.duplicated().any():raise ValueError("HOLD_CANDIDATE_KEY")
    for k in ("sire","dam"):
        a[k]=a.horse.map(prof[k])
        if a[k].isna().any():raise ValueError("HOLD_PROFILE_JOIN")
    years=(2009,2010) if ordered else (2008,2009,2010)
    frames={(m,int(l)):[] for m in MODES for l in PENALTIES}
    out={"candidates":len(a),"positive":int(a.W.gt(0).sum()),"folds":{},"pooled":{}}
    for yr in years:
        tr=a.loc[a.birth.lt(yr) if ordered else a.birth.ne(yr)].reset_index(drop=True)
        te=a.loc[a.birth.eq(yr)].reset_index(drop=True)
        if set(tr.horse)&set(te.horse):raise ValueError("HOLD_HORSE_LEAK")
        if ordered and tr.birth.max()>=yr:raise ValueError("HOLD_COHORT_ORDER")
        g=tr.groupby("sire",sort=True,observed=True)
        counts=g.agg(n=("W","size"),births=("birth","nunique"))
        good=set(counts.index[counts.n.ge(10)&counts.births.eq(tr.birth.nunique())])
        keep=te.sire.isin(good).to_numpy();q=te.loc[keep].reset_index(drop=True)
        qa={"train":len(tr),"train_positive":int(tr.W.gt(0).sum()),"test":len(te),"test_positive":int(te.W.gt(0).sum()),
            "supported":len(q),"supported_positive":int(q.W.gt(0).sum()),"groups":int(q.sire.nunique())}
        if len(q)<100 or qa["supported_positive"]<5 or qa["groups"]<10:
            out["folds"][str(yr)]={"status":"HOLD_FOLD_SUPPORT","qa":qa};continue
        result={"status":"OBSERVED_COMMON_SUPPORT","qa":qa,"models":{}}
        y=tr.W.gt(0).to_numpy(float)
        for name,(quoted,expanded) in MODES.items():
            z,t,diag=baseline(tr,te,quoted,expanded)
            v={"solver":diag,"penalties":{}}
            for lam in PENALTIES:
                shifts={k:offset(z[ix],y[ix],lam) for k,ix in g.indices.items() if k in good}
                delta=q.sire.map(shifts).to_numpy(float)
                if not np.isfinite(delta).all():raise ValueError("HOLD_OFFSET")
                d=score_frame(q,t[keep],delta)
                v["penalties"][str(int(lam))]=metrics(d);frames[(name,int(lam))].append(d)
            result["models"][name]=v
        out["folds"][str(yr)]=result
    combined={}
    for (name,lam),xs in frames.items():
        key=name+"/"+str(lam)
        if len(xs)!=len(years):
            out["pooled"][key]={"status":"HOLD_ALL_FOLDS","supported_folds":len(xs),"required_folds":len(years)}
            continue
        d=pd.concat(xs,ignore_index=True);combined[key]=d
        out["pooled"][key]={"status":"OBSERVED_COMMON_SUPPORT","metrics":metrics(d),
           "sire_cluster":boot(d,"sire",seed+1),"dam_cluster":boot(d,"dam",seed+2),
           "leave_one_sire_fixed_gain_range":influence(d)}
    out["paired_group_gain_overlap"]={str(lam):paired_overlap(combined["RQ/"+str(lam)],combined["RQSC/"+str(lam)],seed+3)
           for lam in (2,10) if "RQ/"+str(lam) in combined and "RQSC/"+str(lam) in combined}
    return out

def analyze(old,archive,newzip,paths):
    cap={}
    def hook(c):cap["c"]=c
    p=representation(old,candidate_hook=hook)
    R={k:json.loads(v.read_text())["result"] for k,v in paths.items()}
    q=R["143"]["representation"]
    if p["status"]!=q["status"] or p["qa"]!=q["qa"]:raise ValueError("HOLD_PR143_QA")
    for sex in ("male","female"):
        a=p["results"][sex];b=q["results"][sex]
        if a["qa"]!=b["qa"] or a["status"]!=b["status"]:raise ValueError("HOLD_PR143_SUPPORT")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):same(a[k],b[k],"PR143")
    c=cap["c"];prof,qa=profiles(old,c)
    if prof is None or qa!=R["151"]["source_group_audit"] or qa!=R["152"]["source_group_audit"]:
        raise ValueError("HOLD_SOURCE_GROUPS")
    for i,sex in enumerate(("male","female")):
        a=c.loc[c.sex.eq(sex)]
        parity_binary(a,prof,R["151"]["all_candidates"][sex])
        check_prior_transfer(transfer(a,prof,False,SEED+20*i),R["152"]["all_candidates"][sex])
    s,sa=read_new(newzip);x,j=join_candidates(old,c,archive,s)
    if sa!=R["145"]["reference_audit"] or j!=R["145"]["join_audit"] or j!=R["152"]["join_audit"]:
        raise ValueError("HOLD_SOURCE_JOIN")
    for i,full in enumerate((True,False)):
        name="full" if full else "partial80";a,keep=aggregate(x,c,None,full)
        for k,sex in enumerate(("male","female")):
            ix=a.sex.eq(sex);b=a.loc[ix&keep]
            ref=R["151"]["quote_coverage"][name][sex]
            if coverage(a.loc[ix],keep.loc[ix])!=ref["coverage"]:raise ValueError("HOLD_QUOTE_COVERAGE")
            parity_binary(b,prof,ref["entry_alignment"])
            check_prior_transfer(transfer(b,prof,True,SEED+10000+1000*i+20*k),R["152"]["quote_coverage"][name][sex]["transfer"])
    s,diag=pooled(add_class(s,newzip))
    x=x.merge(s[KEY+["pool","pool_class","class_shift"]],on=KEY,how="left",validate="one_to_one",indicator=True)
    if len(x)!=j["rank_agree_matches"] or not x["_merge"].eq("both").all():raise ValueError("HOLD_POOLED_JOIN")
    out={}
    f=["rank","speed","evaluation","class_shift"]
    cond=[("evaluation",["rank","speed"]),("speed",["rank","evaluation"]),("rank",["speed","evaluation"]),
          ("speed",["rank"]),("rank",["speed"]),("evaluation",["rank","speed","class_shift"]),
          ("speed",["rank","class_shift"]),("rank",["speed","class_shift"])]
    for i,full in enumerate((True,False)):
        name="full" if full else "partial80";a,keep=aggregate(x,c,"pool_class",full);out[name]={}
        for k,sex in enumerate(("male","female")):
            ix=a.sex.eq(sex);b=a.loc[ix&keep].copy()
            ref=R["146"]["results"]["pool_class/"+name][sex]
            cov=coverage(a.loc[ix],keep.loc[ix])
            if cov!=ref["coverage"]:raise ValueError("HOLD_PR146_COVERAGE")
            v=panel(b,f,cond)
            if v["qa"]!=ref["joint"]["qa"] or v["status"]!=ref["joint"]["status"]:
                raise ValueError("HOLD_PR146_PANEL")
            for key,z in v["traits"].items():
                same(z["total"],ref["joint"]["traits"][key]["total"],"PR146_TRAIT")
            out[name][sex]={"coverage":cov,"leave_one_cohort":fit_compare(b,prof,False,SEED+1000*i+20*k),
                "earlier_cohort_only":fit_compare(b,prof,True,SEED+2000+1000*i+20*k)}
    return {"status":"LINEAGE_SPEED_CLASS_COMMON_SUPPORT","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
        "PR143_145_146_151_152_parity":True,"results":out,"limits":["Observed offspring entry not actual breeding.",
        "Class shift is a scalar proxy, not complete class control; no causal family or genetic interpretation.",
        "Retrospective cohort windows overlap; no independent or real-time forecast validation."]}

def self_test():
    a=pd.DataFrame({"perf":np.linspace(.1,.9,200),"n":np.tile([3,5,9,15],50),
        "bin":np.tile(["3-5","3-5","6-10","11+"],50),"W":np.tile([0,1],100),
        "speed":np.sin(np.arange(200))/100,"class_shift":np.cos(np.arange(200))/100,
        "evaluation":np.linspace(-.2,.3,200)})
    for q,e in MODES.values():
        z,t,d=baseline(a,a.iloc[:10],q,e)
        assert len(z)==200 and len(t)==10 and d["gradient_max"]<=1e-4
    print("Nested fixed-design baseline oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    keys=("143","145","146","151","152")
    for k in ("archive","output"):p.add_argument("--"+k,type=Path)
    for k in keys:p.add_argument("--receipt"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    paths={k:getattr(a,"receipt"+k) for k in keys}
    if not a.archive or not a.output or not all(paths.values()):p.error("required inputs")
    with tempfile.TemporaryDirectory() as td:
        q=Path(td)/"source.zip";download_new(q)
        r=analyze(load(a.archive),a.archive,q,paths)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
