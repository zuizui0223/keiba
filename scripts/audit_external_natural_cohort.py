#!/usr/bin/env python3
"""One-pass public-data intake; no inferred outcome definitions, no raw data export."""
import argparse
import csv
import hashlib
import io
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

DOI="10.5061/dryad.q83bk3jjw"
FILES=(("README.txt",1449380,32768,"readme"),
       ("LH_data.csv",1449381,2*1024*1024,"csv"),
       ("Genetic_pedigree.csv",1449382,2*1024*1024,"csv"))

def inspect(data,kind):
    if not data or data.lstrip().startswith(b"<"):
        raise ValueError("EMPTY_OR_MARKUP")
    s=data.decode("utf-8-sig")
    if "\0" in s:
        raise ValueError("BINARY")
    if kind=="readme":
        # Only line count and documented variable names are released;
        # no verbatim README or individual data are logged.
        return {"lines":len(s.splitlines()),"documentation_review_required":True}
    rows=list(csv.reader(io.StringIO(s)))
    if not rows or len(rows[0])<2:
        raise ValueError("TABLE_FORMAT")
    h=rows[0]
    if (len(set(h))!=len(h) or any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_. ()/-]{0,79}",x) for x in h)
        or not any(re.search(r"ID|bird|ring|dam|sire|mother|father|sex|year|cohort|fledg|recru|hatch|birth|egg|parent",x,re.I) for x in h)):
        raise ValueError("HEADER_UNVERIFIED")
    if any(len(row)!=len(h) for row in rows[1:]):
        raise ValueError("RAGGED")
    return {"rows":len(rows)-1,"columns":h,
            "missing_by_column":{k:sum(row[i].strip().lower() in ("","na","nan","null") for row in rows[1:]) for i,k in enumerate(h)},
            "field_semantics_review_required":True}

def one(item,local):
    name,fid,limit,kind=item
    url="https://datadryad.org/downloads/file_stream/"+str(fid)
    rec={"doi":DOI,"file":name,"url":url,"mode":"local" if local else "one_official_download"}
    try:
        if local:
            p=local/name
            if p.is_symlink() or not p.resolve().is_relative_to(local.resolve()):
                raise ValueError("LOCAL_PATH")
            with p.open("rb") as f: b=f.read(limit+1)
        else:
            # One ordinary request to each advertised new file. No alternate
            # endpoints, cookie simulation, retries, or access-control bypass.
            req=urllib.request.Request(url,headers={"User-Agent":"Academic data reproducibility audit/1.0"})
            with urllib.request.urlopen(req,timeout=20) as f: b=f.read(limit+1)
        if len(b)>limit: raise ValueError("SIZE_CAP")
        rec.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
        rec["schema"]=inspect(b,kind)
        rec["status"]="INTAKE_ONLY"
    except Exception as e:
        rec.update(status="HOLD_INTAKE",error_type=type(e).__name__)
        if isinstance(e,urllib.error.HTTPError):rec["http_status"]=e.code
        if isinstance(e,ValueError) and str(e) in {"EMPTY_OR_MARKUP","BINARY","TABLE_FORMAT","HEADER_UNVERIFIED","RAGGED","LOCAL_PATH","SIZE_CAP"}:
            rec["reason"]=str(e)
    return rec

def self_test():
    t=inspect(b"id,dam,sire,year\na,b,c,2010\nd,,f,2011\n","csv")
    assert t["rows"]==2 and t["missing_by_column"]["dam"]==1
    for bad in (b"<html>blocked",b"a,b\n1\n",b"001,002\nabc,xyz\n"):
        try:inspect(bad,"csv")
        except ValueError:pass
        else:raise AssertionError("unverified table accepted")
    print("Synthetic CSV, HTML, header and missingness guards passed")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--output",type=Path)
    p.add_argument("--local-dir",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.output:p.error("--output required")
    results=[one(x,a.local_dir) for x in FILES]
    out={"status":"EXTERNAL_NATURAL_COHORT_INTAKE","files":results,
         "source_files_accepted":sum(r["status"]=="INTAKE_ONLY" for r in results),
         "empirical_effects_fitted":0,
         "limits":["No raw records retained or logged.","Do not infer field definitions, follow-up or candidate completeness from headers."]}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(out,allow_nan=False))
if __name__=="__main__":main()
