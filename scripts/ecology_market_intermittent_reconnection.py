#!/usr/bin/env python3
"""Reconnection pulse, route diversity and edge acquisition in a real experiment."""
import csv, hashlib, io, json, math, urllib.request, sys
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
from scipy.stats import t
HASH="6ab6d67ba7b64b4a46760cee3217001830e6888ab1ee8504976596915937f69f"
EDGES=[(i,j) for i in range(25) for j in range(i+1,25)]
COLS=["ss"+(str(i) if i else "")+str(j) for i,j in EDGES]
EVENTS=[4,7,10,13,16]
TREAT=[f"{a} {m}" for a in ("soloPlayers","fullVisibility","punctuatedVisibility") for m in (0,1)]
def req(a,b):
    if not a:raise ValueError(b)
def route(r):
    try:
        v=[float(r[k]) for k in COLS]
    except (ValueError,TypeError):return None,"non_numeric"
    if not all(x in (0.,1.) for x in v):return None,"not_binary"
    e=frozenset(i for i,a in enumerate(v) if a)
    if len(e)!=25:return None,"incomplete_or_excess"
    adj=[set() for _ in range(25)]
    for i in e:
        a,b=EDGES[i];adj[a].add(b);adj[b].add(a)
    if any(len(a)!=2 for a in adj):return None,"not_degree_two"
    seen={0};stack=[0]
    while stack:
        u=stack.pop()
        for k in adj[u]-seen:seen.add(k);stack.append(k)
    if len(seen)!=25:return None,"disconnected"
    return e,"complete"
def dist(a,b):return len(a^b)/50.
def read(raw):
    req(hashlib.sha256(raw).hexdigest()==HASH,"SOURCE_SHA")
    s=raw.decode("utf-8-sig");delim="\t" if "\t" in s.splitlines()[0] else ","
    reader=csv.DictReader(io.StringIO(s),delimiter=delim)
    req(len(set(COLS))==300 and set(COLS)<=set(reader.fieldnames),"EDGE_SCHEMA")
    g=defaultdict(lambda:defaultdict(dict));meta={};all_people=set();pid_groups=defaultdict(set);seen=set();counts=Counter();n=0
    for r in reader:
        n+=1;gid=r["group"];pid=r["person"];round_=int(r["round"]);tr=r["fullTreatment"];problem=int(r["problem"]);order=int(r["problem_order"])
        req(gid and pid and tr in TREAT and 1<=round_<=17 and 1<=order<=6 and 1<=problem<=5,"DESIGN")
        key=(gid,pid,round_);req(key not in seen,"DUPLICATE");seen.add(key)
        m=meta.setdefault(gid,{"t":tr,"problem":problem,"orders":{}})
        req((m["t"],m["problem"])==(tr,problem),"TREATMENT_DRIFT")
        req(m["orders"].setdefault(pid,order)==order,"ORDER_DRIFT")
        e,reason=route(r);counts[reason]+=1
        g[gid][round_][pid]=e;all_people.add(pid);pid_groups[pid].add(gid)
    req(n==26214 and len(g)==514,"SIZE")
    first=[];p1=set()
    for gid,rounds in g.items():
        ids=set(rounds[1]);req(len(ids)==3 and set(rounds)==set(range(1,18)) and all(set(x)==ids for x in rounds.values()),"ROSTER")
        if all(v==1 for v in meta[gid]["orders"].values()):
            req(not p1.intersection(ids),"FIRST_TRIAL_NOT_DISJOINT");p1|=ids;first.append(gid)
    # Connected components of groups sharing participants; do not infer sessions.
    comp=[];remaining=set(g)
    while remaining:
        root=remaining.pop();members={root};stack=[root]
        while stack:
            a=stack.pop()
            for p in meta[a]["orders"]:
                for z in pid_groups[p]&remaining:remaining.remove(z);members.add(z);stack.append(z)
        comp.append(members)
    audit={"rows":n,"groups":len(g),"unique_people":len(all_people),"route_status":dict(counts),"first_all_order1_groups":len(first),"first_groups_people":len(p1),"repeated_people":sum(len(v)>1 for v in pid_groups.values()),"participant_overlap_components":len(comp),"component_sizes":sorted(map(len,comp),reverse=True),"mixed_treatment_components":sum(len({meta[x]["t"] for x in v})>1 for v in comp)}
    return g,meta,set(first),audit
def group_rows(rounds):
    ds={};peer={};novel={};history_ok=True;past={}
    for k in range(1,18):
        r=rounds[k];ids=list(r)
        good=[r[i] for i in ids if r[i] is not None]
        values=[dist(good[i],good[j]) for i in range(len(good)) for j in range(i)]
        lo=sum(values)/3;hi=(sum(values)+3-len(values))/3
        ds[k]=(lo,hi,lo if len(values)==3 else None)
        if k>1 and all(rounds[k-1][i] is not None and r[i] is not None for i in ids):
            q=[];n=[]
            for i in ids:
                old=rounds[k-1][i];new=r[i]-old;peers=set().union(*(rounds[k-1][j] for j in ids if j!=i))
                q.append(len(new&peers)/25.)
                if history_ok:
                    everyone=set().union(*past.values());n.append(len(new-everyone)/25.)
            peer[k]=float(np.mean(q))
            if history_ok:novel[k]=float(np.mean(n))
        if any(v is None for v in r.values()):history_ok=False
        if history_ok:
            for i in ids:past.setdefault(i,set()).update(r[i])
    return ds,peer,novel
def stat(x):
    a=np.asarray(x,float);return {"n":len(a),"mean":float(a.mean()),"sd":float(a.std(ddof=1)) if len(a)>1 else None} if len(a) else {"n":0,"mean":None,"sd":None}
def contrast(a,b):
    if min(len(a),len(b))<2:return None
    A,B=stat(a),stat(b);v1=A["sd"]**2/A["n"];v2=B["sd"]**2/B["n"];d=A["mean"]-B["mean"]
    if v1+v2==0:return {"difference":d,"descriptive_welch95":[d,d]}
    df=(v1+v2)**2/(v1*v1/(A["n"]-1)+v2*v2/(B["n"]-1));rad=float(t.ppf(.975,df)*math.sqrt(v1+v2))
    return {"difference":d,"descriptive_welch95":[d-rad,d+rad],"df":df}
def analyze(g,meta,first):
    panels={};allrows={}
    for gid,rounds in g.items():
        ds,peer,novel=group_rows(rounds)
        rr={};bounds=[]
        for k in EVENTS:
            # D(pre)-D(reconnect) minus mean contraction in two earlier transitions
            # =1.5 D(k-1)-D(k)-.5 D(k-3).
            a,b,c=ds[k-1],ds[k],ds[k-3]
            lo=1.5*a[0]-b[1]-.5*c[1];hi=1.5*a[1]-b[0]-.5*c[0]
            bounds.append([lo,hi]);req(lo<=hi+1e-10,"BOUND")
        for name,z in [("diversity_contraction",{k:ds[k-1][2]-ds[k][2] for k in range(2,18) if ds[k-1][2] is not None and ds[k][2] is not None}),("peer_edge_acquisition",peer),("previously_unseen_edge_acquisition",novel)]:
            cycles=[(z[k],(z[k-1]+z[k-2])/2) for k in EVENTS if all(j in z for j in [k,k-1,k-2])]
            rr[name]={"eligible_cycles":len(cycles),"pulse":float(np.mean([a for a,b in cycles])) if cycles else None,"off":float(np.mean([b for a,b in cycles])) if cycles else None,"difference":float(np.mean([a-b for a,b in cycles])) if cycles else None}
        rr["diversity_bounds"]=np.mean(bounds,axis=0).tolist()
        allrows[gid]=rr
    for lane in ("first_trial","all_trials"):
        panel={};selected=first if lane=="first_trial" else set(g)
        for tr in TREAT:
            groups=sorted(i for i in selected if meta[i]["t"]==tr)
            d={"groups":len(groups)}
            for k in ("diversity_contraction","peer_edge_acquisition","previously_unseen_edge_acquisition"):
                q=[allrows[i][k] for i in groups if allrows[i][k]["eligible_cycles"]>0]
                d[k]={a:stat([x[a] for x in q]) for a in ["pulse","off","difference"]}
                d[k]["cycles"]=sum(x["eligible_cycles"] for x in q)
                d[k]["all5_groups"]=sum(x["eligible_cycles"]==5 for x in q)
            if groups:d["mean_diversity_bound"]=np.mean([allrows[i]["diversity_bounds"] for i in groups],axis=0).tolist()
            panel[tr]=d
        cs=[]
        for mem in (0,1):
            a=f"punctuatedVisibility {mem}"
            for ctl in ("fullVisibility","soloPlayers"):
                b=f"{ctl} {mem}";row={"memory":mem,"comparison":a+" minus "+b}
                for k in ("diversity_contraction","peer_edge_acquisition","previously_unseen_edge_acquisition"):
                    x=[allrows[i][k]["difference"] for i in selected if meta[i]["t"]==a and allrows[i][k]["difference"] is not None]
                    y=[allrows[i][k]["difference"] for i in selected if meta[i]["t"]==b and allrows[i][k]["difference"] is not None]
                    row[k]=contrast(x,y) if lane=="first_trial" else {"difference":float(np.mean(x)-np.mean(y))} if x and y else None
                p,q=panel[a].get("mean_diversity_bound"),panel[b].get("mean_diversity_bound")
                row["all_declared_group_missing_bounds"]=[p[0]-q[1],p[1]-q[0]] if p and q else None
                cs.append(row)
        panels[lane]={"treatments":panel,"contrasts":cs}
    return panels
def run():
    # Oracle: 25-edge cycle and deliberately broken cycle.
    edges={tuple(sorted((i,(i+1)%25))) for i in range(25)}
    r={k:int(e in edges) for k,e in zip(COLS,EDGES)}
    q,st=route(r);req(st=="complete" and len(q)==25 and dist(q,q)==0,"ORACLE")
    r[COLS[next(iter(q))]]=0;req(route(r)[0] is None,"INCOMPLETE_ORACLE")
    req(abs(1.5*.6-.3-.5*.8-((.6-.3)-(.8-.6)/2))<1e-12,"CONTRAST_ORACLE")
    url="https://dataverse.harvard.edu/api/access/datafile/3202088?format=original"
    raw=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"ResearchReplication/1.0"}),timeout=90).read()
    g,m,first,audit=read(raw);panel=analyze(g,m,first)
    return {"status":"OBSERVED_INTERMITTENT_EXPERIMENT_EDGE_REANALYSIS","source_doi":"10.7910/DVN/TSSQLY","source_sha256":HASH,"audit":audit,"panels":panel,"limits":["Round-state routes, not actual observed cognitive memory or cumulative vote stocks. Peer-compatible acquisition does not prove copying, unseen edges do not prove independent invention.","Exposure windows fixed by documented assignment. Contrast intermittent pulse versus adjacent off transitions and same rounds in controls; does not isolate order at equal total exposure or state. Own recall availability manipulated, not memory content.","Complete-route cycle eligibility post-treatment, possible missingness bias; conservative bounds for all declared groups over all cycles. First trial triads disjoint by participant, session clustering unknown; Welch intervals descriptive conditional on treating triads independent. All-trial means descriptive only due repeated persons, no participant-level inference.","Codebook optimum score not used here. No real market data, actual wagering or causal extrapolation to animals."]}
if __name__=="__main__":
    z=run();p=Path(sys.argv[1]);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(z,indent=2,allow_nan=False)+"\n");print(json.dumps(z,separators=(",",":"),allow_nan=False))
