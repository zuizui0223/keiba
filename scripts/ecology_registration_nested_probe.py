"""Inspect nested fields and candidate pedigree archive, no raw records emitted."""
import json,hashlib,sqlite3,tempfile,collections,zipfile,csv,io
from urllib.request import urlopen,Request
from urllib.parse import quote
HF="https://huggingface.co/datasets/KBlueLeaf/jp-racing-horse/resolve/7bad21b3be3eba550f262abcf4e682a94cb85d4d/"
def get(url):
    return urlopen(Request(url,headers={"User-Agent":"KeibaResearch/1.0"}),timeout=90)
def download(url,path,digest,algorithm,cap):
    h=hashlib.new(algorithm);n=0
    with get(url) as r,open(path,"wb") as f:
        while chunk:=r.read(4*1024*1024):
            n+=len(chunk);assert n<=cap;h.update(chunk);f.write(chunk)
    assert h.hexdigest()==digest
def shape(x,depth=0):
    if depth>4:return type(x).__name__
    if isinstance(x,dict):return {k:shape(v,depth+1) for k,v in sorted(x.items())}
    if isinstance(x,list):return ["list",len(x),shape(x[0],depth+1) if x else None]
    return type(x).__name__
def audit():
    with tempfile.TemporaryDirectory() as d:
        p=d+"/a.db"
        download(HF+"all_races_1990-2025.db",p,"7c6717f6f081f957721396d1e0e7296b4be3eeaa2fe1a657b41a4b5358474be9","sha256",1_100_000_000)
        with sqlite3.connect("file:"+p+"?mode=ro",uri=True) as c:
            a=collections.Counter(); b=collections.Counter(); births=collections.Counter()
            for born,info,races in c.execute("select born,info,races from horse"):
                births[str(born)[:4]]+=1
                try:a[json.dumps(shape(json.loads(info)),ensure_ascii=False,sort_keys=True)]+=1
                except (ValueError,TypeError):a["missing_or_invalid"]+=1
                try:
                    z=json.loads(races); b[json.dumps(shape(z[0]),ensure_ascii=False,sort_keys=True) if z else "empty"]+=1
                except (ValueError,TypeError,IndexError):b["missing_or_invalid"]+=1
            print("NESTED_INFO",json.dumps(a.most_common(20),ensure_ascii=False),flush=True)
            print("NESTED_RACES",json.dumps(b.most_common(10),ensure_ascii=False),flush=True)
            print("BIRTHS",json.dumps(sorted((k,v) for k,v in births.items() if k.isdigit())),flush=True)
            print("RACE_YEARS",c.execute("select min(date),max(date) from race").fetchone(),flush=True)
        with get("https://zenodo.org/api/records/24487902") as r:m=json.load(r)
        f=m["files"][0]
        p=d+"/b.zip"
        download(f["links"]["self"],p,"ebe5a7c26a4851e62c563a9851c8cf1e","md5",40_000_000)
        with zipfile.ZipFile(p) as z:
            files=[(i.filename,i.file_size) for i in z.infolist() if not i.is_dir()]
            print("ZENODO_CONTENTS",json.dumps(files[:100],ensure_ascii=False),flush=True)
            for n,size in files:
                if n.endswith(".csv") and size<500_000_000:
                    with z.open(n) as f:
                        h=next(csv.reader(io.TextIOWrapper(f,encoding="utf-8-sig",errors="replace")),[])
                        print("ZENODO_HEADER",n,json.dumps(h,ensure_ascii=False),flush=True)
if __name__=="__main__":audit()
