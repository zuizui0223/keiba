#!/usr/bin/env python3
"""Outcome-blind intergenerational opponent-exposure support; not a feedback fit."""
import argparse, hashlib, json, tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load, representation
from ecology_japan_environment_switch_speed import audit_parity, race_metadata, attach, pairs
from ecology_japan_selection_speed_stability import download_new, SOURCE_SHA, CSV
from ecology_japan_prior_opponent_support import receipts as prior_receipts, stable_labels, prior_scores, peer_exposure, future_support, summarize, ERAS
from ecology_japan_parent_offspring_continuity import child_reference, parent_links, compare

ROOT=Path(__file__).resolve().parents[1]
REF={
"143":("context-directional-representation-20261201.json","d348afd599f7319601f4df0c06f1edbdf5e19ff3"),
"147":("selection-transmission-bridge-20261201.json","15db05b109be04ecffee8dc50f9e490b5de975fd"),
"169":("prior-opponent-response-support-20261208.json","c5fd2b6c01783505b3c933ab6dd6360c03a1c6f4")}

def receipts():
    out={}
    for k,(name,expected) in REF.items():
        raw=(ROOT/"docs/evidence"/name).read_bytes()
        if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()!=expected:
            raise ValueError("HOLD_RECEIPT_"+k)
        out[k]=json.loads(raw)["result"]
    return out

def close(a,b,label):
    if isinstance(b,dict):
        if not isinstance(a,dict) or set(a)!=set(b):raise ValueError("HOLD_KEYS_"+label)
        for k in b:close(a[k],b[k],label+"/"+k)
    elif isinstance(b,list):
        if len(a)!=len(b):raise ValueError("HOLD_LENGTH_"+label)
        for x,y in zip(a,b):close(x,y,label)
    elif isinstance(b,float):
        if not np.isclose(a,b,rtol=0,atol=1e-10):raise ValueError("HOLD_VALUE_"+label)
    elif a!=b:raise ValueError("HOLD_VALUE_"+label)

def parent_exposure(d,c):
    # Parent candidate age window; retain all prior-ready peer histories as defined in PR169.
    cols=["horse","birth","sex","n"]
    z=d.loc[d.exposure_ready&d.age_old.between(2,4)].merge(
        c[cols].rename(columns={"birth":"candidate_birth","sex":"candidate_sex","n":"original_n"}),
        on="horse",how="inner",validate="many_to_one")
    z=z.loc[z.year.sub(z.age_old).eq(z.candidate_birth)].copy()
    a=z.groupby("horse",observed=True).agg(exposure_starts=("peer_score","size"),
        exposure_score=("peer_score","mean"),end_year=("year","max"),
        original_n=("original_n","first"),sire=("sire","first"),
        sire_n=("sire","nunique")).reset_index()
    if a.horse.duplicated().any() or not a.sire_n.eq(1).all() or not a.exposure_starts.le(a.original_n).all():
        raise ValueError("HOLD_PARENT_EXPOSURE_DENOMINATOR")
    if not np.isfinite(a.exposure_score).all():raise ValueError("HOLD_PARENT_EXPOSURE_VALUES")
    a["own_early_start_coverage"]=a.exposure_starts/a.original_n
    return a.drop(columns=["sire_n","original_n"])

def panel(a,q,child,exposure):
    # Child reference defines eligible links; do not access child phenotype values here.
    e=q.merge(child[["horse","birth"]].rename(columns={"birth":"child_birth_ref"}),
        on="horse",how="inner",validate="many_to_one")
    if not e.birth.eq(e.child_birth_ref).all():raise ValueError("HOLD_CHILD_BIRTH")
    if e.duplicated(["parent","horse"]).any():raise ValueError("HOLD_CHILD_LINK")
    v=a.merge(exposure,on="horse",how="left",validate="one_to_one")
    v["exposure_starts"]=v.exposure_starts.fillna(0).astype(int)
    j=e.merge(v[["horse","exposure_starts","end_year"]].rename(columns={"horse":"parent"}),
        on="parent",how="left",validate="many_to_one")
    if j.exposure_starts.isna().any():raise ValueError("HOLD_PARENT_LINK")
    j["chronological"]=j.exposure_starts.gt(0)&j.end_year.le(j.birth-2)
    out={}
    for b in (2008,2009,2010):
        p=v.loc[v.birth.eq(b)].copy()
        k=j.loc[j.parent_birth.eq(b)]
        result={"candidate_parents":len(p),"original_observed_positive":int(p.W.gt(0).sum()),
                "original_child_links_all_circuits":int(p.W.sum()),
                "rank_reference_parent_count":int(k.parent.nunique()),
                "rank_reference_child_links":len(k),
                "chronology_excluded_exposed_links":int((k.exposure_starts.gt(0)&~k.chronological).sum())}
        for minimum,label in ((1,"one_exposure_diagnostic"),(3,"three_exposure_primary")):
            u=p.loc[p.exposure_starts.ge(minimum)]
            l=k.loc[k.chronological&k.exposure_starts.ge(minimum)]
            h=u.loc[u.horse.isin(l.parent)].copy()
            sd=float(h.exposure_score.std(ddof=0)) if len(h) else None
            r={"exposed_candidate_parents":len(u),"exposed_original_positive":int(u.W.gt(0).sum()),
               "represented_parents":len(h),"eligible_child_links":len(l),
               "represented_sire_groups":int(h.sire.nunique()),
               "parent_exposure_score_sd":sd,
               "mean_own_early_start_coverage":float(h.own_early_start_coverage.mean()) if len(h) else None}
            if label=="one_exposure_diagnostic":r["status"]="DIAGNOSTIC_ONLY"
            elif len(h)>=100 and len(l)>=100 and h.sire.nunique()>=20 and sd is not None and sd>1e-10:
                r["status"]="SUPPORTED_EXPOSURE_ONLY"
            else:r["status"]="HOLD_SUPPORT"
            result[label]=r
        out[str(b)]=result
    return out

def analyze(archive,newzip):
    ref=receipts();pr=prior_receipts()
    r153=json.loads(pr["153"].read_text())["result"]
    old=load(archive)
    cap={}
    p=representation(old,edge_hook=lambda c,e,ch:cap.update(c=c,e=e,ch=ch))
    prior=ref["143"]["representation"]
    close(p["qa"],prior["qa"],"PR143_QA");close(p["status"],prior["status"],"PR143_STATUS")
    for sex in ("female","male"):
        a=p["results"][sex];b=prior["results"][sex]
        for key in ("qa","status","standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            close(a[key],b[key],"PR143_"+key)
    links={sex:parent_links(cap["c"],cap["e"],cap["ch"],sex) for sex in ("female","male")}
    child,cqa=child_reference(old,3)
    r147=ref["147"]["results"]["3"]
    close(cqa,r147["child_reference"],"PR147_REFERENCE")
    for sex in links:
        close(compare(*links[sex],child),r147["sex"][sex],"PR147_CONTINUITY")
    # Reuse original H3 source/support exactly before the distinct parent question.
    s,sa=audit_parity(old,archive,newzip,pr["148"])
    s=race_metadata(s,newzip)
    x,ja=attach(old,s,archive)
    if sa!=r153["source"] or ja!=r153["join"] or len(pairs(x))!=r153["eligible_adjacent_pairs"]:
        raise ValueError("HOLD_PR153_REPLAY")
    del s
    labels=stable_labels(old,set(x.horse));del old
    for k,v in labels.items():x[k]=x.horse.map(v)
    d=future_support(peer_exposure(prior_scores(x)))
    r169=ref["169"]
    close(len(x),r169["original_matched_starts"],"PR169_ORIGINAL")
    close(len(d),r169["prior_scope_starts"],"PR169_SCOPE")
    check={}
    for lo,hi in ERAS:
        z=d.loc[d.year.between(lo,hi)]
        check[f"{lo}-{hi}"]={"all":summarize(z),
            "turf":summarize(z.loc[z.surface_old.astype(str).eq("turf")]),
            "dirt":summarize(z.loc[z.surface_old.astype(str).eq("dirt")])}
    close(check,r169["results"],"PR169_SUPPORT")
    exposure=parent_exposure(d,cap["c"])
    result={sex:panel(*links[sex],child,exposure) for sex in links}
    decisions={sex:("SUPPORTED_FOR_SEPARATE_MODEL_FREEZE" if all(
        v["three_exposure_primary"]["status"]=="SUPPORTED_EXPOSURE_ONLY" for v in out.values())
        else "HOLD_FIXED_INTERGENERATIONAL_SUPPORT") for sex,out in result.items()}
    return {"status":"OUTCOME_BLIND_PARENT_DESCENDANT_SUPPORT",
        "prior_replay":"PASS_PR143_147_148_153_169","source_sha256":SOURCE_SHA,
        "second_csv_sha256":CSV,"results":result,"decisions":decisions,
        "limits":["No new outcome effect, rank mean, or exposure-phenotype association fitted.",
        "Calendar separation is not verified conception date.",
        "Direct-parent links and observed racing children are selected, not reproductive census.",
        "PR169 next-start question remains HOLD; no genetic or reciprocal arms-race inference."]}

def self_test():
    receipts();prior_receipts()
    a=pd.DataFrame({"horse":["p","q","r"],"birth":[2008,2008,2008],"W":[2,1,0]})
    links=pd.DataFrame({"parent":["p","p","q"],"horse":["c","d","e"],
        "birth":[2014,2015,2014],"parent_birth":[2008]*3})
    ch=pd.DataFrame({"horse":["c","d","e"],"birth":[2014,2015,2014]})
    ex=pd.DataFrame({"horse":["p","q"],"exposure_starts":[3,1],"end_year":[2013,2012],
        "exposure_score":[.1,.2],"sire":["s","t"],"own_early_start_coverage":[.5,.1]})
    z=panel(a,links,ch,ex)["2008"]
    assert z["chronology_excluded_exposed_links"]==1
    assert z["three_exposure_primary"]["represented_parents"]==1
    assert z["three_exposure_primary"]["eligible_child_links"]==1
    assert z["three_exposure_primary"]["status"]=="HOLD_SUPPORT"
    assert z["one_exposure_diagnostic"]["represented_parents"]==2
    print("Frozen receipts, parent child calendar separation, exposure depth and support oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test();return
    if not a.archive or not a.output:p.error("archive/output required")
    with tempfile.TemporaryDirectory() as td:
        q=Path(td)/"source.zip";download_new(q);out=analyze(a.archive,q)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,ensure_ascii=False,allow_nan=False))
if __name__=="__main__":main()
