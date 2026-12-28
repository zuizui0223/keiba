"""Clarify whether horse.info is absent, encoded differently, or useful."""
import sqlite3, tempfile, ast, json, collections
from ecology_registration_nested_probe import HF,download,shape
with tempfile.TemporaryDirectory() as d:
    p=d+"/db"
    download(HF+"all_races_1990-2025.db",p,"7c6717f6f081f957721396d1e0e7296b4be3eeaa2fe1a657b41a4b5358474be9","sha256",1_100_000_000)
    with sqlite3.connect("file:"+p+"?mode=ro",uri=True) as c:
        print("INFO_TYPES",c.execute("select typeof(info),count(*),min(length(info)),max(length(info)) from horse group by typeof(info)").fetchall())
        stats=collections.Counter()
        for val, in c.execute("select info from horse where info is not null and length(info)>0 limit 10000"):
            try:stats[json.dumps(shape(ast.literal_eval(val)),ensure_ascii=False)]+=1
            except (ValueError,SyntaxError,TypeError,MemoryError):stats["not_python_literal"]+=1
        print("INFO_LITERAL",json.dumps(stats.most_common(15),ensure_ascii=False))
        print("HORSE_COHORTS",c.execute("select substr(born,1,4),count(*),sum(case when races is null or races in ('[]','') then 1 else 0 end) from horse where substr(born,1,4) in ('2008','2009','2010') group by substr(born,1,4)").fetchall())
