#!/usr/bin/env python3
"""Matched context response and observed racing offspring representation, research only."""
import argparse,hashlib,json,re,unicodedata,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_archive_forward import COLS,SOURCE_SHA,clean_id,prepare_frame
EXTRA=["weather","going","jockey_id","sire","dam"]
SEED=20261201
DRAWS=999

def stable_half(s):
    return int(hashlib.sha256(str(s).encode()).hexdigest()[:8],16)%2

def norm_name(s):
    return s.astype(str).map(lambda x:re.sub(r"\s+","",unicodedata.normalize("NFKC",x)).casefold())

def load(archive):
    with archive.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=SOURCE_SHA:raise ValueError("HOLD_SOURCE_SHA")
    with zipfile.ZipFile(archive) as z,z.open("2010-2021.csv") as f:
        raw=pd.read_csv(f,usecols=COLS+EXTRA,dtype=str,keep_default_na=False)
    old,_=prepare_frame(raw)
    if len(old)!=2092836 or old.horse.nunique()!=90962:raise ValueError("HOLD_SOURCE_PARITY")
    day=pd.to_datetime(raw.date,format="mixed",errors="coerce")
    n=pd.to_numeric(raw.race_number,errors="coerce")
    ok=day.notna()&n.between(1,20)&n.mod(1).eq(0)
    r=day.dt.strftime("%Y-%m-%d").fillna("")+"|"+raw.racecourse.str.strip()+"|"+n.where(ok,-1).astype("int16").astype(str)
    meta=pd.DataFrame({"horse":clean_id(raw.horse_id),"race":r,"weather":raw.weather.str.strip(),
      "going":raw.going.str.strip(),"rider":clean_id(raw.jockey_id),
      "age":pd.to_numeric(raw.age,errors="coerce"),"sex":raw.sex.str.strip(),
      "name":norm_name(raw.horse_name),"sire_name":norm_name(raw.sire),"dam_name":norm_name(raw.dam)})[ok]
    del raw
    for k in ("horse","race"):old[k]=old[k].astype(str)
    meta=meta.merge(old[["horse","race"]],on=["horse","race"],how="inner",validate="many_to_one")
    old=old.merge(meta,on=["horse","race"],how="left",validate="one_to_one",indicator=True,sort=False)
    if not old["_merge"].eq("both").all():raise ValueError("HOLD_METADATA_JOIN")
    old=old.drop(columns="_merge")
    j=old.loc[old.circuit.eq("JRA")]
    if len(j)!=550062 or j.horse.nunique()!=62199:raise ValueError("HOLD_JRA_PARITY")
    return old

def sequence_candidates(t,axis,strict):
    fixed=["trainer_id","surface","distance","going"]
    if axis!="course":fixed+=["course"]
    if strict:fixed += ["weather"] if axis=="rider" else ["rider"]
    fixed=list(dict.fromkeys(fixed))
    needed=["horse","day","race","y",axis]+fixed
    d=t[needed].copy()
    for c in [axis]+fixed:
        d[c]=d[c].astype(str)
    mask=d[[axis]+fixed].ne("").all(axis=1)
    d=d.loc[mask].sort_values(["horse"]+fixed+["day","race"],kind="mergesort")
    keys=["horse"]+fixed
    g=d.groupby(keys,sort=False,observed=True)
    # Vectorised four-row windows; grouping is fixed before examining any rank.
    lev=[g[axis].shift(-k) for k in range(4)]
    dates=[g.day.shift(-k) for k in range(4)]
    ys=[1-g.y.shift(-k) for k in range(4)]
    use=(lev[0].ne(lev[1])&lev[1].eq(lev[2])&lev[0].eq(lev[3]))
    use &= dates[0].lt(dates[1])&dates[1].lt(dates[2])&dates[2].lt(dates[3])
    use &= (dates[1]-dates[0]).dt.days.le(90)&(dates[3]-dates[2]).dt.days.le(90)&(dates[3]-dates[0]).dt.days.le(365)
    lo=lev[0].lt(lev[1].fillna(''));sgn=np.where(lo,1.,-1.)
    out=d.loc[use,["horse"]+fixed].copy()
    out["lo"]=np.where(lo,lev[0],lev[1])[use]
    out["hi"]=np.where(lo,lev[1],lev[0])[use]
    out["start"]=dates[0][use];out["end"]=dates[3][use]
    out["order"]=lo[use].astype(int)
    out["d1"]=(sgn*(ys[1]-ys[0]))[use];out["d2"]=(sgn*(ys[2]-ys[3]))[use]
    # For ABBA: d1=B1-A1, d2=B2-A2. BAAB: signs reverse.
    out=out.sort_values(["end","start","horse"]+fixed+["lo","hi"],kind="mergesort")
    selected=out.drop_duplicates("horse",keep="first").copy()
    return selected,fixed+["lo","hi"],{"source_rows":len(t),"complete_control_rows":len(d),"candidate_sequences":len(out),"selected_horses":len(selected)}

def context_test(t,axis,strict):
    q,keys,qa=sequence_candidates(t,axis,strict)
    qa["first_order_low_to_high"]=int(q.order.sum())
    if q.empty:return {"status":"HOLD_NO_SWITCH","qa":qa}
    q["half"]=q.horse.map(stable_half)
    train=q.loc[q.half.eq(0)].copy();test=q.loc[q.half.eq(1)].copy()
    g=train.groupby(keys,observed=True).agg(n=("d1","size"),m1=("d1","mean"),m2=("d2","mean")).reset_index()
    g=g[g.n.ge(10)]
    tr=train.merge(g,on=keys,how="inner",validate="many_to_one")
    te=test.merge(g,on=keys,how="inner",validate="many_to_one")
    qa.update(train_horses=len(train),test_horses=len(test),supported_train=len(tr),supported_test=len(te),
              supported_train_cells=len(g),supported_test_cells=int(te[keys].drop_duplicates().shape[0]))
    if len(te)<100 or qa["supported_test_cells"]<10:return {"status":"HOLD_SWITCH_SUPPORT","qa":qa}
    a=tr.d1-tr.m1;b=tr.d2-tr.m2
    if (a*a).sum()<=1e-15:return {"status":"HOLD_ZERO_TRAIN_VARIANCE","qa":qa}
    slope=float(np.clip((a*b).sum()/(a*a).sum(),0,1))
    x=(te.d1-te.m1).to_numpy();y=(te.d2-te.m2).to_numpy()
    base=y*y;personal=(y-slope*x)**2;gain=base-personal
    rng=np.random.default_rng(SEED);draw=[float(gain[rng.integers(len(gain),size=len(gain))].mean()) for _ in range(DRAWS)]
    corr=float(np.corrcoef(x,y)[0,1]) if np.std(x)>0 and np.std(y)>0 else None
    return {"status":"OBSERVED_MATCHED_SWITCH_DIAGNOSTIC","qa":qa,"train_shrink_slope":slope,
      "test_residual_correlation":corr,"baseline_mse":float(base.mean()),"individual_mse":float(personal.mean()),
      "gain":float(gain.mean()),"conditional_horse_95":np.quantile(draw,[.025,.975]).tolist()}

SEX={"牡":"male","牝":"female","male":"male","female":"female","M":"male","F":"female",
     "Male":"male","Female":"female"}
def unique_profile(t,k,cols):
    q=t[[k]+cols].drop_duplicates()
    count=q.groupby(k,observed=True).size()
    return q.loc[q[k].isin(count.index[count.eq(1)])].copy()

def representation(t, candidate_hook=None, edge_hook=None):
    d=t.copy()
    d["birth"]=d.year-d.age
    birth_ok=d.age.between(2,30)&d.age.mod(1).eq(0)
    p=unique_profile(d.loc[birth_ok&d.name.ne("")],"horse",["name","birth"])
    # Exclude names identifying multiple horse IDs.
    ambiguous=set(p.loc[p.name.duplicated(False),"name"])
    p=p.loc[~p.name.isin(ambiguous)]
    qa={"consistent_unique_name_birth_horses":len(p),"ambiguous_names":len(ambiguous),
        "sex_labels":{str(k):int(v) for k,v in d.sex.value_counts().items()}}
    edges={};invalid_parent_ids=set()
    for role in ("sire","dam"):
        pid=role+"_id";pname=role+"_name"
        d[pid]=d[pid].astype(str)
        a=d.loc[d[pid].ne("")&d[pname].ne(""),["horse",pid,pname]].drop_duplicates()
        stable=unique_profile(a,"horse",[pid,pname])
        # Compare every observed link for namespace audit, not just favorable matches.
        right=p.rename(columns={"horse":"parent","name":"parent_name","birth":"parent_birth"})
        aa=a.rename(columns={pid:"parent",pname:"recorded_parent_name"}).merge(right,on="parent",how="inner",validate="many_to_one")
        agree=aa.recorded_parent_name.eq(aa.parent_name)
        invalid_parent_ids.update(aa.loc[~agree,"parent"])
        conflicts=a.loc[~a.horse.isin(stable.horse)]
        invalid_parent_ids.update(conflicts[pid])
        q=stable.rename(columns={pid:"parent",pname:"recorded_parent_name"}).merge(right,on="parent",how="inner",validate="many_to_one")
        q=q.loc[q.recorded_parent_name.eq(q.parent_name)]
        q=q.merge(p[["horse","birth"]],on="horse",how="inner",validate="many_to_one")
        self_n=int(q.horse.eq(q.parent).sum())
        qa[role]={"observed_nonblank_child_parent_name_rows":len(a),"ambiguous_child_roles":int(conflicts.horse.nunique()),
                  "comparable_name_id_links":len(aa),"exact_agreement":int(agree.sum()),
                  "verified_link_rows":len(q),"self_links":self_n,
                  "parent_birth_not_earlier":int(q.parent_birth.ge(q.birth).sum())}
        if len(aa)<100 or agree.mean()<.99 or self_n or len(q)<100:
            return {"status":"HOLD_PARENT_NAMESPACE","qa":qa}
        edges[role]=q.loc[q.parent_birth.lt(q.birth),["horse","parent","birth","parent_birth"]].copy()
    j=d.loc[d.circuit.eq("JRA")&d.birth.between(2008,2010)&d.age.between(2,4)&birth_ok].copy()
    j["role_sex"]=j.sex.map(SEX)
    # Require all retained age-2–4 rows to have consistent explicit intact sex.
    s=j.groupby("horse",observed=True).agg(n=("y","size"),mean_rank=("y","mean"),
        sex=("role_sex","first"),sex_n=("role_sex","nunique"),sex_obs=("role_sex","count"),birth=("birth","first"),
        birth_n=("birth","nunique")).reset_index()
    qa["candidate_before_gates"]=len(s)
    s=s.loc[s.n.ge(3)&s.sex_n.eq(1)&s.sex_obs.eq(s.n)&s.birth_n.eq(1)&s.horse.isin(p.horse)&~s.horse.isin(invalid_parent_ids)].copy()
    qa["excluded_link_conflict_parent_ids"]=len(invalid_parent_ids)
    # Children observed by age 3 within complete cohort follow-up (all circuits).
    child=set(d.loc[birth_ok&d.age.between(2,3),"horse"])
    s["W"]=0
    for sex,role in (("male","sire"),("female","dam")):
        q=edges[role]
        q=q.loc[(q.birth-q.parent_birth).between(6,8)&q.horse.isin(child)]
        # all parents in fixed cohorts have child age-3 observation cutoff <=2021.
        q=q.loc[q.parent_birth.between(2008,2010)]
        count=q.groupby("parent",observed=True).horse.nunique()
        ix=s.sex.eq(sex);s.loc[ix,"W"]=s.loc[ix,"horse"].map(count).fillna(0).astype(int)
    s["perf"]=1-s.mean_rank;s["bin"]=pd.cut(s.n,[2,5,10,np.inf],labels=["3-5","6-10","11+"])
    if candidate_hook is not None: candidate_hook(s.copy())
    if edge_hook is not None: edge_hook(s.copy(), {k:v.copy() for k,v in edges.items()}, child.copy())
    out={}
    for sex in ("male","female"):
        a=s.loc[s.sex.eq(sex)].copy()
        out[sex]=selection_test(a)
    return {"status":"OBSERVED_REPRESENTATION_DIAGNOSTIC","qa":qa,"results":out}

def selection_test(a):
    qa={"candidates":len(a),"positive":int(a.W.gt(0).sum()),"observed_children_links":int(a.W.sum()),
        "by_birth":[{"birth":int(k),"candidates":len(g),"positive":int(g.W.gt(0).sum()),"child_links":int(g.W.sum())}
                    for k,g in a.groupby("birth",observed=True)]}
    cells=[]
    for _,g in a.groupby(["birth","bin"],observed=True):
        z=g.perf.to_numpy(float);w=g.W.to_numpy(float)
        if len(g)>=20 and w.sum()>0 and np.std(z)>0:
            z=(z-z.mean())/z.std();w=w/w.mean()
            cells.append((z,w))
    n=sum(len(z) for z,w in cells)
    qa.update(supported_candidates=n,supported_cells=len(cells))
    if n<100 or len(cells)<3:return {"status":"HOLD_REPRESENTATION_SUPPORT","qa":qa}
    obs=float(sum(np.dot(z,w) for z,w in cells)/n)
    rng=np.random.default_rng(SEED)
    null=np.array([sum(np.dot(z,rng.permutation(w)) for z,w in cells)/n for _ in range(DRAWS)])
    cohort=[]
    for k,g in a.groupby("birth",observed=True):
        if g.W.sum()>0:cohort.append({"birth":int(k),"raw_weighted_difference":float(np.average(g.perf,weights=g.W)-g.perf.mean())})
    return {"status":"OBSERVED_CONDITIONAL_REPRESENTATION","qa":qa,"standardized_differential":obs,
      "null_mean":float(null.mean()),"null_95":np.quantile(null,[.025,.975]).tolist(),
      "p_positive":float((1+np.sum(null>=obs))/(DRAWS+1)),
      "p_two_sided":float((1+np.sum(np.abs(null)>=abs(obs)))/(DRAWS+1)),"raw_cohort_sensitivity":cohort}

def self_test():
    rows=[]
    for i,(lev,score) in enumerate(zip(["A","B","B","A"],[.1,.7,.8,.2])):
        rows.append({"horse":"h","day":pd.Timestamp("2020-01-01")+pd.Timedelta(days=10*i),"race":str(i),
          "course":lev,"y":1-score,"trainer_id":"t","surface":"turf","distance":1200,"going":"good"})
    q,k,qa=sequence_candidates(pd.DataFrame(rows),"course",False)
    assert len(q)==1 and np.allclose(q[["d1","d2"]],.6)
    # Three starts cannot create two disjoint switches.
    assert sequence_candidates(pd.DataFrame(rows[:3]),"course",False)[0].empty
    z=pd.DataFrame({"birth":[2008]*30,"bin":["3-5"]*30,"W":np.arange(30),"perf":np.arange(30)/30})
    assert selection_test(z)["status"]=="HOLD_REPRESENTATION_SUPPORT"
    print("Opposite-order disjoint switch and representation support guards passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test();return
    if not a.archive or not a.output:p.error("archive/output required")
    old=load(a.archive);j=old.loc[old.circuit.eq("JRA")]
    result={"source_sha256":SOURCE_SHA,"status":"RESEARCH_DIAGNOSTICS","JRA_starts":len(j),
      "JRA_horses":int(j.horse.nunique()),"switch":{}}
    for axis in ("course","weather","rider"):
        result["switch"][axis]={lane:context_test(j,axis,lane=="strict") for lane in ("main","strict")}
    del j
    result["representation"]=representation(old)
    result["limits"]=["Nonrandom context assignment, relative rank not absolute speed, repeated response not causal interaction.",
      "Observed racing offspring representation not fertility or genetic fitness; permutation not genetic drift.",
      "No actual causal evolutionary response or market link; aggregate research only."]
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))

if __name__=="__main__":main()
