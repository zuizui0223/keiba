#!/usr/bin/env python3
"""Retrospective context repeatability and observed representation decomposition."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix,hstack
from scipy.sparse.linalg import LinearOperator,cg
from ecology_japan_context_representation import load,representation,SEED,DRAWS

BASE=[
    (("horse",),5.),(("rider",),10.),(("trainer_id",),10.),
    (("agecat","sex"),10.),(("horse","surface"),20.),
    (("horse","distbin"),20.),(("horse","going"),20.),
    (("horse","trainer_id"),20.),(("rider","course"),20.),
    (("rider","surface"),20.),(("trainer_id","course"),20.),
    (("trainer_id","surface"),20.)
]
AXES=("course","weather","rider")

def prepare(t):
    cols=list(dict.fromkeys(["horse","race","day","year","y","age","sex","rider","trainer_id","surface",
                            "distance","going","course","weather"]))
    d=t[cols].copy()
    for k in ("horse","race","sex","rider","trainer_id","surface","going","course","weather"):
        d[k]=d[k].astype(str)
    age=d.age.where(d.age.between(2,30)&d.age.mod(1).eq(0))
    d["agecat"]=age.clip(upper=9).fillna(-1).astype(int).astype(str)
    d["distbin"]=(d.distance//400).astype(int).astype(str)
    return d

def group_codes(t):
    codes,_=pd.factorize(t.race,sort=False)
    return codes,np.bincount(codes).astype(float)

def center(x,c,n):
    return x-np.bincount(c,weights=x,minlength=len(n))[c]/n[c]

def encode(train,test,terms):
    # MultiIndex avoids accidental concatenated-key collisions.
    rr=[];cc=[];rt=[];ct=[];pen=[];offset=0
    for fields,lam in terms:
        k=pd.MultiIndex.from_frame(train[list(fields)])
        v=pd.MultiIndex.from_frame(test[list(fields)])
        a,levels=k.factorize(sort=False)
        b=levels.get_indexer(v)
        if (a<0).any():raise ValueError("HOLD_TRAIN_CATEGORY")
        valid=b>=0
        rr.append(np.arange(len(a),dtype=np.int64));cc.append(a+offset)
        rt.append(np.flatnonzero(valid));ct.append(b[valid]+offset)
        pen.append(np.full(len(levels),lam))
        offset+=len(levels)
    def matrix(rows,cols,n):
        r=np.concatenate(rows);c=np.concatenate(cols)
        return csr_matrix((np.ones(len(r)),(r,c)),shape=(n,offset))
    return matrix(rr,cc,len(train)),matrix(rt,ct,len(test)),np.concatenate(pen)

def ridge(X,T,p,c,n,ct,nt,y):
    # C is the symmetric idempotent projector subtracting race means.
    z=center(y,c,n)
    if not np.allclose(z,y,rtol=0,atol=1e-10):raise ValueError("HOLD_RACE_MEAN")
    def mv(v):
        return np.asarray(X.T@center(np.asarray(X@v).ravel(),c,n)).ravel()+p*v
    b=np.asarray(X.T@z).ravel()
    A=LinearOperator((X.shape[1],X.shape[1]),matvec=mv,dtype=np.float64)
    diag=np.asarray(X.power(2).sum(axis=0)).ravel()+p
    M=LinearOperator(A.shape,matvec=lambda v:v/diag,dtype=np.float64)
    coef,info=cg(A,b,M=M,rtol=1e-7,atol=0,maxiter=300)
    res=float(np.linalg.norm(mv(coef)-b)/max(np.linalg.norm(b),1e-12))
    if info!=0 or res>1e-6 or not np.isfinite(coef).all():raise ValueError("HOLD_RIDGE_CONVERGENCE")
    pred=center(np.asarray(T@coef).ravel(),ct,nt)
    if not np.allclose(np.bincount(ct,weights=pred,minlength=len(nt)),0,atol=1e-8,rtol=0):
        raise ValueError("HOLD_PREDICTION_CENTER")
    return pred,{"columns":int(X.shape[1]),"relative_normal_residual":res}

def support(train,test,axis):
    tr=train.loc[train[axis].ne("")]
    h=train.groupby("horse",observed=True).size()
    k=tr.groupby("horse",observed=True)[axis].nunique()
    m=tr.groupby(["horse",axis],observed=True).size()
    v=m.reindex(pd.MultiIndex.from_frame(test[["horse",axis]]),fill_value=0).to_numpy()
    return (test.horse.map(h).fillna(0).ge(3)&test.horse.map(k).fillna(0).ge(2)&
            test[axis].ne("")&(v>=2)).to_numpy()

def score(test,keep,b,a):
    z=test.loc[keep,["horse","race","day","y"]].copy()
    q={"starts":len(z),"horses":int(z.horse.nunique()),"days":int(z.day.nunique()),"races":int(z.race.nunique())}
    if q["horses"]<100 or q["days"]<30:return {"status":"HOLD_SUPPORT","coverage":q}
    y=.5-z.y.to_numpy()
    z["base"]=(y-b[keep])**2;z["alt"]=(y-a[keep])**2;z["neutral"]=y*y
    z["gain"]=z.base-z.alt
    h=z.groupby("horse",observed=True)[["base","alt","neutral","gain"]].mean()
    rng=np.random.default_rng(SEED)
    hv=h.gain.to_numpy();boot=np.array([hv[rng.integers(len(hv),size=len(hv))].mean() for _ in range(DRAWS)])
    w=1/z.groupby("horse",observed=True).horse.transform("size").to_numpy()
    z["w"]=w;z["wg"]=w*z.gain
    d=z.groupby("day",observed=True)[["wg","w"]].sum().to_numpy()
    draw=d[rng.integers(len(d),size=(DRAWS,len(d)))].sum(axis=1)
    race=z.groupby("race",observed=True).gain.mean()
    return {"status":"OBSERVED_CONTEXT_PREDICTABILITY","coverage":q,
            "horse_equal":{k:float(v) for k,v in h.mean().items()},
            "conditional_horse_95":np.quantile(boot,[.025,.975]).tolist(),
            "conditional_day_95":np.quantile(draw[:,0]/draw[:,1],[.025,.975]).tolist(),
            "race_equal_gain":float(race.mean())}

def contexts(d):
    out={}
    for yr in (2019,2020,2021):
        tr=d.loc[d.year.between(yr-3,yr-1)].reset_index(drop=True)
        te=d.loc[d.year.eq(yr)].reset_index(drop=True)
        if tr.empty or te.empty:raise ValueError("HOLD_YEAR")
        if tr.day.max()>=te.day.min():raise ValueError("HOLD_TIME")
        c,n=group_codes(tr);ct,nt=group_codes(te)
        X,T,p=encode(tr,te,BASE)
        y=.5-tr.y.to_numpy()
        b,diag=ridge(X,T,p,c,n,ct,nt,y)
        r={"train_starts":len(tr),"test_starts":len(te),"baseline_solver":diag,"axis":{}}
        for axis in AXES:
            x,t,pen=encode(tr,te,[(("horse",axis),20.)])
            a,qa=ridge(hstack([X,x],format="csr"),hstack([T,t],format="csr"),
                       np.r_[p,pen],c,n,ct,nt,y)
            k=support(tr,te,axis)
            z=score(te,k,b,a);z["solver"]=qa
            r["axis"][axis]=z
        out[str(yr)]=r
    return out

def decompose(a):
    cells=[]
    for (birth,bin_),g in a.groupby(["birth","bin"],observed=True):
        z=g.perf.to_numpy(float);w=g.W.to_numpy(float)
        if len(g)<20 or w.sum()==0 or np.std(z)==0:continue
        z=(z-z.mean())/z.std();pos=w>0
        d=float(np.average(z,weights=w));e=float(z[pos].mean());i=d-e
        cells.append((int(birth),z,w,pos,d,e,i))
    n=sum(len(z) for _,z,*_ in cells)
    if n<100 or len(cells)<3:return {"status":"HOLD_SUPPORT","supported":n,"cells":len(cells)}
    def pooled(c):
        n=sum(len(x[1]) for x in c)
        return {k:float(sum(len(x[1])*x[j] for x in c)/n)
                for k,j in (("total",4),("entry",5),("intensity",6))}
    obs=pooled(cells)
    if not np.isclose(obs["total"],obs["entry"]+obs["intensity"],atol=1e-12,rtol=0):
        raise ValueError("HOLD_DECOMPOSITION")
    rng=np.random.default_rng(SEED+11);rng2=np.random.default_rng(SEED+12)
    ne=np.zeros(DRAWS);ni=np.zeros(DRAWS)
    for _,z,w,pos,d,e,i in cells:
        k=int(pos.sum());zz=z[pos];ww=w[pos]
        ne+=len(z)/n*np.array([z[rng.choice(len(z),size=k,replace=False)].mean() for _ in range(DRAWS)])
        ni+=len(z)/n*np.array([np.average(zz,weights=rng2.permutation(ww))-e for _ in range(DRAWS)])
    def test(v,h):
        return {"mean":float(h.mean()),"central_95":np.quantile(h,[.025,.975]).tolist(),
                "p_positive":float((1+(h>=v).sum())/(DRAWS+1)),
                "p_two_sided":float((1+(np.abs(h)>=abs(v)).sum())/(DRAWS+1))}
    w=np.concatenate([x[2][x[3]] for x in cells]);share=np.sort(w/w.sum())[::-1]
    vals=[];undefined=0
    for _,z,w,pos,d,e,i in cells:
        W=w.sum();Z=np.dot(z,w)
        for v,ww in zip(z[pos],w[pos]):
            if W<=ww:undefined+=1;continue
            vals.append(obs["total"]+len(z)/n*((Z-v*ww)/(W-ww)-d))
    return {"status":"OBSERVED_ENTRY_INTENSITY","supported_candidates":n,"supported_cells":len(cells),
            "supported_positive":len(share),"observed":obs,
            "entry_null":test(obs["entry"],ne),"intensity_null":test(obs["intensity"],ni),
            "cohorts":{str(k):pooled([x for x in cells if x[0]==k]) for k in sorted({x[0] for x in cells})},
            "count_concentration":{"max_share":float(share[0]),"top5_share":float(share[:5].sum()),
                                   "effective_number":float(1/(share@share))},
            "zero_one_positive_influence":{"finite":len(vals),"undefined":undefined,
                                           "range":[float(min(vals)),float(max(vals))] if vals else None}}

def analyze(old,receipt):
    capture={}
    def hook(s):
        for sex in ("male","female"):capture[sex]=decompose(s.loc[s.sex.eq(sex)])
    prior=representation(old,candidate_hook=hook)
    ref=json.loads(receipt.read_text())["result"]["representation"]
    if prior["status"]!=ref["status"] or prior["qa"]!=ref["qa"]:
        raise ValueError("HOLD_REPRESENTATION_QA_PARITY")
    for sex in ("male","female"):
        a=prior["results"][sex];b=ref["results"][sex]
        if a["qa"]!=b["qa"] or a["status"]!=b["status"]:raise ValueError("HOLD_REPRESENTATION_SUPPORT_PARITY")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            if not np.allclose(a[k],b[k],atol=1e-10,rtol=0):raise ValueError("HOLD_REPRESENTATION_SCORE_PARITY")
        if not np.isclose(capture[sex]["observed"]["total"],b["standardized_differential"],atol=1e-10,rtol=0):
            raise ValueError("HOLD_DECOMPOSITION_PARITY")
    return {"status":"RETROSPECTIVE_RESEARCH_DIAGNOSTICS","PR143_replay_parity":True,
            "representation":capture,"contexts":contexts(prepare(old.loc[old.circuit.eq("JRA")])),
            "limits":["Nonrandom assignments and relative-rank response. No causal or genetic interaction.",
                      "Conditional permutation of observed offspring representation, not fitness, fertility or genetic drift.",
                      "Previously inspected source; conditional intervals omit crossed dependence and fitting uncertainty."]}

def self_test():
    a=pd.DataFrame({"birth":np.repeat([2008,2009,2010],40),"bin":"3-5",
                    "perf":np.tile(np.arange(40,dtype=float),3),"W":np.tile(np.r_[np.zeros(30),np.ones(10)],3)})
    q=decompose(a);assert q["status"]=="OBSERVED_ENTRY_INTENSITY"
    assert abs(q["observed"]["intensity"])<1e-12 and q["observed"]["entry"]>0
    a["W"]=np.tile(np.r_[np.zeros(30),np.arange(1,11)],3)
    q=decompose(a);assert q["observed"]["intensity"]>0
    tr=pd.DataFrame({"race":["r","r","s","s"],"horse":["a","b","a","b"]})
    te=pd.DataFrame({"race":["t","t"],"horse":["a","b"]})
    x,t,p=encode(tr,te,[(("horse",),5.)]);c,n=group_codes(tr);ct,nt=group_codes(te)
    pr,diag=ridge(x,t,p,c,n,ct,nt,np.array([.5,-.5,.5,-.5]))
    assert pr[0]>0 and abs(pr.sum())<1e-10
    print("Entry/intensity decomposition and centered sparse ridge oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--receipt",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt,a.output)):p.error("archive/receipt/output required")
    r=analyze(load(a.archive),a.receipt)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
