#!/usr/bin/env python3
"""Independent randomized network experiment: present composition and prior history.
No raw individual outputs, no causal memory claim."""
import csv,hashlib,io,json,math,sys,zipfile
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from scipy.stats import binomtest,wilcoxon
HASH="eb2291329a94f860e3beef440a2208f56806916ad2d66edfabbb6b26bd2870d2"
CSV_HASH="c685633d725981d8350275539bd3a7aaf01c29708dd7624d3cbee40de1f82b22"
CONDS=("Efficient","Inefficient")
def req(x,m):
    if not x:raise ValueError(m)
def digest(b):return hashlib.sha256(b).hexdigest()
def read(path):
    raw=path.read_bytes();req(digest(raw)==HASH,"HOLD_ARCHIVE_HASH")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        b=z.read("S1_Dataset.csv")
        req(digest(b)==CSV_HASH,"HOLD_CSV_HASH")
        req(digest(z.read("README.txt"))=="ac468967f98a39dd3a68a8daa599111786ecc152a884087bc8b342cf7d6f8432","HOLD_README_HASH")
    r=list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
    req(len(r)==2566,"HOLD_ROW_COUNT")
    panels=defaultdict(lambda:defaultdict(dict));seen=set()
    for a in r:
        t=int(a["trial"]);k=int(a["round"]);g=a["condition"];u=a["node_id"].strip();s=a["bitstring"].strip();act=a["action"].strip()
        v=float(a["bic"]);opt=float(a["best_possible_bic"])
        req(g in CONDS and 0<=k<=15 and u and s and set(s)<=set("01") and math.isfinite(v) and math.isfinite(opt),"HOLD_VALUE")
        req(act in ("I","F","S","C","E") or (act.startswith("R") and set(act[1:])<=set("01")),"HOLD_ACTION")
        req((k==0)==(act=="I"),"HOLD_INITIAL_ACTION")
        key=(t,g,k,u);req(key not in seen,"HOLD_DUPLICATE");seen.add(key)
        panels[t,g][k][u]={"s":s,"v":v,"opt":opt,"act":act[0]}
    req(len(panels)==16 and len({t for t,g in panels})==8,"HOLD_PANEL")
    return panels
def comp(r):
    n=len(r);req(n>0,"HOLD_EMPTY_ROUND")
    co=Counter(a["s"] for a in r.values())
    hh=sum((v/n)**2 for v in co.values())
    q=[a["v"] for a in r.values()];s=list(co)
    # Pair-distance over all observed participant pairs (including identical solutions).
    denom=n*(n-1)/2;dist=0.
    for i in range(len(s)):
        for j in range(i):
            req(len(s[i])==len(s[j]),"HOLD_BIT_LENGTH")
            dist+=co[s[i]]*co[s[j]]*sum(a!=b for a,b in zip(s[i],s[j]))/len(s[i])
    return {"n":n,"distinct":len(co),"hhi":hh,"hamming":dist/denom if denom else None,"mean_bic":float(np.mean(q)),"best_bic":min(q),"copy":sum(a["act"]=="C" for a in r.values()),"explore":sum(a["act"] in ("E","R") for a in r.values()),"forced":sum(a["act"]=="F" for a in r.values()),"freq":co}
def bounds(c,N):
    # Full initial-roster HHI, if all missing states are unobserved.
    m=N-c["n"];req(m>=0,"HOLD_COHORT")
    s=sum(v*v for v in c["freq"].values())
    lo=(s+m)/N**2
    hi=(s+2*m*max(c["freq"].values())+m*m)/N**2
    req(lo<=hi+1e-12,"HOLD_BOUNDS")
    return [lo,hi]
def ci(x):
    a=np.asarray(x,float)
    if not len(a):return None
    return {"n":len(a),"mean":float(a.mean()),"median":float(np.median(a)),"min":float(a.min()),"max":float(a.max()),"positive":int((a>1e-10).sum()),"negative":int((a< -1e-10).sum()),"zero":int((np.abs(a)<=1e-10).sum())}
def pair_summary(a):
    o=ci(a);z=np.asarray(a);p=o["positive"];n=o["negative"];o["two_sided_sign_p"]=float(binomtest(p,p+n,.5).pvalue) if p+n else 1.
    return o
def panel_stats(panels):
    trial_out=[];features=[];audit={"expected_rows":0,"observed_rows":0,"missing_rows":0,"complete_groups":0,"complete_pair_rounds":0,"initial_roster_unknown_ids":0,"score_increase_adjacent":0,"adjacent_comparisons":0,"copy_same_solution":0,"copy_adjacent":0,"missing_rounds":0,"baseline_multiset_equal":0,"nominal_roster_size_sum":0}
    for t in sorted({t for t,g in panels}):
        ps={g:panels[t,g] for g in CONDS}
        req(all(0 in a for a in ps.values()),"HOLD_NO_BASELINE")
        ids={g:set(a[0]) for g,a in ps.items()};N={g:len(ids[g]) for g in CONDS}
        req(N[CONDS[0]]==N[CONDS[1]] and N[CONDS[0]] in (10,20),"HOLD_BASELINE_SIZE")
        N=N[CONDS[0]];audit["nominal_roster_size_sum"]+=2*N
        a0,b0=[Counter(x["s"] for x in ps[g][0].values()) for g in CONDS];equal=a0==b0
        audit["baseline_multiset_equal"]+=int(equal)
        req(equal,"HOLD_INITIAL_SOLUTION_MULTISET")
        all0=[a["v"] for g in CONDS for a in ps[g][0].values()]
        opts={a["opt"] for g in CONDS for r in ps[g].values() for a in r.values()}
        req(len(opts)==1,"HOLD_OPTIMUM");opt=next(iter(opts))
        scale=max(all0)-min(all0)
        req(scale>1e-10,"HOLD_NO_BASELINE_RANGE")
        group={}
        for g in CONDS:
            p=ps[g];audit["expected_rows"]+=16*N;audit["observed_rows"]+=sum(len(r) for r in p.values())
            unknown=set().union(*(set(r) for r in p.values()))-ids[g];audit["initial_roster_unknown_ids"]+=len(unknown);req(not unknown,"HOLD_ROSTER_CHANGE")
            audit["complete_groups"]+=int(len(p)==16 and all(len(p[k])==N for k in range(16)))
            seen=set();visited=Counter();history_hhi=[];past={u:[] for u in ids[g]};rounds=[]
            for k in range(16):
                if k not in p:
                    audit["missing_rounds"]+=1;rounds.append(None);continue
                r=p[k];v=comp(r)
                # Newly observed adopted solutions; not unobserved attempts.
                unseen=set(v["freq"])-seen
                seen|=set(v["freq"])
                row={a:v[a] for a in ["n","distinct","hhi","hamming","copy","explore","forced"]}
                row.update(new_adopted=len(unseen) if k else 0,cumulative_adopted=len(seen),hhi_full_bounds=bounds(v,N),mean_gap=(v["mean_bic"]-opt)/scale,best_gap=(v["best_bic"]-opt)/scale)
                rounds.append(row)
                # Next-round copy indicator; all predictors as of k, never next state.
                # History features use only rounds strictly before k, complete own prefix required.
                if 2<=k<15 and k+1 in p and history_hhi:
                    for u,a in r.items():
                        h=past[u]
                        if u not in p[k+1] or len(h)!=k:continue
                        target=p[k+1][u]["act"]
                        q=np.array([z["v"] for z in r.values()])
                        x=[(k+1)/15,float(g=="Inefficient"),v["n"]/N,(a["v"]-opt)/scale,float(np.mean(q<a["v"])),v["freq"][a["s"]]/v["n"],v["hhi"],float(a["act"]=="C"),float(a["act"] in ("E","R")),float(a["act"]=="F")]
                        z=[sum(hh["act"]=="C" for hh in h)/len(h),len({hh["s"] for hh in h})/len(h),(float(np.mean([hh["v"] for hh in h]))-opt)/scale,float(np.mean(history_hhi)),visited[a["s"]]/sum(visited.values()),len(visited)/(N*k)]
                        features.append({"trial":t,"x":x,"z":z,"y":int(target=="C"),"forced":target=="F","full_current":len(r)==N})
                if k and k-1 in p:
                    for u,a in r.items():
                        if u not in p[k-1]:continue
                        old=p[k-1][u];audit["adjacent_comparisons"]+=1
                        audit["score_increase_adjacent"]+=int(a["v"]>old["v"]+1e-8)
                        if a["act"]=="C":
                            audit["copy_adjacent"]+=1;audit["copy_same_solution"]+=int(a["s"]==old["s"])
                for u,a in r.items():past[u].append(a)
                visited.update(v["freq"]);history_hhi.append(v["hhi"])
            group[g]=rounds
        pairrows=[]
        for k,(a,b) in enumerate(zip(group[CONDS[0]],group[CONDS[1]])):
            if a is None or b is None:continue
            audit["complete_pair_rounds"]+=int(a["n"]==b["n"]==N)
            # Inefficient minus efficient; HHI negative means more diverse.
            z={key:b[key]-a[key] for key in ("hhi","hamming","mean_gap","best_gap","new_adopted","cumulative_adopted") if a[key] is not None and b[key] is not None}
            z["hhi_full_diff_bounds"]=[b["hhi_full_bounds"][0]-a["hhi_full_bounds"][1],b["hhi_full_bounds"][1]-a["hhi_full_bounds"][0]]
            z["copy_rate"]=b["copy"]/b["n"]-a["copy"]/a["n"];z["explore_rate"]=b["explore"]/b["n"]-a["explore"]/a["n"]
            pairrows.append({"round":k,"complete":a["n"]==b["n"]==N,**z})
        trial_out.append({"trial":t,"initial_n":N,"rounds":pairrows,"coverage":{g:[None if z is None else z["n"] for z in group[g]] for g in CONDS}})
    audit["missing_rows"]=audit["expected_rows"]-audit["observed_rows"];req(audit["observed_rows"]==2566,"HOLD_COUNT_ACCOUNT")
    return trial_out,features,audit
def summaries(trials):
    out={}
    for label,rr in [("early",range(1,6)),("late",range(11,16)),("final",[15])]:
        out[label]={}
        for lane in ("available","complete"):
            cells={}
            for key in ("hhi","hamming","mean_gap","best_gap","new_adopted","cumulative_adopted","copy_rate","explore_rate"):
                a=[]
                for t in trials:
                    rows=[r[key] for r in t["rounds"] if r["round"] in rr and key in r and (lane=="available" or r["complete"])]
                    if rows:a.append(float(np.mean(rows)))
                cells[key]=pair_summary(a) if a else None
            # HHI identification under arbitrary missing roster states; no imputation.
            b=[]
            for t in trials:
                q=[r["hhi_full_diff_bounds"] for r in t["rounds"] if r["round"] in rr and (lane=="available" or r["complete"])]
                if q:b.append(np.mean(q,axis=0))
            cells["hhi_missing_robust"]={"trials":len(b),"negative":sum(v[1]<-1e-10 for v in b),"positive":sum(v[0]>1e-10 for v in b),"unresolved":sum(v[0]<=1e-10 and v[1]>=-1e-10 for v in b)}
            out[label][lane]=cells
    return out
def logloss(y,p):
    p=np.clip(p,1e-12,1-1e-12);return float(-np.mean(y*np.log(p)+(1-y)*np.log1p(-p)))
def predict(features):
    out={}
    for lane in ("all","exclude_forced","complete_current"):
        f=[a for a in features if (lane!="exclude_forced" or not a["forced"]) and (lane!="complete_current" or a["full_current"])]
        tr=np.array([a["trial"] for a in f]);y=np.array([a["y"] for a in f]);x=np.array([a["x"] for a in f]);z=np.array([a["z"] for a in f]);rows=[]
        for t in np.unique(tr):
            train=tr!=t;test=~train
            req(len(np.unique(y[train]))==2,"HOLD_TRAIN_CLASS")
            losses=[]
            for X in (x,np.column_stack([x,z])):
                sc=StandardScaler().fit(X[train]);mod=LogisticRegression(C=1.,max_iter=2000,solver="lbfgs",tol=1e-9).fit(sc.transform(X[train]),y[train])
                pr=mod.predict_proba(sc.transform(X[test]))[:,1];losses.append(logloss(y[test],pr))
            rows.append({"trial":int(t),"n":int(test.sum()),"copy_n":int(y[test].sum()),"state":losses[0],"state_history":losses[1],"gain":losses[0]-losses[1]})
        out[lane]={"n":len(f),"copy_n":int(y.sum()),"trials":rows,"equal_trial_logloss_gain":ci([r["gain"] for r in rows]),"mean_state_logloss":float(np.mean([r["state"] for r in rows])),"mean_state_history_logloss":float(np.mean([r["state_history"] for r in rows]))}
    return out
def tests():
    a={"freq":Counter({"a":2,"b":1}),"n":3};req(np.allclose(bounds(a,4),[6/16,10/16]),"HOLD_HHI_ORACLE")
    b={"u":{"s":"00","v":0,"act":"I"},"v":{"s":"11","v":1,"act":"I"}}
    req(comp(b)["hamming"]==1 and comp(b)["hhi"]==.5,"HOLD_DISTANCE_ORACLE")
def run(path):
    tests();p=read(path);tr,f,audit=panel_stats(p)
    return {"status":"OBSERVED_RANDOMIZED_NETWORK_EXPERIMENT_REANALYSIS","source":{"doi":"10.1371/journal.pone.0237978.s012","archive_sha256":HASH,"csv_sha256":CSV_HASH,"data_rows":2566},"qa":{"source_hashes":True,"unique_rows":True,"baseline_roster_and_multiset":True,"analytic_oracles":True,"past_only_predictors":True},"audit":audit,"paired_trial_summaries":summaries(tr),"copy_prediction":predict(f),"trial_round_aggregates":tr,"limits":["Randomized static network packages (global top4 vs lattice local4), not network switching or actual current display exposure logs; no evidence for causal individual memory.","Observed round states, not cumulative vote stocks. Repeated adopted solutions count as repeated states; cumulative distinct counts are observed lower bounds, not total attempted solutions.","Missing participant-round states retained in coverage, available-case summaries and HHI bounds. Complete-case sensitivity is post-treatment selection. Trial-paired sign p-values assume independent symmetric signs, not exact participant assignment randomization; multiple endpoints exploratory.","Prediction uses retrospective data and complete own prefix; conditioning on prior observed behavior, group BIC and actual group composition (not known to all subjects). LOTO fits overlap; predictive increment not causal memory identification, no independence-based pair-level p-values.","No actual horse market, wagering or race prediction; only anonymous trial-level aggregates."]}
def json_scalar(x):
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x).__name__)
if __name__=="__main__":
    z=run(Path(sys.argv[1]));out=Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(z,indent=2,allow_nan=False,default=json_scalar)+"\n")
    # Keep logs compact and avoid raw source records.
    print(json.dumps({k:v for k,v in z.items() if k!="trial_round_aggregates"},separators=(",",":"),allow_nan=False,default=json_scalar))
