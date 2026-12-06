#!/usr/bin/env python3
"""Retrospective cross-cohort group transfer, aggregate research only."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize,brentq
from scipy.special import expit
from ecology_japan_context_representation import load,representation,SEED
from ecology_japan_neutral_transmission import design,profiles,exact
from ecology_japan_lineage_placement import selection_coeff,same
from ecology_japan_lineage_entry_assessment import squares
from ecology_japan_selection_speed_stability import read_new,join_candidates,download_new,SOURCE_SHA,CSV
from ecology_japan_selection_coverage import aggregate,coverage

DRAWS=999
COHORTS=(2008,2009,2010)
LAM=(2.,10.)

def raw_features(a,quoted,expanded=False):
    p=a.perf.to_numpy(float);n=np.log(a.n.to_numpy(float))
    v=[p,p*p,p*p*p,n,n*n,p*n,a.bin.eq("6-10").to_numpy(float),a.bin.eq("11+").to_numpy(float)]
    if quoted:
        q=a.evaluation.to_numpy(float)
        v += [q,q*q,p*q,n*q]
    if expanded:
        s=a.speed.to_numpy(float)*100; c=a.class_shift.to_numpy(float)*100
        v += [s,s*s,c,c*c,s*c,p*s,p*c,n*s,n*c]
        if quoted:v += [q*s,q*c]
    X=np.column_stack(v)
    if not np.isfinite(X).all():raise ValueError("HOLD_FEATURES")
    return X

def baseline(tr,te,quoted,expanded=False):
    x=raw_features(tr,quoted,expanded);t=raw_features(te,quoted,expanded)
    m=x.mean(0);s=x.std(0);s=np.where(s>1e-10,s,1.)
    X=np.column_stack([np.ones(len(tr)),(x-m)/s])
    T=np.column_stack([np.ones(len(te)),(t-m)/s])
    y=tr.W.gt(0).to_numpy(float)
    if y.sum()==0 or y.sum()==len(y):raise ValueError("HOLD_TRAIN_OUTCOME")
    pen=np.r_[0.,np.repeat(2.,X.shape[1]-1)]
    def loss(b):
        z=X@b
        return float(np.sum(np.logaddexp(0,z)-y*z)+.5*np.dot(pen*b,b)),X.T@(expit(z)-y)+pen*b
    init=np.zeros(X.shape[1]);init[0]=np.log(y.mean()/(1-y.mean()))
    fit=minimize(loss,init,method="L-BFGS-B",jac=True,options={"ftol":1e-14,"gtol":1e-7,"maxiter":2000,"maxls":50})
    err=float(np.max(np.abs(loss(fit.x)[1])))
    coef=fit.x.copy()
    method="L-BFGS-B";nit=int(fit.nit)
    if not fit.success or err>1e-4 or not np.isfinite(coef).all():
        # Same objective and gradient gate, with a dense damped Newton
        # refinement for the small, strongly correlated feature set.
        if not np.isfinite(coef).all():coef=init.copy()
        method="damped_newton"
        for j in range(100):
            val,grad=loss(coef)
            err=float(np.max(np.abs(grad)))
            if err<=1e-7:break
            p=expit(X@coef);curv=p*(1-p)
            H=X.T@(curv[:,None]*X)+np.diag(pen)
            step=np.linalg.solve(H,grad)
            dec=float(grad@step)
            if dec<=0 or not np.isfinite(dec):raise ValueError("HOLD_NEWTON_DIRECTION")
            scale=1.
            for _ in range(60):
                cand=coef-scale*step
                vnew,gnew=loss(cand)
                if np.isfinite(vnew) and (vnew<=val-1e-4*scale*dec or
                    (vnew<=val+1e-12*max(1.,abs(val)) and np.max(np.abs(gnew))<err)):
                    coef=cand;break
                scale*=.5
            else:
                if err<=1e-4:break
                raise ValueError("HOLD_NEWTON_LINE_SEARCH")
        nit+=j+1
    err=float(np.max(np.abs(loss(coef)[1])))
    if err>1e-4 or not np.isfinite(coef).all():
        raise ValueError(f"HOLD_BASELINE_SOLVER gradient={err:.6g}")
    return X@coef,T@coef,{"train_candidates":len(tr),"train_positive":int(y.sum()),"gradient_max":err,"iterations":nit,"solver":method}

def offset(a,y,lam):
    def grad(b):return float(np.sum(expit(a+b)-y)+lam*b)
    bound=len(y)/lam+1.
    b=brentq(grad,-bound,bound,xtol=1e-12)
    if abs(grad(b))>1e-9:raise ValueError("HOLD_GROUP_OFFSET")
    return b

def score_frame(te,z,delta):
    y=te.W.gt(0).to_numpy(float);a=z+delta
    p=expit(z);q=expit(a)
    return pd.DataFrame({"y":y,"base_ll":np.logaddexp(0,z)-y*z,
        "alt_ll":np.logaddexp(0,a)-y*a,"base_brier":(p-y)**2,"alt_brier":(q-y)**2,
        "base_p":p,"alt_p":q,"sire":te.sire.to_numpy(),"dam":te.dam.to_numpy(),"birth":te.birth.to_numpy()})

def metrics(d):
    return {"candidates":len(d),"positive":int(d.y.sum()),"observed_rate":float(d.y.mean()),
       "base_log_loss":float(d.base_ll.mean()),"group_log_loss":float(d.alt_ll.mean()),
       "log_loss_gain":float((d.base_ll-d.alt_ll).mean()),
       "base_brier":float(d.base_brier.mean()),"group_brier":float(d.alt_brier.mean()),
       "brier_gain":float((d.base_brier-d.alt_brier).mean()),
       "base_mean_probability":float(d.base_p.mean()),"group_mean_probability":float(d.alt_p.mean())}

def boot(d,key,seed):
    z=d.copy();z["gain"]=z.base_ll-z.alt_ll;z["bgain"]=z.base_brier-z.alt_brier
    a=z.groupby(key,observed=True).agg(n=("y","size"),gain=("gain","sum"),bgain=("bgain","sum")).to_numpy()
    if len(a)<10:return {"status":"HOLD_CLUSTER_SUPPORT","clusters":len(a)}
    rng=np.random.default_rng(seed)
    val=np.array([a[rng.integers(len(a),size=len(a))].sum(0) for _ in range(DRAWS)])
    return {"status":"CONDITIONAL_CLUSTER_BOOTSTRAP","clusters":len(a),
            "log_loss_gain_95":np.quantile(val[:,1]/val[:,0],[.025,.975]).tolist(),
            "brier_gain_95":np.quantile(val[:,2]/val[:,0],[.025,.975]).tolist()}

def transfer(a,prof,quoted,seed):
    a=a.copy().sort_values("horse",kind="mergesort").reset_index(drop=True)
    if a.horse.duplicated().any() or set(a.birth)!=set(COHORTS):raise ValueError("HOLD_COHORTS")
    for key in ("sire","dam"):
        a[key]=a.horse.map(prof[key])
        if a[key].isna().any():raise ValueError("HOLD_GROUP_PROFILE")
    # Preserve test outcomes only for scoring; no target cohort used to fit offsets.
    out={"candidates":len(a),"positive":int(a.W.gt(0).sum()),"folds":{},"pooled":{}}
    frames={(key,lam):[] for key in ("sire","dam") for lam in LAM}
    for birth in COHORTS:
        tr=a.loc[a.birth.ne(birth)].reset_index(drop=True);te=a.loc[a.birth.eq(birth)].reset_index(drop=True)
        if set(tr.horse)&set(te.horse):raise ValueError("HOLD_HORSE_LEAK")
        z,t,qa=baseline(tr,te,quoted)
        fo={"train":qa,"test_candidates":len(te),"test_positive":int(te.W.gt(0).sum()),"roles":{}}
        for key,minimum in (("sire",10),("dam",2)):
            g=tr.groupby(key,sort=True,observed=True)
            counts=g.agg(n=("W","size"),births=("birth","nunique"))
            good=set(counts.index[counts.n.ge(minimum)&counts.births.eq(2)])
            keep=te[key].isin(good).to_numpy()
            q=te.loc[keep].reset_index(drop=True)
            support={"train_supported_groups":len(good),"test_candidates":len(q),
                "test_positive":int(q.W.gt(0).sum()),"test_groups":int(q[key].nunique()),
                "all_test_candidates":len(te),"all_test_positive":int(te.W.gt(0).sum())}
            r={"support":support,"penalties":{}}
            if len(q)<100 or support["test_positive"]<5 or support["test_groups"]<10:
                r["status"]="HOLD_FOLD_SUPPORT";fo["roles"][key]=r;continue
            r["status"]="OBSERVED_HELDOUT_COHORT"
            y=tr.W.gt(0).to_numpy(float)
            for lam in LAM:
                shifts={}
                for label,ix in g.indices.items():
                    if label in good:shifts[label]=offset(z[ix],y[ix],lam)
                delta=q[key].map(shifts).to_numpy(float)
                if not np.isfinite(delta).all():raise ValueError("HOLD_OFFSET_JOIN")
                d=score_frame(q,t[keep],delta)
                r["penalties"][str(int(lam))]=metrics(d)
                frames[(key,lam)].append(d)
            fo["roles"][key]=r
        out["folds"][str(birth)]=fo
    for (key,lam),v in frames.items():
        k=key+"/"+str(int(lam))
        if len(v)!=3:out["pooled"][k]={"status":"HOLD_ALL_FOLDS","supported_folds":len(v)};continue
        d=pd.concat(v,ignore_index=True)
        out["pooled"][k]={"status":"OBSERVED_HELDOUT_COHORT","metrics":metrics(d),
                         "sire_cluster":boot(d,"sire",seed+1),"dam_cluster":boot(d,"dam",seed+2)}
    return out

def parity_binary(a,prof,ref):
    a=a.copy()
    a["W"]=a.W.gt(0).astype(int)
    a,e,r,_,cells=design(a)
    g=tuple(pd.factorize(a.horse.map(prof[k]),sort=True)[0] for k in ("sire","dam"))
    if min(x.min() for x in g)<0:raise ValueError("HOLD_GROUP_PROFILE")
    if len(a)!=ref["candidates"] or int(e.sum())!=ref["positive"]:raise ValueError("HOLD_PR151_COVERAGE")
    same(squares(e,r,g),ref["observed_group_squares"],"PR151_BINARY")

def analyze(old,archive,newzip,paths):
    cap={}
    def hook(c):cap["c"]=c
    p=representation(old,candidate_hook=hook)
    rr={k:json.loads(v.read_text())["result"] for k,v in paths.items()}
    q=rr["143"]["representation"]
    if p["status"]!=q["status"] or p["qa"]!=q["qa"]:raise ValueError("HOLD_PR143_QA")
    for sex in ("male","female"):
        a=p["results"][sex];b=q["results"][sex]
        if a["qa"]!=b["qa"] or a["status"]!=b["status"]:raise ValueError("HOLD_PR143_SUPPORT")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            same(a[k],b[k],"PR143_SCORE")
    c=cap["c"];prof,qa=profiles(old,c)
    if prof is None or any(qa!=rr[k]["source_group_audit"] for k in ("149","150","151")):
        raise ValueError("HOLD_PROFILE_PARITY")
    out={}
    for i,sex in enumerate(("male","female")):
        a=c.loc[c.sex.eq(sex)].copy()
        aa,w,r,_,cells=design(a)
        g=tuple(pd.factorize(aa.horse.map(prof[k]),sort=True)[0] for k in ("sire","dam"))
        for k,v in exact(w,r,g).items():same(v,rr["149"]["results"][sex]["models"]["one_level_source_groups"]["observed"][k],"PR149_EXACT")
        same(selection_coeff(aa,w,cells)@w,rr["150"]["results"][sex]["selection_differential"],"PR150_SELECTION")
        parity_binary(a,prof,rr["151"]["all_candidates"][sex])
        out[sex]=transfer(a,prof,False,SEED+20*i)
    s,sa=read_new(newzip);x,jqa=join_candidates(old,c,archive,s)
    if sa!=rr["145"]["reference_audit"] or jqa!=rr["145"]["join_audit"] or jqa!=rr["151"]["join_audit"]:
        raise ValueError("HOLD_PR145_JOIN")
    quote={}
    for j,full in enumerate((True,False)):
        name="full" if full else "partial80"
        a,keep=aggregate(x,c,None,full);v={}
        for i,sex in enumerate(("male","female")):
            ix=a.sex.eq(sex);b=a.loc[ix&keep].copy()
            cov=coverage(a.loc[ix],keep.loc[ix])
            ref=rr["151"]["quote_coverage"][name][sex]
            if cov!=ref["coverage"]:raise ValueError("HOLD_PR151_COVERAGE")
            parity_binary(b,prof,ref["entry_alignment"])
            v[sex]={"coverage":cov,"transfer":transfer(b,prof,True,SEED+10000+1000*j+20*i)}
        quote[name]=v
    return {"status":"HELDOUT_COHORT_LINEAGE_TRANSFER","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
        "PR143_145_149_150_151_parity":True,"source_group_audit":qa,"join_audit":jqa,
        "all_candidates":out,"quote_coverage":quote,
        "limits":["Retrospective held-out birth cohorts, not prospective or independent replication.",
                  "Observed racing offspring entry not true breeding participation.",
                  "Group offsets may capture shared environment, management or phenotype differences, not genetic effects.",
                  "Conditional bootstrap on fixed model; no crossed/fitting uncertainty."]}

def self_test():
    tr=pd.DataFrame({"perf":np.linspace(.1,.9,200),"n":5,"bin":"3-5",
        "W":np.tile([0,1],100)})
    te=tr.iloc[:10].copy()
    z,t,qa=baseline(tr,te,False)
    assert np.isfinite(t).all() and qa["gradient_max"]<=1e-4
    assert offset(np.zeros(10),np.ones(10),2)>0
    assert offset(np.zeros(10),np.zeros(10),2)<0
    assert abs(offset(np.zeros(10),np.tile([0,1],5),2))<1e-10
    a=pd.DataFrame({"W":[1,0],"birth":[2010,2010],"sire":["s","t"],"dam":["d","e"]})
    d=score_frame(a,np.zeros(2),np.array([1.,-1.]))
    assert metrics(d)["log_loss_gain"]>0 and metrics(d)["brier_gain"]>0
    rare=pd.DataFrame({"perf":np.linspace(.05,.95,3000),"n":np.tile([3,5,9,15,30],600),
        "bin":np.tile(["3-5","3-5","6-10","11+","11+"],600),"W":0})
    rare.loc[[2780,2810,2890,2950,2990],"W"]=1
    rare["evaluation"]=rare.perf*10+1e-5*np.sin(np.arange(len(rare)))
    z,t,qa=baseline(rare,rare.iloc[:10],True)
    assert np.isfinite(t).all() and qa["gradient_max"]<=1e-4
    print("Fixed logistic baseline, rare-event collinearity, group offset and loss direction oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    keys=("143","145","149","150","151")
    for k in ("archive","output"):p.add_argument("--"+k,type=Path)
    for k in keys:p.add_argument("--receipt"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    paths={k:getattr(a,"receipt"+k) for k in keys}
    if not a.archive or not a.output or not all(paths.values()):p.error("required inputs missing")
    with tempfile.TemporaryDirectory() as d:
        q=Path(d)/"source.zip";download_new(q)
        r=analyze(load(a.archive),a.archive,q,paths)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
