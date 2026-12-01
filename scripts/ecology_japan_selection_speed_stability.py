#!/usr/bin/env python3
"""Observed representation association with contextual speed and stability. Aggregate only."""
import argparse,hashlib,json,shutil,tempfile,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,representation,norm_name,SEED,DRAWS
from ecology_japan_archive_forward import clean_id,SOURCE_SHA
from ecology_japan_historical_speed import ZIP,CSV,date_parse,time_parse,SURF,COURSES,GOING
from ecology_japan_crosssource_quote_intake import download as download_new, MEMBER,sha

KEY=["date","course","race_no","runner"]
CTX=["year","course","surface","distance","going","age"]
NEW=["レースID","レース日付","競馬場名","レース番号","馬番","馬名","性別","馬齢","障害区分",
     "芝・ダート区分","芝・ダート区分2","距離(m)","馬場状態1","着順","タイム","単勝"]
OLD=["date","racecourse","race_number","horse_number","horse_id"]
def integer(s,lo,hi):
    v=pd.to_numeric(s,errors="coerce")
    return v.where(v.between(lo,hi)&v.mod(1).eq(0))
def fold(s):
    return int(hashlib.sha256(str(s).encode()).hexdigest()[:8],16)%5
def read_new(path,year_lo=2010,year_hi=2014):
    if sha(path)!=ZIP:raise ValueError("HOLD_ZIP_HASH")
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"source.csv"
        with zipfile.ZipFile(path) as z,z.open(MEMBER) as f,p.open("wb") as g:shutil.copyfileobj(f,g)
        if sha(p)!=CSV:raise ValueError("HOLD_CSV_HASH")
        raw=pd.read_csv(p,usecols=NEW,dtype=str,keep_default_na=False,encoding="utf-8-sig")
    if len(raw)!=1626811:raise ValueError("HOLD_SOURCE_ROWS")
    for k in raw:raw[k]=raw[k].str.strip()
    dt=date_parse(raw["レース日付"])
    raw=raw.loc[dt.dt.year.between(year_lo,year_hi)].copy();dt=dt.loc[raw.index]
    obs=raw["障害区分"];flat=obs.eq("")
    surf=raw["芝・ダート区分"].map(SURF)
    if not obs.isin(["","障害"]).all() or (flat&(raw["芝・ダート区分2"].ne("")|surf.isna())).any():
        raise ValueError("HOLD_FLAT_SCHEMA")
    s=pd.DataFrame({"date":dt,"year":dt.dt.year,"month":dt.dt.month,"course":raw["競馬場名"],
       "race_no":integer(raw["レース番号"],1,20),"runner":integer(raw["馬番"],1,30),
       "raceid":raw["レースID"],"name":norm_name(raw["馬名"]),"sex":raw["性別"],
       "age":integer(raw["馬齢"],2,30),"surface":surf,"distance":integer(raw["距離(m)"],600,3600),
       "going":raw["馬場状態1"],"rank":integer(raw["着順"],1,30),"seconds":time_parse(raw["タイム"]),
       "quote":pd.to_numeric(raw["単勝"],errors="coerce")})
    s=s.loc[flat&s.course.isin(COURSES)&s.distance.notna()&s["rank"].notna()].copy()
    qa={"classified_scope":len(s),"valid_keys":int(s[KEY].notna().all(axis=1).sum())}
    s=s.loc[s[KEY].notna().all(axis=1)&s.raceid.ne("")].copy()
    dup=s.duplicated(KEY,False);qa["ambiguous_key_rows"]=int(dup.sum())
    bad=set(s.loc[dup,"raceid"]);s=s.loc[~s.raceid.isin(bad)].copy()
    speed=s.distance/s.seconds;s["v"]=np.log(speed.where(speed.between(8,25)))
    s=s.sort_values(["raceid","rank"],kind="mergesort")
    s["badorder"]=s.groupby("raceid",sort=False).seconds.diff().lt(-.11)
    g=s.groupby("raceid",sort=False);n=g.size()
    ok=n.ge(2)&g["rank"].min().eq(1)&g["rank"].max().eq(n)&g["rank"].nunique().eq(n)&g.v.count().eq(n)&~g.badorder.any()
    ok &= g[["date","course","race_no","surface","distance","going"]].nunique(dropna=False).eq(1).all(axis=1)
    ok &= g.going.first().isin(GOING)
    qa["valid_races"]=int(ok.sum());s=s.loc[s.raceid.isin(ok.index[ok])].copy()
    qa["valid_rows"]=len(s)
    s["q"]=(-np.log(s.quote.where(np.isfinite(s.quote)&s.quote.ge(1))))
    g=s.groupby("raceid",sort=False)
    s["evaluation"]=(s.q-g.q.transform("mean")).where(g.q.transform("count").eq(g.q.transform("size")))
    qa["complete_quote_rows"]=int(s.evaluation.notna().sum())
    m={d:fold(d.strftime("%Y-%m-%d")) for d in s.date.unique()}
    s["fold"]=s.date.map(m)
    for name,keys in (("speed_primary",CTX+["month"]),("speed_no_month",CTX)):
        s[name]=np.nan
        for k in range(5):
            tr=s.loc[s.fold.ne(k)&s.age.notna()]
            a=tr.groupby(keys,observed=True).agg(mu=("v","mean"),n=("v","size"),races=("raceid","nunique"))
            a=a.loc[a.n.ge(20)&a.races.ge(5)]
            ix=s.fold.eq(k)
            b=a.mu.reindex(pd.MultiIndex.from_frame(s.loc[ix,keys])).to_numpy()
            s.loc[ix,name]=s.loc[ix,"v"].to_numpy()-b
        qa[name+"_supported_rows"]=int(s[name].notna().sum())
    return s,qa

def join_candidates(old,candidates,archive,new,age_lo=2,age_hi=4,birth_lo=2008,birth_hi=2010,year_lo=2010,year_hi=2014):
    h=old.loc[old.circuit.eq("JRA")&old.horse.isin(candidates.horse)&old.age.between(age_lo,age_hi)].copy()
    h["birth"]=h.year-h.age
    h=h.loc[h.birth.between(birth_lo,birth_hi)].copy()
    cnt=h.groupby("horse",observed=True).size()
    if not np.array_equal(candidates.horse.map(cnt).to_numpy(),candidates.n.to_numpy()):raise ValueError("HOLD_EARLY_DENOMINATOR")
    with zipfile.ZipFile(archive) as z,z.open("2010-2021.csv") as f:
        raw=pd.read_csv(f,usecols=OLD,dtype=str,keep_default_na=False)
    day=pd.to_datetime(raw.date,format="mixed",errors="coerce")
    rno=integer(raw.race_number,1,20)
    ok=day.dt.year.between(year_lo,year_hi)&rno.notna()
    raw=raw.loc[ok].copy();day=day.loc[ok];rno=rno.loc[ok]
    course=raw.racecourse.str.strip()
    q=pd.DataFrame({"horse":clean_id(raw.horse_id),"race":day.dt.strftime("%Y-%m-%d")+"|"+course+"|"+rno.astype(int).astype(str),
       "date":day,"course_key":course.replace({"Tokyo":"東京"}),"race_no":rno,"runner":integer(raw.horse_number,1,30)})
    q=q.merge(h[["horse","race"]],on=["horse","race"],how="inner",validate="many_to_one")
    if q.duplicated(["horse","race"]).any():raise ValueError("HOLD_OLD_METADATA_KEY")
    h=h.merge(q,on=["horse","race"],how="left",validate="one_to_one",sort=False)
    h=h.drop(columns="course").rename(columns={"course_key":"course"})
    qa={"old_candidate_starts":len(h),"old_candidate_horses":int(h.horse.nunique()),
        "old_complete_event_keys":int(h[KEY].notna().all(axis=1).sum())}
    h=h.loc[h[KEY].notna().all(axis=1)].copy()
    dup=h.duplicated(KEY,False);qa["old_ambiguous_key_rows"]=int(dup.sum());h=h.loc[~dup]
    keep=KEY+["name","sex","age","surface","distance","going","rank","speed_primary","speed_no_month","evaluation"]
    x=h.merge(new[keep],on=KEY,how="inner",validate="one_to_one",suffixes=("_old","_new"))
    qa["event_runner_matches"]=len(x)
    # Require exact core name/context consistency before assessing rank agreement.
    identity=(x.name_old.eq(x.name_new)&x.name_old.ne("")&x.age_old.eq(x.age_new)&
              x.surface_old.astype(str).eq(x.surface_new)&x.distance_old.eq(x.distance_new))
    # Sex formats can vary. Only explicit comparable labels enter this gate.
    sexmap={"牡":"male","牝":"female","セン":"gelding","せん":"gelding","騸":"gelding",
            "male":"male","female":"female","gelding":"gelding"}
    so=x.sex_old.map(sexmap);sn=x.sex_new.map(sexmap)
    comp=so.notna()&sn.notna();qa["comparable_sex_rows"]=int(comp.sum())
    qa["sex_disagreement_rows"]=int((comp&so.ne(sn)).sum())
    identity &= ~(comp&so.ne(sn))
    qa["identity_context_matches"]=int(identity.sum())
    x=x.loc[identity].copy()
    qa["rank_disagreement_rows"]=int(x.rank_old.ne(x.rank_new).sum())
    x=x.loc[x.rank_old.eq(x.rank_new)].copy()
    qa["rank_agree_matches"]=len(x)
    x["context_key"]=list(zip(x.course,x.surface_new,x.distance_new,x.going_new))
    qa["quote_matched_rows"]=int(x.evaluation.notna().sum())
    return x,qa

def traits(x,c,speed):
    z=x.loc[x[speed].notna()].copy()
    g=z.groupby("horse",observed=True)
    v=g.agg(matched=("y","size"),rank=("y","mean"),speed=(speed,"mean"),
            stability=(speed,"std"),contexts=("context_key","nunique"),
            evaluation=("evaluation","mean"),nq=("evaluation","count")).reset_index()
    v["rank"]=1-v["rank"];v["stability"]=-v.stability
    v=c.merge(v,on="horse",how="left",validate="one_to_one")
    return v.loc[v.matched.eq(v.n)].copy()

def panel(a,features,conditional):
    cells=[];names=features+[f"{k}_given_"+"_".join(v) for k,v in conditional]
    for (birth,b),g in a.groupby(["birth","bin"],observed=True):
        w=g.W.to_numpy(float);v=g[features].to_numpy(float)
        if len(g)<20 or w.sum()==0 or not np.isfinite(v).all() or (v.std(0)<1e-10).any():continue
        z=(v-v.mean(0))/v.std(0);cols=[z]
        ok=True
        for k,controls in conditional:
            y=z[:,features.index(k)]
            X=z[:,[features.index(j) for j in controls]]
            e=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
            if e.std()<1e-10:ok=False;break
            cols.append(((e-e.mean())/e.std())[:,None])
        if not ok:continue
        cells.append((int(birth),np.column_stack(cols),w))
    n=sum(len(z) for _,z,w in cells)
    qa={"candidates":len(a),"positive":int(a.W.gt(0).sum()),"supported_candidates":n,
        "supported_positive":sum(int((w>0).sum()) for _,z,w in cells),"supported_cells":len(cells)}
    if n<100 or len(cells)<3:return {"status":"HOLD_COMMON_SUPPORT","qa":qa}
    obs=np.zeros(len(names));entry=np.zeros(len(names));null=np.zeros((DRAWS,len(names)))
    rng=np.random.default_rng(SEED+93)
    cohort={}
    for birth,z,w in cells:
        k=len(z)/n;d=np.average(z,weights=w,axis=0);e=z[w>0].mean(0)
        obs+=k*d;entry+=k*e
        null+=k*np.array([np.average(z,weights=rng.permutation(w),axis=0) for _ in range(DRAWS)])
        cohort.setdefault(str(birth),[]).append((len(z),d))
    if not np.allclose(obs,entry+(obs-entry),atol=1e-12,rtol=0):raise ValueError("HOLD_IDENTITY")
    out={}
    for i,name in enumerate(names):
        vals=[]
        for _,z,w in cells:
            W=w.sum();Z=np.dot(w,z[:,i]);old=Z/W
            for t,ww in zip(z[w>0,i],w[w>0]):
                if W>ww:vals.append(obs[i]+len(z)/n*((Z-t*ww)/(W-ww)-old))
        h=null[:,i];o=obs[i]
        out[name]={"total":float(o),"entry":float(entry[i]),"intensity":float(o-entry[i]),
          "null_95":np.quantile(h,[.025,.975]).tolist(),"p_positive":float((1+(h>=o).sum())/(DRAWS+1)),
          "p_two_sided":float((1+(abs(h)>=abs(o)).sum())/(DRAWS+1)),
          "cohort":{k:float(sum(n*d[i] for n,d in v)/sum(n for n,d in v)) for k,v in cohort.items()},
          "zero_one_positive_range":[float(min(vals)),float(max(vals))] if vals else None,
          "zero_one_positive_finite":len(vals)}
    return {"status":"OBSERVED_CONDITIONAL_REPRESENTATION","qa":qa,"traits":out}

def analyze(archive,newzip,receipt):
    old=load(archive);hold={}
    def hook(c):hold["c"]=c
    r=representation(old,candidate_hook=hook)
    ref=json.loads(receipt.read_text())["result"]["representation"]
    if r["status"]!=ref["status"] or r["qa"]!=ref["qa"]:raise ValueError("HOLD_PARENT_PARITY")
    for k in ("male","female"):
        a=r["results"][k];b=ref["results"][k]
        if a["qa"]!=b["qa"] or not np.isclose(a["standardized_differential"],b["standardized_differential"],atol=1e-10,rtol=0):
            raise ValueError("HOLD_SELECTION_PARITY")
    c=hold["c"];new,nqa=read_new(newzip);x,jqa=join_candidates(old,c,archive,new)
    out={"status":"RESEARCH_BRIDGE","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
         "PR143_parity":True,"reference_audit":nqa,"join_audit":jqa,"results":{}}
    for mode in ("speed_primary","speed_no_month"):
        t=traits(x,c,mode);d={}
        for sex in ("male","female"):
            a=t.loc[t.sex.eq(sex)].copy()
            f=["rank","speed"];conditional=[("speed",["rank"]),("rank",["speed"])]
            d[sex]={"mean":panel(a,f,conditional),
                    "stability":panel(a.loc[a.n.ge(5)&a.contexts.ge(2)],f+["stability"],
                                      [("stability",f)]),
                    "evaluation":panel(a.loc[a.nq.eq(a.n)],f+["evaluation"],[("evaluation",f)])}
        out["results"][mode]=d
    out["limits"]=["Observed representation not true fertility or genetic response; conditional permutations not drift.",
      "Cross-source record agreement not official identity certificate; time and class/pace confounding.",
      "Speed standardization uses other date folds retrospectively; quote timing unverified; no wagering or prediction."]
    return out

def self_test():
    d=pd.DataFrame({"birth":np.repeat([2008,2009,2010],40),"bin":"3-5",
       "rank":np.tile(np.arange(40),3),"speed":np.tile(np.arange(40)**2,3),
       "W":np.tile(np.r_[np.zeros(30),np.ones(10)],3)})
    a=panel(d,["rank","speed"],[("speed",["rank"]),("rank",["speed"])])
    assert a["status"]=="OBSERVED_CONDITIONAL_REPRESENTATION" and a["traits"]["rank"]["total"]>0
    assert integer(pd.Series(["1","1.5","x"]),1,20).notna().tolist()==[True,False,False]
    print("Conditional trait and exact integer-key oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--receipt",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt,a.output)):p.error("archive/receipt/output required")
    with tempfile.TemporaryDirectory() as td:
        q=Path(td)/"source.zip";download_new(q)
        r=analyze(a.archive,q,a.receipt)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
