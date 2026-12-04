#!/usr/bin/env python3
"""Joint fitting versus sequential offsets on identical assessment/entry support."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix,hstack
from scipy.special import expit
from ecology_japan_context_representation import load,SEED
from ecology_japan_selection_speed_stability import download_new,SOURCE_SHA,CSV
from ecology_japan_context_speed_transfer import fit
from ecology_japan_lineage_cohort_transfer import offset
from ecology_japan_same_support_assessment_entry import analyze,design,logistic_design,solve,MODES,YEARS

PENALTIES=(2,10,50)
DRAWS=999

def parity(a,b,label):
    if not np.isclose(a,b,rtol=0,atol=1e-10):
        print(json.dumps({"status":"HOLD_REPLAY_DETAIL","label":label,"actual":float(a),"prior":float(b),"difference":float(a-b)}),flush=True)
        raise ValueError("HOLD_"+label)

def check_replay(a,b):
    if a["candidates"]!=b["candidates"] or a["positive"]!=b["positive"]:raise ValueError("HOLD_PR160_CANDIDATES")
    for key in ("folds","pooled"):
        for k,v in a[key].items():
            w=b[key][k]
            if v["status"]!=w["status"]:raise ValueError("HOLD_PR160_STATUS")
            if key=="folds":
                if v["qa"]!=w["qa"]:raise ValueError("HOLD_PR160_FOLD")
                aa=v.get("penalties",{});bb=w.get("penalties",{})
            elif "results" in v:aa={"pooled":v["results"]};bb={"pooled":w["results"]}
            else:continue
            for p,z in aa.items():
                t=bb[p]
                for j in ("candidates","positive","groups"):
                    if z[j]!=t[j]:raise ValueError("HOLD_PR160_SUPPORT")
                for j,val in z["loss_means"].items():parity(val,t["loss_means"][j],"PR160_LOSS_"+key+"_"+k+"_"+p+"_"+j)
                for j,val in z["contrasts"].items():parity(val["mean"],t["contrasts"][j]["mean"],"PR160_GAIN_"+key+"_"+k+"_"+p+"_"+j)

def group_design(tr,te,good):
    levels=pd.Index(sorted(good));a=levels.get_indexer(tr.sire);b=levels.get_indexer(te.sire)
    def mat(v):
        k=v>=0
        return csr_matrix((np.ones(int(k.sum())),(np.flatnonzero(k),v[k])),shape=(len(v),len(levels)))
    return mat(a),mat(b)

def columns(lam):
    out=[]
    for mode in MODES:
        for endpoint in ("a","e","ll"):
            out.extend([mode+"_"+endpoint+"_base",mode+"_"+endpoint+"_joint"])
            if lam!=50:out.append(mode+"_"+endpoint+"_sequential")
    return out

def ratios(values,lam):
    m=dict(zip(columns(lam),values));out={}
    for mode in MODES:
        for method in (("joint",) if lam==50 else ("joint","sequential")):
            for endpoint in ("a","e","ll"):
                b=m[mode+"_"+endpoint+"_base"]
                if b<=0:raise ValueError("HOLD_BASE_LOSS")
                out[mode+"_"+endpoint+"_"+method]=(b-m[mode+"_"+endpoint+"_"+method])/b
            out[mode+"_contrast_"+method]=out[mode+"_e_"+method]-out[mode+"_a_"+method]
        if lam!=50:out[mode+"_joint_minus_sequential_contrast"]=out[mode+"_contrast_joint"]-out[mode+"_contrast_sequential"]
    for method in (("joint",) if lam==50 else ("joint","sequential")):
        for endpoint in ("a","e"):
            out["CP_attenuation_"+endpoint+"_"+method]=out["C_"+endpoint+"_"+method]-out["CP_"+endpoint+"_"+method]
    return out

def summary(d,lam,seed):
    c=columns(lam);v=d[c].sum().to_numpy(float);r=ratios(v,lam);ci={k:{} for k in r}
    for i,key in enumerate(("sire","dam")):
        z=d.groupby(key,observed=True)[c].sum().to_numpy()
        if len(z)<10:
            for k in ci:ci[k][key]=None
            continue
        rng=np.random.default_rng(seed+i)
        sims=[ratios(z[rng.integers(len(z),size=len(z))].sum(0),lam) for _ in range(DRAWS)]
        for k in ci:ci[k][key]=np.quantile([q[k] for q in sims],[.025,.975]).tolist()
    return {"candidates":len(d),"positive":int(d.y.sum()),"groups":int(d.sire.nunique()),
        "loss_means":dict(zip(c,(v/len(d)).tolist())),
        "contrasts":{k:{"mean":float(x),"conditional_cluster_95":ci[k]} for k,x in r.items()}}

def evaluate_joint(late,c,prof,replay,seed):
    a=late.merge(c[["horse","W"]],on="horse",how="left",validate="one_to_one").sort_values("horse",kind="mergesort").reset_index(drop=True)
    if a.W.isna().any() or a.horse.duplicated().any():raise ValueError("HOLD_ENTRY_KEY")
    for key in ("sire","dam"):
        a[key]=a.horse.map(prof[key])
        if a[key].isna().any():raise ValueError("HOLD_PROFILE")
    out={"candidates":len(a),"positive":int(a.W.gt(0).sum()),"folds":{},"pooled":{}};parts={l:[] for l in PENALTIES}
    for yr in YEARS:
        tr=a.loc[a.birth.ne(yr)].reset_index(drop=True);te=a.loc[a.birth.eq(yr)].reset_index(drop=True)
        if set(tr.horse)&set(te.horse):raise ValueError("HOLD_HORSE_LEAK")
        g=tr.groupby("sire",sort=True,observed=True)
        n=g.agg(n=("horse","size"),births=("birth","nunique"))
        good=set(n.index[n.n.ge(10)&n.births.eq(2)])
        keep=te.sire.isin(good).to_numpy();q=te.loc[keep].reset_index(drop=True)
        qa={"train":len(tr),"test":len(te),"supported":len(q),"groups":int(q.sire.nunique()),"positive":int(q.W.gt(0).sum())}
        old=replay["folds"][str(yr)]
        if qa!=old["qa"]:raise ValueError("HOLD_PR160_FOLD_SUPPORT")
        if old["status"]=="HOLD_FOLD_SUPPORT":
            out["folds"][str(yr)]={"status":"HOLD_FOLD_SUPPORT","qa":qa};continue
        Z,U=group_design(tr,te,good)
        mats={l:q[["sire","dam","birth"]].assign(y=q.W.gt(0).astype(float)) for l in PENALTIES}
        diag={};ey=tr.W.gt(0).to_numpy(float);obs=q.W.gt(0).to_numpy(float)
        for mode,(p,v) in MODES.items():
            X,T,pen=design(tr,te,p,v,False)
            y,t,b0,b1,da=solve(tr,te,p,v)
            _,e0,e1,de=logistic_design(X,T,pen,ey)
            av=t[keep];ev=e1[keep]
            abase=(av-b1[keep])**2;ebase=(expit(ev)-obs)**2;llbase=np.logaddexp(0,ev)-obs*ev
            diag[mode]={"base_assessment":da,"base_entry":de,"joint":{}}
            for lam in PENALTIES:
                d=mats[lam];d[mode+"_a_base"]=abase;d[mode+"_e_base"]=ebase;d[mode+"_ll_base"]=llbase
                if lam!=50:
                    ex=old["penalties"][str(lam)]["loss_means"]
                    for j,k in (("a","a"),("e","e"),("ll","e_ll")):parity(float(d[mode+"_"+j+"_base"].mean()),ex[mode+"_"+k+"_base"],"PR160_BASE_"+str(yr)+"_"+mode+"_"+j)
                    sh={k:float(np.sum(y[ix]-b0[ix])/(len(ix)+lam)) for k,ix in g.indices.items() if k in good}
                    delta=q.sire.map(sh).to_numpy(float)
                    d[mode+"_a_sequential"]=(av-b1[keep]-delta)**2
                    sh={k:offset(e0[ix],ey[ix],lam) for k,ix in g.indices.items() if k in good}
                    ez=ev+q.sire.map(sh).to_numpy(float)
                    d[mode+"_e_sequential"]=(expit(ez)-obs)**2;d[mode+"_ll_sequential"]=np.logaddexp(0,ez)-obs*ez
                    for j,k in (("a","a"),("e","e"),("ll","e_ll")):parity(float(d[mode+"_"+j+"_sequential"].mean()),ex[mode+"_"+k+"_alt"],"PR160_SEQ_"+str(yr)+"_"+mode+"_"+j)
                XX=hstack([X,Z],format="csr");TT=hstack([T,U],format="csr");pp=np.r_[pen,np.full(Z.shape[1],float(lam))]
                # Remove explicit intercept for the unchanged centered-ridge solver.
                aj,ja=fit(XX[:,1:],TT[:,1:],pp[1:],y)
                _,_,ej,je=logistic_design(XX,TT,pp,ey)
                ez=ej[keep]
                d[mode+"_a_joint"]=(av-aj[keep])**2;d[mode+"_e_joint"]=(expit(ez)-obs)**2;d[mode+"_ll_joint"]=np.logaddexp(0,ez)-obs*ez
                diag[mode]["joint"][str(lam)]={"assessment":ja,"entry":je,"group_columns":Z.shape[1]}
        f={"status":"OBSERVED_JOINT_SENSITIVITY","qa":qa,"solver":diag,"penalties":{}}
        for lam in PENALTIES:
            d=mats[lam]
            if not np.isfinite(d[columns(lam)].to_numpy()).all():raise ValueError("HOLD_LOSS")
            f["penalties"][str(lam)]=summary(d,lam,seed+yr);parts[lam].append(d)
        out["folds"][str(yr)]=f
    for lam,fs in parts.items():
        out["pooled"][str(lam)]={"status":"HOLD_ALL_FOLDS","supported_folds":len(fs)} if len(fs)!=3 else {"status":"OBSERVED_JOINT_SENSITIVITY","results":summary(pd.concat(fs,ignore_index=True),lam,seed+1)}
    return out

def self_test():
    a=pd.DataFrame({"sire":["a","b","a","c"]});z,t=group_design(a,a,{"a","b"})
    assert z.shape==(4,2) and np.array_equal(z.toarray(),[[1,0],[0,1],[1,0],[0,0]])
    X=csr_matrix(np.column_stack([np.ones(4),np.arange(4.)]));Y=hstack([X,z],format="csr")
    pen=np.array([0.,2.,2.,2.]);y=np.array([0.,1.,0.,1.])
    _,p,q,d=logistic_design(Y,Y,pen,y)
    assert np.allclose(p,q) and d["gradient_max"]<=1e-4
    v,d=fit(Y[:,1:],Y[:,1:],pen[1:],y)
    dense=np.linalg.solve((Y.T@Y).toarray()+np.diag(pen),np.asarray(Y.T@y).ravel())
    assert np.allclose(v,Y@dense,atol=1e-8,rtol=0)
    for lam in PENALTIES:
        c=columns(lam);r=ratios(np.array([2. if k.endswith("_base") else 1. for k in c]),lam)
        assert r["CP_contrast_joint"]==0 and r["CP_e_joint"]==.5
    print("Supported-group encoding, joint convex objectives and paired ratio oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    keys=("143","145","146","151","158","159","160")
    for k in ("archive","output"):p.add_argument("--"+k,type=Path)
    for k in keys:p.add_argument("--receipt"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    paths={k:getattr(a,"receipt"+k) for k in keys}
    if not a.archive or not a.output or not all(paths.values()):p.error("required inputs")
    old=json.loads(paths.pop("160").read_text())["result"];out={}
    def hook(k,sex,late,c,prof,replay):
        check_replay(replay,old["results"][str(k)]["sex"][sex])
        out.setdefault(str(k),{})[sex]=evaluate_joint(late,c,prof,replay,SEED+14000+100*k+(20 if sex=="female" else 0))
    with tempfile.TemporaryDirectory() as td:
        q=Path(td)/"source.zip";download_new(q)
        analyze(load(a.archive),a.archive,q,paths,comparison_hook=hook)
    r={"status":"JOINT_LINEAGE_CROSS_ENDPOINT","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
        "PR160_replay":True,"results":out,"limits":["Joint-fit estimator sensitivity, not independent replication or comparable information amounts.",
        "Observed entry is not reproductive fitness; retrospective cohort splits, selected continuing horses and unverified quote clock."]}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
