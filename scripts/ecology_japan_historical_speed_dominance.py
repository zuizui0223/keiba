#!/usr/bin/env python3
"""Fixed-support cross-era speed superiority; aggregate descriptive robustness only."""
import argparse, hashlib, json, math, shutil, tempfile, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import ecology_japan_historical_speed as old
import ecology_japan_percentile_transport as prior

ROOT=Path(__file__).resolve().parents[1]
H1=ROOT/"docs/evidence/historical-percentile-transport-20261206.json"
H1_BLOB="74e4c366af2489320ffbf0088a96a7d6902f5764"

def receipt():
    raw=H1.read_bytes()
    if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()!=H1_BLOB:
        raise ValueError("HOLD_H1_RECEIPT")
    return json.loads(raw)["result"]

def pair_counts(a,b):
    """Later strict wins, ties, total cross-pairs, exactly and without matrix allocation."""
    a=np.sort(np.asarray(a,dtype=float));b=np.asarray(b,dtype=float)
    if not len(a) or not len(b) or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("HOLD_PAIR_INPUT")
    lo=np.searchsorted(a,b,side="left");hi=np.searchsorted(a,b,side="right")
    wins=int(lo.sum());ties=int((hi-lo).sum());n=len(a)*len(b)
    if wins<0 or ties<0 or wins+ties>n:raise ValueError("HOLD_PAIR_COUNTS")
    return wins,ties,n

def prob(counts):
    w,t,n=counts
    if n<=0:return None
    return (w+.5*t)/n

def year_counts(p,t,metric,early_years,late_years):
    """Year-pair sufficient statistics for all deletions; no change of context set."""
    out=np.zeros((len(early_years),len(late_years),3),dtype=np.int64)
    for i,y in enumerate(early_years):
        a=p.loc[p.year.eq(y),metric].to_numpy()
        if not len(a):continue
        for j,k in enumerate(late_years):
            b=t.loc[t.year.eq(k),metric].to_numpy()
            if len(b):out[i,j]=pair_counts(a,b)
    direct=pair_counts(p[metric],t[metric])
    reverse=pair_counts(t[metric],p[metric])
    if tuple(out.sum((0,1)))!=direct or direct[0]+reverse[0]+direct[1]!=direct[2] or direct[1]!=reverse[1]:
        raise ValueError("HOLD_YEAR_OR_REVERSAL_IDENTITY")
    return out

def cell_statistics(arr):
    total=arr.sum((0,1));w,t,n=total
    if n<=0:raise ValueError("HOLD_EMPTY_CONTEXT")
    year_p=(arr[:,:,0]+.5*arr[:,:,1])/np.where(arr[:,:,2]>0,arr[:,:,2],np.nan)
    # Rows/columns are frozen calendar years (including years absent from this context).
    # Original occupied years >=3 in each period, so deletion cannot empty a context.
    dels=[]
    for i in range(arr.shape[0]):
        for j in range(arr.shape[1]):
            sub=total-arr[i].sum(0)-arr[:,j].sum(0)+arr[i,j]
            v=prob(sub)
            if v is None:raise ValueError("HOLD_DELETION_EMPTY")
            dels.append(v)
    return {"D":prob(total),"strict":float(w/n),"tie":float(t/n),
            "year_balanced_D":float(np.nanmean(year_p)),"deletions":dels,
            "pairs":int(n),"sign":int(np.sign(2*w+t-n))}

def contrast(x,years,keys,ref):
    _,a,b,c,d=years
    ey=list(range(a,b+1));ly=list(range(c,d+1))
    early=prior.supported_groups(x.loc[x.year.between(a,b)],keys)
    late=prior.supported_groups(x.loc[x.year.between(c,d)],keys)
    common=[k for k in early if k in late]
    counts=[sum(len(g[k]) for k in common) for g in (early,late)]
    if len(common)!=ref["matched_contexts"] or counts!=ref["matched_races"]:
        raise ValueError("HOLD_COMMON_SUPPORT_PARITY")
    out={k:ref[k] for k in ("period","all_races","matched_contexts","matched_races")}
    if not common:return {**out,"status":"HOLD_COMMON_SUPPORT"}
    w0=np.array([len(early[k]) for k in common],dtype=float)
    out.update(status="DESCRIPTIVE_PAIR_SUPERIORITY",results={})
    for metric in ("winner","median"):
        cells=[cell_statistics(year_counts(early[k],late[k],metric,ey,ly)) for k in common]
        signs=[q["sign"] for q in cells]
        q={"cross_period_pairs":sum(v["pairs"] for v in cells),
           "context_direction_counts":{"positive":signs.count(1),"equal":signs.count(0),"negative":signs.count(-1)},
           "weights":{}}
        for name,w in (("equal_context",np.ones(len(cells))),("baseline_race",w0)):
            v={k:float(np.average([t[k] for t in cells],weights=w))
               for k in ("D","strict","tie","year_balanced_D")}
            if not math.isclose(v["D"],v["strict"]+.5*v["tie"],abs_tol=1e-12,rel_tol=0):
                raise ValueError("HOLD_WIN_TIE_IDENTITY")
            dv=np.average(np.asarray([t["deletions"] for t in cells]),axis=0,weights=w)
            v["paired_year_deletion"]={"n":len(dv),"minimum":float(dv.min()),"maximum":float(dv.max()),
                "above_half":int((dv>.5).sum()),"equal_half":int((dv==.5).sum()),
                "below_half":int((dv<.5).sum()),"values":dv.tolist(),
                "order":[[y,k] for y in ey for k in ly]}
            q["weights"][name]=v
        out["results"][metric]=q
    return out

def analyze(z,audit):
    expected=receipt()
    replay=prior.analyze(z,audit,prior.frozen_receipt())
    prior.parity(replay,expected,"PR167")
    out={}
    for panel,cat,x,years,keys in prior.panels(z):
        out.setdefault(panel,{})[cat]=contrast(x,years,keys,replay["results"][panel][cat])
    return {"status":"DESCRIPTIVE_THRESHOLD_FREE_BENCHMARK",
        "prior_replay":"PASS_PR142_PR167","source_zip_sha256":old.ZIP,
        "source_csv_sha256":old.CSV,"h1_receipt_blob":H1_BLOB,"results":out,
        "limits":["Cross-period matched race pairs, not independent observations or horse winning probabilities.",
                  "Calendar deletion ranges are descriptive sensitivities, not sampling intervals.",
                  "Secondary same-source result; no evolutionary, causal, or reciprocal-response identification."]}

def self_test():
    receipt();prior.frozen_receipt()
    assert pair_counts([1,2,2],[2,3])==(4,2,6)
    assert prob(pair_counts([1,2,2],[2,3]))==5/6
    assert prob(pair_counts([1,2,2],[1,2,2]))==.5
    assert prob(pair_counts([3,3],[2,2]))==0.
    assert prob(pair_counts([1,1],[2,2]))==1.
    # With unequal year counts, race weighting and occupied-year weighting differ.
    p=pd.DataFrame({"year":[1,1,1,2,3],"v":[1,1,1,3,3]})
    t=pd.DataFrame({"year":[6,7,8],"v":[2,2,2]})
    arr=year_counts(p,t,"v",range(1,6),range(6,11))
    s=cell_statistics(arr)
    assert math.isclose(s["D"],.6) and math.isclose(s["year_balanced_D"],1/3)
    assert len(s["deletions"])==25 and min(s["deletions"])==0.
    assert math.isclose(max(s["deletions"]),.75)
    # Ensure original context weighting is used even after deletion.
    rows=[]
    for ctx,n,shift in (("A",20,10),("B",40,-10)):
        for base in (2001,2016):
            for i in range(n):
                v=(shift if base==2016 else 0)+i%3
                rows.append({"context":ctx,"year":base+i%5,"winner":v,"median":v-.1,
                             "gap":.1,"iqr":.05})
    df=pd.DataFrame(rows);years=old.PERIODS[0]
    result=contrast(df,years,["context"],old.contrast(df,years,["context"]))
    w=result["results"]["winner"]["weights"]
    assert math.isclose(w["equal_context"]["D"],.5)
    assert math.isclose(w["baseline_race"]["D"],1/3)
    assert all(math.isclose(v,1/3) for v in w["baseline_race"]["paired_year_deletion"]["values"])
    print("Pair-count ties, symmetry, year balance, fixed-context deletion and original weights oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--output",type=Path);p.add_argument("--source-zip",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.output:p.error("output required")
    with tempfile.TemporaryDirectory() as td:
        root=Path(td);zp=a.source_zip or root/"source.zip"
        if not a.source_zip:old.download(zp)
        if old.sha(zp)!=old.ZIP:raise ValueError("HOLD_ZIP_HASH")
        cp=root/"source.csv"
        with zipfile.ZipFile(zp) as z,z.open(old.MEMBER) as inp,cp.open("wb") as dst:shutil.copyfileobj(inp,dst)
        if old.sha(cp)!=old.CSV:raise ValueError("HOLD_CSV_HASH")
        raw=pd.read_csv(cp,usecols=old.COLS,dtype=str,keep_default_na=False,encoding="utf-8-sig")
        if len(raw)!=1626811:raise ValueError("HOLD_ROWS")
        z,audit,status=old.make_races(raw);del raw
        if status!="READY":raise ValueError(status)
        result=analyze(z,audit)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    # Print the same full aggregate compactly for connector inspection.
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))

if __name__=="__main__":main()
