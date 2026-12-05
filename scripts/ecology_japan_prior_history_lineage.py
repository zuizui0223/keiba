#!/usr/bin/env python3
"""Prior observed history versus recorded sire-group association with assessment."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix,hstack,vstack
from ecology_japan_context_representation import load,representation,SEED
from ecology_japan_selection_speed_stability import read_new,join_candidates,KEY,download_new,SOURCE_SHA,CSV
from ecology_japan_selection_coverage import aggregate,coverage,pooled,add_class
from ecology_japan_neutral_transmission import profiles
from ecology_japan_experience_lineage_assessment import original_sequence,make_panel,analyze_panel,cluster_ci
from ecology_japan_context_entry_intensity import encode
from ecology_japan_context_speed_transfer import fit
from ecology_japan_lineage_placement import same

TERMS=[(("course","surface","distance"),5.),(("age","surface"),10.),(("month","surface"),10.),
 (("going","surface"),10.),(("class_label","surface"),10.),(("class_label","distbin"),10.),
 (("trainer_id",),10.),(("rider",),10.)]
P=["mean_rank","last_rank","mean_rel","last_rel"]
Q=["mean_q","last_q"]
LAM=(2.,10.)
YEARS=(2008,2009,2010)
MODES={"C":(False,False),"CP":(True,False),"CQ":(False,True),"CPQ":(True,True)}

def build_rows(seq,x,a,k):
    z=seq.loc[seq.horse.isin(a.horse)&seq.seq.le(2*k)].merge(
        x[["horse","race","date","course","surface_new","distance_new","age_new","going_new",
           "class_label","trainer_id","rider","y","evaluation","relative_v"]],
        on=["horse","race"],how="left",validate="one_to_one",indicator=True)
    if not z["_merge"].eq("both").all() or not z.groupby("horse",observed=True).size().eq(2*k).all():
        raise ValueError("HOLD_SEQUENCE_JOIN")
    z=z.drop(columns="_merge").sort_values(["horse","seq"],kind="mergesort")
    z["date"]=pd.to_datetime(z.date)
    if z.date.isna().any() or z.groupby("horse",observed=True).date.diff().dropna().le(pd.Timedelta(0)).any():
        raise ValueError("HOLD_DATE_ORDER")
    if not np.isfinite(z[["y","evaluation","relative_v"]].to_numpy(float)).all():raise ValueError("HOLD_HISTORY")
    z["rank_value"]=1-z.y
    z["rel"]=100*z.relative_v
    past=z.loc[z.seq.le(k)].copy()
    history=past.groupby("horse",observed=True).agg(mean_rank=("rank_value","mean"),last_rank=("rank_value","last"),
      mean_rel=("rel","mean"),last_rel=("rel","last"),mean_q=("evaluation","mean"),last_q=("evaluation","last"),
      last_date=("date","max"),past_count=("seq","size")).reset_index()
    if not history.past_count.eq(k).all():raise ValueError("HOLD_PAST_DEPTH")
    frames={}
    for stage,num in (("early",1),("late",k+1)):
        d=z.loc[z.seq.eq(num)].copy()
        if len(d)!=len(a) or d.horse.duplicated().any():raise ValueError("HOLD_TARGET_ROWS")
        d=d.merge(a[["horse","birth","sex"]],on="horse",how="inner",validate="one_to_one")
        if stage=="late":
            d=d.merge(history,on="horse",how="inner",validate="one_to_one")
            if len(d)!=len(a) or not d.last_date.lt(d.date).all():raise ValueError("HOLD_FUTURE_HISTORY")
        d=d.rename(columns={"surface_new":"surface","distance_new":"distance","age_new":"age","going_new":"going"})
        d["month"]=d.date.dt.month.astype(str)
        d["distbin"]=(d.distance//400).astype(int).astype(str)
        for c in {v for cols,_ in TERMS for v in cols}:
            d[c]=d[c].astype("string").fillna("__missing__").astype(str).replace("","__missing__")
        frames[stage]=d.sort_values("horse",kind="mergesort").reset_index(drop=True)
    if not frames["early"].horse.equals(frames["late"].horse):raise ValueError("HOLD_STAGE_SUPPORT")
    return frames

def features(d,p,q):
    cols=[]
    if p:
        a=d[P].to_numpy(float);cols.extend([a,a*a,(a[:,0]*a[:,2])[:,None]])
    if q:
        a=d[Q].to_numpy(float);cols.extend([a,a*a])
    if not cols:return np.empty((len(d),0))
    x=np.column_stack(cols)
    if not np.isfinite(x).all():raise ValueError("HOLD_NONFINITE_HISTORY")
    return x

def solve(tr,te,p,q):
    X,T,pen=encode(tr,te,TERMS)
    a,b=features(tr,p,q),features(te,p,q)
    if a.shape[1]:
        mu=a.mean(0);sd=a.std(0);sd=np.where(sd>1e-10,sd,1.)
        X=hstack([X,csr_matrix((a-mu)/sd)],format="csr")
        T=hstack([T,csr_matrix((b-mu)/sd)],format="csr")
        pen=np.r_[pen,np.full(a.shape[1],2.)]
    y=tr.evaluation.to_numpy(float);v=te.evaluation.to_numpy(float)
    mu=float(y.mean());sd=float(y.std())
    if sd<=1e-10 or not np.isfinite(sd):raise ValueError("HOLD_ASSESSMENT_SD")
    y=(y-mu)/sd;v=(v-mu)/sd
    pred,qa=fit(X,vstack([X,T],format="csr"),pen,y)
    return y,v,pred[:len(tr)],pred[len(tr):],{"target_train_sd":sd,"target_train_mean":mu,"ridge":qa}

def summarize(d,seed):
    out={}
    for name in ("early_C","late_C","late_CP","late_CQ","late_CPQ"):
        b=float(d[name+"_base"].mean());a=float(d[name+"_alt"].mean())
        out[name]={"base_mse":b,"group_mse":a,"group_gain":b-a,
                   "relative_mse_reduction":(b-a)/b,"raw_group_gain":float(d[name+"_raw_gain"].mean()),
                   "conditional_cluster_95":cluster_ci(d,name+"_gain",seed)}
    contrasts={}
    for mode in ("CP","CQ","CPQ"):
        for label,col in ((mode+"_group_attenuation","gain"),(mode+"_baseline_improvement","base")):
            z=d.assign(contrast=d["late_C_"+col]-d["late_"+mode+"_"+col])
            contrasts[label]={"mean":float(z.contrast.mean()),"conditional_cluster_95":cluster_ci(z,"contrast",seed)}
    for mode in ("C","CP","CQ","CPQ"):
        z=d.assign(contrast=d.early_C_gain-d["late_"+mode+"_gain"])
        contrasts["early_minus_late_"+mode]={"mean":float(z.contrast.mean()),"conditional_cluster_95":cluster_ci(z,"contrast",seed)}
    return {"metrics":out,"contrasts":contrasts}

def evaluate(frames,prof,prior,seed):
    a=frames["early"].copy();l=frames["late"].copy()
    for d in (a,l):
        for key in ("sire","dam"):
            d[key]=d.horse.map(prof[key])
            if d[key].isna().any():raise ValueError("HOLD_PROFILE")
    if not a.horse.equals(l.horse):raise ValueError("HOLD_PAIR_KEY")
    out={"candidates":len(a),"folds":{},"pooled":{}};parts={int(v):[] for v in LAM}
    for yr in YEARS:
        train=a.birth.ne(yr);test=a.birth.eq(yr)
        tr=a.loc[train].reset_index(drop=True);te=a.loc[test].reset_index(drop=True)
        tl=l.loc[train].reset_index(drop=True);el=l.loc[test].reset_index(drop=True)
        if not tr.horse.equals(tl.horse) or not te.horse.equals(el.horse) or set(tr.horse)&set(te.horse):
            raise ValueError("HOLD_COHORT_KEY")
        g=tr.groupby("sire",sort=True,observed=True)
        n=g.agg(n=("horse","size"),births=("birth","nunique"))
        good=set(n.index[n.n.ge(10)&n.births.eq(2)])
        keep=te.sire.isin(good).to_numpy();q=te.loc[keep].reset_index(drop=True)
        qa={"train":len(tr),"test":len(te),"supported":len(q),"groups":int(q.sire.nunique())}
        if any(qa[key]!=prior["folds"][str(yr)]["qa"][key] for key in qa):
            raise ValueError("HOLD_PR158_FOLD_SUPPORT")
        if len(q)<100 or qa["groups"]<10:
            out["folds"][str(yr)]={"status":"HOLD_FOLD_SUPPORT","qa":qa};continue
        mats={int(v):q[["sire","dam","birth"]].copy() for v in LAM};diag={}
        for stage,mode in [("early","C")]+[("late",m) for m in MODES]:
            p,qq=MODES[mode];u,v,b,t,d=solve(tr if stage=="early" else tl,te if stage=="early" else el,p,qq)
            name=stage+"_"+mode;diag[name]=d
            for lam in LAM:
                off={key:float(np.sum(u[ix]-b[ix])/(len(ix)+lam)) for key,ix in g.indices.items() if key in good}
                delta=q.sire.map(off).to_numpy(float)
                if not np.isfinite(delta).all():raise ValueError("HOLD_OFFSET")
                base=(v[keep]-t[keep])**2;alt=(v[keep]-t[keep]-delta)**2
                z=mats[int(lam)];z[name+"_base"]=base;z[name+"_alt"]=alt
                z[name+"_gain"]=base-alt;z[name+"_raw_gain"]=(base-alt)*d["target_train_sd"]**2
        f={"status":"OBSERVED_PRIOR_RECORD_DIAGNOSTIC","qa":qa,"solver":diag,"penalties":{}}
        for lam in LAM:
            d=mats[int(lam)];parts[int(lam)].append(d);f["penalties"][str(int(lam))]=summarize(d,seed+yr)
        out["folds"][str(yr)]=f
    for lam,fs in parts.items():
        if len(fs)!=3:out["pooled"][str(lam)]={"status":"HOLD_ALL_FOLDS","supported_folds":len(fs)};continue
        d=pd.concat(fs,ignore_index=True);out["pooled"][str(lam)]={"status":"OBSERVED_PRIOR_RECORD_DIAGNOSTIC",
            "candidates":len(d),"groups":int(d.sire.nunique()),"results":summarize(d,seed+1)}
    return out

def check_prior(a,b):
    if a["coverage"]!=b["coverage"]:raise ValueError("HOLD_PR158_CANDIDATES")
    for key in ("direct_pooled","entry_pooled"):
        for name,r in a[key].items():
            q=b[key][name]
            if r["status"]!=q["status"]:raise ValueError("HOLD_PR158_STATUS")
            if "results" not in r:continue
            if r["candidates"]!=q["candidates"] or r["groups"]!=q["groups"]:raise ValueError("HOLD_PR158_SUPPORT")
            if key=="direct_pooled":
                for stage in ("early","late"):same(r["results"][stage]["gain"],q["results"][stage]["gain"],"PR158_ASSESSMENT")
                same(r["results"]["early_minus_late"]["mean"],q["results"]["early_minus_late"]["mean"],"PR158_CONTRAST")
            else:
                for stage in ("none","early","late"):same(r["results"][stage]["gain"],q["results"][stage]["gain"],"PR158_ENTRY")
                same(r["results"]["late_minus_early_group_gain"]["mean"],q["results"]["late_minus_early_group_gain"]["mean"],"PR158_ENTRY_CONTRAST")

def analyze(old,archive,newzip,paths):
    R={k:json.loads(p.read_text())["result"] for k,p in paths.items()};cap={}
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
    s["relative_v"]=s.v-s.groupby("raceid",observed=True).v.transform("median")
    s["class_label"]=s["class"]
    x=x.merge(s[KEY+["pool","pool_class","class_shift","relative_v","class_label"]],on=KEY,how="left",validate="one_to_one",indicator=True)
    if len(x)!=j["rank_agree_matches"] or not x["_merge"].eq("both").all():raise ValueError("HOLD_POOLED_JOIN")
    for full in (True,False):
        mode="full" if full else "partial80";a,k=aggregate(x,c,"pool_class",full)
        for sex in ("male","female"):
            ix=a.sex.eq(sex)
            if coverage(a.loc[ix],k.loc[ix])!=R["146"]["results"]["pool_class/"+mode][sex]["coverage"]:
                raise ValueError("HOLD_PR146_COVERAGE")
    seq,tied=original_sequence(old,c);out={}
    for k in (3,2):
        a,qa=make_panel(seq,tied,x,c,k);ref=R["158"]["results"][str(k)]
        if qa!=ref["coverage"]:raise ValueError("HOLD_PR158_COVERAGE")
        out[str(k)]={"coverage":qa,"sex":{}}
        for i,sex in enumerate(("male","female")):
            q=a.loc[a.sex.eq(sex)];b=ref["sex"][sex]
            check_prior(analyze_panel(q,prof,SEED+100*k+20*i),b)
            frames=build_rows(seq,x,q,k)
            out[str(k)]["sex"][sex]=evaluate(frames,prof,b,SEED+5000+100*k+20*i)
    return {"status":"PRIOR_RECORD_LINEAGE_SUBSTITUTION","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
        "PR143_145_146_151_158_parity":True,"results":out,
        "limits":["Retrospective matched continuing horses; no verified assessment clock or lifetime debut.",
        "Strictly prior individual history features but nonchronological cohort training; no actual forecasts.",
        "Model-loss contrasts not causal cue use, genetic effects, or breeding mechanisms."]}

def self_test():
    a=pd.DataFrame({"horse":["a","b","c","d"],"course":["x"]*4,"surface":["turf"]*4,"distance":[1600]*4,
       "age":["2"]*4,"month":["7"]*4,"going":["good"]*4,"class_label":["new"]*4,"distbin":["4"]*4,
       "trainer_id":["t","t","u","u"],"rider":["r","s","r","s"],"evaluation":[.1,.4,.2,.5]})
    for i,k in enumerate(P+Q):a[k]=np.arange(4)*.1+i
    for p,q in MODES.values():
        u,v,b,t,qa=solve(a,a,p,q)
        assert len(u)==len(v)==len(b)==len(t)==4 and np.allclose(b,t) and qa["ridge"]["residual"]<=1e-6
    # Real row path and strictly prior date check, no current outcome in history.
    c=pd.DataFrame({"horse":["a"],"birth":[2008],"sex":["female"]})
    seq=pd.DataFrame({"horse":["a"]*6,"race":[str(i) for i in range(6)],"seq":range(1,7)})
    x=pd.DataFrame({"horse":["a"]*6,"race":[str(i) for i in range(6)],"date":pd.date_range("2010-07-01",periods=6),
       "course":"x","surface_new":"turf","distance_new":1600,"age_new":2,"going_new":"good",
       "class_label":"new","trainer_id":"t","rider":"r","y":[.1,.2,.3,.9,.8,.7],
       "evaluation":[0.,1.,2.,99.,98.,97.],"relative_v":[.01,.02,.03,.9,.8,.7]})
    # Reproduce actual archive categorical dtypes and missing labels.
    x["trainer_id"]=pd.Categorical(["t","t","t",None,"t","t"])
    x["rider"]=pd.Categorical(["r","r","r","","r","r"])
    f=build_rows(seq,x,c,3)
    assert f["late"].trainer_id.iloc[0]=="__missing__"
    assert f["late"].rider.iloc[0]=="__missing__"
    assert f["early"].trainer_id.iloc[0]=="t"
    assert np.isclose(f["late"].mean_rank.iloc[0],.8) and np.isclose(f["late"].mean_rel.iloc[0],2.)
    assert f["late"].last_q.iloc[0]==2. and f["late"].evaluation.iloc[0]==99.
    assert "mean_q" not in f["early"]
    print("Sparse context/history ridge and strictly prior sequence oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    keys=("143","145","146","151","158")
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
