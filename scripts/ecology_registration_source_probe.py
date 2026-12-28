"""Probe licensed archive schema, never publish row-level data."""
import json, hashlib, sqlite3, tempfile, os, re
from urllib.request import urlopen, Request
from urllib.parse import quote
BASE="https://huggingface.co"
REPO="KBlueLeaf/jp-racing-horse"
UA="KeibaResearch/1.0"
def fetch(url):
    return urlopen(Request(url,headers={"User-Agent":UA}),timeout=90)
def inspect_db(url, path, sha):
    with fetch(url) as r,open(path,"wb") as f:
        h=hashlib.sha256(); n=0
        while chunk:=r.read(4*1024*1024):
            n+=len(chunk)
            if n>2_000_000_000: raise ValueError("file size exceeds limit")
            h.update(chunk);f.write(chunk)
    assert h.hexdigest()==sha,(h.hexdigest(),sha)
    with sqlite3.connect("file:"+path+"?mode=ro",uri=True) as c:
        tables={}
        for name, in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'"):
            quoted='"'+name.replace('"','""')+'"'
            columns=[x[1] for x in c.execute("pragma table_info("+quoted+")")]
            tables[name]=dict(columns=columns,rows=c.execute("select count(*) from "+quoted).fetchone()[0])
        print("SCHEMA",json.dumps(dict(sha256=sha,bytes=n,tables=tables),ensure_ascii=False),flush=True)
    os.remove(path)
def main():
    with fetch(BASE+"/api/datasets/"+REPO) as r: meta=json.load(r)
    revision=meta["sha"]
    print("HF_META",json.dumps(dict(sha=revision,license=meta.get("cardData",{}).get("license"),
                      files=[x["rfilename"] for x in meta.get("siblings",[])])),flush=True)
    assert meta.get("cardData",{}).get("license")=="apache-2.0"
    with fetch(BASE+"/api/datasets/"+REPO+"/tree/"+revision+"?recursive=true&expand=true") as r: files=json.load(r)
    print("HF_FILES",json.dumps([dict(path=x["path"],size=x.get("size"),sha256=x.get("lfs",{}).get("oid")) for x in files]),flush=True)
    with tempfile.TemporaryDirectory() as td:
        for f in files:
            path=f["path"];sha=f.get("lfs",{}).get("oid")
            if path.endswith((".db",".sqlite",".sqlite3")) and sha and f.get("size",0)<=2_000_000_000:
                try: inspect_db(BASE+"/datasets/"+REPO+"/resolve/"+revision+"/"+quote(path),td+"/data.db",sha)
                except Exception as e: print("HOLD_SOURCE",path,type(e).__name__,str(e)[:200],flush=True)
    # Graded-race source: metadata only, since it is not a production census.
    try:
        with fetch("https://zenodo.org/api/records/24487902") as r: m=json.load(r)
        print("ZENODO_META",json.dumps(dict(doi=m.get("doi"),license=m.get("metadata",{}).get("license"),files=[dict(key=f.get("key"),size=f.get("size"),checksum=f.get("checksum")) for f in m.get("files",[])])),flush=True)
    except Exception as e: print("HOLD_ZENODO",type(e).__name__,str(e)[:200],flush=True)
if __name__=="__main__":main()
