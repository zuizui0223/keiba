#!/usr/bin/env python3
"""Retrospective aggregate-only information-source comparison; not a forecast."""
import argparse, hashlib, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_archive_forward import SOURCE_SHA, COLS, clean_id, prepare_frame
from ecology_japan_family_depth_unconstrained import (
    prepare_parents, replay, groupmask, fit, predict, same, weights, MODELS, CAL, TEST,
    MIN_PAIRS, MIN_DAYS, DRAWS, SEED
)
EXPLICIT={"win_odds","final_win_odds","win_final_odds","confirmed_win_odds",
          "tansho_odds","単勝オッズ","単勝"}
GROUPS=("first_meeting","first_both_1_to_3_starts","first_both_4_plus_starts")
SPEC={"N":MODELS["N"],"U":MODELS["U"],"NM":MODELS["N"]+("quote",),
      "UM":MODELS["U"]+("quote",),"M":("quote",)}

def header_gate(columns):
    candidates=[c for c in columns if c.strip().casefold() in EXPLICIT]
    hints=[c for c in columns if any(s in c.casefold() for s in ("odds","popularity","人気","単勝","オッズ"))]
    return {"columns":list(columns),"explicit_candidates":candidates,"other_hints":hints,
            "selected":candidates[0] if len(candidates)==1 else None}

def quote_keys(raw, col):
    day=pd.to_datetime(raw.date,format="mixed",errors="coerce")
    number=pd.to_numeric(raw.race_number,errors="coerce")
    mask=day.notna() & number.between(1,20) & number.mod(1).eq(0)
    course=raw.racecourse.astype(str).str.strip()
    key=day.dt.strftime("%Y-%m-%d").fillna("")+"|"+course+"|"+number.where(mask, -1).astype("int16").astype(str)
    q=pd.to_numeric(raw[col].astype(str).str.strip(),errors="coerce")
    q=q.where(np.isfinite(q)&q.ge(1))
    return pd.DataFrame({"horse":clean_id(raw.horse_id),"race":key,"quote_value":q})[mask]

def attach_quotes(t, raw_keys):
    keys=t[["horse","race"]].copy()
    keys=keys.astype(str)
    q=keys.merge(raw_keys,on=["horse","race"],how="left",validate="one_to_one",indicator=True,sort=False)
    if len(q)!=len(t) or not q["_merge"].eq("both").all():
        raise ValueError("HOLD_EXACT_QUOTE_JOIN")
    # Merge order is verified, not assumed.
    if not np.array_equal(q[["horse","race"]].to_numpy(),keys.to_numpy()):
        raise ValueError("HOLD_QUOTE_KEY_ORDER")
    t=t.copy()
    t["quote_value"]=q.quote_value.to_numpy()
    t["quote_complete"]=t.groupby("race",observed=True).quote_value.transform("count").eq(t.field)
    return t

def attach_pair_quote(p,t):
    z=t[["race","id","quote_value","quote_complete"]].copy()
    q=p.copy()
    for k in ("a","b"):
        v=z.rename(columns={"id":k,"quote_value":k+"_quote","quote_complete":k+"_complete"})
        q=q.merge(v,on=["race",k],how="left",validate="many_to_one",sort=False)
    if len(q)!=len(p) or not np.array_equal(q.key.to_numpy(),p.key.to_numpy()):
        raise ValueError("HOLD_PAIR_JOIN")
    if q[["a_complete","b_complete"]].isna().any().any() or not (q.a_complete==q.b_complete).all():
        raise ValueError("HOLD_QUOTE_COVERAGE")
    q["eligible"]=q.a_complete.astype(bool)
    q["quote"]=np.log(q.b_quote)-np.log(q.a_quote)
    if not np.isfinite(q.loc[q.eligible,"quote"]).all():raise ValueError("HOLD_QUOTE_FINITE")
    return q.drop(columns=["a_quote","b_quote","a_complete","b_complete"])

def components(loss):
    k0=loss["N"]-loss["U"]; kq=loss["NM"]-loss["UM"]
    q0=loss["N"]-loss["NM"]; qk=loss["U"]-loss["UM"]
    r=k0-kq
    same(r,q0-qk,"VALUE_IDENTITY")
    return {"K0":k0,"KQ":kq,"Q0":q0,"QK":qk,"R":r}

def score(z, models):
    w=weights(z); y=z.y.to_numpy(float)
    pred={k:predict(z,m) for k,m in models.items()}
    p={k:np.clip(v,1e-15,1-1e-15) for k,v in pred.items()}
    losses={"log":{k:-(y*np.log(v)+(1-y)*np.log1p(-v)) for k,v in p.items()},
            "Brier":{k:(y-v)**2 for k,v in pred.items()}}
    result={}
    for metric,L in losses.items():
        d=components(L);names=list(d)
        a=pd.DataFrame({k:w*v for k,v in d.items()})
        a["w"]=w;a["day"]=z.day.to_numpy()
        tab=a.groupby("day",observed=True)[names+["w"]].sum().to_numpy()
        rng=np.random.default_rng(SEED)
        b=tab[rng.integers(len(tab),size=(DRAWS,len(tab)))].sum(axis=1)
        result[metric]={"loss":{k:float(np.average(v,weights=w)) for k,v in L.items()},
            "gain":{k:float(np.average(v,weights=w)) for k,v in d.items()},
            "conditional_day_97_5":dict(zip(names,np.quantile(b[:,:-1]/b[:,-1,None],[.0125,.9875],axis=0).T.tolist()))}
    return result

def coverage(p):
    return {"pairs":len(p),"days":int(p.day.nunique()),"races":int(p.race.nunique()),
            "horses":int(len(np.unique(np.r_[p.a,p.b])))}

def supported(z):
    return len(z)>=MIN_PAIRS and z.day.nunique()>=MIN_DAYS

def analyze(archive,receipt):
    with archive.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=SOURCE_SHA:raise ValueError("HOLD_SOURCE_SHA")
    with zipfile.ZipFile(archive) as z,z.open("2010-2021.csv") as f:
        header=pd.read_csv(f,nrows=0).columns.tolist()
    gate=header_gate(header)
    out={"status":"HOLD_QUOTE_SCHEMA","source_sha256":SOURCE_SHA,"schema":gate,
         "interpretation":"No verified publication clock; no market causality or future prediction."}
    if gate["selected"] is None:return out
    col=gate["selected"]
    with zipfile.ZipFile(archive) as z,z.open("2010-2021.csv") as f:
        raw=pd.read_csv(f,usecols=COLS+[col],dtype=str,keep_default_na=False)
    old,_=prepare_frame(raw)
    if len(old)!=2092836 or old.horse.nunique()!=90962:raise ValueError("HOLD_SOURCE_PARITY")
    t,N,sizes=prepare_parents(old);del old
    keys=quote_keys(raw,col);del raw
    # Restrict quote keys to retained classified JRA keys before uniqueness checking.
    keys=keys.merge(t[["horse","race"]].astype(str),on=["horse","race"],how="inner",validate="many_to_one")
    t=attach_quotes(t,keys);del keys
    out["coverage"]={}
    for yr in (CAL,*TEST):
        x=t.loc[t.year.eq(yr)]
        out["coverage"][str(yr)]={"classified_starts":len(x),"complete_quote_starts":int(x.quote_complete.sum()),
          "classified_races":int(x.race.nunique()),"complete_quote_races":int(x.loc[x.quote_complete,"race"].nunique())}
    if any(v["complete_quote_races"]<30 for v in out["coverage"].values()):
        out["status"]="HOLD_QUOTE_SUPPORT";return out
    panels,qa=replay(t,N,sizes)
    prior=json.loads(receipt.read_text())["result"]
    ref=prior["calibration"]; full=panels[CAL].loc[groupmask(panels[CAL],"first_meeting")]
    same(len(full),ref["pairs"],"CALIBRATION_PARITY")
    for k in ("N","U"):
        m=fit(full,MODELS[k]); same(m["beta"],ref["fits"][k]["beta"],"PR111_BETA")
        same(m["scale"],ref["fits"][k]["scale"],"PR111_SCALE")
        for yr in TEST:
            p=panels[yr].loc[groupmask(panels[yr],"first_meeting")]
            r=prior["results"][str(yr)]["groups"]["first_meeting"]
            same(len(p),r["pairs"],"PR111_PAIRS")
            same(np.average((p.y.to_numpy()-predict(p,m))**2,weights=weights(p)),r["Brier"][k],"PR111_BRIER")
    out["PR111_parity"]=True
    joined={}
    out["pair_coverage"]={}
    for yr,p in panels.items():
        z=attach_pair_quote(p,t.loc[t.year.eq(yr)])
        joined[yr]=z
        out["pair_coverage"][str(yr)]={}
        for g in GROUPS:
            a=z.loc[groupmask(z,g)];b=a.loc[a.eligible]
            out["pair_coverage"][str(yr)][g]={"all":coverage(a),"eligible":coverage(b)}
    z=joined[CAL]; cal=z.loc[groupmask(z,"first_meeting")&z.eligible]
    if not supported(cal):
        out["status"]="HOLD_CALIBRATION_SUPPORT";return out
    models={k:fit(cal,v) for k,v in SPEC.items()}
    out["calibration"]={"year":CAL,"coverage":coverage(cal),"models":models}
    out["results"]={}
    for yr in TEST:
        p=joined[yr];res={}
        for g in GROUPS:
            q=p.loc[groupmask(p,g)&p.eligible]
            res[g]={"status":"ARCHIVED_QUOTE_ASSOCIATION" if supported(q) else "HOLD_SUPPORT",
                    "coverage":coverage(q)}
            if supported(q):res[g]["scores"]=score(q,models)
        out["results"][str(yr)]=res
    out["status"]=out["results"]["2021"]["first_meeting"]["status"]
    out["limits"]=["Explicit column label is not independent confirmation of semantics/timing.",
      "Classified finishers only, not full entry roster. Same inspected source. No true odds-derived pair probabilities.",
      "Conditional log/Brier gains are model-dependent, not identified mutual information or causal redundancy.",
      "No participant-level influence, time-series feedback, inheritance or wagering inference."]
    return out

def self_test():
    assert header_gate(["odds","popularity"])["selected"] is None
    assert header_gate(["win_odds","final_win_odds"])["selected"] is None
    assert header_gate(["win_odds"])["selected"]=="win_odds"
    t=pd.DataFrame({"horse":["a","b","c","d"],"race":["r","r","s","s"],"id":[0,1,2,3],"field":[2]*4})
    q=pd.DataFrame({"horse":["a","b","c","d"],"race":["r","r","s","s"],"quote_value":[2.,4.,3.,np.nan]})
    t=attach_quotes(t,q)
    assert t.quote_complete.tolist()==[True,True,False,False]
    p=pd.DataFrame({"race":["r","s"],"a":[0,2],"b":[1,3],"key":[1,11]})
    z=attach_pair_quote(p,t)
    assert z.eligible.tolist()==[True,False];same(z.quote.iloc[0],np.log(2),"QUOTE_SIGN")
    c=components({"N":np.array([.5,.4]),"U":np.array([.4,.2]),
        "NM":np.array([.3,.3]),"UM":np.array([.25,.1])})
    same(c["R"],[.05,0.],"ARITHMETIC")
    print("Synthetic schema ambiguity, complete-field, key, orientation, and value identity passed")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--receipt",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt,a.output)):p.error("archive/receipt/output required")
    r=analyze(a.archive,a.receipt);a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))

if __name__=="__main__":main()
