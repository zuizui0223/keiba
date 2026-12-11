#!/usr/bin/env python3
"""Fixed same-support bridge: recorded sire association after both speed measures."""
import argparse, hashlib, json, tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from ecology_japan_context_representation import SEED
import ecology_japan_relative_speed_offspring as h2
import ecology_japan_lineage_speed_class as prior
from ecology_japan_lineage_cohort_transfer import raw_features, baseline, offset, score_frame, metrics, boot

ROOT=Path(__file__).resolve().parents[1]
REF={
"157":("lineage-speed-class-transfer-20261202.json","9a514c4ceed266675aa44429990641c91bd1c1f8"),
"168":("relative-speed-offspring-20261207.json","2ee8d6be7743419272e3bee85948b4a04106a4dc")}
MODES=("A","R","AR")
LAM=(2.,10.)

def receipts():
    out={}
    for key,(name,expected) in REF.items():
        b=(ROOT/"docs/evidence"/name).read_bytes()
        if hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()!=expected:
            raise ValueError("HOLD_RECEIPT_"+key)
        out[key]=json.loads(b)["result"]
    return out

def parity(a,b,path,atol=1e-8):
    # Optimizer diagnostics (iteration counts/gradient magnitudes) are not scientific estimands.
    skip={"solver","solver_gradient_max"}
    if isinstance(b,dict):
        if not isinstance(a,dict) or set(a)-skip!=set(b)-skip:raise ValueError("HOLD_KEYS:"+path)
        for k in set(b)-skip:parity(a[k],b[k],path+"/"+k,atol)
    elif isinstance(b,list):
        if not isinstance(a,list) or len(a)!=len(b):raise ValueError("HOLD_LENGTH:"+path)
        for i,(x,y) in enumerate(zip(a,b)):parity(x,y,path+"/"+str(i),atol)
    elif isinstance(b,float):
        if not isinstance(a,(int,float)) or not np.isclose(a,b,rtol=0,atol=atol):raise ValueError("HOLD_VALUE:"+path)
    elif a!=b:raise ValueError("HOLD_VALUE:"+path)

def joint_features(a):
    x=raw_features(a,True,True)
    r=a.R.to_numpy(float)*100.; c=a.class_shift.to_numpy(float)*100.
    p=a.perf.to_numpy(float);n=np.log(a.n.to_numpy(float));q=a.evaluation.to_numpy(float)
    v=np.column_stack([x,r,r*r,r*c,r*p,r*n,r*q])
    if not np.isfinite(v).all():raise ValueError("HOLD_FEATURES")
    return v

def joint_baseline(tr,te):
    x,t=joint_features(tr),joint_features(te)
    m=x.mean(0);sd=x.std(0);sd=np.where(sd>1e-10,sd,1.)
    X=np.column_stack([np.ones(len(tr)),(x-m)/sd]);T=np.column_stack([np.ones(len(te)),(t-m)/sd])
    y=tr.W.gt(0).to_numpy(float)
    if y.sum()==0 or y.sum()==len(y):raise ValueError("HOLD_TRAIN_OUTCOME")
    pen=np.r_[0.,np.full(X.shape[1]-1,2.)]
    b=np.zeros(X.shape[1]);b[0]=np.log(y.mean()/(1-y.mean()))
    def objective(c):
        z=X@c;p=expit(z)
        return float(np.sum(np.logaddexp(0,z)-y*z)+.5*np.dot(pen*c,c)),X.T@(p-y)+pen*c,p*(1-p)
    for it in range(100):
        val,grad,curv=objective(b);err=float(np.abs(grad).max())
        if err<=1e-7:break
        H=X.T@(curv[:,None]*X)+np.diag(pen)
        step=np.linalg.solve(H,grad);dec=float(grad@step)
        if not np.isfinite(dec) or dec<=0:raise ValueError("HOLD_NEWTON_DIRECTION")
        scale=1.
        for _ in range(60):
            nxt=b-scale*step;v,g,_=objective(nxt)
            if np.isfinite(v) and (v<=val-1e-4*scale*dec or
                (v<=val+1e-12*max(1.,abs(val)) and np.abs(g).max()<err)):
                b=nxt;break
            scale*=.5
        else:
            if err<=1e-4:break
            raise ValueError("HOLD_NEWTON_LINE_SEARCH")
    err=float(np.abs(objective(b)[1]).max())
    if err>1e-4 or not np.isfinite(b).all():raise ValueError("HOLD_JOINT_SOLVER")
    return X@b,T@b,{"gradient_max":err,"iterations":it+1,"solver":"damped_newton"}

def model(tr,te,mode):
    if mode=="AR":return joint_baseline(tr,te)
    if mode=="R":
        return baseline(tr.assign(speed=tr.R),te.assign(speed=te.R),True,True)
    return baseline(tr,te,True,True)

def pair(a,b,seed):
    for k in ("y","birth","sire","dam"):
        if not np.array_equal(a[k].to_numpy(),b[k].to_numpy()):raise ValueError("HOLD_PAIRED_SUPPORT")
    d=a[["birth","sire","dam"]].copy()
    d["group_gain"]= (a.base_ll-a.alt_ll)-(b.base_ll-b.alt_ll)
    d["baseline_loss"]=a.base_ll-b.base_ll
    d["group_loss"]=a.alt_ll-b.alt_ll
    out={}
    for j,k in enumerate(("group_gain","baseline_loss","group_loss")):
        v=d[k].to_numpy()
        x=d[["birth","sire","dam"]].copy();x["delta"]=v
        r={"mean":float(v.mean()),"folds":{str(y):float(g.delta.mean()) for y,g in x.groupby("birth",observed=True)}}
        for i,role in enumerate(("sire","dam")):
            q=x.groupby(role,observed=True).delta.agg(["sum","size"]).to_numpy()
            if len(q)<10:r[role]={"status":"HOLD_CLUSTER_SUPPORT","clusters":len(q)};continue
            rng=np.random.default_rng(seed+2*j+i)
            z=np.array([q[rng.integers(len(q),size=len(q))].sum(0) for _ in range(999)])
            r[role]={"status":"CONDITIONAL_FIXED_PREDICTION","clusters":len(q),
                     "interval95":np.quantile(z[:,0]/z[:,1],[.025,.975]).tolist()}
        out[k]=r
    if not np.isclose(out["group_gain"]["mean"],out["baseline_loss"]["mean"]-out["group_loss"]["mean"],atol=1e-12,rtol=0):
        raise ValueError("HOLD_GAIN_IDENTITY")
    return out

def fit_compare(a,ordered,seed,reference):
    a=a.sort_values("horse",kind="mergesort").reset_index(drop=True)
    if a.horse.duplicated().any():raise ValueError("HOLD_CANDIDATE_KEY")
    years=(2009,2010) if ordered else (2008,2009,2010)
    frames={(m,int(l)):[] for m in MODES for l in LAM}
    out={"candidates":len(a),"positive":int(a.W.gt(0).sum()),"folds":{},"pooled":{}}
    for yr in years:
        tr=a.loc[a.birth.lt(yr) if ordered else a.birth.ne(yr)].reset_index(drop=True)
        te=a.loc[a.birth.eq(yr)].reset_index(drop=True)
        if set(tr.horse)&set(te.horse) or (ordered and tr.birth.max()>=yr):raise ValueError("HOLD_LEAK")
        g=tr.groupby("sire",sort=True,observed=True)
        count=g.agg(n=("W","size"),births=("birth","nunique"))
        good=set(count.index[count.n.ge(10)&count.births.eq(tr.birth.nunique())])
        keep=te.sire.isin(good).to_numpy();q=te.loc[keep].reset_index(drop=True)
        qa={"train":len(tr),"train_positive":int(tr.W.gt(0).sum()),"test":len(te),
            "test_positive":int(te.W.gt(0).sum()),"supported":len(q),
            "supported_positive":int(q.W.gt(0).sum()),"groups":int(q.sire.nunique())}
        ref=reference["folds"][str(yr)]
        parity(qa,ref["qa"],"PR157_NEW_FOLD_SUPPORT")
        if len(q)<100 or qa["supported_positive"]<5 or qa["groups"]<10:
            if ref["status"]!="HOLD_FOLD_SUPPORT":raise ValueError("HOLD_PR157_STATUS")
            out["folds"][str(yr)]={"status":"HOLD_FOLD_SUPPORT","qa":qa};continue
        row={"status":"OBSERVED_COMMON_SUPPORT","qa":qa,"models":{}}
        y=tr.W.gt(0).to_numpy(float)
        for m in MODES:
            z,t,diag=model(tr,te,m)
            if not np.isfinite(z).all() or not np.isfinite(t).all():raise ValueError("HOLD_LOGITS")
            v={"solver":diag,"penalties":{}}
            for lam in LAM:
                shifts={k:offset(z[ix],y[ix],lam) for k,ix in g.indices.items() if k in good}
                delta=q.sire.map(shifts).to_numpy(float)
                if not np.isfinite(delta).all():raise ValueError("HOLD_OFFSET")
                d=score_frame(q,t[keep],delta)
                val=metrics(d)
                if m=="A":parity(val,ref["models"]["RQSC"]["penalties"][str(int(lam))],"PR157_ORIGINAL_FOLD")
                v["penalties"][str(int(lam))]=val
                frames[(m,int(lam))].append(d)
            row["models"][m]=v
        out["folds"][str(yr)]=row
    combined={}
    for (m,l),xs in frames.items():
        key=m+"/"+str(l)
        if len(xs)!=len(years):
            out["pooled"][key]={"status":"HOLD_ALL_FOLDS","supported_folds":len(xs),"required_folds":len(years)}
            continue
        d=pd.concat(xs,ignore_index=True);combined[key]=d
        val={"status":"OBSERVED_COMMON_SUPPORT","metrics":metrics(d),
             "sire_cluster":boot(d,"sire",seed+1),"dam_cluster":boot(d,"dam",seed+2),
             "leave_one_sire_fixed_gain_range":prior.influence(d)}
        if m=="A":parity(val,reference["pooled"]["RQSC/"+str(l)],"PR157_ORIGINAL_POOLED")
        out["pooled"][key]=val
    out["paired"]={}
    for l in (2,10):
        k="A/"+str(l)
        if k not in combined:continue
        for m in ("R","AR"):
            kk=m+"/"+str(l)
            v=pair(combined[k],combined[kk],seed+100+(0 if m=="R" else 10))
            original=out["pooled"][k]["metrics"]["log_loss_gain"]
            v["descriptive_attenuation_fraction"]=v["group_gain"]["mean"]/original if original>0 else None
            out["paired"]["A_minus_"+m+"/"+str(l)]=v
    return out

def analyze(archive,newzip):
    refs=receipts()
    panels,cov,j,qa=h2.make_traits(archive,newzip,h2.receipts())
    parity(j,refs["168"]["join_audit"],"PR168_JOIN")
    parity(qa,refs["168"]["source_group_audit"],"PR168_GROUPS")
    # Reproduce scientific summaries of H2 and prior PR157 before new fits.
    replay={}
    for i,name in enumerate(("full","partial80")):
        replay[name]={}
        for k,sex in enumerate(("male","female")):
            a=panels[name][sex].assign(speed=panels[name][sex].A)
            h=refs["168"]["results"][name][sex]
            parity(cov[name][sex],h["coverage"],"PR168_COVERAGE")
            parity(a[["A","R","C","rank"]].corr().to_dict(),h["correlations"],"PR168_CORR")
            parity(h2.differential(a),h["differential"],"PR168_DIFFERENTIAL")
            prof={role:a.set_index("horse")[role].to_dict() for role in ("sire","dam")}
            ref=refs["157"]["results"][name][sex]
            parity(cov[name][sex],ref["coverage"],"PR157_COVERAGE")
            for ordered,split in ((False,"leave_one_cohort"),(True,"earlier_cohort_only")):
                parity(h2.evaluate(a,ordered),h[split],"PR168_"+split)
                seed=SEED+1000*i+20*k+(2000 if ordered else 0)
                parity(prior.fit_compare(a,prof,ordered,seed),ref[split],"PR157_"+split)
            replay[name][sex]="PASS"
    out={}
    for i,name in enumerate(("full","partial80")):
        out[name]={}
        for k,sex in enumerate(("male","female")):
            a=panels[name][sex].assign(speed=panels[name][sex].A)
            ref=refs["157"]["results"][name][sex];out[name][sex]={}
            for ordered,split in ((False,"leave_one_cohort"),(True,"earlier_cohort_only")):
                seed=SEED+1000*i+20*k+(2000 if ordered else 0)
                out[name][sex][split]=fit_compare(a,ordered,seed,ref[split])
    return {"status":"LINEAGE_RELATIVE_SPEED_COMMON_SUPPORT","prior_replay":"PASS_PR157_PR168",
            "replay":replay,"source_sha256":h2.SOURCE_SHA,"second_csv_sha256":h2.CSV,
            "results":out,"limits":["Recorded sire association with observed racing descendants; not genetic causation or reproductive fitness.",
                 "Retrospective reference and cohort splits; not prospective or independent validation.",
                 "Fixed-prediction single-family cluster intervals omit refitting and crossed dependence."]}

def self_test():
    receipts();h2.receipts()
    rng=np.random.default_rng(20261211);n=900
    a=pd.DataFrame({"horse":np.arange(n),"birth":np.repeat([2008,2009,2010],300),
       "n":rng.integers(3,16,n),"bin":np.tile(["3-5","6-10","11+"],300),
       "perf":rng.uniform(.1,.9,n),"evaluation":rng.normal(0,1,n),
       "speed":rng.normal(0,.01,n),"R":rng.normal(0,.01,n),"class_shift":rng.normal(0,.01,n),
       "sire":np.tile(np.arange(20),45),"dam":np.arange(n)})
    a["W"]=(rng.random(n)<expit(100*a.R+np.where(a.sire<10,2.,-2.))).astype(int)
    tr=a.loc[a.birth.ne(2010)];te=a.loc[a.birth.eq(2010)]
    assert joint_features(tr).shape[1]==raw_features(tr,True,True).shape[1]+6
    assert np.array_equal(joint_features(tr)[:,:-6],raw_features(tr,True,True))
    z,t,diag=joint_baseline(tr,te)
    assert diag["gradient_max"]<=1e-4 and np.isfinite(t).all()
    prof={k:a.set_index("horse")[k].to_dict() for k in ("sire","dam")}
    ref=prior.fit_compare(a,prof,False,SEED)
    result=fit_compare(a,False,SEED,ref)
    assert result["pooled"]["AR/2"]["metrics"]["log_loss_gain"]>0
    assert result["pooled"]["AR/2"]["metrics"]["candidates"]==n
    assert result["paired"]["A_minus_AR/2"]["group_gain"]["sire"]["clusters"]==20
    print("Receipt hashes, nested features, original-model replay, paired gain identity and imposed family-signal oracles passed")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test();return
    if not a.archive or not a.output:p.error("archive/output required")
    with tempfile.TemporaryDirectory() as d:
        q=Path(d)/"source.zip";h2.download_new(q);out=analyze(a.archive,q)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,allow_nan=False))
if __name__=="__main__":main()
