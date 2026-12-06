#!/usr/bin/env python3
"""Same-horse early/later archived assessment and lineage association; aggregate only."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,representation,SEED
from ecology_japan_selection_speed_stability import read_new,join_candidates,KEY,download_new,SOURCE_SHA,CSV
from ecology_japan_selection_coverage import aggregate,coverage,pooled,add_class
from ecology_japan_neutral_transmission import profiles
from ecology_japan_lineage_cohort_transfer import raw_features,baseline,offset,score_frame,metrics
from ecology_japan_lineage_speed_class import fit_compare
from ecology_japan_lineage_placement import same

LAM=(2.,10.)
DRAWS=999
YEARS=(2008,2009,2010)

def describe(a):
    return {"candidates":len(a),"positive":int(a.W.gt(0).sum()),"child_links":int(a.W.sum()),
            "mean_original_rank":float(a.perf.mean()) if len(a) else None,
            "mean_original_starts":float(a.n.mean()) if len(a) else None}

def original_sequence(old,c):
    h=old.loc[old.circuit.eq("JRA")&old.horse.isin(c.horse)&old.age.between(2,4)].copy()
    h=h.loc[(h.year-h.age).between(2008,2010)]
    n=h.groupby("horse",observed=True).size()
    if not np.array_equal(c.horse.map(n).to_numpy(),c.n.to_numpy()):raise ValueError("HOLD_SEQUENCE_DENOMINATOR")
    if h.duplicated(["horse","race"]).any() or h.day.isna().any():raise ValueError("HOLD_SEQUENCE_KEY")
    tied=set(h.loc[h.duplicated(["horse","day"],False),"horse"])
    h=h.sort_values(["horse","day","race"],kind="mergesort")
    h["seq"]=h.groupby("horse",observed=True).cumcount()+1
    return h[["horse","race","seq"]],tied

def make_panel(seq,tied,x,c,k):
    q=c.loc[c.n.ge(2*k)].copy()
    h=seq.loc[seq.horse.isin(q.horse)&~seq.horse.isin(tied)&seq.seq.le(2*k)].copy()
    z=h.merge(x[["horse","race","evaluation","pool_class","class_shift","y"]],on=["horse","race"],
              how="left",validate="one_to_one",indicator=True)
    ok=z["_merge"].eq("both")&np.isfinite(z[["evaluation","pool_class","class_shift","y"]]).all(axis=1)
    z=z.loc[ok].copy()
    counts=z.groupby("horse",observed=True).size()
    z=z.loc[z.horse.isin(counts.index[counts.eq(2*k)])].copy()
    z["block"]=np.where(z.seq.le(k),"early","late")
    z["rank"]=1-z.y
    spec={"rank":("rank","mean"),"speed":("pool_class","mean"),"class_shift":("class_shift","mean"),
          "assessment":("evaluation","mean"),"n_matched":("seq","size")}
    a=z.groupby(["horse","block"],observed=True).agg(**spec).reset_index()
    if not a.n_matched.eq(k).all():raise ValueError("HOLD_BLOCK_DEPTH")
    early=a.loc[a.block.eq("early")].drop(columns=["block","n_matched"]).rename(columns={v:v+"_early" for v in spec if v!="n_matched"})
    late=a.loc[a.block.eq("late")].drop(columns=["block","n_matched"]).rename(columns={v:v+"_late" for v in spec if v!="n_matched"})
    b=q.merge(early,on="horse",how="inner",validate="one_to_one").merge(late,on="horse",how="inner",validate="one_to_one")
    for v in ("rank","speed","class_shift"):
        b[v+"_common"]=(b[v+"_early"]+b[v+"_late"])/2
    qa={}
    for sex in ("male","female"):
        all_=c.loc[c.sex.eq(sex)];eligible=q.loc[q.sex.eq(sex)];ret=b.loc[b.sex.eq(sex)]
        qa[sex]={"original":describe(all_),"minimum_depth":describe(eligible),
            "ambiguous_day_horses":int(eligible.horse.isin(tied).sum()),"retained":describe(ret),
            "excluded_from_depth_eligible":describe(eligible.loc[~eligible.horse.isin(ret.horse)])}
    return b,qa

def model_frame(a,which,quote=None):
    b=a.copy()
    b["perf"]=b["rank_"+which]
    b["speed"]=b["speed_"+which];b["class_shift"]=b["class_shift_"+which]
    if quote:b["evaluation"]=b["assessment_"+quote]
    return b

def ridge_assessment(tr,te,which,target):
    x=raw_features(model_frame(tr,which),False,True)
    t=raw_features(model_frame(te,which),False,True)
    m=x.mean(0);sd=x.std(0);sd=np.where(sd>1e-10,sd,1.)
    X=np.column_stack([np.ones(len(x)),(x-m)/sd])
    T=np.column_stack([np.ones(len(t)),(t-m)/sd])
    y=tr["assessment_"+target].to_numpy(float)
    mu=float(y.mean());s=float(y.std())
    if not np.isfinite(s) or s<=1e-10:raise ValueError("HOLD_ASSESSMENT_SD")
    u=(y-mu)/s;v=(te["assessment_"+target].to_numpy(float)-mu)/s
    pen=np.r_[0.,np.repeat(2.,X.shape[1]-1)]
    h=X.T@X+np.diag(pen);rhs=X.T@u
    coef=np.linalg.solve(h,rhs)
    err=float(np.linalg.norm(h@coef-rhs)/max(1e-12,np.linalg.norm(rhs)))
    if err>1e-8 or not np.isfinite(coef).all():raise ValueError("HOLD_RIDGE")
    return u,v,X@coef,T@coef,{"target_train_sd":s,"target_train_mean":mu,"normal_residual":err}

def cluster_ci(d,col,seed):
    out={}
    for i,key in enumerate(("sire","dam")):
        z=d.groupby(key,observed=True)[col].agg(["sum","size"]).to_numpy()
        if len(z)<10:out[key]=None;continue
        rng=np.random.default_rng(seed+i)
        h=np.array([z[rng.integers(len(z),size=len(z))].sum(0) for _ in range(DRAWS)])
        out[key]=np.quantile(h[:,0]/h[:,1],[.025,.975]).tolist()
    return out

def direct_summary(d,seed):
    out={}
    for block in ("early","late"):
        b=float(d[block+"_base"].mean());a=float(d[block+"_alt"].mean())
        out[block]={"base_mse":b,"group_mse":a,"gain":b-a,"relative_mse_reduction":(b-a)/b,
                    "raw_unit_mse_gain":float(d[block+"_raw_gain"].mean()),
                    "conditional_cluster_95":cluster_ci(d,block+"_gain",seed)}
    d=d.assign(contrast=d.early_gain-d.late_gain)
    out["early_minus_late"]={"mean":float(d.contrast.mean()),"conditional_cluster_95":cluster_ci(d,"contrast",seed)}
    return out

def entry_summary(d,seed):
    out={}
    for block in ("none","early","late"):
        b=float(d[block+"_base"].mean());a=float(d[block+"_alt"].mean())
        out[block]={"base_log_loss":b,"group_log_loss":a,"gain":b-a,
            "base_brier":float(d[block+"_base_brier"].mean()),"group_brier":float(d[block+"_alt_brier"].mean()),
            "conditional_cluster_95":cluster_ci(d,block+"_gain",seed)}
    d=d.assign(contrast=d.late_gain-d.early_gain,base_contrast=d.early_base-d.late_base)
    out["late_minus_early_group_gain"]={"mean":float(d.contrast.mean()),"conditional_cluster_95":cluster_ci(d,"contrast",seed)}
    out["early_minus_late_baseline_loss"]={"mean":float(d.base_contrast.mean()),"conditional_cluster_95":cluster_ci(d,"base_contrast",seed)}
    return out

def analyze_panel(a,prof,seed):
    a=a.copy().sort_values("horse",kind="mergesort").reset_index(drop=True)
    if a.horse.duplicated().any():raise ValueError("HOLD_CANDIDATE_KEY")
    for key in ("sire","dam"):
        a[key]=a.horse.map(prof[key])
        if a[key].isna().any():raise ValueError("HOLD_GROUP_JOIN")
    direct={(which,int(lam)):[] for which in ("common","stage") for lam in LAM}
    ent={int(lam):[] for lam in LAM}
    out={"coverage":describe(a),"folds":{},"direct_pooled":{},"entry_pooled":{}}
    for yr in YEARS:
        tr=a.loc[a.birth.ne(yr)].reset_index(drop=True);te=a.loc[a.birth.eq(yr)].reset_index(drop=True)
        if set(tr.horse)&set(te.horse):raise ValueError("HOLD_HORSE_LEAK")
        g=tr.groupby("sire",sort=True,observed=True)
        n=g.agg(n=("horse","size"),births=("birth","nunique"))
        good=set(n.index[n.n.ge(10)&n.births.eq(2)])
        keep=te.sire.isin(good).to_numpy();q=te.loc[keep].reset_index(drop=True)
        qa={"train":len(tr),"train_positive":int(tr.W.gt(0).sum()),"test":len(te),"test_positive":int(te.W.gt(0).sum()),
            "supported":len(q),"supported_positive":int(q.W.gt(0).sum()),"groups":int(q.sire.nunique())}
        if len(q)<100 or qa["groups"]<10:
            out["folds"][str(yr)]={"status":"HOLD_FOLD_SUPPORT","qa":qa};continue
        f={"status":"OBSERVED_COMMON_SUPPORT","qa":qa,"direct":{},"entry":{}}
        meta=q[["sire","dam","birth"]].copy()
        for which in ("common","stage"):
            frames={int(l):meta.copy() for l in LAM};diag={}
            for block in ("early","late"):
                y,v,b,p,qq=ridge_assessment(tr,te,which if which=="common" else block,block)
                diag[block]=qq
                for lam in LAM:
                    off={label:float(np.sum(y[ix]-b[ix])/(len(ix)+lam)) for label,ix in g.indices.items() if label in good}
                    delta=q.sire.map(off).to_numpy(float)
                    if not np.isfinite(delta).all():raise ValueError("HOLD_OFFSET")
                    u=(v[keep]-p[keep])**2;w=(v[keep]-p[keep]-delta)**2
                    d=frames[int(lam)];d[block+"_base"]=u;d[block+"_alt"]=w;d[block+"_gain"]=u-w
                    d[block+"_raw_gain"]=(u-w)*qq["target_train_sd"]**2
            r={"solver":diag,"penalties":{}}
            for lam in LAM:
                d=frames[int(lam)];direct[(which,int(lam))].append(d)
                r["penalties"][str(int(lam))]=direct_summary(d,seed+yr)
            f["direct"][which]=r
        if qa["supported_positive"]<5 or tr.W.gt(0).sum()==0 or tr.W.gt(0).all():
            f["entry"]={"status":"HOLD_ENTRY_SUPPORT"}
        else:
            frames={int(l):meta.copy() for l in LAM};diag={}
            for block in ("none","early","late"):
                quot=None if block=="none" else block
                z,t,qq=baseline(model_frame(tr,"common",quot),model_frame(te,"common",quot),quot is not None,True)
                y=tr.W.gt(0).to_numpy(float);diag[block]=qq
                for lam in LAM:
                    off={label:offset(z[ix],y[ix],lam) for label,ix in g.indices.items() if label in good}
                    delta=q.sire.map(off).to_numpy(float)
                    if not np.isfinite(delta).all():raise ValueError("HOLD_OFFSET")
                    w=score_frame(q,t[keep],delta)
                    d=frames[int(lam)];d[block+"_base"]=w.base_ll;d[block+"_alt"]=w.alt_ll
                    d[block+"_gain"]=w.base_ll-w.alt_ll
                    d[block+"_base_brier"]=w.base_brier;d[block+"_alt_brier"]=w.alt_brier
            f["entry"]={"status":"OBSERVED_COMMON_SUPPORT","solver":diag,"penalties":{}}
            for lam in LAM:
                d=frames[int(lam)];ent[int(lam)].append(d)
                f["entry"]["penalties"][str(int(lam))]=entry_summary(d,seed+yr)
        out["folds"][str(yr)]=f
    for (which,lam),frames in direct.items():
        k=which+"/"+str(lam)
        if len(frames)!=3:out["direct_pooled"][k]={"status":"HOLD_ALL_FOLDS","supported_folds":len(frames)};continue
        d=pd.concat(frames,ignore_index=True)
        out["direct_pooled"][k]={"status":"OBSERVED_COMMON_SUPPORT","candidates":len(d),"groups":int(d.sire.nunique()),
                               "results":direct_summary(d,seed+1)}
    for lam,frames in ent.items():
        if len(frames)!=3:out["entry_pooled"][str(lam)]={"status":"HOLD_ALL_FOLDS","supported_folds":len(frames)};continue
        d=pd.concat(frames,ignore_index=True)
        out["entry_pooled"][str(lam)]={"status":"OBSERVED_COMMON_SUPPORT","candidates":len(d),"groups":int(d.sire.nunique()),
                                     "results":entry_summary(d,seed+2)}
    return out

def analyze(old,archive,newzip,paths):
    R={k:json.loads(v.read_text())["result"] for k,v in paths.items()}
    cap={}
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
    s,diag=pooled(add_class(s,newzip))
    x=x.merge(s[KEY+["pool","pool_class","class_shift"]],on=KEY,how="left",validate="one_to_one",indicator=True)
    if len(x)!=j["rank_agree_matches"] or not x["_merge"].eq("both").all():raise ValueError("HOLD_POOLED_JOIN")
    for full in (True,False):
        mode="full" if full else "partial80";a,k=aggregate(x,c,"pool_class",full)
        for sex in ("male","female"):
            ix=a.sex.eq(sex)
            cov=coverage(a.loc[ix],k.loc[ix])
            if cov!=R["146"]["results"]["pool_class/"+mode][sex]["coverage"] or cov!=R["157"]["results"][mode][sex]["coverage"]:
                raise ValueError("HOLD_COVERAGE_PARITY")
        if full:
            r=fit_compare(a.loc[a.sex.eq("female")&k],prof,False,SEED+20)
            prior=R["157"]["results"]["full"]["female"]["leave_one_cohort"]
            for yr,f in r["folds"].items():
                if f["qa"]!=prior["folds"][yr]["qa"]:raise ValueError("HOLD_PR157_FOLD")
                same(f["models"]["RQSC"]["penalties"]["2"]["log_loss_gain"],
                    prior["folds"][yr]["models"]["RQSC"]["penalties"]["2"]["log_loss_gain"],"PR157_GAIN")
    seq,tied=original_sequence(old,c);out={}
    for k in (3,2):
        a,qa=make_panel(seq,tied,x,c,k)
        out[str(k)]={"coverage":qa,"sex":{s:analyze_panel(a.loc[a.sex.eq(s)],prof,SEED+100*k+20*i)
                                           for i,s in enumerate(("male","female"))}}
    return {"status":"EXPERIENCE_LINEAGE_ASSESSMENT","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
            "PR143_145_146_151_157_parity":True,"results":out,
            "limits":["Archived quote clock unverified, early means first observed classified age-2–4 starts.",
            "Retrospective common realized performance, not an information set at race time.",
            "Selected continuing horses, no causal information pathway or actual breeding/genes."]}

def self_test():
    c=pd.DataFrame({"horse":["a","b"],"n":[6,6],"sex":["female","female"],"W":[1,0],"perf":[.5,.5]})
    seq=pd.DataFrame({"horse":np.repeat(["a","b"],6),"race":[str(i) for i in range(12)],"seq":list(range(1,7))*2})
    x=seq[["horse","race"]].copy();x["evaluation"]=np.arange(12,dtype=float)
    x["pool_class"]=.1;x["class_shift"]=.2;x["y"]=.5
    a,_=make_panel(seq,set(),x,c,3)
    assert len(a)==2 and np.allclose(a.assessment_late-a.assessment_early,3)
    a,_=make_panel(seq,set(),x.loc[x.race.ne("2")],c,3)
    assert a.horse.tolist()==["b"]
    a,_=make_panel(seq,{"b"},x,c,3);assert a.horse.tolist()==["a"]
    q=pd.DataFrame({"perf":np.linspace(.1,.9,100),"n":6,"bin":"6-10"})
    for block in ("early","late","common"):
        q["rank_"+block]=q.perf;q["speed_"+block]=np.sin(np.arange(100))*.01
        q["class_shift_"+block]=np.cos(np.arange(100))*.01
    q["assessment_early"]=q.perf+.1*np.sin(np.arange(100));q["assessment_late"]=q.perf
    u,v,b,p,d=ridge_assessment(q,q.iloc[:10],"common","early")
    assert len(u)==100 and len(v)==10 and d["normal_residual"]<=1e-8
    print("Original start blocks, missing-start exclusion, ambiguity and ridge oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    keys=("143","145","146","151","157")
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
