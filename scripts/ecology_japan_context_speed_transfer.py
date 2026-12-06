#!/usr/bin/env python3
"""Retrospective absolute/relative context transfer; aggregate only."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import hstack
from scipy.sparse.linalg import LinearOperator,cg
from ecology_japan_context_representation import load,SEED,DRAWS
from ecology_japan_context_entry_intensity import encode,support
from ecology_japan_environment_switch_speed import audit_parity,race_metadata,attach,pairs,compare,GOING,WEATHER
from ecology_japan_selection_speed_stability import download_new,SOURCE_SHA,CSV

BASE=[(("course","surface","distance"),5.),(("agecat","sex"),10.),
 (("month","surface"),10.),(("going","surface"),5.),(("weather","surface"),10.),
 (("course","surface","going"),15.),(("raw_class","surface","distbin"),10.),
 (("field_bin","surface"),10.),(("horse",),5.),(("trainer_id",),10.),
 (("horse","surface"),20.),(("horse","distbin"),20.),(("horse","trainer_id"),20.),
 (("trainer_id","course"),20.),(("trainer_id","surface"),20.)]
RIDER=[(("rider",),10.),(("rider","course"),20.),(("rider","surface"),20.)]
AXES=("course","weather","going","rider")
NAMES=["absolute","field","relative","cross"]

def equal(a,b):
    if isinstance(a,dict) and isinstance(b,dict):
        return set(a)==set(b) and all(equal(a[k],b[k]) for k in a)
    if isinstance(a,list) and isinstance(b,list):
        return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
    if isinstance(a,(int,float,np.number)) and isinstance(b,(int,float,np.number)):
        return bool(np.isclose(a,b,rtol=0,atol=1e-10))
    return a==b

def prepare(old,archive,newzip,r148,r153):
    s,qa=audit_parity(old,archive,newzip,r148)
    x,j=attach(old,race_metadata(s,newzip),archive)
    r=json.loads(r153.read_text())["result"]
    if not equal(qa,r["source"]) or not equal(j,r["join"]):raise ValueError("HOLD_PR153_JOIN")
    p=pairs(x)
    if len(p)!=r["eligible_adjacent_pairs"]:raise ValueError("HOLD_PR153_PAIRS")
    venues=sorted(set(p.a_course)|set(p.b_course))
    cs=[(a,b) for i,a in enumerate(venues) for b in venues[i+1:]]
    for name,z in [("going",compare(p,"going_new",GOING,["course","new_weather","rider"],True)),
        ("weather",compare(p,"new_weather",WEATHER,["course","going_new","rider"],True)),
        ("course",compare(p,"course",cs,["new_weather","going_new","rider"],False))]:
        if not equal(z,r[name]):raise ValueError("HOLD_PR153_"+name)
    d=x[["horse","race","date","year","course","surface_old","distance_old","age_old","sex_old",
         "raw_class","field_bin","going_new","new_weather","rider","trainer_id","v","other_median","relative_speed"]].copy()
    d=d.rename(columns={"date":"day","surface_old":"surface","distance_old":"distance","sex_old":"sex",
        "going_new":"going","new_weather":"weather","v":"absolute","other_median":"field","relative_speed":"relative"})
    d["month"]=d.day.dt.month.astype(str);d["agecat"]=d.age_old.clip(upper=9).astype(int).astype(str)
    d["distbin"]=(d.distance//400).astype(int).astype(str)
    for k in ("horse","race","course","surface","sex","raw_class","field_bin","going","weather","rider","trainer_id"):
        d[k]=d[k].astype(str)
    if not np.allclose(d.absolute,d.field+d.relative,atol=1e-12,rtol=0):raise ValueError("HOLD_TARGET_IDENTITY")
    return d

def fit(X,T,p,y):
    n=X.shape[0];mx=np.asarray(X.mean(axis=0)).ravel();mu=float(y.mean())
    b=np.asarray(X.T@(y-mu)).ravel()
    def mv(v):
        z=np.asarray(X@v).ravel()
        return np.asarray(X.T@(z-z.mean())).ravel()+p*v
    A=LinearOperator((X.shape[1],X.shape[1]),matvec=mv,dtype=float)
    diag=np.asarray(X.power(2).sum(axis=0)).ravel()-n*mx*mx+p
    if (diag<=0).any():raise ValueError("HOLD_DIAGONAL")
    M=LinearOperator(A.shape,matvec=lambda v:v/diag,dtype=float)
    c,info=cg(A,b,M=M,rtol=1e-8,atol=0,maxiter=1500)
    err=float(np.linalg.norm(mv(c)-b)/max(np.linalg.norm(b),1e-12))
    if info or err>1e-6 or not np.isfinite(c).all():raise ValueError(f"HOLD_SOLVER {info} {err}")
    return mu+np.asarray(T@c).ravel()-mx@c,{"columns":int(X.shape[1]),"residual":err}

def fit_pair(X,T,p,tr):
    c,a=fit(X,T,p,tr.field.to_numpy(float));u,b=fit(X,T,p,tr.relative.to_numpy(float))
    return np.column_stack([c+u,c,u]),{"field":a,"relative":b}

def errors(y,p):
    e=y-p
    q=np.column_stack([e**2,2*e[:,1]*e[:,2]])
    if not np.allclose(q[:,0],q[:,1:].sum(1),atol=1e-10,rtol=0):raise ValueError("HOLD_LOSS_IDENTITY")
    return q

def score(te,k,b,a,seed):
    z=te.loc[k,["horse","race","day"]].reset_index(drop=True)
    cov={"starts":len(z),"horses":int(z.horse.nunique()),"days":int(z.day.nunique()),"races":int(z.race.nunique())}
    if cov["horses"]<100 or cov["days"]<30:return {"status":"HOLD_SUPPORT","coverage":cov}
    y=te.loc[k,NAMES[:3]].to_numpy(float);u=errors(y,b[k]);v=errors(y,a[k])
    def avg(q):return pd.DataFrame(q,columns=NAMES).assign(horse=z.horse).groupby("horse",observed=True).mean().mean().to_numpy()
    bm=avg(u);am=avg(v);g=bm-am
    if not np.isclose(g[0],g[1:].sum(),atol=1e-10,rtol=0):raise ValueError("HOLD_GAIN_IDENTITY")
    q=pd.concat([z,pd.DataFrame(u-v,columns=NAMES)],axis=1);rng=np.random.default_rng(seed);ci={}
    h=q.groupby("horse",observed=True)[NAMES].mean().to_numpy()
    h=np.column_stack([np.ones(len(h)),h])
    w=1/q.groupby("horse",observed=True).horse.transform("size")
    day=q.copy();day["w"]=w
    for k1 in NAMES:day[k1]*=w
    day=day.groupby("day",observed=True)[["w"]+NAMES].sum().to_numpy()
    for name,t in [("horse",h),("day",day)]:
        z1=np.array([t[rng.integers(len(t),size=len(t))].sum(0) for _ in range(DRAWS)])
        ci[name]={k1:np.quantile(z1[:,1+i]/z1[:,0],[.025,.975]).tolist() for i,k1 in enumerate(NAMES)}
    return {"status":"HELDOUT_CONTEXT_DIAGNOSTIC","coverage":cov,"base_components":dict(zip(NAMES,bm.tolist())),
        "alt_components":dict(zip(NAMES,am.tolist())),"horse_equal_gain":dict(zip(NAMES,g.tolist())),
        "relative_mse_reduction":{k1:float(g[i]/bm[i]) if bm[i]>0 else None for i,k1 in enumerate(NAMES[:3])},
        "race_equal_gain":{k1:float(v) for k1,v in q.groupby("race",observed=True)[NAMES].mean().mean().items()},
        "conditional_intervals":ci}

def analyze(d):
    out={}
    for yr in (2018,2019,2020):
        tr=d.loc[d.year.between(yr-3,yr-1)].reset_index(drop=True);te=d.loc[d.year.eq(yr)].reset_index(drop=True)
        if tr.empty or te.empty or tr.day.max()>=te.day.min():raise ValueError("HOLD_TIME")
        x,t,p=encode(tr,te,BASE);r,s,pr=encode(tr,te,RIDER)
        X=hstack([x,r],format="csr");T=hstack([t,s],format="csr");pen=np.r_[p,pr]
        b,qa=fit_pair(X,T,pen,tr);nr,qb=fit_pair(x,t,p,tr)
        res={"train":len(tr),"test":len(te),"base_solver":qa,"no_rider_solver":qb,"axes":{}}
        res["population_rider"]=score(te,support(tr,te,"rider"),nr,b,SEED+yr)
        del x,t,r,s,nr
        for i,k in enumerate(AXES):
            z,u,q=encode(tr,te,[(("horse",k),20.)])
            a,diag=fit_pair(hstack([X,z],format="csr"),hstack([T,u],format="csr"),np.r_[pen,q],tr)
            res["axes"][k]=score(te,support(tr,te,k),b,a,SEED+yr+10*i)
            res["axes"][k]["solver"]=diag
        out[str(yr)]=res
    return out

def self_test():
    a=pd.DataFrame({"h":["a","b","a","b"],"g":["x","x","y","y"]})
    x,t,p=encode(a,a,[(("h",),2.),(("g",),3.)])
    y=np.array([1.,2.,3.,6.]);z,_=fit(x,t,p,y)
    q=x.toarray();q=q-q.mean(0)
    c=np.linalg.solve(q.T@q+np.diag(p),q.T@(y-y.mean()))
    assert np.allclose(z,y.mean()+q@c,atol=1e-10,rtol=0)
    f=np.array([1.,1.,2.,2.]);u=y-f
    b,_=fit_pair(x,t,p,pd.DataFrame({"field":f,"relative":u}))
    assert np.allclose(z,b[:,0],atol=1e-10,rtol=0)
    errors(np.column_stack([y,f,u]),b)
    print("Centered ridge dense equivalence and additive loss oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for k in ("archive","receipt148","receipt153","output"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt148,a.receipt153,a.output)):p.error("required inputs missing")
    with tempfile.TemporaryDirectory() as td:
        q=Path(td)/"source.zip";download_new(q)
        d=prepare(load(a.archive),a.archive,q,a.receipt148,a.receipt153)
        r={"status":"HELDOUT_ABSOLUTE_RELATIVE_CONTEXT","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
           "PR148_PR153_parity":True,"matched_starts":len(d),"results":analyze(d),
           "limits":["Retrospective nonrandom assignments; no causal or genetic reaction norm.",
            "Other-finisher median is shared field outcome, not pure environmental effect.",
            "Conditional fixed-model intervals; residuals not neutral genetic variation."]}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
