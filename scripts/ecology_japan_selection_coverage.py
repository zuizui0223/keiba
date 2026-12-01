#!/usr/bin/env python3
"""Coverage-sensitive descriptive trait/representation bridge, aggregate research only."""
import argparse,json,tempfile,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, hstack, diags
from scipy.sparse.linalg import spsolve
from ecology_japan_context_representation import load,representation
from ecology_japan_context_entry_intensity import encode
from ecology_japan_selection_speed_stability import (
    read_new,join_candidates,traits,panel,download_new,MEMBER,CSV,SOURCE_SHA
)
TERMS=[(("course","surface","distance"),5.),(("year","surface"),10.),
       (("age","surface","distbin"),10.),(("going","surface"),5.),
       (("month","surface"),10.),(("course","surface","going"),15.),
       (("year","course","surface","distance"),25.),(("fieldbin","surface"),10.)]
CLASS=[(("class","surface"),10.),(("class","surface","distbin"),20.)]
def add_class(s,path):
    with zipfile.ZipFile(path) as z,z.open(MEMBER) as f:
        r=pd.read_csv(f,usecols=["レースID","競争条件"],dtype=str,keep_default_na=False,encoding="utf-8-sig")
    r=r.rename(columns={"レースID":"raceid","競争条件":"class"})
    r=r.astype(str).apply(lambda x:x.str.strip()).drop_duplicates()
    r=r.loc[r.raceid.isin(s.raceid)]
    if r.raceid.duplicated().any():raise ValueError("HOLD_CLASS_NOT_RACE_CONSTANT")
    s=s.merge(r,on="raceid",how="left",validate="many_to_one",sort=False)
    if s["class"].isna().any():raise ValueError("HOLD_CLASS_JOIN")
    return s
def fit(X,T,p,y):
    mu=float(y.mean()); b=np.asarray(X.T@(y-mu)).ravel()
    def mv(v):return np.asarray(X.T@(X@v)).ravel()+p*v
    # Same strictly convex ridge objective; direct sparse solve avoids the
    # ill-conditioned iterative stopping rule in the original attempt.
    normal=(X.T@X).tocsc()+diags(p,format="csc")
    c=spsolve(normal,b)
    err=float(np.linalg.norm(mv(c)-b)/max(np.linalg.norm(b),1e-12))
    if err>1e-6 or not np.isfinite(c).all():raise ValueError("HOLD_SPEED_RIDGE")
    return mu+np.asarray(T@c).ravel(),{"columns":int(X.shape[1]),"residual":err,"solver":"sparse_direct"}
def support(tr,te,keys):
    g=tr.groupby(keys,observed=True).agg(n=("v","size"),r=("raceid","nunique"))
    g=g.loc[g.n.ge(20)&g.r.ge(5)]
    return pd.MultiIndex.from_frame(te[keys]).isin(g.index)
def pooled(s):
    s=s.copy()
    n=s.groupby("raceid",observed=True).raceid.transform("size")
    s["fieldbin"]=pd.cut(n,[1,7,11,15,np.inf],labels=["2-7","8-11","12-15","16+"]).astype(str)
    s["distbin"]=(s.distance//400).astype(int).astype(str)
    s["pool"]=np.nan;s["pool_class"]=np.nan;s["class_shift"]=np.nan
    diag=[]
    for k in range(5):
        tr=s.loc[s.fold.ne(k)&s.age.notna()].copy()
        te=s.loc[s.fold.eq(k)&s.age.notna()].copy()
        # Both nested references fitted on identical class-observed training rows.
        tr=tr.loc[tr["class"].ne("")].copy()
        if tr.empty or te.empty:raise ValueError("HOLD_REFERENCE_FOLD")
        if set(tr.date)&set(te.date):raise ValueError("HOLD_DATE_LEAK")
        X,T,p=encode(tr,te,TERMS);x,t,pc=encode(tr,te,CLASS)
        a,d=fit(X,T,p,tr.v.to_numpy())
        b,e=fit(hstack([X,x],format="csr"),hstack([T,t],format="csr"),np.r_[p,pc],tr.v.to_numpy())
        keep=support(tr,te,["course","surface","distance"])
        cls=keep&te["class"].ne("").to_numpy()&support(tr,te,["class","surface"])
        v=te.v.to_numpy()
        s.loc[te.index,"pool"]=np.where(keep,v-a,np.nan)
        s.loc[te.index,"pool_class"]=np.where(cls,v-b,np.nan)
        s.loc[te.index,"class_shift"]=np.where(cls,b-a,np.nan)
        diag.append({"fold":k,"train":len(tr),"test":len(te),"supported":int(keep.sum()),
                     "class_supported":int(cls.sum()),"solver":d,"class_solver":e})
    return s,diag
def aggregate(x,c,speed,full):
    if speed is None:z=x.loc[x.evaluation.notna()].copy()
    else:z=x.loc[x[speed].notna()&x.evaluation.notna()].copy()
    g=z.groupby("horse",observed=True)
    spec={"matched":("y","size"),"rank":("y","mean"),"evaluation":("evaluation","mean"),
          "contexts":("context_key","nunique")}
    if speed:spec.update(speed=(speed,"mean"),stability=(speed,"std"))
    if speed=="pool_class":spec["class_shift"]=("class_shift","mean")
    q=g.agg(**spec).reset_index();q["rank"]=1-q["rank"]
    if speed:q["stability"]=-q.stability
    q=c.merge(q,on="horse",how="left",validate="one_to_one")
    q["matched"]=q.matched.fillna(0)
    keep=q.matched.eq(q.n) if full else (q.matched.ge(3)&q.matched.ge(.8*q.n))
    return q,keep
def coverage(q,keep):
    def summary(z):
        return {"candidates":len(z),"positive":int(z.W.gt(0).sum()),"child_links":int(z.W.sum()),
                "mean_original_performance":float(z.perf.mean()) if len(z) else None,
                "mean_original_starts":float(z.n.mean()) if len(z) else None}
    return {"retained":summary(q.loc[keep]),"excluded":summary(q.loc[~keep])}
def evaluate(x,c):
    out={}
    for name in (None,"pool","pool_class"):
        for full in (True,False):
            q,k=aggregate(x,c,name,full);v={}
            for sex in ("male","female"):
                ix=q.sex.eq(sex);a=q.loc[ix&k].copy()
                cov=coverage(q.loc[ix],k.loc[ix])
                f=["rank","evaluation"] if name is None else ["rank","speed","evaluation"]
                cond=[("evaluation",["rank"]),("rank",["evaluation"])] if name is None else [
                    ("evaluation",["rank","speed"]),("speed",["rank","evaluation"]),
                    ("rank",["speed","evaluation"]),("speed",["rank"]),("rank",["speed"])]
                if name=="pool_class":
                    f+=["class_shift"];cond += [("evaluation",["rank","speed","class_shift"]),
                      ("speed",["rank","class_shift"]),("rank",["speed","class_shift"])]
                r={"coverage":cov,"original_rank_on_support":panel(a,["perf"],[]),
                   "joint":panel(a,f,cond)}
                if name:
                    b=a.loc[a.matched.ge(5)&a.contexts.ge(2)]
                    r["stability"]=panel(b,["rank","speed","stability"],[("stability",["rank","speed"])])
                v[sex]=r
            out[(name or "quote_only")+"/"+("full" if full else "partial80")]=v
    return out
def analyze(archive,newzip,receipt143,receipt145):
    old=load(archive);hold={}
    def hook(c):hold["c"]=c
    p=representation(old,candidate_hook=hook)
    r=json.loads(receipt143.read_text())["result"]["representation"]
    if p["qa"]!=r["qa"] or p["status"]!=r["status"]:raise ValueError("HOLD_PR143_QA")
    for sex in ("male","female"):
        a=p["results"][sex];b=r["results"][sex]
        if a["qa"]!=b["qa"] or not np.isclose(a["standardized_differential"],b["standardized_differential"],atol=1e-10,rtol=0):
            raise ValueError("HOLD_PR143_SCORE")
    c=hold["c"];s,qa=read_new(newzip);x,jqa=join_candidates(old,c,archive,s)
    ref=json.loads(receipt145.read_text())["result"]
    if qa!=ref["reference_audit"] or jqa!=ref["join_audit"]:raise ValueError("HOLD_PR145_JOIN_PARITY")
    # Verify exact prior supported panels (not just source counts).
    for name in ("speed_primary","speed_no_month"):
        t=traits(x,c,name)
        for sex in ("male","female"):
            a=t.loc[t.sex.eq(sex)]
            f=["rank","speed"];cond=[("speed",["rank"]),("rank",["speed"])]
            z=panel(a,f,cond);rr=ref["results"][name][sex]["mean"]
            if z["qa"]!=rr["qa"] or z["status"]!=rr["status"]:raise ValueError("HOLD_PR145_PANEL_PARITY")
            if "traits" in z:
                for k,v in z["traits"].items():
                    if not np.isclose(v["total"],rr["traits"][k]["total"],atol=1e-10,rtol=0):
                        raise ValueError("HOLD_PR145_VALUE_PARITY")
    s,diag=pooled(add_class(s,newzip))
    # Attach new references to the already-audited identical matched records.
    from ecology_japan_selection_speed_stability import KEY
    x=x.merge(s[KEY+["pool","pool_class","class_shift"]],on=KEY,how="left",validate="one_to_one",indicator=True)
    if len(x)!=jqa["rank_agree_matches"] or not x["_merge"].eq("both").all():raise ValueError("HOLD_POOLED_JOIN")
    return {"status":"COVERAGE_ROBUSTNESS","PR143_PR145_parity":True,"source_sha256":SOURCE_SHA,
         "second_csv_sha256":CSV,"reference_audit":qa,"join_audit":jqa,"pooling":diag,
         "results":evaluate(x,c),"limits":["Secondary same-source analysis; no independent replication.",
          "Conditional representation and assessment associations not breeder causal preferences or genetic response.",
          "Selection on history coverage, unverified quote clock, and no complete fertility census."]}
def self_test():
    tr=pd.DataFrame({"h":["a","b","a","b"]});te=pd.DataFrame({"h":["a","b"]})
    X,T,p=encode(tr,te,[(("h",),1.)]);v,d=fit(X,T,p,np.array([2.,0.,2.,0.]))
    assert v[0]>v[1] and np.isclose(v.mean(),1)
    dense=np.linalg.solve((X.T@X).toarray()+np.diag(p),np.asarray(X.T@np.array([1.,-1.,1.,-1.])).ravel())
    assert np.allclose(v,1+T@dense,atol=1e-12,rtol=0)
    c=pd.DataFrame({"horse":["a","b"],"n":[3,5],"W":[1,0],"perf":[.5,.5]})
    x=pd.DataFrame({"horse":["a"]*3+["b"]*4,"y":[.4]*7,"evaluation":[0.]*7,"context_key":["c"]*7})
    assert aggregate(x,c,None,True)[1].tolist()==[True,False]
    assert aggregate(x,c,None,False)[1].tolist()==[True,True]
    print("Pooled speed solver and complete/partial support oracles passed")
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--receipt143",type=Path);p.add_argument("--receipt145",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt143,a.receipt145,a.output)):p.error("required inputs missing")
    with tempfile.TemporaryDirectory() as td:
        q=Path(td)/"source.zip";download_new(q);r=analyze(a.archive,q,a.receipt143,a.receipt145)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
