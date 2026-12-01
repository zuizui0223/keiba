#!/usr/bin/env python3
"""Independent network experiment: historical vs current signal quality after shock.
Aggregate-only, not an actual horse-market or causal cognitive-memory estimate."""
import json,sys,math
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import t
from ecology_market_adaptive_shock_design import rows,missing,HASH
Q={"easy":1.,"medium":0.,"hard":-1.}
CONDITIONS={("1","dynamic"):20,("1","static"):20,("2","dynamic_full_feedback"):15,("2","dynamic_self_feedback"):15,("2","dynamic_no_feedback"):15}
WINDOWS={"pre":list(range(6,11)),"shock":[11],"early":list(range(12,16)),"late":list(range(16,21))}
PAIRS=[("1","dynamic","static"),("2","dynamic_full_feedback","dynamic_no_feedback"),("2","dynamic_full_feedback","dynamic_self_feedback")]
def req(a,m):
    if not a:raise ValueError(m)
def near(a,b,tol=1e-9):req(abs(a-b)<=tol,"IDENTITY")
def number(x):
    if missing(x):return None
    v=float(x);req(math.isfinite(v),"NONFINITE");return v
def stat(x):
    a=np.asarray(x,float);n=len(a)
    if not n:return {"n":0,"mean":None,"sd":None,"interval95":None}
    m=float(a.mean());s=float(a.std(ddof=1)) if n>1 else None
    d=float(t.ppf(.975,n-1)*s/math.sqrt(n)) if n>1 else None
    return {"n":n,"mean":m,"sd":s,"interval95":[m-d,m+d] if d is not None else None,"positive":int((a>1e-10).sum()),"negative":int((a< -1e-10).sum())}
def contrast(a,b):
    A,B=stat(a),stat(b)
    if min(A["n"],B["n"])<2:return {"status":"HOLD"}
    d=A["mean"]-B["mean"];v=A["sd"]**2/A["n"];w=B["sd"]**2/B["n"]
    if v+w==0:return {"difference":d,"interval95":[d,d]}
    df=(v+w)**2/(v*v/(A["n"]-1)+w*w/(B["n"]-1));rad=float(t.ppf(.975,df)*math.sqrt(v+w))
    return {"difference":d,"interval95":[d-rad,d+rad],"df":df}
def measure_edges(e,q):
    # Relative weighting above equally weighting all twelve members.
    return float(np.mean([q[j] for i,j in e])-np.mean(list(q.values()))) if e else None
def performance(a,b,y):
    a=np.asarray(a,float);b=np.asarray(b,float);n=len(a)
    req(n==len(b) and n>0,"PERF_SIZE")
    ai,bi=a-y,b-y
    gi=float(ai.mean()**2-bi.mean()**2)
    di=float(ai.var()-bi.var())
    mi=float(np.mean(ai**2)-np.mean(bi**2))
    near(mi,gi+di)
    return {"n_paired":n,"collective_squared_error_gain":gi,"dispersion_reduction":di,"individual_mse_gain":mi,"individual_mae_gain":float(np.mean(np.abs(ai)-np.abs(bi))),"collective_mae_gain":float(abs(ai.mean())-abs(bi.mean())),"independent_group_squared_error":float(ai.mean()**2),"revised_group_squared_error":float(bi.mean()**2),"contraction_wrong_direction":int(di>1e-10 and gi< -1e-10),"contraction":int(di>1e-10)}
def tests():
    q={"a":1.,"b":-1.};near(measure_edges({("b","a")},q),1.)
    p=performance([-1.,1.],[1.,1.],0.)
    near(p["collective_squared_error_gain"],-1.);near(p["dispersion_reduction"],1.);near(p["individual_mse_gain"],0.);req(p["contraction_wrong_direction"]==1,"DIRECTION_ORACLE")
    p=performance([.5,1.],[0.,0.],0.);req(p["individual_mse_gain"]>0 and p["collective_squared_error_gain"]>0,"GAIN_ORACLE")
def read():
    data=rows();games=defaultdict(lambda:defaultdict(dict));aud=Counter();people=defaultdict(set)
    for x in data:
        c=(x["study"],x["condition"])
        if c not in CONDITIONS:aud["excluded_solo_rows"]+=1;continue
        key=(*c,x["game_id"]);r=int(x["round_index"]);u=x["player_id"]
        req(1<=r<=20 and u not in games[key][r],"GRAIN")
        req(x["difficulty"] in Q,"QUALITY")
        req(int(x["round_after_shock"])==(r-1)%10+1,"SHOCK_PHASE")
        a=number(x["independent_guess"]);b=number(x["revised_guess"]);y=number(x["correct_answer"])
        req(y is not None and abs(y)<=1+1e-9,"CORRECT_RANGE")
        for val,col in [(a,"independent_error"),(b,"revised_error")]:
            if val is None:
                aud["missing_"+col]+=1;continue
            req(abs(val)<=1+1e-9,"GUESS_RANGE")
            err=number(x[col])
            if err is None:aud["missing_reported_"+col]+=1
            else:
                aud["error_checks"]+=1
                if abs(err-abs(val-y))>1e-6:aud["reported_error_disagreement"]+=1
        peers=[x["alter_"+str(i)] for i in range(1,4) if not missing(x["alter_"+str(i)])]
        req(len(peers)==len(set(peers)) and u not in peers,"ALTER_DUP_OR_SELF")
        games[key][r][u]={"q":Q[x["difficulty"]],"a":a,"b":b,"y":y,"peers":peers,"degree":number(x["in_degree"])}
        people[u].add(key);aud["network_rows"]+=1
    req(Counter(k[:2] for k in games)==Counter(CONDITIONS),"GAME_COUNTS")
    aud["distinct_network_people"]=len(people);aud["repeated_across_games"]=sum(len(v)>1 for v in people.values())
    return games,aud
def game_analysis(key,r,aud):
    ids=set(r[1]);req(len(ids)==12 and set(r)==set(range(1,21)) and all(set(x)==ids for x in r.values()),"ROSTER")
    old={u:r[1][u]["q"] for u in ids};new={u:r[11][u]["q"] for u in ids}
    for k in range(1,21):
        req(all(r[k][u]["q"]==(old if k<=10 else new)[u] for u in ids),"QUALITY_NOT_CONSTANT_IN_HALF")
    req(Counter(old.values())==Counter({-1.:4,0.:4,1.:4}) and Counter(new.values())==Counter({-1.:4,0.:4,1.:4}),"QUALITY_BALANCE")
    aud["quality_switched_people"]+=sum(old[u]!=new[u] for u in ids)
    aud["unchanged_quality_people"]+=sum(old[u]==new[u] for u in ids)
    E={};out={}
    for k in range(1,21):
        z=r[k];ys={a["y"] for a in z.values()};req(len(ys)==1,"TASK_ANSWER")
        e={(u,v) for u,a in z.items() for v in a["peers"]};req(all(v in ids for u,v in e),"ALTER_JOIN");req(len(e)>0,"EMPTY_NETWORK")
        indeg=Counter(v for u,v in e)
        for u,a in z.items():
            aud["degree_checks"]+=1
            if a["degree"]!=indeg[u]:aud["degree_disagreement"]+=1
        E[k]=e;cur=old if k<=10 else new
        o=measure_edges(e,old);n=measure_edges(e,new)
        q={"old_quality_alignment":o,"new_quality_alignment":n,"new_minus_old":n-o,"current_quality_alignment":measure_edges(e,cur),"edge_count":len(e),"degree_hhi":sum((indeg[u]/len(e))**2 for u in ids)}
        # Actual replacement of edges, normalized by present/previous edge sets.
        # Added-minus-removed quality is a descriptive diagnostic, not a causal effect.
        if k>1:
            added=e-E[k-1];removed=E[k-1]-e
            q["edge_churn"]=len(e^E[k-1])/len(e|E[k-1])
            q["old_edge_retention"]=len(e&E[10])/len(E[10]) if k>=11 else None
            q["added_edges"]=len(added);q["removed_edges"]=len(removed)
            q["net_new_quality_weight_shift"]=measure_edges(e,new)-measure_edges(E[k-1],new)
            if added and removed:q["replacement_quality_difference"]=float(np.mean([cur[v] for u,v in added])-np.mean([cur[v] for u,v in removed]))
        p=[a for a in z.values() if a["a"] is not None and a["b"] is not None]
        if p:
            q.update(performance([a["a"] for a in p],[a["b"] for a in p],next(iter(ys))))
            aud["performance_game_rounds"]+=1;aud["paired_observations"]+=len(p)
            aud["complete_performance_game_rounds"]+=int(len(p)==12)
            aud["mse_identity_checks"]+=1
        else:aud["empty_performance_game_rounds"]+=1
        out[k]=q
    if key[1]=="static":req(all(e==E[1] for e in E.values()),"STATIC_NETWORK_CHANGED")
    aud["shock_edges_identical_to_pre"]+=int(E[11]==E[10])
    aud["shock_games"]+=1
    return out
METRICS=("old_quality_alignment","new_quality_alignment","new_minus_old","current_quality_alignment","edge_count","degree_hhi","edge_churn","old_edge_retention","replacement_quality_difference","collective_squared_error_gain","dispersion_reduction","individual_mse_gain","individual_mae_gain","collective_mae_gain","independent_group_squared_error","revised_group_squared_error")
PERF=set(METRICS[9:])
def window(r,kk,m,lane):
    values=[r[k][m] for k in kk if r[k].get(m) is not None and (m not in PERF or lane!="complete" or r[k].get("n_paired")==12)]
    # Require the entire declared window, no selective missing rounds;
    # replacement quality has structurally undefined values: available only, reported separately.
    if m=="replacement_quality_difference":return float(np.mean(values)) if values else None
    return float(np.mean(values)) if len(values)==len(kk) else None
def collect(games,condition,metric,w,lane):
    return [a for key,r in games.items() if key[:2]==condition and (a:=window(r,WINDOWS[w],metric,lane)) is not None]
def change(games,condition,metric,w1,w0,lane):
    v=[]
    for key,r in games.items():
        if key[:2]!=condition:continue
        a,b=window(r,WINDOWS[w1],metric,lane),window(r,WINDOWS[w0],metric,lane)
        if a is not None and b is not None:v.append(a-b)
    return v
def run():
    tests();raw,aud=read();games={key:game_analysis(key,r,aud) for key,r in raw.items()}
    panels={};contrasts=[]
    for c in CONDITIONS:
        out={}
        for lane in ("available","complete"):
            ms=METRICS if lane=="available" else [m for m in METRICS if m in PERF]
            out[lane]={"windows":{w:{m:stat(collect(games,c,m,w,lane)) for m in ms} for w in WINDOWS},"late_minus_shock":{m:stat(change(games,c,m,"late","shock",lane)) for m in ms},"shock_minus_pre":{m:stat(change(games,c,m,"shock","pre",lane)) for m in ms}}
        time=[]
        for k in range(1,21):
            rr=[r[k] for key,r in games.items() if key[:2]==c]
            line={"round":k}
            for m in ("old_quality_alignment","new_quality_alignment","new_minus_old","current_quality_alignment","collective_squared_error_gain","dispersion_reduction","individual_mse_gain","collective_mae_gain","edge_churn","old_edge_retention"):
                line[m]=stat([a[m] for a in rr if a.get(m) is not None])
            time.append(line)
        out["rounds"]=time
        # Ratio of observed game-round contraction events, report equal-game means.
        for w,kk in WINDOWS.items():
            frac=[];n=0;wrong=0
            for key,r in games.items():
                if key[:2]!=c:continue
                d=[r[k] for k in kk if r[k].get("contraction")==1]
                n+=len(d);wrong+=sum(x["contraction_wrong_direction"] for x in d)
                if d:frac.append(sum(x["contraction_wrong_direction"] for x in d)/len(d))
            out.setdefault("nonalignment",{})[w]={"contraction_game_rounds":n,"accuracy_worsened":wrong,"equal_game_fraction":stat(frac)}
        panels["/".join(c)]=out
    for study,a,b in PAIRS:
        A,B=(study,a),(study,b)
        for m in ["new_minus_old","new_quality_alignment","old_quality_alignment","current_quality_alignment","collective_squared_error_gain","dispersion_reduction","individual_mse_gain","collective_mae_gain"]:
            for lane in (["available","complete"] if m in PERF else ["available"]):
                for w in ("shock","late"):
                    contrasts.append({"study":study,"A":a,"B":b,"metric":m,"lane":lane,"window":w,"contrast":contrast(collect(games,A,m,w,lane),collect(games,B,m,w,lane))})
                contrasts.append({"study":study,"A":a,"B":b,"metric":m,"lane":lane,"window":"late_minus_shock","contrast":contrast(change(games,A,m,"late","shock",lane),change(games,B,m,"late","shock",lane))})
    # Missing participant outcomes remain missing, not imputed; exact decomposition on matched available people.
    return {"status":"OBSERVED_ADAPTIVE_SHOCK_REANALYSIS","source_sha256":HASH,"audit":dict(aud),"games":len(games),"panels":panels,"contrasts":contrasts,"limits":["Original static/dynamic and feedback randomized packages; signal-quality labels easy/medium/hard coded 1/0/-1, equal weight benchmark. Old/new labels fixed by halves; future labels used only retrospectively, not a prediction.","Reconstructed outgoing alter edges are documented round-specific network; compare reported indegree, not removed mislabeled alter guesses. Alignment is association with objective assigned signal quality, not actual cognitive weight.","No unannounced-shock no-treatment comparison; stage trajectories may include task/learning changes. Equal-game Welch/t intervals descriptive, no exact assignment test or multiplicity correction. Report all contrasts; no causal mediation or fitted memory trace.","Paired independent and revised observations only. Available lane requires each round in window has at least one pair; complete lane requires all 12 in all rounds, post-treatment selection. Missing outcomes not bounded, complete lane may have limited support.","Accuracy and dispersion decomposition exact for matched same-person roster; not independent pair inference. No actual horse market, race prediction or wagering."]}
def scalar(x):
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x).__name__)
if __name__=="__main__":
    z=run();p=Path(sys.argv[1]);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(z,indent=2,allow_nan=False,default=scalar)+"\n")
    # Compact receipt includes all window/contrast results, exclude repeated round profiles.
    print("RESULT "+json.dumps({**z,"panels":{k:{a:b for a,b in v.items() if a!="rounds"} for k,v in z["panels"].items()}},separators=(",",":"),allow_nan=False,default=scalar))
