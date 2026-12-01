#!/usr/bin/env python3
import csv,hashlib,io,json,sys,zipfile
from pathlib import Path
p=Path(sys.argv[1]);raw=p.read_bytes()
with zipfile.ZipFile(p) as z:
    out={"status":"PUBLIC_EXPERIMENT_SCHEMA_ONLY","sha256":hashlib.sha256(raw).hexdigest(),"files":[]}
    for i in z.infolist():
        if i.is_dir() or "__MACOSX" in i.filename or Path(i.filename).name.startswith("."):continue
        a={"name":i.filename,"size":i.file_size,"sha256":hashlib.sha256(z.read(i)).hexdigest()}
        if i.filename.lower().endswith(".txt"):
            a["documentation"]=z.read(i).decode("utf-8-sig",errors="replace")[:16000]
        elif i.filename.lower().endswith(".csv"):
            s=z.read(i).decode("utf-8-sig",errors="strict");r=csv.reader(io.StringIO(s));a["columns"]=next(r);a["rows"]=sum(1 for _ in r)
        out["files"].append(a)
    print(json.dumps(out,separators=(",",":")))
