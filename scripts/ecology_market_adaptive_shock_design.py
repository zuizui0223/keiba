import csv,io,hashlib,json,urllib.request
from collections import Counter,defaultdict
URL="https://dataverse.harvard.edu/api/access/datafile/10620361?format=original"
HASH="531eb85b4af7a462962244deb059b4eb5a6788d7fcb51f4ebf1cd7c49b635797"
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"ResearchReplication/1.0"}),timeout=90).read()
def rows():
    raw=get(URL)
    assert hashlib.sha256(raw).hexdigest()==HASH,"HOLD_HASH"
    s=raw.decode("utf-8-sig");d="\t" if "\t" in s.splitlines()[0] else ","
    r=list(csv.DictReader(io.StringIO(s),delimiter=d));assert len(r)==28460
    return r
def missing(v):return v is None or v.strip().lower() in ("","na","nan","null","none")
if __name__=="__main__":
    r=rows();g=defaultdict(list)
    for a in r:g[a["study"],a["condition"]].append(a)
    out=[]
    for k,x in sorted(g.items()):
        p=defaultdict(set);rr=defaultdict(list);duplicates=Counter()
        for a in x:
            p[a["game_id"]].add(a["player_id"]);rr[a["game_id"],a["round_index"]].append(a);duplicates[a["game_id"],a["round_index"],a["player_id"]]+=1
        vals={v:dict(Counter(a[v] for a in x)) for v in ("round_index","difficulty","round_after_shock","quarter","half")}
        miss={v:sum(missing(a[v]) for a in x) for v in ("independent_guess","revised_guess","correct_answer","independent_error","revised_error","in_degree","alter_1","alter_2","alter_3","difficulty","game_id","group")}
        valid=Counter()
        for y in rr.values():
            ids={a["player_id"] for a in y}
            for a in y:
                for v in ("alter_1","alter_2","alter_3"):
                    if missing(a[v]):valid["missing"]+=1
                    elif a[v] in ids and a[v]!=a["player_id"]:valid["within_round_other"]+=1
                    elif a[v]==a["player_id"]:valid["self"]+=1
                    else:valid["other_token"]+=1
        out.append({"study_condition":k,"rows":len(x),"games":len(p),"player_ids":len({a["player_id"] for a in x}),"game_roster_sizes":dict(Counter(map(len,p.values()))),"game_round_sizes":dict(Counter(map(len,rr.values()))),"duplicate_keys":sum(v-1 for v in duplicates.values()),"groups_count":len({a["group"] for a in x}),"missing":miss,"categories":vals,"alter_audit":dict(valid)})
    print("DESIGN "+json.dumps(out,separators=(",",":")))
    # Read original author notebook source only, no stored cell output.
    for i in (3813939,3813941):
        try:
            raw=get("https://dataverse.harvard.edu/api/access/datafile/"+str(i)+"?format=original");z=json.loads(raw)
            selected=[]
            for cell in z.get("cells",[]):
                s="".join(cell.get("source",[]))
                if cell.get("cell_type")=="code" and any(k in s for k in ("in_degree","difficulty","alter_1","round_after_shock","groupby","correct_answer")):selected.append(s[:2000])
            print("AUTHOR_CODE "+json.dumps({"id":i,"sha256":hashlib.sha256(raw).hexdigest(),"source":selected})[:18000])
        except Exception as e:print("AUTHOR_CODE_HOLD "+str(i)+" "+str(e)[:160])
