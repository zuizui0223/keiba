#!/usr/bin/env python3
"""Outcome-blind H3 precursor: support for strictly prior opponent exposure."""
import argparse, hashlib, json, tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load
from ecology_japan_environment_switch_speed import audit_parity, race_metadata, attach, pairs, BASE
from ecology_japan_selection_speed_stability import download_new, SOURCE_SHA, CSV

ROOT=Path(__file__).resolve().parents[1]
REF={
 "148":("parent-offspring-contextual-speed-20261201.json","563c6ac672a28f1b2817c8d2622178e26f8ee16d"),
 "153":("environment-switch-speed-20261202.json","487b9752d6c01bef12f2ca4fa5c04e70421f7eba"),
 "168":("relative-speed-offspring-20261207.json","2ee8d6be7743419272e3bee85948b4a04106a4dc")}
ERAS=((2010,2014),(2015,2017),(2018,2020))
FIXED=list(dict.fromkeys(BASE+["course","going_new","new_weather","rider"]))

def receipts():
    out={}
    for k,(name,expected) in REF.items():
        p=ROOT/"docs/evidence"/name
        b=p.read_bytes()
        if hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()!=expected:
            raise ValueError("HOLD_RECEIPT_"+k)
        out[k]=p
    return out

def stable_labels(old, horses):
    """Stable recorded parent ID/name, excluding inconsistent mappings."""
    labels={}
    for role in ("sire","dam"):
        idcol=role+"_id";namecol=role+"_name"
        q=old[["horse",idcol,namecol]].astype(str).drop_duplicates()
        a=q.loc[q.horse.isin(horses)].copy()
        n=a.groupby("horse",observed=True).size()
        a=a.loc[a.horse.isin(n.index[n.eq(1)])&a[idcol].ne("")&a[namecol].ne("")]
        names=q.loc[q[idcol].isin(a[idcol])&q[namecol].ne(""),[idcol,namecol]].drop_duplicates()
        bad=set(names.loc[names[idcol].duplicated(False),idcol])
        a=a.loc[~a[idcol].isin(bad)]
        labels[role]=a.set_index("horse")[idcol]
    return labels

def prior_scores(x):
    """Exactly three earlier eligible starts in the same surface/distance band."""
    d=x.loc[~x.duplicated(["horse","date"],False)].copy()
    d["band"]=pd.cut(d.distance_old,[999,1400,2000,3600],labels=["short","middle","long"])
    d=d.loc[d.band.notna()].sort_values(["horse","surface_old","band","date","seq"],kind="mergesort")
    g=d.groupby(["horse","surface_old","band"],observed=True,sort=False)
    days=[g.date.shift(k) for k in (1,2,3)]
    keep=(days[0]<d.date)&(days[1]<days[0])&(days[2]<days[1])&d.date.sub(days[2]).dt.days.le(365)
    for src,dest in (("relative_speed","prior_r"),("v","prior_v")):
        v=sum(g[src].shift(k) for k in (1,2,3))/3.
        d[dest]=v.where(keep)
    return d

def peer_exposure(d):
    """Inclusion-exclusion removes focal and all shared recorded parent labels."""
    d=d.copy()
    known=d.sire.notna()&d.dam.notna()
    d["sire"]=d.sire.fillna("");d["dam"]=d.dam.fillna("")
    ready=known&d.prior_r.notna()&d.prior_v.notna()
    d["_n"]=ready.astype(np.int64)
    d["_s"]=d.prior_r.where(ready,0.)
    def totals(keys):
        return d.groupby(keys,observed=True,sort=False)[["_n","_s"]].transform("sum")
    allp=totals(["race"])
    same_s=totals(["race","sire"])
    same_d=totals(["race","dam"])
    both=totals(["race","sire","dam"])
    a=allp-same_s-same_d+both
    n=a._n.to_numpy(np.int64)
    if (n<0).any() or (n>d.field.to_numpy()-1).any():raise ValueError("HOLD_PEER_DENOMINATOR")
    d["peer_count"]=n
    d["peer_coverage"]=n/(d.field-1)
    d["peer_score"]=a._s.to_numpy()/np.where(n>0,n,np.nan)
    d["known_family"]=known
    d["prior_ready"]=ready
    d["exposure_ready"]=ready&(n>=4)&d.peer_coverage.ge(.8)&np.isfinite(d.peer_score)
    return d.drop(columns=["_n","_s"])

def future_support(d):
    """Require actual original next classified start and fixed context."""
    z=d.sort_values(["horse","seq"],kind="mergesort").copy()
    g=z.groupby("horse",observed=True,sort=False)
    nxt=g[["seq","date"]+FIXED].shift(-1)
    k=nxt.seq.sub(z.seq).eq(1)&nxt.date.sub(z.date).dt.days.between(7,90)
    for c in FIXED:k &= nxt[c].eq(z[c])
    z["next_context_ready"]=k
    return z

def summarize(d):
    q=d.loc[d.exposure_ready&d.next_context_ready].sort_values(["date","seq"],kind="mergesort").drop_duplicates("horse")
    out={"eligible_matched_starts":len(d),"known_family_starts":int(d.known_family.sum()),
         "prior_ready_starts":int(d.prior_ready.sum()),"exposure_ready_starts":int(d.exposure_ready.sum()),
         "next_context_ready_starts":int(d.next_context_ready.sum()),
         "both_ready_starts":int((d.exposure_ready&d.next_context_ready).sum()),
         "selected_horses":len(q),"selected_exposure_days":int(q.date.nunique()),
         "selected_races":int(q.race.nunique()),"selected_sire_groups":int(q.sire.nunique())}
    if len(q)<100 or out["selected_exposure_days"]<30 or out["selected_sire_groups"]<20:
        return {**out,"status":"HOLD_SUPPORT"}
    sd=float(q.peer_score.std(ddof=0))
    if not np.isfinite(sd) or sd<=1e-10:return {**out,"status":"HOLD_EXPOSURE_VARIATION"}
    return {**out,"status":"SUPPORTED_EXPOSURE_ONLY","peer_score_sd":sd,
            "peer_coverage_mean":float(q.peer_coverage.mean()),
            "peer_coverage_min":float(q.peer_coverage.min()),
            "peer_count_mean":float(q.peer_count.mean())}

def analyze(archive,newzip):
    ref=receipts();r=json.loads(ref["153"].read_text())["result"]
    old=load(archive)
    s,sa=audit_parity(old,archive,newzip,ref["148"])
    s=race_metadata(s,newzip)
    x,ja=attach(old,s,archive)
    if sa!=r["source"] or ja!=r["join"] or len(pairs(x))!=r["eligible_adjacent_pairs"]:
        raise ValueError("HOLD_PR153_REPLAY")
    del s
    labels=stable_labels(old,set(x.horse))
    del old
    for k,v in labels.items():x[k]=x.horse.map(v)
    d=future_support(peer_exposure(prior_scores(x)))
    out={}
    for lo,hi in ERAS:
        z=d.loc[d.year.between(lo,hi)]
        out[f"{lo}-{hi}"]={"all":summarize(z),
                           "turf":summarize(z.loc[z.surface_old.astype(str).eq("turf")]),
                           "dirt":summarize(z.loc[z.surface_old.astype(str).eq("dirt")])}
    return {"status":"OUTCOME_BLIND_SUPPORT_AUDIT",
            "prior_replay":"PASS_PR148_PR153","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
            "original_matched_starts":len(x),"prior_scope_starts":len(d),
            "prior_scope_excluded":len(x)-len(d),"results":out,
            "limits":["No new response associations or coefficients calculated.",
                      "Prior relative-speed histories are realized performance, not opponent genetic merit.",
                      "Shared recorded parent exclusion is not proof of unrelatedness.",
                      "Selected classified-field and next-start common support; nonrandom race assignment."]}

def self_test():
    receipts()
    d=pd.DataFrame({"race":["r"]*7,"field":7,
                    "sire":["s","s","t","s","u","v",None],
                    "dam":["d","e","d","d","f","g","h"],
                    "prior_r":[1.,100.,200.,300.,4.,6.,1000.],"prior_v":1.})
    q=peer_exposure(d)
    assert q.peer_count.iloc[0]==2 and np.isclose(q.peer_score.iloc[0],5.)
    assert not q.exposure_ready.iloc[0]
    # All eligible peers, no same-parent contamination, correct 80% support.
    d=pd.DataFrame({"race":["r"]*6,"field":6,"sire":list("abcdef"),"dam":list("uvwxyz"),
                    "prior_r":np.arange(6.),"prior_v":1.})
    q=peer_exposure(d)
    assert q.exposure_ready.all() and np.isclose(q.peer_score.iloc[0],3.)
    assert np.isclose(q.peer_score.iloc[-1],2.)
    p=pd.DataFrame({"horse":["h"]*5,"surface_old":"turf","distance_old":1200,
                    "date":pd.to_datetime(["2020-01-01","2020-01-11","2020-01-21","2020-02-01","2021-02-01"]),
                    "seq":np.arange(5),"relative_speed":[1.,2.,3.,100.,5.],"v":[2.,3.,4.,200.,6.]})
    u=prior_scores(p)
    assert u.prior_r.iloc[:3].isna().all() and u.prior_r.iloc[3]==2.
    assert u.prior_v.iloc[3]==3. and np.isnan(u.prior_r.iloc[4])
    for k in FIXED:
        if k not in p:p[k]="fixed"
    p["year"]=p.date.dt.year
    q=future_support(p)
    assert q.next_context_ready.tolist()==[True,True,True,False,False]
    q=future_support(p.loc[p.seq.ne(1)])
    assert not q.next_context_ready.iloc[0]
    print("Receipt hashes, prior-only histories, shared-parent exclusion, exposure denominator and original adjacency oracles passed")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.archive or not a.output:p.error("archive/output required")
    with tempfile.TemporaryDirectory() as d:
        q=Path(d)/"source.zip";download_new(q);out=analyze(a.archive,q)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,ensure_ascii=False,allow_nan=False))

if __name__=="__main__":main()
