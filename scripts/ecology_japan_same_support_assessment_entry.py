#!/usr/bin/env python3
"""Cross-endpoint comparison on identical horse, stage and feature support."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix,hstack,vstack,diags
from scipy.sparse.linalg import spsolve
from scipy.optimize import minimize
from scipy.special import expit
from ecology_japan_context_representation import load,representation,SEED
from ecology_japan_selection_speed_stability import read_new,join_candidates,KEY,download_new,SOURCE_SHA,CSV
from ecology_japan_selection_coverage import aggregate,coverage,pooled,add_class
from ecology_japan_neutral_transmission import profiles
from ecology_japan_experience_lineage_assessment import original_sequence,make_panel,analyze_panel
from ecology_japan_prior_history_lineage import TERMS,MODES,LAM,YEARS,features,build_rows,solve,evaluate,check_prior
from ecology_japan_context_entry_intensity import encode
from ecology_japan_lineage_cohort_transfer import offset
from ecology_japan_lineage_placement import same

DRAWS=999
ALL_MODES=tuple(MODES)+("CPQ_current",)

def design(tr,te,p,q,current=False):
    X,T,pen=encode(tr,te,TERMS)
    a,b=features(tr,p,q),features(te,p,q)
    if current:
        v=tr.evaluation.to_numpy(float);w=te.evaluation.to_numpy(float)
        a=np.column_stack([a,v,v*v]);b=np.column_stack([b,w,w*w])
    if a.shape[1]:
        mu=a.mean(0);sd=a.std(0);sd=np.where(sd>1e-10,sd,1.)
        X=hstack([X,csr_matrix((a-mu)/sd)],format="csr")
        T=hstack([T,csr_matrix((b-mu)/sd)],format="csr")
        pen=np.r_[pen,np.full(a.shape[1],2.)]
    X=hstack([csr_matrix(np.ones((len(tr),1))),X],format="csr")
    T=hstack([csr_matrix(np.ones((len(te),1))),T],format="csr")
    return X,T,np.r_[0.,pen]

def logistic(tr,te,p,q,current=False):
    X,T,pen=design(tr,te,p,q,current)
    return logistic_design(X,T,pen,tr.W.gt(0).to_numpy(float))

def logistic_design(X,T,pen,y):
    if y.sum()==0 or y.sum()==len(y):raise ValueError("HOLD_TRAIN_ENTRY")
    def objective(b):
        z=np.asarray(X@b).ravel()
        return float(np.sum(np.logaddexp(0,z)-y*z)+.5*np.dot(pen*b,b)),np.asarray(X.T@(expit(z)-y)).ravel()+pen*b
    start=np.zeros(X.shape[1]);start[0]=np.log(y.mean()/(1-y.mean()))
    r=minimize(objective,start,method="L-BFGS-B",jac=True,options={"maxiter":3000,"ftol":1e-14,"gtol":1e-7,"maxls":50})
    b=r.x.copy();method="L-BFGS-B";nit=int(r.nit)
    if not r.success or np.max(np.abs(objective(b)[1]))>1e-4 or not np.isfinite(b).all():
        method="damped_newton"
        if not np.isfinite(b).all():b=start.copy()
        for i in range(100):
            val,g=objective(b);err=float(np.max(np.abs(g)))
            if err<=1e-7:break
            p0=expit(np.asarray(X@b).ravel());w=p0*(1-p0)
            h=(X.T@X.multiply(w[:,None])).tocsc()+diags(pen,format="csc")
            step=spsolve(h,g);dec=float(g@step)
            if dec<=0 or not np.isfinite(dec):raise ValueError("HOLD_NEWTON_DIRECTION")
            rate=1.
            for _ in range(60):
                cand=b-rate*step;v,gg=objective(cand)
                if np.isfinite(v) and (v<=val-1e-4*rate*dec or (v<=val+1e-12*max(1.,abs(val)) and np.max(np.abs(gg))<err)):
                    b=cand;break
                rate*=.5
            else:
                if err<=1e-4:break
                raise ValueError("HOLD_NEWTON_LINE_SEARCH")
        nit+=i+1
    err=float(np.max(np.abs(objective(b)[1])))
    if err>1e-4 or not np.isfinite(b).all():raise ValueError(f"HOLD_LOGISTIC gradient={err:.6g}")
    return y,np.asarray(X@b).ravel(),np.asarray(T@b).ravel(),{"gradient_max":err,"solver":method,"iterations":nit,"columns":X.shape[1]}

def cols():
    a=[]
    for mode in MODES:a.extend([mode+"_a_base",mode+"_a_alt"])
    for mode in ALL_MODES:a.extend([mode+"_e_base",mode+"_e_alt",mode+"_e_ll_base",mode+"_e_ll_alt"])
    return a

def statistics(v):
    # v contains pooled sums; ratios are calculated after pooling, not averaged across horses.
    c=cols();m=dict(zip(c,v));out={}
    for mode in ALL_MODES:
        e0=m[mode+"_e_base"];e1=m[mode+"_e_alt"]
        if e0<=0:raise ValueError("HOLD_ENTRY_BASE")
        e=(e0-e1)/e0
        out[mode+"_entry_fractional_gain"]=float(e)
        if mode in MODES:
            a0=m[mode+"_a_base"];a1=m[mode+"_a_alt"]
            if a0<=0:raise ValueError("HOLD_ASSESSMENT_BASE")
            a=(a0-a1)/a0
            out[mode+"_assessment_fractional_gain"]=float(a)
            out[mode+"_entry_minus_assessment"]=float(e-a)
    for mode in ("CP","CQ","CPQ"):
        for endpoint in ("entry","assessment"):
            out[mode+"_"+endpoint+"_fractional_attenuation"]=out["C_"+endpoint+"_fractional_gain"]-out[mode+"_"+endpoint+"_fractional_gain"]
    return out

def summarize(d,seed):
    c=cols();v=d[c].sum().to_numpy();n=len(d);out={"candidates":n,"positive":int(d.y.sum()),"groups":int(d.sire.nunique()),"loss_means":dict(zip(c,(v/n).tolist())),"contrasts":{}}
    obs=statistics(v);ci={k:{} for k in obs}
    for i,key in enumerate(("sire","dam")):
        z=d.groupby(key,observed=True)[c].sum().to_numpy()
        if len(z)<10:
            for k in ci:ci[k][key]=None
            continue
        rng=np.random.default_rng(seed+i)
        sims=[statistics(z[rng.integers(len(z),size=len(z))].sum(0)) for _ in range(DRAWS)]
        for k in ci:ci[k][key]=np.quantile([x[k] for x in sims],[.025,.975]).tolist()
    out["contrasts"]={k:{"mean":v,"conditional_cluster_95":ci[k]} for k,v in obs.items()}
    return out

def cross_endpoint(late,c,prof,prior,seed):
    a=late.merge(c[["horse","W"]],on="horse",how="left",validate="one_to_one").sort_values("horse",kind="mergesort").reset_index(drop=True)
    if a.W.isna().any() or a.horse.duplicated().any():raise ValueError("HOLD_ENTRY_KEY")
    for key in ("sire","dam"):
        a[key]=a.horse.map(prof[key])
        if a[key].isna().any():raise ValueError("HOLD_GROUP_KEY")
    result={"candidates":len(a),"positive":int(a.W.gt(0).sum()),"folds":{},"pooled":{}}
    parts={int(l):[] for l in LAM}
    for yr in YEARS:
        tr=a.loc[a.birth.ne(yr)].reset_index(drop=True);te=a.loc[a.birth.eq(yr)].reset_index(drop=True)
        if set(tr.horse)&set(te.horse):raise ValueError("HOLD_HORSE_LEAK")
        g=tr.groupby("sire",sort=True,observed=True)
        n=g.agg(n=("horse","size"),births=("birth","nunique"))
        good=set(n.index[n.n.ge(10)&n.births.eq(2)])
        keep=te.sire.isin(good).to_numpy();q=te.loc[keep].reset_index(drop=True)
        qa={"train":len(tr),"test":len(te),"supported":len(q),"groups":int(q.sire.nunique()),"positive":int(q.W.gt(0).sum())}
        for key in ("train","test","supported","groups"):
            if qa[key]!=prior["folds"][str(yr)]["qa"][key]:raise ValueError("HOLD_PR159_SUPPORT")
        if len(q)<100 or qa["groups"]<10 or qa["positive"]<5 or tr.W.gt(0).sum()==0 or tr.W.gt(0).all():
            result["folds"][str(yr)]={"status":"HOLD_FOLD_SUPPORT","qa":qa};continue
        frames={int(l):q[["sire","dam","birth"]].assign(y=q.W.gt(0).astype(float)) for l in LAM}
        diagnostics={}
        for mode in ALL_MODES:
            p,v=MODES["CPQ" if mode=="CPQ_current" else mode]
            diagnostics[mode]={}
            if mode in MODES:
                y,t,z,b,diag=solve(tr,te,p,v);diagnostics[mode]["assessment"]=diag
                for lam in LAM:
                    shifts={k:float(np.sum(y[ix]-z[ix])/(len(ix)+lam)) for k,ix in g.indices.items() if k in good}
                    delta=q.sire.map(shifts).to_numpy(float)
                    if not np.isfinite(delta).all():raise ValueError("HOLD_OFFSET")
                    d=frames[int(lam)]
                    d[mode+"_a_base"]=(t[keep]-b[keep])**2
                    d[mode+"_a_alt"]=(t[keep]-b[keep]-delta)**2
                    expected=prior["folds"][str(yr)]["penalties"][str(int(lam))]["metrics"]["late_"+mode]["group_gain"]
                    same(float((d[mode+"_a_base"]-d[mode+"_a_alt"]).mean()),expected,"PR159_ASSESSMENT")
            y,z,t,diag=logistic(tr,te,p,v,mode=="CPQ_current")
            diagnostics[mode]["entry"]=diag
            o=q.W.gt(0).to_numpy(float);t=t[keep]
            for lam in LAM:
                shifts={k:offset(z[ix],y[ix],lam) for k,ix in g.indices.items() if k in good}
                delta=q.sire.map(shifts).to_numpy(float)
                if not np.isfinite(delta).all():raise ValueError("HOLD_OFFSET")
                d=frames[int(lam)];b=t+delta
                d[mode+"_e_base"]=(expit(t)-o)**2;d[mode+"_e_alt"]=(expit(b)-o)**2
                d[mode+"_e_ll_base"]=np.logaddexp(0,t)-o*t
                d[mode+"_e_ll_alt"]=np.logaddexp(0,b)-o*b
        f={"status":"OBSERVED_SAME_SUPPORT","qa":qa,"solver":diagnostics,"penalties":{}}
        for lam in LAM:
            d=frames[int(lam)]
            if not np.isfinite(d[cols()].to_numpy()).all():raise ValueError("HOLD_LOSS")
            parts[int(lam)].append(d);f["penalties"][str(int(lam))]=summarize(d,seed+yr)
        result["folds"][str(yr)]=f
    for lam,fs in parts.items():
        if len(fs)!=3:result["pooled"][str(lam)]={"status":"HOLD_ALL_FOLDS","supported_folds":len(fs)};continue
        d=pd.concat(fs,ignore_index=True)
        result["pooled"][str(lam)]={"status":"OBSERVED_SAME_SUPPORT","results":summarize(d,seed+1)}
    return result

def analyze(old,archive,newzip,paths,comparison_hook=None):
    R={k:json.loads(v.read_text())["result"] for k,v in paths.items()};cap={}
    def hook(c):cap["c"]=c
    p=representation(old,candidate_hook=hook);r=R["143"]["representation"]
    if p["status"]!=r["status"] or p["qa"]!=r["qa"]:raise ValueError("HOLD_PR143_QA")
    for sex in ("male","female"):
        a=p["results"][sex];b=r["results"][sex]
        if a["qa"]!=b["qa"] or a["status"]!=b["status"]:raise ValueError("HOLD_PR143_SUPPORT")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):same(a[k],b[k],"PR143")
    c=cap["c"];prof,qa=profiles(old,c)
    if prof is None or qa!=R["151"]["source_group_audit"]:raise ValueError("HOLD_GROUP_AUDIT")
    s,sa=read_new(newzip);x,j=join_candidates(old,c,archive,s)
    if sa!=R["145"]["reference_audit"] or j!=R["145"]["join_audit"]:raise ValueError("HOLD_SOURCE_JOIN")
    s,_=pooled(add_class(s,newzip))
    s["relative_v"]=s.v-s.groupby("raceid",observed=True).v.transform("median")
    s["class_label"]=s["class"]
    x=x.merge(s[KEY+["pool","pool_class","class_shift","relative_v","class_label"]],on=KEY,how="left",validate="one_to_one",indicator=True)
    if len(x)!=j["rank_agree_matches"] or not x["_merge"].eq("both").all():raise ValueError("HOLD_POOLED_JOIN")
    for full in (True,False):
        mode="full" if full else "partial80";a,k=aggregate(x,c,"pool_class",full)
        for sex in ("male","female"):
            ix=a.sex.eq(sex)
            if coverage(a.loc[ix],k.loc[ix])!=R["146"]["results"]["pool_class/"+mode][sex]["coverage"]:raise ValueError("HOLD_PR146_COVERAGE")
    seq,tied=original_sequence(old,c);out={}
    for k in (3,2):
        a,qa=make_panel(seq,tied,x,c,k);ref=R["158"]["results"][str(k)]
        if qa!=ref["coverage"] or qa!=R["159"]["results"][str(k)]["coverage"]:raise ValueError("HOLD_PR158_159_COVERAGE")
        out[str(k)]={"coverage":qa,"sex":{}}
        for i,sex in enumerate(("male","female")):
            q=a.loc[a.sex.eq(sex)];b=ref["sex"][sex];prior=R["159"]["results"][str(k)]["sex"][sex]
            check_prior(analyze_panel(q,prof,SEED+100*k+20*i),b)
            frames=build_rows(seq,x,q,k);v=evaluate(frames,prof,b,SEED+5000+100*k+20*i)
            for pen,r in v["pooled"].items():
                t=prior["pooled"][pen]
                if r["status"]!=t["status"]:raise ValueError("HOLD_PR159_STATUS")
                if "results" not in r:continue
                if r["candidates"]!=t["candidates"] or r["groups"]!=t["groups"]:raise ValueError("HOLD_PR159_POOLED_SUPPORT")
                for m,z in r["results"]["metrics"].items():
                    got=z["group_gain"];want=t["results"]["metrics"][m]["group_gain"]
                    if not np.isclose(got,want,rtol=0,atol=1e-10):
                        print(json.dumps({"status":"HOLD_PR159_GAIN_DETAIL","depth":k,"sex":sex,"penalty":pen,"metric":m,"actual":got,"prior":want,"difference":got-want},allow_nan=False),flush=True)
                    same(got,want,"PR159_GAIN")
                for m,z in r["results"]["contrasts"].items():
                    got=z["mean"];want=t["results"]["contrasts"][m]["mean"]
                    if not np.isclose(got,want,rtol=0,atol=1e-10):
                        print(json.dumps({"status":"HOLD_PR159_CONTRAST_DETAIL","depth":k,"sex":sex,"penalty":pen,"metric":m,"actual":got,"prior":want,"difference":got-want},allow_nan=False),flush=True)
                    same(got,want,"PR159_CONTRAST")
            out[str(k)]["sex"][sex]=cross_endpoint(frames["late"],q,prof,prior,SEED+9000+100*k+20*i)
            if comparison_hook is not None:comparison_hook(k,sex,frames["late"],q,prof,out[str(k)]["sex"][sex])
    return {"status":"SAME_SUPPORT_ASSESSMENT_ENTRY","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
        "PR143_145_146_151_158_159_parity":True,"results":out,
        "limits":["Retrospective cohort comparison, selected continuing horses, quote clock unverified.",
        "Fractional squared-error reductions are model-dependent, not comparable information quantities.",
        "Observed racing offspring entry is not reproductive fitness or causal family/genetic effects."]}

def self_test():
    a=pd.DataFrame({"horse":[str(i) for i in range(8)],"course":["x"]*8,"surface":["turf"]*8,"distance":[1600]*8,
        "age":["2"]*8,"month":["7"]*8,"going":["good"]*8,"class_label":["new"]*8,"distbin":["4"]*8,
        "trainer_id":["t","t","u","u"]*2,"rider":["r","s","r","s"]*2,"evaluation":np.arange(8)/10,
        "W":[0,1,0,1,0,1,0,1]})
    from ecology_japan_prior_history_lineage import P,Q
    for i,k in enumerate(P+Q):a[k]=np.arange(8)*.1+i
    for mode in ALL_MODES:
        p,q=MODES["CPQ" if mode=="CPQ_current" else mode]
        y,z,t,d=logistic(a,a,p,q,mode=="CPQ_current")
        assert len(z)==8 and np.allclose(z,t) and d["gradient_max"]<=1e-4
    v=np.array([2. if k.endswith("base") else 1. for k in cols()])
    s=statistics(v)
    assert s["CP_entry_minus_assessment"]==0 and s["CP_entry_fractional_gain"]==.5
    print("Sparse logistic and paired fractional gain oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    keys=("143","145","146","151","158","159")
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
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
