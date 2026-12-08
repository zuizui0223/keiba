#!/usr/bin/env python3
"""H2: fixed-census matched absolute/relative realized speed and observed offspring."""
import argparse, hashlib, json, tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit, xlogy
from ecology_japan_context_representation import load, representation
from ecology_japan_selection_speed_stability import read_new, join_candidates, KEY, download_new, SOURCE_SHA, CSV, panel
from ecology_japan_selection_coverage import pooled, add_class, aggregate, coverage
from ecology_japan_neutral_transmission import profiles

ROOT=Path(__file__).resolve().parents[1]
RECEIPTS={
"143":("context-directional-representation-20261201.json","d348afd599f7319601f4df0c06f1edbdf5e19ff3"),
"145":("selection-speed-stability-bridge-20261201.json","be06e19a70f3b11e6d83d8b3c079e3a6735845bc"),
"146":("selection-coverage-robustness-20261201.json","69e5bb768a12ef6277d1ffa38a837f9145bd256a"),
"151":("lineage-entry-assessment-20261202.json","a136fbb3fdc42cd8f26286c29eb0df31c141d9bb")}
MODES={"B":(),"A":("A",),"R":("R",),"AR":("A","R"),"K":("rank",),
       "KA":("rank","A"),"KR":("rank","R"),"KAR":("rank","A","R")}
CONTRASTS={"relative_vs_absolute":("A","R"),"relative_given_absolute":("A","AR"),
           "absolute_given_relative":("R","AR"),"relative_vs_absolute_given_rank":("KA","KR"),
           "relative_given_rank_absolute":("KA","KAR"),"absolute_given_rank_relative":("KR","KAR")}
SEED=20261207

def receipts():
    out={}
    for key,(name,expected) in RECEIPTS.items():
        raw=(ROOT/"docs/evidence"/name).read_bytes()
        sha=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
        if sha!=expected: raise ValueError("HOLD_RECEIPT_"+key)
        out[key]=json.loads(raw)["result"]
    return out

def close(a,b,label):
    if isinstance(b,dict):
        if set(a)!=set(b):raise ValueError("HOLD_KEYS_"+label)
        for k in b:close(a[k],b[k],label+"/"+k)
    elif isinstance(b,list):
        if len(a)!=len(b):raise ValueError("HOLD_LENGTH_"+label)
        for x,y in zip(a,b):close(x,y,label)
    elif isinstance(b,float):
        if not np.isclose(a,b,rtol=0,atol=1e-10):raise ValueError("HOLD_VALUE_"+label)
    elif a!=b:raise ValueError("HOLD_VALUE_"+label)

def relative_speed(s):
    # Sort by realized speed, not finishing rank. Exact median of all other finishers.
    z=s.sort_values(["raceid","v"],kind="mergesort").copy()
    g=z.groupby("raceid",sort=False)
    n=g.v.transform("size").to_numpy(int);i=g.cumcount().to_numpy(int)
    v=z.v.to_numpy(float);start=np.arange(len(z))-i;k=n//2
    if np.any(n<2) or not np.isfinite(v).all():raise ValueError("HOLD_FIELD")
    lo=v[start+k-1];mid=v[start+k]
    hi=v[start+np.minimum(k+1,n-1)]
    other=np.where(n%2==0,np.where(i<k,mid,lo),
                   np.where(i<k,(mid+hi)/2,np.where(i==k,(lo+hi)/2,(lo+mid)/2)))
    z["R"]=v-other
    return z

def make_traits(archive,newzip,ref):
    old=load(archive);cap={}
    p=representation(old,candidate_hook=lambda c:cap.update(c=c))
    q=ref["143"]["representation"]
    close(p["qa"],q["qa"],"PR143_QA");close(p["status"],q["status"],"PR143_STATUS")
    for sex in ("male","female"):
        a=p["results"][sex];b=q["results"][sex]
        for k in ("qa","status","standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            close(a[k],b[k],"PR143_"+k)
    c=cap["c"];prof,qa=profiles(old,c)
    if prof is None or qa!=ref["151"]["source_group_audit"]:raise ValueError("HOLD_PROFILE")
    s,sa=read_new(newzip);x,j=join_candidates(old,c,archive,s)
    if sa!=ref["145"]["reference_audit"] or j!=ref["145"]["join_audit"] or j!=ref["151"]["join_audit"]:
        raise ValueError("HOLD_PR145_JOIN")
    s,_=pooled(add_class(s,newzip))
    s=relative_speed(s)
    s["C"]=s.pool_class-s.R
    x=x.merge(s[KEY+["pool","pool_class","class_shift","R","C"]],on=KEY,how="left",validate="one_to_one",indicator=True)
    if len(x)!=j["rank_agree_matches"] or not x["_merge"].eq("both").all():raise ValueError("HOLD_POOLED_JOIN")
    zz=x.loc[x.pool_class.notna()&x.evaluation.notna()].copy()
    if not np.isfinite(zz[["R","C","pool_class"]]).all().all():raise ValueError("HOLD_RELATIVE_COVERAGE")
    rel=zz.groupby("horse",observed=True).agg(R=("R","mean"),C=("C","mean"),matched_R=("R","size")).reset_index()
    out={};cov={}
    f=["rank","speed","evaluation","class_shift"]
    cond=[("evaluation",["rank","speed"]),("speed",["rank","evaluation"]),("rank",["speed","evaluation"]),
          ("speed",["rank"]),("rank",["speed"]),("evaluation",["rank","speed","class_shift"]),
          ("speed",["rank","class_shift"]),("rank",["speed","class_shift"])]
    # Replay prior complete and partial support before any new endpoint fits.
    for full in (True,False):
        name="full" if full else "partial80";a,keep=aggregate(x,c,"pool_class",full)
        out[name]={};cov[name]={}
        for sex in ("male","female"):
            ix=a.sex.eq(sex);z=a.loc[ix&keep].copy()
            prior=ref["146"]["results"]["pool_class/"+name][sex]
            cv=coverage(a.loc[ix],keep.loc[ix]);close(cv,prior["coverage"],"PR146_COVERAGE")
            v=panel(z,f,cond)
            close(v["qa"],prior["joint"]["qa"],"PR146_PANEL_QA")
            close(v["status"],prior["joint"]["status"],"PR146_PANEL_STATUS")
            for k,t in v.get("traits",{}).items():close(t["total"],prior["joint"]["traits"][k]["total"],"PR146_TOTAL")
            z=z.merge(rel,on="horse",how="left",validate="one_to_one").rename(columns={"speed":"A"})
            if not z.matched.eq(z.matched_R).all() or not np.isfinite(z[["A","R","C"]]).all().all():raise ValueError("HOLD_MATCHED_STARTS")
            if not np.allclose(z.A,z.R+z.C,rtol=0,atol=1e-12):raise ValueError("HOLD_DECOMPOSITION")
            for k in ("sire","dam"):z[k]=z.horse.map(prof[k])
            if z[["sire","dam"]].isna().any().any():raise ValueError("HOLD_GROUPS")
            out[name][sex]=z.sort_values("horse",kind="mergesort").reset_index(drop=True)
            cov[name][sex]=cv
    return out,cov,j,qa

def design(a,mode):
    n=np.log(a.n.to_numpy(float));cs=a.class_shift.to_numpy(float)*100
    cols=[n,n*n,a.bin.eq("6-10").to_numpy(float),a.bin.eq("11+").to_numpy(float),cs,cs*cs]
    for k in MODES[mode]:cols.append(a[k].to_numpy(float)*(100 if k in ("A","R") else 1))
    X=np.column_stack(cols)
    if not np.isfinite(X).all():raise ValueError("HOLD_FEATURES")
    return X

def fit(tr,te,mode,endpoint):
    x=design(tr,mode);t=design(te,mode);m=x.mean(0);sd=x.std(0);sd=np.where(sd>1e-10,sd,1.)
    X=np.column_stack([np.ones(len(tr)),(x-m)/sd]);T=np.column_stack([np.ones(len(te)),(t-m)/sd])
    y=tr.W.to_numpy(float);y=(y>0).astype(float) if endpoint=="E" else y
    pen=np.r_[0.,np.full(X.shape[1]-1,2.)];b=np.zeros(X.shape[1]);mu=y.mean()
    b[0]=np.log(mu/(1-mu)) if endpoint=="E" else np.log(mu)
    def eval_at(c):
        z=X@c
        if endpoint=="E":
            p=expit(z);loss=np.logaddexp(0,z)-y*z;curv=p*(1-p)
        else:
            if z.max()>50:return None
            p=np.exp(z);loss=p-y*z;curv=p
        return float(loss.sum()+.5*np.dot(pen*c,c)),X.T@(p-y)+pen*c,curv
    for it in range(100):
        val,grad,curv=eval_at(b);err=float(np.abs(grad).max())
        if err<1e-7:break
        H=X.T@(curv[:,None]*X)+np.diag(pen)
        step=np.linalg.solve(H,grad);dec=float(grad@step);scale=1.
        for _ in range(60):
            nxt=b-scale*step;res=eval_at(nxt)
            if res is not None and (res[0]<=val-1e-4*scale*dec or
                (res[0]<=val+1e-12*max(1.,abs(val)) and np.abs(res[1]).max()<err)):
                b=nxt;break
            scale*=.5
        else:
            if err<=1e-4:break
            raise ValueError("HOLD_LINE_SEARCH")
    err=float(np.abs(eval_at(b)[1]).max())
    z=T@b
    if err>1e-4 or not np.isfinite(z).all() or (endpoint=="W" and z.max()>50):raise ValueError("HOLD_SOLVER")
    y=te.W.to_numpy(float)
    if endpoint=="E":
        y=(y>0).astype(float);p=expit(z)
        return {"logloss":np.logaddexp(0,z)-y*z,"brier":(p-y)**2},err
    p=np.exp(z)
    return {"deviance":2*(xlogy(y,y)-y*z-y+p)},err

def summary(a):
    return {"candidates":len(a),"positive":int(a.W.gt(0).sum()),"links":int(a.W.sum()),
            "sire_groups":int(a.sire.nunique()),"dam_groups":int(a.dam.nunique())}

def paired(d,key,seed):
    a=d.groupby(key,observed=True).delta.agg(["sum","size"]).to_numpy()
    if len(a)<10:return {"status":"HOLD_CLUSTER_SUPPORT","groups":len(a)}
    rng=np.random.default_rng(seed)
    v=np.array([a[rng.integers(len(a),size=len(a))].sum(0) for _ in range(999)])
    return {"status":"CONDITIONAL_FIXED_PREDICTION","groups":len(a),"interval95":np.quantile(v[:,0]/v[:,1],[.025,.975]).tolist()}

def evaluate(a,ordered):
    years=(2009,2010) if ordered else (2008,2009,2010)
    out={"support":summary(a),"folds":{},"pooled":{}}
    saved=[]
    for yr in years:
        tr=a.loc[a.birth.lt(yr) if ordered else a.birth.ne(yr)]
        te=a.loc[a.birth.eq(yr)]
        if set(tr.horse)&set(te.horse):raise ValueError("HOLD_HORSE_LEAK")
        q={"train":summary(tr),"test":summary(te)}
        pos=te.W.gt(0).sum();n=len(te);trainpos=tr.W.gt(0).sum()
        if n<100 or pos<5 or n-pos<5 or te.sire.nunique()<10 or trainpos<5 or len(tr)-trainpos<5:
            out["folds"][str(yr)]={"status":"HOLD_FOLD_SUPPORT",**q};continue
        frame=te[["sire","dam","birth"]].copy()
        losses={};errs={}
        for endpoint in ("E","W"):
            for mode in MODES:
                v,err=fit(tr,te,mode,endpoint)
                errs[endpoint+"/"+mode]=err
                for metric,values in v.items():
                    if not np.isfinite(values).all() or np.min(values)<-1e-8:raise ValueError("HOLD_LOSS")
                    k=metric+"/"+mode;frame[k]=values;losses[k]=float(values.mean())
        out["folds"][str(yr)]={"status":"OBSERVED_HELDOUT_COHORT",**q,"losses":losses,"solver_gradient_max":errs}
        saved.append(frame)
    if len(saved)!=len(years):
        out["pooled"]={"status":"HOLD_ALL_FOLDS","supported_folds":len(saved),"required_folds":len(years)}
        return out
    d=pd.concat(saved,ignore_index=True)
    res={"status":"OBSERVED_HELDOUT_COHORT","candidates":len(d),"losses":{},"contrasts":{}}
    for metric in ("logloss","brier","deviance"):
        res["losses"][metric]={m:float(d[metric+"/"+m].mean()) for m in MODES}
        for j,(name,(left,right)) in enumerate(CONTRASTS.items()):
            t=d[["sire","dam","birth"]].copy();t["delta"]=d[metric+"/"+left]-d[metric+"/"+right]
            res["contrasts"][metric+"/"+name]={"mean":float(t.delta.mean()),
              "folds":{str(k):float(g.delta.mean()) for k,g in t.groupby("birth")},
              "sire":paired(t,"sire",SEED+2*j),"dam":paired(t,"dam",SEED+2*j+1)}
    out["pooled"]=res
    return out

def differential(a):
    vals=[];n=0;pos=0;links=0
    for _,g in a.groupby(["birth","bin"],observed=True):
        x=g[["A","R"]].to_numpy(float);w=g.W.to_numpy(float)
        if len(g)<20 or w.sum()==0 or np.any(x.std(0)<1e-10):continue
        z=(x-x.mean(0))/x.std(0)
        total=np.average(z,weights=w,axis=0);entry=z[w>0].mean(0)
        vals.append(len(g)*np.stack([total,entry,total-entry]));n+=len(g);pos+=int((w>0).sum());links+=int(w.sum())
    if not n:return {"status":"HOLD_CELL_SUPPORT"}
    v=np.sum(vals,axis=0)/n
    return {"status":"DESCRIPTIVE","candidates":n,"positive":pos,"links":links,"cells":len(vals),
            "A":dict(zip(("total","entry","intensity"),v[:,0].tolist())),
            "R":dict(zip(("total","entry","intensity"),v[:,1].tolist()))}

def analyze(archive,newzip):
    ref=receipts();panels,cov,j,qa=make_traits(archive,newzip,ref)
    out={}
    for name,p in panels.items():
        out[name]={}
        for sex,a in p.items():
            corr=a[["A","R","C","rank"]].corr()
            if not np.isfinite(corr).all().all():raise ValueError("HOLD_CORRELATION")
            out[name][sex]={"coverage":cov[name][sex],"correlations":corr.to_dict(),
              "differential":differential(a),"leave_one_cohort":evaluate(a,False),"earlier_cohort_only":evaluate(a,True)}
    return {"status":"OBSERVED_RELATIVE_SPEED_REPRESENTATION","prior_replay":"PASS_PR143_145_146_151",
      "source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,"join_audit":j,"source_group_audit":qa,"results":out,
      "limits":["Observed racing descendants only; not reproductive fitness or causal selection.",
                "Retrospective date folds and held-out birth cohorts; not chronological predictions.",
                "Class and field composition/pace endogenous. Fixed-prediction single-family cluster intervals."]}

def self_test():
    receipts()
    z=pd.DataFrame({"raceid":["a"]*2+["b"]*3+["c"]*4+["d"]*5,
                   "v":[1.,2.,1.,2.,4.,1.,1.,4.,6.,2.,3.,4.,5.,6.]})
    q=relative_speed(z)
    for _,g in q.groupby("raceid"):
        v=g.v.to_numpy()
        assert np.allclose(g.R,[a-np.median(np.delete(v,i)) for i,a in enumerate(v)])
    rng=np.random.default_rng(8);n=300
    a=pd.DataFrame({"horse":np.arange(n),"birth":np.repeat([2008,2009,2010],100),
                    "n":rng.integers(3,15,n),"bin":"6-10","class_shift":rng.normal(0,.01,n),
                    "A":rng.normal(0,.01,n),"R":rng.normal(0,.01,n),"rank":rng.random(n),
                    "sire":np.tile(np.arange(20),15),"dam":np.arange(n)})
    a["W"]=rng.poisson(np.exp(100*a.R-.6));a["C"]=a.A-a.R
    e=evaluate(a,False)["pooled"]
    assert e["status"]=="OBSERVED_HELDOUT_COHORT"
    assert e["contrasts"]["logloss/relative_vs_absolute"]["mean"]>0
    assert e["contrasts"]["deviance/relative_vs_absolute"]["mean"]>0
    assert differential(a)["status"]=="DESCRIPTIVE"
    a.loc[a.birth.eq(2010),"W"]=0
    assert evaluate(a,False)["pooled"]["status"]=="HOLD_ALL_FOLDS"
    print("Receipt hashes, leave-focal-out medians including ties, matched models, count/entry and sparse support oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.archive or not a.output:p.error("archive/output required")
    with tempfile.TemporaryDirectory() as d:
        q=Path(d)/"source.zip";download_new(q);out=analyze(a.archive,q)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,allow_nan=False))
if __name__=="__main__":main()
