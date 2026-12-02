#!/usr/bin/env python3
"""Matched consecutive starts: descriptive absolute/relative speed decomposition."""
import argparse,json,tempfile,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load
from ecology_japan_selection_speed_stability import read_new,join_candidates,KEY,download_new,MEMBER,CSV,SOURCE_SHA

BASE=["trainer_id","sex_old","age_old","year","surface_old","distance_old","raw_class","field_bin"]
OUT=["absolute","field","relative","rank"]
GOING=[("良","稍重"),("良","重"),("良","不良")]
WEATHER=[("晴","雨"),("晴","曇"),("曇","雨")]

def loo_median(s):
    a=s.sort_values(["raceid","v","runner"],kind="mergesort").copy()
    g=a.groupby("raceid",sort=False,observed=True)
    n=g.v.transform("size").to_numpy(np.int64)
    i=g.cumcount().to_numpy(np.int64)
    start=np.arange(len(a))-i
    k1=(n-2)//2;k2=(n-1)//2
    v=a.v.to_numpy(float)
    a["other_median"]=(v[start+k1+(i<=k1)]+v[start+k2+(i<=k2)])/2
    a["new_field"]=n
    a["relative_speed"]=v-a.other_median
    return a

def race_metadata(s,path):
    with zipfile.ZipFile(path) as z,z.open(MEMBER) as f:
        r=pd.read_csv(f,usecols=["レースID","競争条件","天候"],dtype=str,keep_default_na=False,encoding="utf-8-sig")
    r=r.rename(columns={"レースID":"raceid","競争条件":"raw_class","天候":"new_weather"})
    r=r.apply(lambda x:x.str.strip()).drop_duplicates()
    r=r.loc[r.raceid.isin(s.raceid)]
    if r.raceid.duplicated().any():raise ValueError("HOLD_RACE_METADATA")
    a=loo_median(s).merge(r,on="raceid",how="left",validate="many_to_one",sort=False)
    if a[["raw_class","new_weather"]].isna().any().any():raise ValueError("HOLD_RACE_METADATA_JOIN")
    return a

def attach(old,s,archive):
    j=old.loc[old.circuit.eq("JRA")&old.year.between(2010,2020)].copy()
    j=j.sort_values(["horse","day","race"],kind="mergesort")
    j["seq"]=j.groupby("horse",observed=True).cumcount()
    q=j.loc[j.age.between(2,12)&j.age.mod(1).eq(0)].copy()
    n=q.groupby("horse",observed=True).size().rename("n").reset_index()
    x,qa=join_candidates(q,n,archive,s,age_lo=2,age_hi=12,birth_lo=1998,birth_hi=2018,year_lo=2010,year_hi=2020)
    keep=KEY+["v","other_median","relative_speed","new_field","raw_class","new_weather"]
    x=x.merge(s[keep],on=KEY,how="left",validate="one_to_one",indicator=True)
    if len(x)!=qa["rank_agree_matches"] or not x["_merge"].eq("both").all():raise ValueError("HOLD_MATCH_REFERENCE")
    x=x.drop(columns="_merge")
    before=len(x)
    x=x.loc[x.field.eq(x.new_field)&x.field.ge(5)].copy()
    qa.update(all_original_JRA_starts=len(j),eligible_original_starts=len(q),
              field_agree_and_min5=len(x),field_gate_excluded=before-len(x))
    valid=x.raw_class.ne("")&x.new_weather.ne("")&x.trainer_id.astype(str).ne("")&x.rider.astype(str).ne("")
    x=x.loc[valid].copy()
    x["field_bin"]=pd.cut(x.field,[4,7,11,15,np.inf],labels=["5-7","8-11","12-15","16+"]).astype(str)
    x["rank_score"]=1-x.y
    qa["valid_controls"]=len(x)
    qa["weather_labels"]={str(k):int(v) for k,v in x.new_weather.value_counts().items()}
    qa["going_labels"]={str(k):int(v) for k,v in x.going_new.value_counts().items()}
    return x,qa

def pairs(x):
    cols=list(dict.fromkeys(["horse","seq","date","course","going_new","new_weather","rider"]+BASE+["v","other_median","relative_speed","rank_score"]))
    z=x[cols].sort_values(["horse","seq"],kind="mergesort").reset_index(drop=True)
    prev=z.groupby("horse",observed=True,sort=False).shift(1)
    mask=z.seq.sub(prev.seq).eq(1)&z.date.sub(prev.date).dt.days.between(7,90)
    for k in BASE:mask &= z[k].eq(prev[k])
    a=z.loc[mask].reset_index(drop=True);b=prev.loc[mask].reset_index(drop=True)
    d=pd.DataFrame({"horse":a.horse,"date":a.date,"start":b.date,"year":a.year,"course":a.course,"surface":a.surface_old.astype(str)})
    for k in ("course","going_new","new_weather","rider"):
        d["a_"+k]=b[k].astype(str);d["b_"+k]=a[k].astype(str)
    for k,c in zip(OUT,["v","other_median","relative_speed","rank_score"]):
        d[k]=a[c].to_numpy(float)-b[c].to_numpy(float)
    if not np.allclose(d.absolute,d.field+d.relative,atol=1e-12,rtol=0):raise ValueError("HOLD_PAIR_IDENTITY")
    return d

def select(p,axis,controls):
    ok=p["a_"+axis].ne(p["b_"+axis])
    for k in controls:ok &= p["a_"+k].eq(p["b_"+k])
    return p.loc[ok].copy()

def summary(q,limits=(100,20,30)):
    n,m,days=limits
    coverage={"horses":len(q),"forward":int(q.forward.sum()),"reverse":int((~q.forward).sum()),"second_days":int(q.date.nunique())}
    if len(q)<n or min(coverage["forward"],coverage["reverse"])<m or coverage["second_days"]<days:
        return {"status":"HOLD_SUPPORT","coverage":coverage}
    mu=q.groupby("forward",observed=True)[OUT].mean()
    point=mu.mean(0)
    if not np.isclose(point.absolute,point.field+point.relative,atol=1e-12,rtol=0):raise ValueError("HOLD_SUMMARY_IDENTITY")
    return {"status":"DESCRIPTIVE_SWITCH","coverage":coverage,
        "order_balanced":{k:float(point[k]) for k in OUT},
        "order_specific":{str(k):{c:float(v) for c,v in a.items()} for k,a in mu.to_dict("index").items()},
        "unweighted":{k:float(v) for k,v in q[OUT].mean().items()}}

def compare(p,axis,labels,controls,subcourses):
    v=select(p,axis,controls)
    out={}
    for surface in ("turf","dirt"):
        t=v.loc[v.surface.eq(surface)]
        for A,B in labels:
            ok=(t["a_"+axis].eq(A)&t["b_"+axis].eq(B))|(t["a_"+axis].eq(B)&t["b_"+axis].eq(A))
            z=t.loc[ok].copy()
            z["forward"]=z["a_"+axis].eq(A)
            z[OUT]=z[OUT].mul(np.where(z.forward,1.,-1.),axis=0)
            z=z.sort_values(["date","start","horse"],kind="mergesort").drop_duplicates("horse")
            r=summary(z)
            r["eras"]={f"{lo}-{hi}":summary(z.loc[z.year.between(lo,hi)],(30,10,15)) for lo,hi in [(2010,2013),(2014,2017),(2018,2020)]}
            if subcourses:r["courses"]={str(k):summary(a,(30,10,15)) for k,a in z.groupby("course",observed=True)}
            out[f"{surface}/{A}/{B}"]=r
    return out

def audit_parity(old,archive,newzip,r148):
    ref=json.loads(r148.read_text())["result"]
    s,qa=read_new(newzip,2010,2020)
    if qa!=ref["source_audit"]:raise ValueError("HOLD_PR148_SOURCE")
    # Reconstruct original parent and child scope using unchanged prior functions.
    from ecology_japan_context_representation import representation
    from ecology_japan_parent_offspring_continuity import child_reference
    cap={}
    def hook(c):cap["c"]=c
    p=representation(old,candidate_hook=hook)
    if p["status"]!="OBSERVED_REPRESENTATION_DIAGNOSTIC":raise ValueError("HOLD_PARENT_SCOPE")
    c=cap["c"]
    px,pqa=join_candidates(old,c,archive,s)
    if pqa!=ref["parent_join"]:raise ValueError("HOLD_PR148_PARENT")
    del px
    ch,_=child_reference(old,3)
    ch=ch.loc[ch.birth.between(2014,2017)].rename(columns={"nchild":"n"}).copy()
    cx,cqa=join_candidates(old,ch,archive,s,age_lo=2,age_hi=3,birth_lo=2014,birth_hi=2017,year_lo=2016,year_hi=2020)
    if cqa!=ref["child_join"]:raise ValueError("HOLD_PR148_CHILD")
    del cx
    return s,qa

def analyze(old,archive,newzip,receipt):
    s,qa=audit_parity(old,archive,newzip,receipt)
    s=race_metadata(s,newzip)
    x,jqa=attach(old,s,archive)
    p=pairs(x)
    venues=sorted(set(p.a_course)|set(p.b_course))
    course=[(a,b) for i,a in enumerate(venues) for b in venues[i+1:]]
    r=select(p,"rider",["course","going_new","new_weather"])
    support={}
    for sf,a in r.groupby("surface",observed=True):
        # An unordered rider-pair key is internal only; publish counts, never names.
        key=[tuple(sorted(x)) for x in zip(a.a_rider,a.b_rider)]
        q=a.assign(pair=key).groupby("pair",observed=True).horse.nunique()
        support[str(sf)]={"pairs":len(a),"horses":int(a.horse.nunique()),"distinct_rider_pairs":len(q),
                          "rider_pairs_with_100_horses":int(q.ge(100).sum())}
    return {"status":"MATCHED_ENVIRONMENT_SWITCH_DIAGNOSTIC","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
            "PR148_source_and_join_parity":True,"source":qa,"join":jqa,"eligible_adjacent_pairs":len(p),
            "going":compare(p,"going_new",GOING,["course","new_weather","rider"],True),
            "weather":compare(p,"new_weather",WEATHER,["course","going_new","rider"],True),
            "course":compare(p,"course",course,["new_weather","going_new","rider"],False),
            "rider_support_only":support,
            "limits":["Observational nonrandom race assignments, class and opponent confounding.",
                      "Other-finisher median is a shared field outcome, not a causal environmental effect.",
                      "Descriptive common support, no independence p-values or neutral/genetic residual claim."]}
def self_test():
    s=pd.DataFrame({"raceid":["a"]*5+["b"]*4,"runner":list(range(5))+list(range(4)),
                    "v":[0.,1.,1.,3.,4.,0.,2.,4.,6.]})
    z=loo_median(s)
    for k,a in z.groupby("raceid"):
        for _,r in a.iterrows():
            assert np.isclose(r.other_median,np.median(a.loc[a.runner.ne(r.runner),"v"]))
    # Missing adjacent start must not be silently bridged.
    x=pd.DataFrame({"horse":"h","seq":[0,2,3],"date":pd.to_datetime(["2020-01-01","2020-01-15","2020-02-01"]),
        "year":2020,"course":"東京","going_new":["良","良","重"],"new_weather":"晴","rider":"r",
        "trainer_id":"t","sex_old":"牡","age_old":3,"surface_old":"turf","distance_old":1600,"raw_class":"c","field_bin":"8-11",
        "v":[2.,2.5,2.2],"other_median":[1.8,2.2,2.],"relative_speed":[.2,.3,.2],"rank_score":[.6,.7,.6]})
    p=pairs(x);assert len(p)==1 and np.isclose(p.absolute.iloc[0],-.3)
    q=compare(p,"going_new",[("良","重")],["course","new_weather","rider"],True)
    assert q["turf/良/重"]["coverage"]["forward"]==1
    print("Leave-one-out median, missing adjacency, additive identity and orientation oracles passed")
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for k in ("archive","receipt148","output"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt148,a.output)):p.error("required inputs missing")
    with tempfile.TemporaryDirectory() as d:
        q=Path(d)/"source.zip";download_new(q)
        r=analyze(load(a.archive),a.archive,q,a.receipt148)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False)+"\n");print(json.dumps(r,ensure_ascii=False,allow_nan=False))
if __name__=="__main__":main()
