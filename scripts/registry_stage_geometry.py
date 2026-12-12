#!/usr/bin/env python3
"""Private provider-side registry stage geometry; only scalar aggregates leave analysis."""
import argparse
import hashlib
import itertools
import json
import math
import os
from collections import Counter, defaultdict
from pathlib import Path

import validate_registry_stages as reg

ROOT = reg.ROOT
PRIOR = ROOT / "docs/evidence/lineage-entry-assessment-20261202.json"
PRIOR_BLOB = "a136fbb3fdc42cd8f26286c29eb0df31c141d9bb"
TARGETS = (100, 50, 20)
ROLES = ("sire", "dam", "combined")
EPS = 1e-10


def require(ok, message):
    reg.require(ok, message)


def near(x, y, message):
    require(math.isclose(x, y, rel_tol=0, abs_tol=EPS), message)


def sq(v):
    return math.fsum(x*x for x in v.values())


def subtract(x, y):
    return {k: x.get(k, 0.) - y.get(k, 0.) for k in x.keys() | y.keys()}


def base_cells(a):
    cells = defaultdict(list)
    for i, r in enumerate(a):
        cells[(r["birth"], r["effort"])].append(i)
    return [cells[k] for k in sorted(cells)]


def rank_blocks(a, base, target):
    # Exact average-tie percentile rule. W receipt parity is mandatory because
    # the original pandas floating-point bin boundary can differ in exact ties.
    out = []
    for cell in base:
        ix = sorted(cell, key=lambda i: a[i]["perf"])
        n = len(ix)
        b = (n + target - 1) // target
        blocks = defaultdict(list)
        lo = 0
        while lo < n:
            hi = lo+1
            while hi < n and a[ix[lo]]["perf"] == a[ix[hi]]["perf"]:
                hi += 1
            k = min(b-1, b*(lo+1+hi)//(2*n))
            blocks[k].extend(ix[lo:hi])
            lo = hi
        out.extend(blocks[k] for k in sorted(blocks))
    return out


def partitions(a):
    base = base_cells(a)
    return base, {"base": base, **{f"rank{t}": rank_blocks(a, base, t) for t in TARGETS}}


def support(e, part):
    mov = [s for s in part if 0 < sum(e[i] for i in s) < len(s)]
    return {"strata": len(part), "movable_strata": len(mov),
            "movable_candidates": sum(map(len, mov)),
            "movable_positives": sum(e[i] for s in mov for i in s)}


def geometry(a, e, base, part, role):
    M = sum(e)
    require(M > 0 and len(e) == len(a), "ZERO_ENTRY")
    require(sorted(i for s in part for i in s) == list(range(len(a))), "PARTITION")
    roles = ("sire", "dam") if role == "combined" else (role,)
    r = [0.] * len(a)
    mu = [0.] * len(a)
    for cell in base:
        m = sum(e[i] for i in cell)
        for i in cell:
            r[i] = m/len(cell)/M
    for cell in part:
        m = sum(e[i] for i in cell)
        for i in cell:
            mu[i] = m/len(cell)/M
    g, v = defaultdict(float), defaultdict(float)
    terms = []
    for rr in roles:
        for i, row in enumerate(a):
            k = (rr, row[rr])
            g[k] += e[i]/M-r[i]
            v[k] += mu[i]-r[i]
        for cell in part:
            n = len(cell)
            m = sum(e[i] for i in cell)
            if n <= 1 or m in (0, n):
                continue
            c = Counter(a[i][rr] for i in cell)
            terms.append(m*(n-m)/(n-1)/M**2 *
                         math.fsum((x/n)*(1-x/n) for x in c.values()))
    V = math.fsum(terms)
    G, B = sq(g), sq(v)
    residual = subtract(g, v)
    return {"G": G, "B": B, "V": V, "expected": B+V,
            "ratio": G/(B+V) if B+V > 1e-15 else None,
            "T": sq(residual), "support": support(e, part)}, dict(g), residual


def vector_change(x, y):
    delta = subtract(y, x)
    cross = 2*math.fsum(x.get(k, 0.)*v for k, v in delta.items())
    D = sq(delta)
    near(sq(y), sq(x)+cross+D, "VECTOR_CHANGE")
    return {"before": sq(x), "after": sq(y), "aligned_cross": cross,
            "change_squared": D}


def check_w(a, base, parts, prior):
    e = [int(r["W"] > 0) for r in a]
    require(len(a)==prior["candidates"] and sum(e)==prior["positive"] and
            sum(r["W"] for r in a)==prior["original_child_links"], "PR151_COUNTS")
    for k, part in parts.items():
        p = prior["nulls"][k]
        for role in ROLES:
            got, _, _ = geometry(a, e, base, part, role)
            require(got["support"] == p["support"], "PR151_SUPPORT")
            roles = ("sire","dam") if role=="combined" else (role,)
            near(got["G"], p["metrics"][role]["observed"], "PR151_G")
            near(got["expected"], p["metrics"][role]["exact_expected"], "PR151_EXPECTATION")
            near(got["B"], sum(p["analytic_group_components"][r]["mean_placement"] for r in roles), "PR151_B")
            near(got["V"], sum(p["analytic_group_components"][r]["within_stratum_randomization"] for r in roles), "PR151_V")


def stage_geometry(a, stages, base, parts):
    out = {}
    for k, part in parts.items():
        out[k] = {}
        for role in ROLES:
            gg = {}
            for stage in stages:
                e = [int(r[stage] > 0) for r in a]
                if len(a)<100 or sum(e)<10:
                    gg[stage] = None
                else:
                    gg[stage] = geometry(a, e, base, part, role)
            endpoints = {s: ({"status":"HOLD_ENTRY_SUPPORT"} if g is None else
                            {"status":"DESCRIPTIVE_EXACT_EXPECTATION", **g[0]})
                         for s,g in gg.items()}
            changes = {}
            for s,t in itertools.combinations(stages,2):
                if gg[s] is None or gg[t] is None:
                    changes[f"{s}_to_{t}"] = {"status":"HOLD_ENTRY_SUPPORT"}
                else:
                    changes[f"{s}_to_{t}"] = {
                        "status":"DESCRIPTIVE_VECTOR_CHANGE",
                        "observed":vector_change(gg[s][1],gg[t][1]),
                        "conditional_null_residual":vector_change(gg[s][2],gg[t][2])}
            out[k][role] = {"endpoints":endpoints, "changes":changes}
    return out


def load_private(path):
    reg.outside_repo(path)
    manifest = json.loads((path/"manifest.json").read_text(encoding="utf-8"))
    reg.require(manifest.get("authorized_local_analysis") is True and
                manifest.get("scope_attested") is True and
                isinstance(manifest.get("authorization_reference"), str) and
                bool(manifest["authorization_reference"].strip()), "AUTHORIZATION_ATTESTATION")
    # A further explicit provider-side identity attestation is necessary; a hash
    # or matching counts alone do not prove actual candidate identity.
    require(manifest.get("provider_candidate_and_parent_labels_verified") is True,
            "PROVIDER_IDENTITY_ATTESTATION")
    ref=json.loads(reg.REFERENCE.read_text())["result"]
    require(manifest.get("source_archive_sha256")==ref["source_sha256"], "ARCHIVE_HASH")
    raw={}
    for name, fields in reg.SCHEMAS.items():
        f=path/name
        reg.outside_repo(f)
        require(reg.digest(f)==manifest.get("file_sha256",{}).get(name), "FILE_HASH")
        raw[name]=reg.read_csv(f,fields)
    require(reg.keyhash([reg.key(r["parent_id"]) for r in raw["candidates.csv"]])==
            manifest.get("candidate_keyset_sha256"), "CANDIDATE_HASH")
    expected={(sex,r["birth"]):[r["candidates"],r["positive"],r["child_links"]]
              for sex,v in ref["representation"]["results"].items() for r in v["qa"]["by_birth"]}
    b=PRIOR.read_bytes()
    require(hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()==PRIOR_BLOB, "PR151_BLOB")
    prior=json.loads(b)["result"]
    require(prior["source_sha256"]==ref["source_sha256"], "PR151_SOURCE")
    return raw, expected, prior


def analyze(raw, expected, prior):
    # Existing linkage validator verifies candidate parity, link identity/counts,
    # year coverage, registry states and sex-specific lineage mapping.
    audit=reg.audit(raw,expected)
    links=defaultdict(list)
    for l in raw["links.csv"]:
        links[l["parent_id"]].append(l)
    out={}
    for sex in ("male","female"):
        q=audit["roles"][sex]
        a=[]
        if (q["all"]["candidates"]!=q["registry_complete"]["candidates"] or
            q["status"]!="DESCRIPTIVE_COMPLETE_CASES"):
            out[sex]={"status":"HOLD_FULL_CANDIDATE_REGISTRY_COVERAGE",
                      "all_candidates":q["all"]["candidates"],
                      "complete_candidates":q["registry_complete"]["candidates"],
                      "contradictory_complete_candidates":q["contradictory_complete_candidates"]}
            continue
        for row in raw["candidates.csv"]:
            if row["sex"]!=sex:
                continue
            ls=links[row["parent_id"]]
            n=int(row["starts"])
            a.append({"birth":int(row["birth_year"]),
                      "effort":"3-5" if n<=5 else "6-10" if n<=10 else "11+",
                      "perf":float(row["performance"]),
                      "sire":row["sire_group"], "dam":row["dam_group"],
                      "W":int(row["archive_W"]),
                      "F":sum(l["registry_present"]=="yes" for l in ls),
                      "R":sum(l["registry_present"]=="yes" and l["official_raced"]=="yes" for l in ls)})
        base, parts=partitions(a)
        check_w(a,base,parts,prior["all_candidates"][sex])
        # F and W are verified as nested by child link. A distinct R stage
        # requires complete independent race follow-up and nested archive links.
        official_ok=(q["registered_official_race_unknown"]==0 and q["official_race_conflicts"]==0)
        stages=("F","R","W") if official_ok else ("F","W")
        require(all(r["W"]<=r["F"] for r in a), "FW_NESTED")
        if official_ok:
            require(all(r["W"]<=r["R"]<=r["F"] for r in a), "FRW_NESTED")
        out[sex]={"status":"DESCRIPTIVE_FULL_COHORT",
                  "original_W_receipt_parity":True,"official_race_stage":("COMPLETE" if official_ok else "HOLD_OFFICIAL_FOLLOWUP"),
                  "candidates":len(a),
                  "stage_counts":{s:{"positive":sum(r[s]>0 for r in a),"links":sum(r[s] for r in a)} for s in stages},
                  "partitions":stage_geometry(a,stages,base,parts)}
    return {"status":"PRIVATE_REGISTRY_STAGE_GEOMETRY",
            "prior_blob":PRIOR_BLOB,"roles":out,
            "limits":["No identifiers, group vectors, group-level counts or raw records exported.",
                      "Complete candidate coverage required; no partial-cohort substitution.",
                      "Analytic expectations and vector changes only; no new p-values.",
                      "Endpoint-specific references and expected vectors differ; not causal attribution.",
                      "Actual permissions, registered-foal scope and identity require human/provider verification."]}


def integration_self_test():
    # Synthetic linkage only. Construct a receipt from the fixture for testing
    # the fail-closed adapter, not for independent empirical replay.
    raw={name:[] for name in reg.SCHEMAS}
    expected={}
    prior={"all_candidates":{}}
    for sex in ("male","female"):
        a=[]
        for birth in (2008,2009,2010):
            expected[(sex,birth)]=[40,20,20]
            for i in range(40):
                pid=f"fictional-{sex}-{birth}-{i}"
                F,R,W=int(i>=10),int(i>=15),int(i>=20)
                sire,dam=f"s{i//10}",f"d{i%5}"
                perf=i/39
                raw["candidates.csv"].append(dict(
                    parent_id=pid,sex=sex,birth_year=str(birth),sire_group=sire,
                    dam_group=dam,starts="5",performance=str(perf),archive_W=str(W)))
                for y in range(birth+6,birth+9):
                    raw["parent_years.csv"].append(dict(
                        parent_id=pid,foal_year=str(y),registered_status="yes" if F else "no",
                        service_status="yes" if F else "no",foal_coverage="complete"))
                if F:
                    raw["links.csv"].append(dict(
                        parent_id=pid,child_id="child-"+pid,child_birth_year=str(birth+6),
                        registry_present="yes",archive_seen="yes" if W else "no",
                        official_raced="yes" if R else "no"))
                a.append(dict(birth=birth,effort="3-5",perf=perf,sire=sire,dam=dam,W=W))
        base,parts=partitions(a)
        e=[r["W"] for r in a]
        p={"candidates":120,"positive":60,"original_child_links":60,"nulls":{}}
        for name,part in parts.items():
            got={role:geometry(a,e,base,part,role)[0] for role in ROLES}
            p["nulls"][name]={
                "support":support(e,part),
                "metrics":{r:{"observed":g["G"],"exact_expected":g["expected"]}
                           for r,g in got.items()},
                "analytic_group_components":{
                    r:{"mean_placement":got[r]["B"],
                       "within_stratum_randomization":got[r]["V"]}
                    for r in ("sire","dam")}}
        prior["all_candidates"][sex]=p
    good=analyze(raw,expected,prior)
    for q in good["roles"].values():
        require(q["status"]=="DESCRIPTIVE_FULL_COHORT" and
                q["official_race_stage"]=="COMPLETE","TOY_FULL_ADAPTER")
        require([q["stage_counts"][k]["positive"] for k in ("F","R","W")]==[90,75,60],
                "TOY_STAGE_COUNTS")
        require(len(q["partitions"])==4 and
                len(q["partitions"]["rank20"]["combined"]["changes"])==3,
                "TOY_REPORT_COVERAGE")
    x=next(l for l in raw["links.csv"] if l["archive_seen"]=="no")
    original=x["official_raced"]; x["official_raced"]="unknown"
    q=analyze(raw,expected,prior)["roles"]["male"]
    require(q["official_race_stage"]=="HOLD_OFFICIAL_FOLLOWUP" and
            set(q["stage_counts"])=={"F","W"},"TOY_UNKNOWN_R_GATE")
    x["official_raced"]=original
    y=raw["parent_years.csv"][0]
    y["foal_coverage"]="unknown"
    q=analyze(raw,expected,prior)["roles"]["male"]
    require(q["status"]=="HOLD_FULL_CANDIDATE_REGISTRY_COVERAGE","TOY_COMPLETE_GATE")
    y["foal_coverage"]="complete"
    prior["all_candidates"]["female"]["nulls"]["rank20"]["metrics"]["combined"]["observed"]+=.01
    try:
        analyze(raw,expected,prior)
    except ValueError as exc:
        require(str(exc)=="HOLD_PR151_G","TOY_EXPECTED_REPLAY_FAILURE")
    else:
        raise AssertionError("Tampered receipt was accepted")
    print("Synthetic full adapter, official-followup, coverage and tampered-receipt gates passed")


def self_test():
    integration_self_test()
    # Exact enumeration with crossed family groups and two strata.
    a=[{"birth":2008,"effort":"3-5","perf":i/7,"sire":str(i//2),"dam":str(i%3)} for i in range(8)]
    base=[list(range(8))]
    part=[list(range(4)),list(range(4,8))]
    e=[1,0,1,0,1,0,0,0]
    for role in ROLES:
        got,g,res=geometry(a,e,base,part,role)
        G=[];T=[]
        for x in itertools.combinations(part[0],2):
            for y in itertools.combinations(part[1],1):
                ep=[int(i in x+y) for i in range(8)]
                p,_,_=geometry(a,ep,base,part,role)
                G.append(p["G"]);T.append(p["T"])
        near(math.fsum(G)/len(G),got["expected"],"TOY_EXPECTATION")
        near(math.fsum(T)/len(T),got["V"],"TOY_RESIDUAL")
        near(vector_change(g,g)["change_squared"],0.,"TOY_ZERO_CHANGE")
    # Ties cannot be split; exact rank percentile assignment.
    a=[{"perf":v} for v in (0.,.1,.2,.2,.2,.5,.6,.8)]
    p=rank_blocks(a,[list(range(8))],2)
    require(any(set((2,3,4)).issubset(s) for s in p),"TIE")
    # Equal count multiset and fixed observed child vector need not identify
    # registered parent entry direction. All 35 feasible placements tested.
    w=[2,1,0,0,0,0,2,1,1,0,0,0]
    zero=[i for i,v in enumerate(w) if not v]
    observed=sum(v>0 for v in w[:6])-sum(v>0 for v in w[6:])
    states=Counter(); multisets=set()
    for add in itertools.combinations(zero,3):
        f=[v+int(i in add) for i,v in enumerate(w)]
        require(sum(f)==10 and sum(v>0 for v in f)==8,"TOY_COUNTS")
        states[sum(v>0 for v in f[:6])-sum(v>0 for v in f[6:])]+=1
        multisets.add(tuple(sorted(f)))
    require(observed==-1 and dict(states)=={2:4,0:18,-2:12,-4:1} and len(multisets)==1,"TOY_NONIDENTIFICATION")
    print(json.dumps({"status":"PASS_SYNTHETIC_ONLY","crossed_family_allocations":24,
                      "missing_parent_allocations":sum(states.values()),
                      "true_entry_count_contrast_allocations":dict(states),
                      "real_registry_records":0}))


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--input-dir",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    if args.self_test:
        self_test()
        return
    require(args.input_dir is not None and args.output is not None,"INPUT_OUTPUT_REQUIRED")
    reg.outside_repo(args.output)
    raw, expected, prior=load_private(args.input_dir)
    result=analyze(raw,expected,prior)
    # Never overwrite or upload a private output. Restrict file permissions.
    fd=os.open(args.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"w",encoding="utf-8") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
    print("Private scalar-only registry audit written. No data uploaded.")

if __name__=="__main__":
    main()
