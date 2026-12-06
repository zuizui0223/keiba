#!/usr/bin/env python3
"""Race-level historical percentile transport, a frozen secondary PR142 analysis."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import tempfile
import zipfile

import numpy as np
import pandas as pd
import ecology_japan_historical_speed as old

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT / "docs/evidence/historical-speed-relative-selection-20261201.json"
RECEIPT_BLOB = "52b762126b7955a5a54516ea28f094d0d766985e"
Q = (90, 50)
METRICS = ("winner", "median")
WEIGHTS = ("equal_context", "baseline_race")


def frozen_receipt():
    raw = RECEIPT.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if blob != RECEIPT_BLOB:
        raise ValueError("HOLD_RECEIPT_HASH")
    r = json.loads(raw)["result"]
    if r["source_zip_sha256"] != old.ZIP or r["source_csv_sha256"] != old.CSV:
        raise ValueError("HOLD_SOURCE_CONTRACT")
    return r


def parity(actual, expected, path="root"):
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or set(actual) != set(expected):
            raise ValueError(f"HOLD_PARITY_KEYS:{path}")
        for k in expected:
            parity(actual[k], expected[k], f"{path}/{k}")
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            raise ValueError(f"HOLD_PARITY_LENGTH:{path}")
        for i, (a, b) in enumerate(zip(actual, expected)):
            parity(a, b, f"{path}/{i}")
    elif type(expected) is float:
        if not isinstance(actual, (int, float)) or not math.isclose(actual, expected, rel_tol=0, abs_tol=1e-12):
            raise ValueError(f"HOLD_PARITY_FLOAT:{path}")
    elif actual != expected:
        raise ValueError(f"HOLD_PARITY_VALUE:{path}")


def threshold(values, q):
    """Inverse empirical CDF, exact integer order statistic (q in percent)."""
    a = np.sort(np.asarray(values, dtype=float))
    if len(a) == 0 or not np.isfinite(a).all() or not 0 < q <= 100:
        raise ValueError("HOLD_QUANTILE_INPUT")
    return float(a[(q * len(a) + 99) // 100 - 1])


def mid_cdf(values, x):
    a = np.asarray(values, dtype=float)
    if not len(a) or not np.isfinite(a).all() or not np.isfinite(x):
        raise ValueError("HOLD_CDF_INPUT")
    return float(100 * (np.count_nonzero(a < x) + .5 * np.count_nonzero(a == x)) / len(a))


def transport(a, b, q):
    early = threshold(a, q)
    late = threshold(b, q)
    ee, el = mid_cdf(a, early), mid_cdf(b, early)
    ll, le = mid_cdf(b, late), mid_cdf(a, late)
    return dict(early_threshold_early_percentile=ee,
                early_threshold_late_percentile=el,
                forward_change_pp=el-ee,
                late_threshold_late_percentile=ll,
                late_threshold_early_percentile=le,
                reverse_change_pp=le-ll,
                threshold_log_change_times100=100*(late-early))


def panels(z):
    for name, a, b, c, d in old.PERIODS:
        modes = [("all", z, old.KEY), ("class_matched", z, old.KEY+["raw_class"])]
        if a >= 2001:
            modes.append(("age3", z.loc[z.age3], old.KEY))
        for mode, df, keys in modes:
            for surf in ("turf", "dirt"):
                for band in ("short", "middle", "long"):
                    x = df.loc[df.surface.eq(surf)&df.band.eq(band)]
                    yield name+"/"+mode, surf+"/"+band, x, (name,a,b,c,d), keys


def supported_groups(df, keys):
    groups = {}
    for key, g in df.groupby(keys, observed=True, sort=False):
        if len(g) >= 20 and g.year.nunique() >= 3:
            groups[key] = g
    return groups


def compare(x, years, keys, reference):
    _, a, b, c, d = years
    early = supported_groups(x.loc[x.year.between(a,b)], keys)
    late = supported_groups(x.loc[x.year.between(c,d)], keys)
    common = [k for k in early if k in late]
    counts = [sum(len(groups[k]) for k in common) for groups in (early,late)]
    if len(common) != reference["matched_contexts"] or counts != reference["matched_races"]:
        raise ValueError("HOLD_TRANSPORT_SUPPORT")
    out = {k:reference[k] for k in ("period","all_races","matched_contexts","matched_races")}
    if not common:
        return {**out,"status":"HOLD_COMMON_SUPPORT"}
    cells = {(m,q):[] for m in METRICS for q in Q}
    n = []
    for k in common:
        p, t = early[k], late[k]
        n.append(len(p))
        for m,q in cells:
            cells[m,q].append(transport(p[m].to_numpy(),t[m].to_numpy(),q))
    out["status"]="DESCRIPTIVE_PERCENTILE_TRANSPORT"
    out["results"]={}
    for weight in WEIGHTS:
        w = np.ones(len(common)) if weight == "equal_context" else np.array(n)
        out["results"][weight]={}
        for (m,q), values in cells.items():
            result={k:float(np.average([v[k] for v in values],weights=w)) for k in values[0]}
            if not math.isclose(result["forward_change_pp"],
                                result["early_threshold_late_percentile"]-result["early_threshold_early_percentile"],
                                abs_tol=1e-10,rel_tol=0):
                raise ValueError("HOLD_FORWARD_IDENTITY")
            if not math.isclose(result["reverse_change_pp"],
                                result["late_threshold_early_percentile"]-result["late_threshold_late_percentile"],
                                abs_tol=1e-10,rel_tol=0):
                raise ValueError("HOLD_REVERSE_IDENTITY")
            out["results"][weight][f"{m}_q{q}"]=result
    return out


def analyze(z, audit, expected):
    parity(audit,expected["audit"],"audit")
    spec=list(panels(z))
    replay={}
    for panel, category, x, years, keys in spec:
        replay.setdefault(panel,{})[category]=old.contrast(x,years,keys)
    # No new distribution statistic evaluated until every historical lane replays.
    parity(replay,expected["results"],"prior_results")
    results={}
    for panel, category, x, years, keys in spec:
        results.setdefault(panel,{})[category]=compare(x,years,keys,replay[panel][category])
    return {"status":"DESCRIPTIVE_RACE_PERCENTILE_TRANSPORT",
            "prior_replay":"PASS","source_zip_sha256":old.ZIP,"source_csv_sha256":old.CSV,
            "prior_receipt_blob":RECEIPT_BLOB,"results":results,
            "limitations":["Race-winner or race-median distributions, not individual horse ranks or fitness.",
                           "Post-result secondary design; no causal arms-race or genetic inference.",
                           "No sampling interval; common support is selective and period dependent."]}


def self_test():
    frozen_receipt()
    a=np.arange(1.,21.)
    assert threshold(a,90)==18 and threshold(a,50)==10
    assert mid_cdf([1,2,2,3],2)==50
    same=transport(a,a,90)
    assert same["forward_change_pp"]==same["reverse_change_pp"]==0
    up=transport(a,a+30,90)
    assert up["early_threshold_early_percentile"]==87.5
    assert up["early_threshold_late_percentile"]==0
    assert up["forward_change_pp"]==-87.5 and up["reverse_change_pp"]==12.5
    down=transport(a,a-30,90)
    assert down["forward_change_pp"]==12.5
    assert transport(np.ones(20),np.ones(20),90)["forward_change_pp"]==0
    try:
        parity({"n":3},{"n":4})
    except ValueError:
        pass
    else:
        raise AssertionError("bad parity accepted")
    rows=[]
    # Two supported contexts with different early race counts and shifts,
    # plus an unsupported 2-year context, a 19-race context and an unmatched context.
    for ctx, ne, nl, shift, nyr in [
            ("A",20,20,30,4),("B",40,20,0,4),
            ("short_year",20,20,30,2),("short_count",19,20,30,4),
            ("no_late",20,0,30,4)]:
        for period,n in [(2001,ne),(2016,nl)]:
            for i in range(n):
                value=float(i%20+1+(shift if period==2016 else 0))
                rows.append(dict(context=ctx,year=period+i%nyr,winner=value,
                                 median=value-.1,gap=.1,iqr=.05))
    frame=pd.DataFrame(rows)
    ref=old.contrast(frame,old.PERIODS[0],["context"])
    assert ref["matched_contexts"]==2 and ref["matched_races"]==[60,40]
    z=compare(frame,old.PERIODS[0],["context"],ref)
    assert math.isclose(z["results"]["equal_context"]["winner_q90"]["forward_change_pp"],-43.75)
    assert math.isclose(z["results"]["baseline_race"]["winner_q90"]["forward_change_pp"],-87.5/3)
    assert compare(frame.loc[frame.context=="short_year"],old.PERIODS[0],["context"],
                   old.contrast(frame.loc[frame.context=="short_year"],old.PERIODS[0],["context"]))["status"]=="HOLD_COMMON_SUPPORT"
    print("Frozen receipt, order statistic, ties, bidirectional shifts, weights, support and parity tests passed")


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--output",type=Path)
    p.add_argument("--source-zip",type=Path,help="Optional authorized offline copy of the identical pinned archive")
    a=p.parse_args()
    if a.self_test:
        self_test()
        return
    if not a.output:
        p.error("--output required")
    expected=frozen_receipt()
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        zp=a.source_zip or root/"source.zip"
        if not a.source_zip:
            old.download(zp)
        if old.sha(zp)!=old.ZIP:
            raise ValueError("HOLD_ZIP_HASH")
        cp=root/"source.csv"
        with zipfile.ZipFile(zp) as z,z.open(old.MEMBER) as inp,cp.open("wb") as dst:
            shutil.copyfileobj(inp,dst)
        if old.sha(cp)!=old.CSV:
            raise ValueError("HOLD_CSV_HASH")
        raw=pd.read_csv(cp,usecols=old.COLS,dtype=str,keep_default_na=False,encoding="utf-8-sig")
        if len(raw)!=1626811:
            raise ValueError("HOLD_ROWS")
        z,audit,status=old.make_races(raw)
        del raw
        if status!="READY":
            raise ValueError(status)
        result=analyze(z,audit,expected)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))


if __name__=="__main__":
    main()
