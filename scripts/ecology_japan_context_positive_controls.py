#!/usr/bin/env python3
"""Synthetic persistent vs renewed context signal calibration, aggregate only."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import hstack
from ecology_japan_context_speed_transfer import BASE,RIDER,AXES,prepare,fit_pair,fit,score,equal
from ecology_japan_context_entry_intensity import encode,support
from ecology_japan_context_representation import load,SEED
from ecology_japan_selection_speed_stability import download_new,SOURCE_SHA,CSV

AMPS=(0.,.001,.0025,.005,.01)
REPS=8

def coeff(tr,axis,z,rng):
    key=pd.MultiIndex.from_frame(tr[["horse",axis]])
    ids,lev=key.factorize(sort=False)
    if len(lev)!=z.shape[1]:raise ValueError("HOLD_SIGNAL_LEVELS")
    # Verify identical ordering to encode, not just length.
    if not np.array_equal(z.indices,ids):raise ValueError("HOLD_SIGNAL_INDEX")
    h,_=pd.factorize(lev.get_level_values(0),sort=False)
    b=rng.choice([-1.,1.],len(lev))
    b-=np.bincount(h,weights=b)[h]/np.bincount(h)[h]
    v=np.asarray(z@b).ravel()
    rms=float(np.sqrt(np.mean(v*v)))
    if rms<1e-12:raise ValueError("HOLD_SIGNAL_VARIANCE")
    return b/rms

def weight(te,k):
    a=te.loc[k,"horse"]
    w=1/a.groupby(a,sort=False).transform("size").to_numpy(float)
    return w/w.sum()

def mse(e,w):return float(w@(e*e))
def rms(v,w):return float(np.sqrt(mse(v,w)))
def gain(y,b,a,w):return mse(y-b,w)-mse(y-a,w)

def crossing(g0,q):
    if g0<0 and q>0:return float(np.sqrt(-g0/q))
    return None

def summary(values):
    v=np.asarray(values,float)
    return {"mean":float(v.mean()),"min":float(v.min()),"max":float(v.max()),"positive":int((v>0).sum()),"n":len(v)}

def parity_differences(a,b,path=""):
    if isinstance(a,dict) and isinstance(b,dict):
        if set(a)!=set(b):return [{"path":path,"actual_keys":sorted(a),"prior_keys":sorted(b)}]
        return [v for k in a for v in parity_differences(a[k],b[k],path+"/"+k)]
    if isinstance(a,list) and isinstance(b,list):
        if len(a)!=len(b):return [{"path":path,"actual_length":len(a),"prior_length":len(b)}]
        return [v for i,(x,y) in enumerate(zip(a,b)) for v in parity_differences(x,y,path+"/"+str(i))]
    if not equal(a,b):return [{"path":path,"actual":a,"prior":b}]
    return []

def diagnostic(d,prior):
    tr=d.loc[d.year.between(2017,2019)].reset_index(drop=True)
    te=d.loc[d.year.eq(2020)].reset_index(drop=True)
    if tr.empty or te.empty or tr.day.max()>=te.day.min():raise ValueError("HOLD_TIME")
    if len(tr)!=prior["train"] or len(te)!=prior["test"]:raise ValueError("HOLD_PR154_SCOPE")
    x,t,p=encode(tr,te,BASE);r,s,pr=encode(tr,te,RIDER)
    X=hstack([x,r],format="csr");T=hstack([t,s],format="csr");pen=np.r_[p,pr]
    b,qa=fit_pair(X,T,pen,tr)
    out={}
    for i,axis in enumerate(AXES):
        z,u,q=encode(tr,te,[(("horse",axis),20.)])
        A=hstack([X,z],format="csr");B=hstack([T,u],format="csr");pa=np.r_[pen,q]
        a,di=fit_pair(A,B,pa,tr)
        k=support(tr,te,axis)
        actual=score(te,k,b,a,SEED+2020+10*i)
        actual["solver"]=di
        if not equal(actual,prior["axes"][axis]):
            print(json.dumps({"status":"HOLD_PARITY_DETAILS","axis":axis,
                              "differences":parity_differences(actual,prior["axes"][axis])},
                             allow_nan=False),flush=True)
            raise ValueError("HOLD_PR154_"+axis)
        if actual["status"]!="HELDOUT_CONTEXT_DIAGNOSTIC":raise ValueError("HOLD_SUPPORT")
        w=weight(te,k);y=te.loc[k,["absolute","relative"]].to_numpy(float)
        bp=b[k][:,[0,2]];ap=a[k][:,[0,2]]
        g0=np.array([gain(y[:,j],bp[:,j],ap[:,j],w) for j in range(2)])
        if not np.allclose(g0,[actual["horse_equal_gain"][c] for c in ("absolute","relative")],atol=1e-12,rtol=0):
            raise ValueError("HOLD_BASE_GAIN")
        rng=np.random.default_rng(SEED+4000+i)
        outrep=[];by={"stable":[],"renewed":[]}
        for j in range(REPS):
            co=coeff(tr,axis,z,rng);renew=coeff(tr,axis,z,rng)
            v=np.asarray(z@co).ravel()
            ts=np.asarray(u@co).ravel()[k]
            tn=np.asarray(u@renew).ravel()[k]
            if not np.isclose(np.mean(v*v),1.,atol=1e-12,rtol=0):raise ValueError("HOLD_RMS")
            pb,db=fit(X,T,pen,v);p1,da=fit(A,B,pa,v)
            pb=pb[k];p1=p1[k]
            obs={"train_rms":float(np.sqrt(np.mean(v*v))),"stable_test_rms":rms(ts,w),
                "renewed_test_rms":rms(tn,w),"test_signal_correlation":float(np.corrcoef(ts,tn)[0,1]),
                "solver":{"base":db,"alt":da},"conditions":{}}
            for name,h in (("stable",ts),("renewed",tn)):
                Q=gain(h,pb,p1,w)
                estimates={}
                for amp in AMPS:
                    g=g0+amp*amp*Q
                    for m in range(2):
                        direct=(gain(y[:,m]+amp*h,bp[:,m]+amp*pb,ap[:,m]+amp*p1,w)+
                                gain(y[:,m]-amp*h,bp[:,m]-amp*pb,ap[:,m]-amp*p1,w))/2
                        if not np.isclose(g[m],direct,rtol=0,atol=1e-12):raise ValueError("HOLD_SIGN_PAIR")
                    estimates[str(amp)]=dict(zip(("absolute","relative"),map(float,g)))
                val={"quadratic_gain":Q,"gains":estimates,
                     "crossing_log_rms":{c:crossing(g0[m],Q) for m,c in enumerate(("absolute","relative"))}}
                obs["conditions"][name]=val;by[name].append(val)
            outrep.append(obs)
        out[axis]={"coverage":actual["coverage"],"original_gain":dict(zip(("absolute","relative"),g0.tolist())),
                   "replicates":outrep,"summary":{name:{"quadratic_gain":summary([v["quadratic_gain"] for v in vals]),
                    "gains":{str(amp):{c:summary([v["gains"][str(amp)][c] for v in vals]) for c in ("absolute","relative")}
                             for amp in AMPS}} for name,vals in by.items()}}
    return out

def self_test():
    a=pd.DataFrame({"horse":["a","a","a","b","b","b"],"course":["x","y","x","x","z","z"]})
    z,u,p=encode(a,a,[(("horse","course"),20.)])
    rng=np.random.default_rng(4)
    # A deterministic test of centering and ordering independent of actual data.
    for _ in range(20):
        try:co=coeff(a,"course",z,rng);break
        except ValueError as e:
            if str(e)!="HOLD_SIGNAL_VARIANCE":raise
    else:raise AssertionError("synthetic zero signal")
    assert np.isclose(np.mean((z@co)**2),1.)
    y=np.array([1.,2.,3.]);h=np.array([.5,1.,-.7]);b=y*.8;p=y*.9
    s=h*.2;t=h*.8;w=np.ones(3)/3;amp=.1
    g=gain(y,b,p,w)+amp**2*gain(h,s,t,w)
    d=(gain(y+amp*h,b+amp*s,p+amp*t,w)+gain(y-amp*h,b-amp*s,p-amp*t,w))/2
    assert np.isclose(g,d,atol=1e-12,rtol=0)
    print("Synthetic level alignment, normalization and sign-pair identity passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for k in ("archive","receipt148","receipt153","receipt154","output"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt148,a.receipt153,a.receipt154,a.output)):p.error("required inputs missing")
    with tempfile.TemporaryDirectory() as td:
        q=Path(td)/"source.zip";download_new(q)
        d=prepare(load(a.archive),a.archive,q,a.receipt148,a.receipt153)
        ref=json.loads(a.receipt154.read_text())["result"]
        if len(d)!=ref["matched_starts"]:raise ValueError("HOLD_PR154_MATCHED")
        r={"status":"SYNTHETIC_CONTEXT_SENSITIVITY","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
           "PR148_PR153_PR154_primary_parity":True,"amplitudes":list(AMPS),"replicates":REPS,
           "results":diagnostic(d,ref["results"]["2020"]),
           "limits":["Synthetic target perturbations, not coherent new race fields or real interaction estimates.",
                     "Fixed design and model, finite synthetic draws, no biological power or equivalence claim."]}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
