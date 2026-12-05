#!/usr/bin/env python3
"""Read-only external CC0 dataset intake, aggregate schema only."""
import argparse,csv,hashlib,io,json,re,tempfile,urllib.request,zipfile
from pathlib import Path

FILES=(
 ("gb_speed","10.5061/dryad.qn82p","1997_2012.xlsx",91001,"xlsx",65*1024**2),
 ("gb_parental","10.5061/dryad.qbzkh18m0","parental_ageing_data.zip",1885332,"zip",32*1024**2),
 ("gb_parental_readme","10.5061/dryad.qbzkh18m0","README.txt",1885334,"readme",64*1024),
 ("eur_anz","10.5061/dryad.rn8pk0pcr","data_dryad_anon_codes.txt",1563728,"table",2*1024**2),
 ("eur_anz_readme","10.5061/dryad.rn8pk0pcr","README_file.txt",1563729,"readme",64*1024),
 ("north_america","10.5061/dryad.1jwstqjzf","USA_data_public_FROH.csv",1873311,"table",512*1024),
 ("north_america_readme","10.5061/dryad.1jwstqjzf","README_file.txt",1873310,"readme",64*1024),
)
def sha(b):return hashlib.sha256(b).hexdigest()
def table(b):
    s=b.decode("utf-8-sig")
    lines=[x for x in s.splitlines() if x.strip()]
    if not lines:raise ValueError("EMPTY_TABLE")
    # Identify delimiter using header only. No inferred variable semantics or raw rows.
    h=lines[0]
    delim="\t" if "\t" in h else ("," if "," in h else None)
    parse=(lambda x:next(csv.reader([x],delimiter=delim))) if delim else (lambda x:re.split(r"\s+",x.strip()))
    rows=[parse(x) for x in lines]
    head=rows[0];width=len(head)
    # Conservative identifier-like header gate; do not print first row if it might be data.
    known_header=width>=2 and all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_. /()%-]{0,79}",x or "") for x in head)
    known_header &= any(re.search(r"race|roh|sex|birth|year|region|start|horse|inbreed|foal",x,re.I) for x in head)
    return {"nonblank_lines":len(lines),"first_line_fields":width,"header_candidates":head if known_header else None,
            "ragged_lines":sum(len(r)!=width for r in rows),"delimiter":"whitespace" if delim is None else repr(delim)}
def inspect(b,kind):
    if b.lstrip()[:30].lower().startswith((b"<!doctype html",b"<html")):raise ValueError("HTML_NOT_DATA")
    if kind=="readme":
        s=b.decode("utf-8-sig")
        return {"text_lines":len(s.splitlines()),"manual_documentation_review_required":True}
    if kind=="table":return table(b)
    if kind=="zip":
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            files=[v for v in z.infolist() if not v.is_dir()]
            if sum(v.file_size for v in files)>512*1024**2:raise ValueError("UNCOMPRESSED_CAP")
            if z.testzip() is not None:raise ValueError("ZIP_CRC")
            return {"member_count":len(files),"members":[{"name":v.filename,"bytes":v.file_size,"crc32":f"{v.CRC:08x}"} for v in files],
                    "manual_schema_review_required":True}
    if kind=="xlsx":
        import openpyxl
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            if sum(v.file_size for v in z.infolist())>1024*1024**2:raise ValueError("UNCOMPRESSED_CAP")
            if z.testzip() is not None:raise ValueError("XLSX_CRC")
        w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
        out=[]
        for sheet in w:
            header=next(sheet.iter_rows(min_row=1,max_row=1,values_only=True),())
            ok=bool(header) and all(isinstance(v,str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_. /()%-]{0,79}",v) for v in header)
            out.append({"sheet":sheet.title,"dimension_rows":sheet.max_row,"dimension_columns":sheet.max_column,
                        "header_candidates":list(header) if ok else None,"manual_field_completeness_review_required":True})
        w.close()
        return {"sheets":out}
    raise ValueError("UNKNOWN_FORMAT")
def one(item,local=None):
    key,doi,name,fid,kind,limit=item
    url="https://datadryad.org/downloads/file_stream/"+str(fid)
    out={"source_key":key,"doi":doi,"file":name,"url":url}
    try:
        if local is not None:
            # Each DOI has its own directory to avoid duplicate README filenames.
            path=local/doi.split("/",1)[1]/name
            if path.is_symlink() or not path.resolve().is_relative_to(local.resolve()):raise ValueError("UNSAFE_LOCAL_PATH")
            with path.open("rb") as src:b=src.read(limit+1)
            out["acquisition"]="user_supplied_local_file"
        else:
            req=urllib.request.Request(url,headers={"User-Agent":"Academic reproducibility source audit/1.0"})
            with urllib.request.urlopen(req,timeout=90) as r:
                b=r.read(limit+1)
            out["acquisition"]="official_file_link"
        if len(b)>limit:raise ValueError("DOWNLOAD_CAP")
        if not b:raise ValueError("EMPTY_FILE")
        out.update(bytes=len(b),sha256=sha(b))
        out["schema"]=inspect(b,kind)
        out["status"]="INTAKE_SCHEMA_ONLY"
    except Exception as e:
        # Do not log potentially identifying field values or raw response bodies.
        out["status"]="HOLD_INTAKE";out["error_type"]=type(e).__name__
        if isinstance(e,ValueError) and str(e) in {"DOWNLOAD_CAP","EMPTY_FILE","HTML_NOT_DATA","EMPTY_TABLE","UNCOMPRESSED_CAP","ZIP_CRC","XLSX_CRC","UNKNOWN_FORMAT"}:out["error_code"]=str(e)
        if hasattr(e,"code") and isinstance(e.code,int):out["http_status"]=e.code
    return out
def self_test():
    a=table(b"horse_id,sex,FROH,races\nabc,M,.25,4\nxyz,F,.3,0\n")
    assert a["nonblank_lines"]==3 and a["header_candidates"]==["horse_id","sex","FROH","races"]
    assert table(b"abc M 0.25 4\nxyz F 0.3 0\n")["header_candidates"] is None
    try:inspect(b"<!DOCTYPE html>not data","table")
    except ValueError as e:assert str(e)=="HTML_NOT_DATA"
    else:raise AssertionError("HTML accepted")
    with tempfile.TemporaryDirectory() as td:
        root=Path(td);p=root/"dryad.test";p.mkdir()
        f=p/"toy.csv";f.write_text("horse_id,sex,FROH,races\nabc,M,.25,4\n",encoding="utf-8")
        r=one(("test","10.5061/dryad.test","toy.csv",1,"table",1024),root)
        assert r["status"]=="INTAKE_SCHEMA_ONLY" and r["acquisition"]=="user_supplied_local_file"
    print("Synthetic schema/header, HTML and local intake guards passed")
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path);p.add_argument("--local-dir",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.output:p.error("--output required")
    results=[]
    for f in FILES:
        r=one(f,a.local_dir);results.append(r);print(json.dumps(r,allow_nan=False),flush=True)
    out={"status":"EXTERNAL_COHORT_INTAKE","results":results,
         "limits":["Metadata/schema only; no actual reproductive census or independent empirical result.",
                   "File identities based on documented Dryad links; semantics and exact analytical support still require review.",
                   "No raw rows or individual-level data retained."]}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n",encoding="utf-8");print(json.dumps(out,allow_nan=False))
if __name__=="__main__":main()
