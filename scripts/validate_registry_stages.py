#!/usr/bin/env python3
"""Offline registry linkage and descriptive stage accounting. No network or individual output."""
import argparse,csv,hashlib,itertools,json,math,tempfile
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean,pstdev

ROOT=Path(__file__).resolve().parents[1]
REFERENCE=ROOT/"docs/evidence/context-directional-representation-20261201.json"
SCHEMAS={
 "candidates.csv":("parent_id","sex","birth_year","sire_group","dam_group","starts","performance","archive_W"),
 "parent_years.csv":("parent_id","foal_year","registered_status","service_status","foal_coverage"),
 "links.csv":("parent_id","child_id","child_birth_year","registry_present","archive_seen","official_raced")}
TRI={"yes","no","unknown"}

def require(ok,label):
    if not ok:raise ValueError("HOLD_"+label)

def key(x):
    require(isinstance(x,str) and bool(x) and x.strip()==x and not any(c in x for c in "\r\n\t"),"KEY")
    return x

def integer(x,lo=0,hi=1000000):
    try:v=int(x)
    except (ValueError,TypeError):raise ValueError("HOLD_INTEGER") from None
    require(str(v)==str(x) and lo<=v<=hi,"INTEGER_RANGE")
    return v

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def keyhash(ids):
    return hashlib.sha256("".join(k+"\n" for k in sorted(ids)).encode("utf-8")).hexdigest()

def read_csv(path,fields):
    with path.open(encoding="utf-8-sig",newline="") as f:
        d=csv.DictReader(f)
        require(d.fieldnames is not None and len(d.fieldnames)==len(fields) and set(d.fieldnames)==set(fields),"SCHEMA")
        rows=list(d)
        require(all(None not in r and all(v is not None for v in r.values()) for r in rows),"CSV_ROW")
        return rows

def tri(x):
    require(x in TRI,"TRI_STATUS")
    return x

def counts(rows):
    c=defaultdict(lambda:[0,0,0])
    for r in rows:
        v=c[(r["sex"],r["birth"])]
        v[0]+=1;v[1]+=int(r["W"]>0);v[2]+=r["W"]
    return dict(c)

def status_window(v):
    return "yes" if "yes" in v else ("no" if set(v)=={"no"} else "unknown")

def hhi_bounds(N,G,top):
    # Exact extrema with positive integer group counts and reported highest counts.
    require(isinstance(N,int) and isinstance(G,int) and 1<=G<=N,"HHI_SIZE")
    require(len(top)<=G and all(isinstance(x,int) and x>=1 for x in top)
            and top==sorted(top,reverse=True),"HHI_TOP")
    R=N-sum(top);K=G-len(top);ss=sum(x*x for x in top)
    if K==0:
        require(R==0,"HHI_TOTAL");lo=hi=ss
    else:
        cap=top[-1] if top else N
        require(K<=R<=K*cap,"HHI_FEASIBILITY")
        q,m=divmod(R,K)
        lo=ss+(K-m)*q*q+m*(q+1)**2
        if cap==1:hi=ss+K
        else:
            j,r=divmod(R-K,cap-1)
            hi=ss+j*cap*cap+(r+1)**2+(K-j-1) if j<K else ss+K*cap*cap
    return {"hhi_lower":lo/N**2,"hhi_upper":hi/N**2,
            "effective_groups_lower":N*N/hi,"effective_groups_upper":N*N/lo,
            "uniform_ratio_lower":G*lo/N**2}

def cells(rows):
    out=defaultdict(list)
    for r in rows:out[(r["birth"],r["bin"])].append(r)
    return out

def stage_accounting(rows,mincell=20,minn=100,mincells=3):
    out=defaultdict(float);n=0;k=0;qa=[]
    for (birth,effort),a in sorted(cells(rows).items()):
        f=[r["F"] for r in a];w=[r["W"] for r in a];p=[r["perf"] for r in a]
        sd=pstdev(p)
        require(all(0<=y<=x for x,y in zip(f,w)),"NESTED_COUNTS")
        supported=len(a)>=mincell and sum(w)>0 and sd>1e-10
        qa.append({"birth":birth,"effort":effort,"candidates":len(a),"F_positive":sum(v>0 for v in f),
                   "W_positive":sum(v>0 for v in w),"supported":supported})
        if not supported:continue
        z=[(v-mean(p))/sd for v in p]
        m0=mean(z);mf=mean(v for v,x in zip(z,f) if x>0);mw=mean(v for v,x in zip(z,w) if x>0)
        F=sum(v*x for v,x in zip(z,f))/sum(f);W=sum(v*x for v,x in zip(z,w))/sum(w)
        terms={"D_W":W-m0,"registered_foal_parent_entry":mf-m0,
               "observed_entry_among_F_positive":mw-mf,"observed_positive_intensity":W-mw,
               "D_F":F-m0,"registered_positive_intensity":F-mf}
        require(math.isclose(terms["D_W"],terms["registered_foal_parent_entry"]+terms["observed_entry_among_F_positive"]+
            terms["observed_positive_intensity"],abs_tol=1e-12,rel_tol=0),"DECOMPOSITION")
        for label,v in terms.items():out[label]+=len(a)*v
        n+=len(a);k+=1
    result={"supported_candidates":n,"supported_cells":k,"cells":qa}
    if n<minn or k<mincells:return {**result,"status":"HOLD_CELL_SUPPORT"}
    return {**result,"status":"DESCRIPTIVE_ACCOUNTING","terms":{j:v/n for j,v in out.items()}}

def group_vector(rows,endpoint):
    M=sum(r[endpoint]>0 for r in rows)
    if M==0:return None
    v=defaultdict(float)
    for a in cells(rows).values():
        m=sum(r[endpoint]>0 for r in a)
        for r in a:
            d=(int(r[endpoint]>0)-m/len(a))/M
            for role in ("sire_group","dam_group"):v[(role,r[role])]+=d
    return v

def family_accounting(rows):
    f=group_vector(rows,"F");w=group_vector(rows,"W")
    if f is None or w is None:return {"status":"HOLD_NO_POSITIVES"}
    keys=set(f)|set(w);gF=sum(v*v for v in f.values());gW=sum(v*v for v in w.values())
    d={k:w[k]-f[k] for k in keys}
    cross=2*sum(f[k]*d[k] for k in keys);sq=sum(v*v for v in d.values())
    require(math.isclose(gW,gF+cross+sq,abs_tol=1e-12,rel_tol=0),"GROUP_IDENTITY")
    return {"status":"DESCRIPTIVE_VECTOR_ACCOUNTING","G_F":gF,"G_W":gW,"aligned_cross_term":cross,
            "change_vector_squared":sq,"G_W_over_G_F":gW/gF if gF>1e-15 else None}

def audit(raw,expected):
    c={}
    for r in raw["candidates.csv"]:
        pid=key(r["parent_id"]);require(pid not in c,"DUPLICATE_CANDIDATE")
        sex=r["sex"];require(sex in ("male","female"),"SEX")
        birth=integer(r["birth_year"],2008,2010);n=integer(r["starts"],3)
        try:p=float(r["performance"])
        except ValueError:raise ValueError("HOLD_PERFORMANCE") from None
        require(math.isfinite(p) and 0<=p<=1,"PERFORMANCE")
        c[pid]={"sex":sex,"birth":birth,"starts":n,"bin":"3-5" if n<=5 else ("6-10" if n<=10 else "11+"),
                "perf":p,"W":integer(r["archive_W"]),"sire_group":key(r["sire_group"]),"dam_group":key(r["dam_group"])}
    require(bool(c) and counts(c.values())==expected,"PR143_COHORT_PARITY")
    years={}
    for r in raw["parent_years.csv"]:
        pid=key(r["parent_id"]);require(pid in c,"YEAR_PARENT")
        y=integer(r["foal_year"],2014,2018);require(6<=y-c[pid]["birth"]<=8,"YEAR_WINDOW")
        pair=(pid,y);require(pair not in years,"DUPLICATE_YEAR")
        require(r["foal_coverage"] in ("complete","unknown"),"COVERAGE_STATUS")
        years[pair]=(tri(r["registered_status"]),tri(r["service_status"]),r["foal_coverage"])
    require(len(years)==3*len(c) and all((p,y) in years for p,r in c.items() for y in range(r["birth"]+6,r["birth"]+9)),"YEAR_GRID")
    links=defaultdict(list);seen=set();child_year={};role_parent={}
    for r in raw["links.csv"]:
        pid=key(r["parent_id"]);cid=key(r["child_id"]);require(pid in c and pid!=cid,"LINK_PARENT")
        y=integer(r["child_birth_year"],2014,2018);require((pid,y) in years,"CHILD_WINDOW")
        require((pid,cid) not in seen,"DUPLICATE_LINK");seen.add((pid,cid))
        require(child_year.setdefault(cid,y)==y,"CHILD_YEAR_CONFLICT")
        require(role_parent.setdefault((c[pid]["sex"],cid),pid)==pid,"CHILD_ROLE_CONFLICT")
        reg=tri(r["registry_present"]);obs=r["archive_seen"];official=tri(r["official_raced"])
        require(obs in ("yes","no") and (reg=="yes" or obs=="yes"),"LINK_UNION")
        links[pid].append((y,reg,obs,official))
    for pid,r in c.items():
        yy=[years[(pid,y)] for y in range(r["birth"]+6,r["birth"]+9)];ll=links[pid]
        require(sum(o=="yes" for _,_,o,_ in ll)==r["W"],"ARCHIVE_LINK_COUNT")
        r["F"]=sum(f=="yes" for _,f,_,_ in ll)
        r["registered"]=status_window([x[0] for x in yy]);r["service"]=status_window([x[1] for x in yy])
        r["coverage_complete"]=all(x[2]=="complete" for x in yy)
        r["unmatched_archive"]=sum(o=="yes" and f!="yes" for _,f,o,_ in ll)
        r["unknown_registry"]=sum(f=="unknown" for _,f,_,_ in ll)
        r["official_conflict"]=sum(o=="yes" and t=="no" for _,_,o,t in ll)
        r["registered_official_yes"]=sum(f=="yes" and t=="yes" for _,f,_,t in ll)
        r["registered_official_unknown"]=sum(f=="yes" and t=="unknown" for _,f,_,t in ll)
        r["registered_not_archive"]=sum(f=="yes" and o=="no" for _,f,o,_ in ll)
        r["foal_service_conflict"]=sum(f=="yes" and years[(pid,y)][1]=="no" for y,f,_,_ in ll)
    out={}
    for sex in ("male","female"):
        a=[r for r in c.values() if r["sex"]==sex]
        b=[r for r in a if r["coverage_complete"]]
        bad=[r for r in b if r["unmatched_archive"] or r["unknown_registry"]]
        def cov(q):
            return {"candidates":len(q),"W_positive":sum(r["W"]>0 for r in q),"W_links":sum(r["W"] for r in q),
                "registered_status":dict(Counter(r["registered"] for r in q)),"service_status":dict(Counter(r["service"] for r in q)),
                "known_registered_links":sum(r["F"] for r in q),
                "mean_performance":mean(r["perf"] for r in q) if q else None}
        v={"all":cov(a),"registry_complete":cov(b),"registry_incomplete":cov([r for r in a if not r["coverage_complete"]]),
            "coverage_by_birth":[{"birth":y,"all":cov([r for r in a if r["birth"]==y]),
                                  "complete":cov([r for r in b if r["birth"]==y])} for y in (2008,2009,2010)],
            "unmatched_archive_links_all":sum(r["unmatched_archive"] for r in a),
            "contradictory_complete_candidates":len(bad),
            "official_race_conflicts":sum(r["official_conflict"] for r in a),
            "registered_foal_service_conflicts":sum(r["foal_service_conflict"] for r in a)}
        if not b or bad:
            v["status"]="HOLD_REGISTRY_LINKAGE" if bad else "HOLD_NO_COMPLETE_CANDIDATES"
        else:
            pos=[r for r in b if r["F"]>0];F=sum(r["F"] for r in b)
            v.update(status="DESCRIPTIVE_COMPLETE_CASES",
                F_positive=len(pos),W_positive=sum(r["W"]>0 for r in b),
                F_positive_with_W_positive=sum(r["W"]>0 for r in pos),
                W_over_F_pooled=sum(r["W"] for r in b)/F if F else None,
                W_over_F_parent_equal=mean(r["W"]/r["F"] for r in pos) if pos else None,
                registered_not_seen_archive=sum(r["registered_not_archive"] for r in b),
                registered_official_race_yes=sum(r["registered_official_yes"] for r in b),
                registered_official_race_unknown=sum(r["registered_official_unknown"] for r in b),
                differential=stage_accounting(b),family=family_accounting(b))
        out[sex]=v
    return {"status":"REGISTRY_LINKAGE_AUDIT","roles":out,"limits":[
        "Manifest and aggregate parity are not proof of lawful use or exact candidate identity.",
        "Complete-case scope may be selective; no unseen foal imputed as zero on incomplete coverage.",
        "Official race conflicts require reconciliation before independent racing validation.",
        "Descriptive accounting, not causal stage shares, fine-rank null, reproductive fitness or genetic response."]}

def self_test():
    checks=0
    # Exhaustively verify partial top-count HHI bounds on small integer compositions.
    for n in range(2,10):
        for g in range(1,n+1):
            groups=defaultdict(list)
            for cuts in itertools.combinations(range(1,n),g-1):
                v=sorted([b-a for a,b in zip((0,*cuts),(*cuts,n))],reverse=True)
                for k in range(g+1):groups[tuple(v[:k])].append(sum(x*x for x in v)/n**2)
            for top,v in groups.items():
                b=hhi_bounds(n,g,list(top))
                assert math.isclose(b["hhi_lower"],min(v),abs_tol=1e-12)
                assert math.isclose(b["hhi_upper"],max(v),abs_tol=1e-12);checks+=1
    raw={x:[] for x in SCHEMAS}
    for birth in (2008,2009,2010):
        for i in range(40):
            pid=f"p{birth}-{i}";f=i>=12;w=i>=20
            raw["candidates.csv"].append(dict(parent_id=pid,sex="female",birth_year=str(birth),
                sire_group=f"s{i//10}",dam_group=f"d{i%10}",starts="5",performance=str(i/39),archive_W=str(int(w))))
            for y in range(birth+6,birth+9):
                raw["parent_years.csv"].append(dict(parent_id=pid,foal_year=str(y),registered_status="yes" if f else "no",
                    service_status="yes" if f else "no",foal_coverage="complete"))
            if f:raw["links.csv"].append(dict(parent_id=pid,child_id="c"+pid,child_birth_year=str(birth+6),
                registry_present="yes",archive_seen="yes" if w else "no",official_raced="yes" if w else "unknown"))
    expected={("female",y):[40,20,20] for y in (2008,2009,2010)}
    a=audit(raw,expected)["roles"]["female"]
    assert a["F_positive"]==84 and a["W_positive"]==60 and a["differential"]["status"]=="DESCRIPTIVE_ACCOUNTING"
    t=a["differential"]["terms"];assert abs(t["D_W"]-t["registered_foal_parent_entry"]-t["observed_entry_among_F_positive"]-t["observed_positive_intensity"])<1e-12
    assert a["family"]["status"]=="DESCRIPTIVE_VECTOR_ACCOUNTING"
    r=next(r for r in raw["links.csv"] if r["archive_seen"]=="yes");r["registry_present"]="no"
    assert audit(raw,expected)["roles"]["female"]["status"]=="HOLD_REGISTRY_LINKAGE"
    for y in raw["parent_years.csv"]:
        if y["parent_id"]==r["parent_id"]:y["foal_coverage"]="unknown"
    a=audit(raw,expected)["roles"]["female"]
    assert a["registry_incomplete"]["candidates"]==1 and a["registry_complete"]["candidates"]==119
    assert a["status"]=="DESCRIPTIVE_COMPLETE_CASES"
    raw["links.csv"].append(dict(r))
    try:audit(raw,expected)
    except ValueError as e:assert str(e)=="HOLD_DUPLICATE_LINK"
    else:raise AssertionError("duplicate accepted")
    print("Synthetic registry stage/coverage/linkage checks passed; exact partial-HHI bound cases:",checks)

def outside_repo(p):
    require(not p.resolve().is_relative_to(ROOT),"PRIVATE_PATH_REQUIRED")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--input-dir",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    require(a.input_dir is not None and a.output is not None,"INPUT_OUTPUT_REQUIRED")
    outside_repo(a.input_dir);outside_repo(a.output)
    manifest=json.loads((a.input_dir/"manifest.json").read_text(encoding="utf-8"))
    require(manifest.get("authorized_local_analysis") is True and manifest.get("scope_attested") is True and
        isinstance(manifest.get("authorization_reference"),str) and bool(manifest["authorization_reference"].strip()),"AUTHORIZATION_ATTESTATION")
    ref=json.loads(REFERENCE.read_text())["result"]
    require(manifest.get("source_archive_sha256")==ref["source_sha256"],"ARCHIVE_HASH")
    raw={}
    for name,fields in SCHEMAS.items():
        path=a.input_dir/name;outside_repo(path)
        require(digest(path)==manifest.get("file_sha256",{}).get(name),"FILE_HASH")
        raw[name]=read_csv(path,fields)
    require(keyhash([key(r["parent_id"]) for r in raw["candidates.csv"]])==manifest.get("candidate_keyset_sha256"),"CANDIDATE_HASH")
    expected={(sex,r["birth"]):[r["candidates"],r["positive"],r["child_links"]]
              for sex,v in ref["representation"]["results"].items() for r in v["qa"]["by_birth"]}
    result=audit(raw,expected)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print("Local aggregate audit written; no individual output or upload.")
if __name__=="__main__":
    main()
