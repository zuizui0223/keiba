#!/usr/bin/env python3
"""Schema-only public data intake; never export row values."""
import argparse,csv,hashlib,io,json,shutil,tempfile,zipfile
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError

DATASET="https://www.kaggle.com/datasets/takamotoki/jra-horse-racing-dataset"
MEMBER="19860105-20210731_race_result.csv"
URL="https://www.kaggle.com/api/v1/datasets/download/takamotoki/jra-horse-racing-dataset/"+MEMBER
MAX_BYTES=1_000_000_000

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def download(p):
    with urlopen(Request(URL,headers={"User-Agent":"research-schema-audit/1.0"}),timeout=90) as r,p.open("wb") as f:
        n=0
        while True:
            b=r.read(1024*1024)
            if not b:break
            n+=len(b)
            if n>MAX_BYTES:raise ValueError("HOLD_DOWNLOAD_SIZE")
            f.write(b)
        return {"bytes":n,"content_type":r.headers.get("Content-Type","")}

def audit_csv(p):
    # Header only determines candidate encoding; validate full CSV at same encoding.
    with p.open("rb") as f: first=f.read(65536)
    if first.lstrip().lower().startswith((b"<html",b"<!doctype",b"{")):raise ValueError("HOLD_NON_CSV")
    chosen=None
    for enc in ("utf-8-sig","cp932"):
        try:
            # Incremental decoding avoids a split multibyte character at chunk end.
            import codecs
            sample=codecs.getincrementaldecoder(enc)().decode(first,final=False)
            cols=next(csv.reader(io.StringIO(sample)))
            if len(cols)>=5 and len(set(cols))==len(cols):
                chosen=enc;break
        except (UnicodeError,StopIteration,csv.Error):pass
    if chosen is None:raise ValueError("HOLD_HEADER_ENCODING")
    with p.open("r",encoding=chosen,newline="") as f:
        rd=csv.reader(f);cols=next(rd)
        rows=bad=0
        for row in rd:
            rows+=1;bad+=len(row)!=len(cols)
    if rows==0 or bad:status="HOLD_ROW_SHAPE"
    else:status="SCHEMA_ONLY"
    hints=[c for c in cols if any(s in c.casefold() for s in ("odds","fav","人気","単勝","オッズ"))]
    return {"status":status,"csv_sha256":sha(p),"csv_bytes":p.stat().st_size,
            "encoding":chosen,"columns":cols,"rows":rows,"malformed_width_rows":bad,
            "quote_related_header_candidates":hints,
            "limitations":"Header labels and row widths do not verify timing, semantics, identities, or license."}

def analyze():
    out={"source":DATASET,"requested_member":MEMBER,"status":"HOLD_DOWNLOAD"}
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);p=root/"original"
        try:
            out["retrieval"]=download(p);out["download_sha256"]=sha(p)
            if zipfile.is_zipfile(p):
                with zipfile.ZipFile(p) as z:
                    names=z.namelist();out["archive_members"]=names
                    hit=[n for n in names if Path(n).name==MEMBER and not n.endswith("/")]
                    if len(hit)!=1:
                        # Single-member downloads can rename their sole CSV; never guess.
                        out["status"]="HOLD_MEMBER";return out
                    info=z.getinfo(hit[0])
                    if info.file_size>MAX_BYTES:
                        out["status"]="HOLD_MEMBER_SIZE";return out
                    q=root/"member.csv"
                    with z.open(info) as f,q.open("wb") as g:shutil.copyfileobj(f,g)
                    out.update(audit_csv(q))
            else:out.update(audit_csv(p))
        except HTTPError as e:out.update(status="HOLD_HTTP",http_status=e.code)
        except (URLError,TimeoutError) as e:out.update(status="HOLD_NETWORK",error_type=type(e).__name__)
        except (UnicodeError,csv.Error,zipfile.BadZipFile) as e:out.update(status="HOLD_FORMAT",error_type=type(e).__name__)
        except ValueError as e:out.update(status=str(e) if str(e).startswith("HOLD_") else "HOLD_FORMAT")
    return out

def self_test():
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"x.csv"
        p.write_text("a,b,c,単勝オッズ,e\n1,2,3,4,5\n",encoding="utf-8")
        r=audit_csv(p)
        assert r["rows"]==1 and r["status"]=="SCHEMA_ONLY" and r["quote_related_header_candidates"]==["単勝オッズ"]
        p.write_text("a,b,c,d,e\n1,2\n",encoding="utf-8")
        assert audit_csv(p)["status"]=="HOLD_ROW_SHAPE"
        p.write_text("<!doctype html>",encoding="utf-8")
        try:audit_csv(p)
        except ValueError as e:assert str(e)=="HOLD_NON_CSV"
        else:raise AssertionError("accepted HTML")
    print("Schema-only CSV, malformed-row and HTML guards passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.output:p.error("--output required")
    r=analyze();a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r,ensure_ascii=False,allow_nan=False))
if __name__=="__main__":main()
