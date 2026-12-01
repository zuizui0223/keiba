#!/usr/bin/env python3
"""Historical race-level speed and relative separation; aggregate research only."""
import argparse, hashlib, json, shutil, tempfile, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_crosssource_quote_intake import download, MEMBER, sha

ZIP="39c429f8dcb864664029d53b046ddc75200bfb8f43bcb1381eb9f2a5288e23ed"
CSV="f3f585bf3ed7822e6a0a8d7d4bc6cb41c08c1026c17b210aaaba12e810c03f4e"
COLS=["レースID","レース日付","競馬場名","競争条件","障害区分","芝・ダート区分",
      "芝・ダート区分2","右左回り・直線区分","内・外・襷区分","距離(m)","馬場状態1",
      "着順","馬番","馬齢","タイム"]
COURSES={"札幌","函館","福島","新潟","東京","中山","中京","京都","阪神","小倉"}
SURF={"芝":"turf","ダート":"dirt","ダ":"dirt"}
GOING={"良","稍重","重","不良"}
KEY=["course","distance","surface","going","month","direction","layout","field_bin"]
METRICS=["winner","median","gap","iqr"]
PERIODS=[("primary",2001,2005,2016,2020),("early",1986,1990,1996,2000),
         ("long",1986,1990,2016,2020)]
def date_parse(s):
    t=pd.Series(pd.NaT,index=s.index,dtype="datetime64[ns]")
    for pat,fmt in [(r"\d{4}-\d{2}-\d{2}","%Y-%m-%d"),(r"\d{4}/\d{1,2}/\d{1,2}","%Y/%m/%d"),(r"\d{8}","%Y%m%d")]:
        k=s.str.fullmatch(pat);t.loc[k]=pd.to_datetime(s.loc[k],format=fmt,errors="coerce")
    return t
def time_parse(s):
    a=s.str.extract(r"^(\d{1,2}):([0-5]\d)[.:](\d{1,2})$")
    frac=pd.to_numeric(a[2],errors="coerce")/10.**a[2].str.len()
    return 60*pd.to_numeric(a[0],errors="coerce")+pd.to_numeric(a[1],errors="coerce")+frac
def counts(s):
    return {str(k):int(v) for k,v in s.value_counts().head(25).items()}
def make_races(raw):
    d=raw.copy();del raw
    for c in d:d[c]=d[c].astype(str).str.strip()
    date=date_parse(d["レース日付"])
    secs=time_parse(d["タイム"])
    rank=pd.to_numeric(d["着順"],errors="coerce")
    age=pd.to_numeric(d["馬齢"],errors="coerce")
    distance=pd.to_numeric(d["距離(m)"],errors="coerce")
    # Aggregate format/metadata audit; no horse names, IDs or raw times.
    def fmt(s):return s.str.replace(r"[A-Za-z]","A",regex=True).str.replace(r"\d","D",regex=True)
    audit={"rows":len(d),"date_patterns":counts(fmt(d["レース日付"])),
           "time_patterns":counts(fmt(d["タイム"])),"course":counts(d["競馬場名"]),
           "surface1":counts(d["芝・ダート区分"]),"surface2":counts(d["芝・ダート区分2"]),
           "obstacle":counts(d["障害区分"]),"going":counts(d["馬場状態1"]),
           "age":counts(d["馬齢"]),"parsed_dates":int(date.notna().sum())}
    if date.notna().mean()<.95:return None,audit,"HOLD_DATE_ENCODING"
    # The pinned archive uses blank or 障害 for obstacle status; mixed surfaces
    # are documented for jump courses. Validate rather than repair any flat row.
    obs=d["障害区分"];second=d["芝・ダート区分2"]
    a=d["芝・ダート区分"].map(SURF)
    audit["obstacle_surface_cells"]=[
        {"obstacle":str(k[0]),"first":str(k[1]),"second":str(k[2]),"rows":int(n)}
        for k,n in d.groupby(["障害区分","芝・ダート区分","芝・ダート区分2"],dropna=False).size().items()]
    if not obs.isin(["","障害"]).all() or not obs.eq("障害").any():
        return None,audit,"HOLD_OBSTACLE_ENCODING"
    flat=obs.eq("")
    audit["flat_rows"]=int(flat.sum())
    audit["flat_nonempty_secondary"]=int((flat&second.ne("")).sum())
    audit["flat_unknown_primary"]=int((flat&a.isna()).sum())
    audit["race_mixed_obstacle_labels"]=int((d.groupby("レースID",sort=False)["障害区分"].nunique()>1).sum())
    if audit["flat_nonempty_secondary"] or audit["flat_unknown_primary"] or audit["race_mixed_obstacle_labels"]:
        return None,audit,"HOLD_FLAT_SURFACE_SCHEMA"
    surf=a
    if not flat.any():return None,audit,"HOLD_FLAT_ENCODING"
    universe=date.dt.year.between(1986,2020)&d["競馬場名"].isin(COURSES)&flat&surf.notna()&distance.between(1000,3600)&distance.mod(1).eq(0)
    validrank=rank.ge(1)&rank.mod(1).eq(0)
    k=universe&validrank
    audit["classified_scope_rows"]=int(k.sum())
    if k.sum()==0:return None,audit,"HOLD_SCOPE"
    speed=distance/secs
    good_time=secs.notna()&speed.between(8,25)
    audit["valid_time_fraction"]=float(good_time[k].mean())
    if audit["valid_time_fraction"]<.95:return None,audit,"HOLD_TIME_ENCODING"
    x=pd.DataFrame({"race":d["レースID"],"runner":d["馬番"],"year":date.dt.year,"month":date.dt.month,
       "date":date,"course":d["競馬場名"],"surface":surf,"distance":distance,
       "going":d["馬場状態1"],"direction":d["右左回り・直線区分"],"layout":d["内・外・襷区分"],
       "raw_class":d["競争条件"],"rank":rank,"age":age,
       "seconds":secs.where(good_time),"v":np.log(speed.where(good_time))}).loc[k].copy()
    del d
    if x.race.eq("").any() or x.runner.eq("").any() or x.duplicated(["race","runner"]).any():
        return None,audit,"HOLD_RACE_RUNNER_KEYS"
    x=x.sort_values(["race","rank"],kind="mergesort")
    x["nonmonotone"]=x.groupby("race",sort=False).seconds.diff().lt(-.11)
    g=x.groupby("race",sort=False,observed=True)
    n=g.size()
    ok=n.ge(2)&g["rank"].min().eq(1)&g["rank"].max().eq(n)&g["rank"].nunique().eq(n)&g["seconds"].count().eq(n)&~g.nonmonotone.any()
    context=["year","month","date","course","surface","distance","going","direction","layout","raw_class"]
    ok &= g[context].nunique(dropna=False).eq(1).all(axis=1)
    ok &= g["going"].first().isin(GOING)
    audit["classified_races"]=len(n);audit["eligible_races"]=int(ok.sum())
    if not ok.any():return None,audit,"HOLD_RACE_SUPPORT"
    x=x.loc[x.race.isin(ok.index[ok])]
    g=x.groupby("race",sort=False,observed=True)
    z=g[context].first()
    z["field"]=g.size();z["winner"]=g.v.first();z["median"]=g.v.median()
    z["gap"]=z.winner-z["median"];z["iqr"]=g.v.quantile(.75)-g.v.quantile(.25)
    z["age3"]=g.age.min().eq(3)&g.age.max().eq(3)&g.age.count().eq(z.field)
    z["field_bin"]=pd.cut(z.field,[1,7,11,15,np.inf],labels=["2-7","8-11","12-15","16+"]).astype(str)
    z["band"]=pd.cut(z.distance,[999,1400,2000,3600],labels=["short","middle","long"]).astype(str)
    return z.reset_index(drop=True),audit,"READY"
def contrast(z,years,keys):
    name,a,b,c,d=years
    p=z.loc[z.year.between(a,b)];q=z.loc[z.year.between(c,d)]
    def summarise(t):
        g=t.groupby(keys,observed=True,sort=False)
        m=g[METRICS].mean();m["n"]=g.size();m["ny"]=g.year.nunique()
        return m.loc[m.n.ge(20)&m.ny.ge(3)]
    x=summarise(p);y=summarise(q)
    x,y=x.align(y,join="inner",axis=0)
    out={"period":[a,b,c,d],"all_races":[len(p),len(q)],"matched_contexts":len(x),
         "matched_races":[int(x.n.sum()),int(y.n.sum())]}
    if len(x)==0:return {**out,"status":"HOLD_COMMON_SUPPORT"}
    delta=y[METRICS]-x[METRICS]
    result={}
    for weight in ("equal_context","baseline_race"):
        w=np.ones(len(x)) if weight=="equal_context" else x.n.to_numpy()
        v=np.average(delta.to_numpy(),axis=0,weights=w)
        if not np.isclose(v[0],v[1]+v[2],atol=1e-12,rtol=0):raise ValueError("HOLD_IDENTITY")
        result[weight]={"log_changes":dict(zip(METRICS,v.tolist())),
           "winner_percent":float(100*np.expm1(v[0])),"median_percent":float(100*np.expm1(v[1])),
           "gap_log_percent":float(100*v[2]),"iqr_log_percent":float(100*v[3])}
    return {**out,"status":"DESCRIPTIVE","results":result}
def analyze(raw):
    z,audit,status=make_races(raw)
    out={"status":status,"source_zip_sha256":ZIP,"source_csv_sha256":CSV,"audit":audit}
    if z is None:return out
    out["status"]="DESCRIPTIVE_HISTORICAL_RACE_SPEED"
    out["results"]={}
    for name,a,b,c,d in PERIODS:
        modes=[("all",z,KEY),("class_matched",z,KEY+["raw_class"])]
        if a>=2001:modes.append(("age3",z.loc[z.age3],KEY))
        for mode,p,keys in modes:
            out["results"][name+"/"+mode]={}
            for surf in ("turf","dirt"):
                for band in ("short","middle","long"):
                    x=p.loc[p.surface.eq(surf)&p.band.eq(band)]
                    out["results"][name+"/"+mode][surf+"/"+band]=contrast(x,(name,a,b,c,d),keys)
    out["limits"]=["Realized race speed, not genetic gain or physiological maximum.",
      "No control for unobserved environmental change, cohort-age-period confounding, or selection into racing.",
      "No inferred reproductive success, market causality, or forecasts. Aggregate-only descriptive contrasts."]
    return out
def self_test():
    s=pd.Series(["1:23.4","1:23:45","83.4","1:65.0"])
    assert np.allclose(time_parse(s).iloc[:2],[83.4,83.45]) and time_parse(s).iloc[2:].isna().all()
    assert date_parse(pd.Series(["20010101","2001/1/1","2001-01-01"])).nunique()==1
    rows=[]
    for yr in list(range(2001,2006))+list(range(2016,2021)):
        for j in range(5):
            v=1. if yr<2010 else 1.02
            rows.append({"year":yr,"context":1,"winner":v+.1,"median":v,"gap":.1,"iqr":.05})
    r=contrast(pd.DataFrame(rows),PERIODS[0],["context"])
    assert r["matched_contexts"]==1 and np.isclose(r["results"]["equal_context"]["gap_log_percent"],0)
    # One mixed-surface obstacle race is excluded, not treated as a flat conflict.
    sample=[]
    for race,obs,second in [("flat","",""),("jump","障害","ダート")]:
        for runner,t in [("1","1:20.0"),("2","1:20.5")]:
            sample.append(dict(zip(COLS,[race,"20010101","東京","class",obs,"芝",second,"左","","1400","良",runner,runner,"3",t])))
    q=pd.DataFrame(sample)
    z,audit,status=make_races(q)
    assert status=="READY" and len(z)==1 and audit["flat_rows"]==2
    q.loc[0,"芝・ダート区分2"]="ダート"
    assert make_races(q)[2]=="HOLD_FLAT_SURFACE_SCHEMA"
    print("Historical time/date parsing, flat/obstacle schema and constant-relative-gap oracle passed")
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.output:p.error("--output required")
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);f=root/"source.zip";download(f)
        if sha(f)!=ZIP:raise ValueError("HOLD_ZIP_HASH")
        with zipfile.ZipFile(f) as z,z.open(MEMBER) as inp,(root/"source.csv").open("wb") as dst:
            shutil.copyfileobj(inp,dst)
        pth=root/"source.csv"
        if sha(pth)!=CSV:raise ValueError("HOLD_CSV_HASH")
        raw=pd.read_csv(pth,usecols=COLS,dtype=str,keep_default_na=False,encoding="utf-8-sig")
        if len(raw)!=1626811:raise ValueError("HOLD_ROWS")
        r=analyze(raw)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r,ensure_ascii=False,allow_nan=False))
if __name__=="__main__":main()
