#!/usr/bin/env python3
"""Cross-endpoint sensitivity with matched conditional local shrinkage."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import hstack
from scipy.special import expit
from ecology_japan_context_representation import load,SEED
from ecology_japan_selection_speed_stability import download_new,SOURCE_SHA,CSV
from ecology_japan_context_speed_transfer import fit
from ecology_japan_same_support_assessment_entry import analyze,design,logistic_design,solve,MODES,YEARS
from ecology_japan_joint_lineage_cross_endpoint import check_replay,evaluate_joint,group_design,parity

KAPPAS=(.1,.5,2.)
DRAWS=999
COLS=[m+"_"+e+"_"+v for m in MODES for e in ("a","e","ll") for v in ("base","joint")]

def scale_penalties(Z,logits,k):
    n=np.asarray(Z.sum(axis=0)).ravel()
    p=expit(logits)
    h=np.asarray(Z.T@(p*(1-p))).ravel()
    if not np.isfinite(h).all() or (h<=1e-10).any() or (n<10).any() or (h>n/4+1e-10).any():
        raise ValueError("HOLD_CURVATURE")
    a=k*n;e=k*h
    if not np.allclose(n/(n+a),h/(h+e),atol=1e-12,rtol=0):
        raise ValueError("HOLD_LOCAL_RETENTION")
    def stats(x):return [float(np.min(x)),float(np.median(x)),float(np.max(x))]
    return a,e,{"groups":len(n),"group_size_min_median_max":stats(n),"h_over_n_min_median_max":stats(h/n),
        "gaussian_penalty_min_median_max":stats(a),"bernoulli_penalty_min_median_max":stats(e),"nominal_local_retention":1/(1+k)}

def ratios(v):
    m=dict(zip(COLS,v));out={}
    for mode in MODES:
        for e in ("a","e","ll"):
            b=m[mode+"_"+e+"_base"]
            if b<=0:raise ValueError("HOLD_BASE_LOSS")
            out[mode+"_"+e+"_gain"]=float((b-m[mode+"_"+e+"_joint"])/b)
        out[mode+"_entry_minus_assessment"]=out[mode+"_e_gain"]-out[mode+"_a_gain"]
    return out

def summary(d,seed):
    v=d[COLS].sum().to_numpy(float);obs=ratios(v);ci={k:{} for k in obs}
    for i,key in enumerate(("sire","dam")):
        z=d.groupby(key,observed=True)[COLS].sum().to_numpy()
        if len(z)<10:
            for k in ci:ci[k][key]=None
            continue
        rng=np.random.default_rng(seed+i)
        sim=[ratios(z[rng.integers(len(z),size=len(z))].sum(0)) for _ in range(DRAWS)]
        for k in ci:ci[k][key]=np.quantile([s[k] for s in sim],[.025,.975]).tolist()
    return {"candidates":len(d),"positive":int(d.y.sum()),"groups":int(d.sire.nunique()),
        "loss_means":dict(zip(COLS,(v/len(d)).tolist())),
        "contrasts":{k:{"mean":x,"conditional_cluster_95":ci[k]} for k,x in obs.items()}}

def replay_joint(a,b):
    for key in ("candidates","positive"):
        if a[key]!=b[key]:raise ValueError("HOLD_PR161_SCOPE")
    for kind in ("folds","pooled"):
        for k,v in a[kind].items():
            w=b[kind][k]
            if v["status"]!=w["status"]:raise ValueError("HOLD_PR161_STATUS")
            if kind=="folds":
                if v["qa"]!=w["qa"]:raise ValueError("HOLD_PR161_FOLD")
                aa=v.get("penalties",{});bb=w.get("penalties",{})
            elif "results" in v:aa={"pooled":v["results"]};bb={"pooled":w["results"]}
            else:continue
            for p,z in aa.items():
                t=bb[p]
                for j in ("candidates","positive","groups"):
                    if z[j]!=t[j]:raise ValueError("HOLD_PR161_SUPPORT")
                for j,val in z["loss_means"].items():
                    parity(val,t["loss_means"][j],"PR161_LOSS_"+kind+"_"+k+"_"+p+"_"+j)
                for j,val in z["contrasts"].items():
                    parity(val["mean"],t["contrasts"][j]["mean"],"PR161_GAIN_"+kind+"_"+k+"_"+p+"_"+j)

def evaluate(late,c,prof,prior,seed):
    a=late.merge(c[["horse","W"]],on="horse",how="left",validate="one_to_one").sort_values("horse",kind="mergesort").reset_index(drop=True)
    if a.W.isna().any() or a.horse.duplicated().any():raise ValueError("HOLD_ENTRY_KEY")
    for key in ("sire","dam"):
        a[key]=a.horse.map(prof[key])
        if a[key].isna().any():raise ValueError("HOLD_PROFILE")
    out={"candidates":len(a),"positive":int(a.W.gt(0).sum()),"folds":{},"pooled":{}}
    parts={k:[] for k in KAPPAS}
    for yr in YEARS:
        tr=a.loc[a.birth.ne(yr)].reset_index(drop=True);te=a.loc[a.birth.eq(yr)].reset_index(drop=True)
        if set(tr.horse)&set(te.horse):raise ValueError("HOLD_HORSE_LEAK")
        g=tr.groupby("sire",sort=True,observed=True)
        n=g.agg(n=("horse","size"),births=("birth","nunique"))
        good=set(n.index[n.n.ge(10)&n.births.eq(2)])
        keep=te.sire.isin(good).to_numpy();q=te.loc[keep].reset_index(drop=True)
        qa={"train":len(tr),"test":len(te),"supported":len(q),"groups":int(q.sire.nunique()),"positive":int(q.W.gt(0).sum())}
        old=prior["folds"][str(yr)]
        if qa!=old["qa"]:raise ValueError("HOLD_PR161_FOLD_SUPPORT")
        if old["status"]=="HOLD_FOLD_SUPPORT":
            out["folds"][str(yr)]={"status":"HOLD_FOLD_SUPPORT","qa":qa};continue
        Z,U=group_design(tr,te,good)
        mats={k:q[["sire","dam","birth"]].assign(y=q.W.gt(0).astype(float)) for k in KAPPAS}
        diag={};ey=tr.W.gt(0).to_numpy(float);obs=q.W.gt(0).to_numpy(float)
        for mode,(p,v) in MODES.items():
            X,T,pen=design(tr,te,p,v,False)
            y,t,b0,b1,da=solve(tr,te,p,v)
            _,e0,e1,de=logistic_design(X,T,pen,ey)
            av=t[keep];ev=e1[keep]
            abase=(av-b1[keep])**2;ebase=(expit(ev)-obs)**2;llbase=np.logaddexp(0,ev)-obs*ev
            ex=old["penalties"]["2"]["loss_means"]
            for name,z in (("a",abase),("e",ebase),("ll",llbase)):
                parity(float(z.mean()),ex[mode+"_"+name+"_base"],"PR161_BASE_"+str(yr)+"_"+mode+"_"+name)
            XX=hstack([X,Z],format="csr");TT=hstack([T,U],format="csr")
            diag[mode]={"base_assessment":da,"base_entry":de,"calibrated":{}}
            for k in KAPPAS:
                pa,pe,cal=scale_penalties(Z,e0,k)
                a_pen=np.r_[pen,pa];e_pen=np.r_[pen,pe]
                aj,ja=fit(XX[:,1:],TT[:,1:],a_pen[1:],y)
                _,_,ej,je=logistic_design(XX,TT,e_pen,ey)
                ez=ej[keep];d=mats[k]
                d[mode+"_a_base"]=abase;d[mode+"_e_base"]=ebase;d[mode+"_ll_base"]=llbase
                d[mode+"_a_joint"]=(av-aj[keep])**2
                d[mode+"_e_joint"]=(expit(ez)-obs)**2
                d[mode+"_ll_joint"]=np.logaddexp(0,ez)-obs*ez
                diag[mode]["calibrated"][str(k)]={"calibration":cal,"assessment":ja,"entry":je}
        f={"status":"OBSERVED_CURVATURE_SENSITIVITY","qa":qa,"solver":diag,"kappas":{}}
        for k in KAPPAS:
            d=mats[k]
            if not np.isfinite(d[COLS].to_numpy()).all():raise ValueError("HOLD_LOSS")
            f["kappas"][str(k)]=summary(d,seed+yr);parts[k].append(d)
        out["folds"][str(yr)]=f
    for k,fs in parts.items():
        out["pooled"][str(k)]={"status":"HOLD_ALL_FOLDS","supported_folds":len(fs)} if len(fs)!=3 else {"status":"OBSERVED_CURVATURE_SENSITIVITY","results":summary(pd.concat(fs,ignore_index=True),seed+1)}
    return out

def self_test():
    from scipy.sparse import csr_matrix
    Z=csr_matrix(np.column_stack([np.r_[np.ones(12),np.zeros(15)],np.r_[np.zeros(12),np.ones(15)]]))
    logits=np.linspace(-2,2,27)
    for k in KAPPAS:
        a,e,r=scale_penalties(Z,logits,k)
        assert np.allclose(a,k*np.array([12,15]))
        assert np.all(e<a/4+1e-12)
        assert abs(r["nominal_local_retention"]-1/(1+k))<1e-12
    r=ratios(np.array([2. if c.endswith("_base") else 1. for c in COLS]))
    assert r["CP_entry_minus_assessment"]==0 and r["CP_e_gain"]==.5
    print("Training-only curvature, local retention and paired ratio oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    keys=("143","145","146","151","158","159","160","161")
    for k in ("archive","output"):p.add_argument("--"+k,type=Path)
    for k in keys:p.add_argument("--receipt"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    paths={k:getattr(a,"receipt"+k) for k in keys}
    if not a.archive or not a.output or not all(paths.values()):p.error("required inputs")
    prior160=json.loads(paths.pop("160").read_text())["result"]
    prior161=json.loads(paths.pop("161").read_text())["result"];out={}
    def hook(k,sex,late,c,prof,replay):
        check_replay(replay,prior160["results"][str(k)]["sex"][sex])
        prior=prior161["results"][str(k)][sex]
        j=evaluate_joint(late,c,prof,replay,SEED+14000+100*k+(20 if sex=="female" else 0))
        replay_joint(j,prior)
        out.setdefault(str(k),{})[sex]=evaluate(late,c,prof,prior,SEED+17000+100*k+(20 if sex=="female" else 0))
    with tempfile.TemporaryDirectory() as td:
        q=Path(td)/"source.zip";download_new(q)
        analyze(load(a.archive),a.archive,q,paths,comparison_hook=hook)
    r={"status":"CURVATURE_MATCHED_LINEAGE","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
        "PR160_PR161_replay":True,"results":out,"limits":["Matched conditional local shrinkage only, not exact joint effective degrees of freedom.",
        "Retrospective same archive, no actual reproductive fitness, genetic effect or causal information use."]}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
