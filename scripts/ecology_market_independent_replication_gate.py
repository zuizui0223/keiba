#!/usr/bin/env python3
"""Private external validation of stock-blind vs stock-known support bounds.
No provider scraping, outcomes, wagering, or raw unit outputs.
"""
import argparse, hashlib, itertools, json, math
from datetime import datetime
from pathlib import Path
import numpy as np
from ecology_market_new_arrival_bounds import Poly, vec, marginal, group, relative, direction, sign

TOL=2e-7
def require(x,msg):
    if not x: raise ValueError(msg)
def clock(v):
    t=datetime.fromisoformat(v.replace("Z","+00:00"))
    require(t.tzinfo is not None,"HOLD_NAIVE_CLOCK")
    return t.timestamp()
def close(a,b):
    require(abs(a-b)<=TOL,"HOLD_NUMERIC")
def contained(x,b):
    return b[0]-TOL<=x<=b[1]+TOL
def box(o,factor,tick,w):
    lo=factor/(o+tick+w);hi=factor/np.maximum(1.,o-w)
    require(np.all(lo>0) and np.all(lo<=hi) and lo.sum()<=1+TOL and hi.sum()>=1-TOL,"HOLD_QUOTE_SIMPLEX")
    return lo,hi
def known(poly,h):
    a=np.zeros(poly.k)
    a[2*poly.n]=1
    if poly.ratio:a[-1]=-h
    poly.E=np.vstack([poly.E,a]);poly.d=np.append(poly.d,0 if poly.ratio else h)
    return poly
def compare(blind,fixed,truth=None):
    require(blind[0]<=fixed[0]+TOL and blind[1]>=fixed[1]-TOL,"HOLD_KNOWN_NOT_SUBSET")
    if truth is not None:
        require(contained(truth,blind) and contained(truth,fixed),"HOLD_TRUTH_NOT_COVERED")
    return blind[1]-blind[0],fixed[1]-fixed[0]
def initial_stats():
    return {"metrics":0,"blind_width":0.,"known_width":0.,"truth_checks":0,"blind_sign_resolved":0,"known_sign_resolved":0}
def add(stats,b,k,t=None):
    bw,kw=compare(b,k,t)
    stats["metrics"]+=1;stats["blind_width"]+=bw;stats["known_width"]+=kw
    for prefix,v in [("blind",b),("known",k)]:
        s=sign(*v)
        if s:stats[prefix+"_sign_resolved"]+=1
        if t is not None and s:require(s==sign(t,t),"HOLD_WRONG_SIGN")
    if t is not None:stats["truth_checks"]+=1
def append_summary(dst,src):
    for k,v in src.items():dst[k]+=v
def validate_meta(meta,allow_fixture):
    require(meta["domain"] in ("pari_mutuel","cultural_choice"),"DOMAIN")
    require(meta["mode"] in ("exact_counts","quoted_totals"),"MODE")
    require(isinstance(meta["synthetic"],bool),"SYNTHETIC_FLAG")
    require(allow_fixture==meta["synthetic"],"FIXTURE_REAL_SEPARATION")
    for k in ("source_url","rights_evidence","roster_evidence","clock_basis","selection_rule"):
        require(isinstance(meta[k],str) and meta[k].strip(),"HOLD_PROVENANCE:"+k)
    require(meta["predeclared"] is True,"HOLD_UNFROZEN_SELECTION")
    require(meta["monotone_stock_documented"] is True,"HOLD_MONOTONICITY")
    if meta["mode"]=="quoted_totals":
        require(meta["domain"]=="pari_mutuel","HOLD_POOL_TYPE")
        require(meta["ordinary_payout_documented"] is True and meta["rounding_documented"] is True,"HOLD_PRICE_MODEL")
        require(0<meta["factor"]<=1 and 0<meta["tick"]<=.1,"HOLD_PAYOUT_PARAMS")
def read_state(x,ids,mode):
    total=x["total"]
    require(type(total)==int and total>0,"HOLD_TOTAL")
    key="counts" if mode=="exact_counts" else "quotes"
    require(set(x[key])==set(ids),"HOLD_ROSTER")
    raw=[x[key][i] for i in ids]
    if key=="counts":
        require(all(type(a)==int and a>=0 for a in raw) and sum(raw)==total,"HOLD_COUNTS")
    else:require(all(type(a) in (float,int) and math.isfinite(a) and a>=1 for a in raw),"HOLD_QUOTES")
    return np.array(raw,float),total
def validate_interval(row,meta):
    ids=row["roster"];require(len(ids)>=3 and len(ids)==len(set(ids)) and all(isinstance(i,str) and i for i in ids),"HOLD_DECLARED_ROSTER")
    a,b=row["before"],row["after"]
    if meta["domain"]=="pari_mutuel":
        u,v=clock(a["source_at"]),clock(b["source_at"]);r,s=clock(a["received_at"]),clock(b["received_at"]);end=clock(row["cutoff"])
        require(u<=r<s<end and u<v<=s,"HOLD_CLOCK_ORDER")
    else:require(type(a["event_index"])==int and type(b["event_index"])==int and 0<=a["event_index"]<b["event_index"],"HOLD_EVENT_ORDER")
    p,T0=read_state(a,ids,meta["mode"]);q,T1=read_state(b,ids,meta["mode"])
    require(T1>T0,"HOLD_NO_NEW_STOCK")
    if meta["mode"]=="exact_counts":require(np.all(q>=p),"HOLD_DECREASING_COUNT")
    return p,q,T0,T1
def actual_summary(p,q,T0,T1):
    a=(q-p)/(T1-T0);x=p/T0;y=q/T1
    require(np.all(a>=0),"HOLD_NEGATIVE_FLOW")
    close(float(a.sum()),1.)
    counts={"runner_intervals":len(a),"pair_intervals":0,"pair_positive_all_three":0,"absolute_gap_opposite":0,"stock_order_stable":0,"observed_incoming_rank_reversal":0,"observed_pair_attention_vs_internal_opposite":0,"individual_direction_nonzero":int(np.sum(np.abs(y-x)>TOL))}
    for i,j in itertools.combinations(range(len(a)),2):
        counts["pair_intervals"]+=1
        m0,m1,ma=x[i]+x[j],y[i]+y[j],a[i]+a[j]
        d0,d1=x[i]-x[j],y[i]-y[j]
        if min(m0,m1,ma)<=TOL:continue
        counts["pair_positive_all_three"]+=1
        r0,r1,ra=d0/m0,d1/m1,(a[i]-a[j])/ma
        close(d1,m1*r1)
        close((T0*m0*r0+(T1-T0)*ma*ra)/(T1*m1),r1)
        if (abs(d1)-abs(d0))*(abs(r1)-abs(r0))< -TOL*TOL:counts["absolute_gap_opposite"]+=1
        old,new,flow=sign(r0,r0),sign(r1,r1),sign(ra,ra)
        if old and old==new:
            counts["stock_order_stable"]+=1
            if flow==-old:counts["observed_incoming_rank_reversal"]+=1
            if sign(m1-m0,m1-m0)*old*sign(r1-r0,r1-r0)==-1:counts["observed_pair_attention_vs_internal_opposite"]+=1
    return counts,a
def check_masked(p,q,T0,T1,meta):
    mode=meta["mode"];n=len(p);h=T0/(T1-T0)
    truth=None
    if mode=="exact_counts":
        if np.any(p<=0) or np.any(q<=0):return {"status":"HOLD_ZERO_STOCK_FOR_PRICE_MASK"}
        truth=(q-p)/(T1-T0)
        factor,tick=.8,.1
        # Artificial display censoring only. No real price semantics inferred.
        x=np.floor((factor/(p/T0))/tick+1e-10)*tick;y=np.floor((factor/(q/T1))/tick+1e-10)*tick
    else:
        factor,tick=meta["factor"],meta["tick"];x,y=p,q
    if min(x.min(),y.min())<=1.1:return {"status":"HOLD_SPECIAL_PRICE"}
    result={}
    for label,w in [("floor",0.),("widened",.05)]:
        P,Q=box(x,factor,tick,w),box(y,factor,tick,w)
        if truth is not None:
            require(np.all(p/T0>=P[0]-TOL) and np.all(p/T0<=P[1]+TOL) and np.all(q/T1>=Q[0]-TOL) and np.all(q/T1<=Q[1]+TOL),"HOLD_MASK_TRUTH")
        m=Poly(P,Q);fixed=known(Poly(P,Q),h)
        require(m.max_h()>=h-TOL,"HOLD_TOTAL_INFEASIBLE")
        result[label]={k:initial_stats() for k in ("individual_share","pair_mass","pair_signed_difference","pair_relative")}
        for i in range(n):
            v=vec(n,i);add(result[label]["individual_share"],m.bounds(v),fixed.bounds(v),None if truth is None else float(truth@v))
        for i,j in itertools.combinations(range(n),2):
            v=vec(n,i,j);b,k=m.bounds(v),fixed.bounds(v);tm=None if truth is None else float(truth@v)
            add(result[label]["pair_mass"],b,k,tm)
            d=vec(n,i,j,-1)
            add(result[label]["pair_signed_difference"],m.bounds(d),fixed.bounds(d),None if truth is None else float(truth@d))
            if k[1]>TOL:
                rr=Poly(P,Q,(i,j));fr=known(Poly(P,Q,(i,j)),h)
                add(result[label]["pair_relative"],rr.bounds(d),fr.bounds(d),None if tm is None or tm<=TOL else float(truth@d/tm))
    return {"status":"ELIGIBLE_CONDITIONAL_BOUNDS","measurement":"artificial_mask" if truth is not None else "documented_quote_assumptions","models":result}
def analyze(data,allow_fixture=False):
    require(data["schema"]=="MARKET_EXTERNAL_REPLICATION_V1","SCHEMA")
    meta=data["metadata"];validate_meta(meta,allow_fixture)
    seen=set();clusters={};hold={};aggregate={};truth_counts={}
    for row in data["intervals"]:
        try:
            require(isinstance(row["cohort"],str) and isinstance(row["cluster"],str) and row["cohort"] and row["cluster"],"HOLD_CLUSTER")
            key=(row["cluster"],row["cohort"],json.dumps(row["before"],sort_keys=True),json.dumps(row["after"],sort_keys=True))
            require(key not in seen,"HOLD_DUPLICATE_INTERVAL");seen.add(key)
            p,q,T0,T1=validate_interval(row,meta)
        except (KeyError,ValueError,TypeError) as exc:
            k=str(exc) if str(exc).startswith("HOLD_") else "HOLD_SCHEMA_OR_VALUE"
            hold[k]=hold.get(k,0)+1;continue
        cl=clusters.setdefault(row["cluster"],{"valid_intervals":0,"bound_intervals":0,"actual":{},"bounds":{}});cl["valid_intervals"]+=1
        if meta["mode"]=="exact_counts":
            ts,_=actual_summary(p,q,T0,T1)
            for k,v in ts.items():cl["actual"][k]=cl["actual"].get(k,0)+v;truth_counts[k]=truth_counts.get(k,0)+v
        # Optimization failures are fail-closed, not silently removed.
        ans=check_masked(p,q,T0,T1,meta)
        if ans["status"]!="ELIGIBLE_CONDITIONAL_BOUNDS":
            k=ans["status"];hold[k]=hold.get(k,0)+1;continue
        cl["bound_intervals"]+=1
        for model,metrics in ans["models"].items():
            for k,s in metrics.items():
                for d in (aggregate,cl["bounds"]):
                    dest=d.setdefault(model,{}).setdefault(k,initial_stats());append_summary(dest,s)
    # Do not export cohort identifiers or individual observations.
    for d in [aggregate,*[c["bounds"] for c in clusters.values()]]:
        for m in d.values():
            for s in m.values():
                if s["metrics"]:
                    s["blind_width"]/=s["metrics"];s["known_width"]/=s["metrics"]
    return {"status":"SYNTHETIC_QA_ONLY" if allow_fixture else "EXTERNAL_SOURCE_CONDITIONAL_DESCRIPTIVE",
            "domain":meta["domain"],"mode":meta["mode"],"declared_intervals":len(data["intervals"]),
            "valid_intervals":sum(c["valid_intervals"] for c in clusters.values()),"bound_intervals":sum(c["bound_intervals"] for c in clusters.values()),
            "clusters":len(clusters),"hold_counts":hold,"exact_count_descriptive":truth_counts,"marginal_bounds":aggregate,
            "cluster_summaries_anonymous":list(clusters.values()),
            "limits":["Source rights and timestamps are supplied assertions, not independently attested by this tool.",
            "Artificial price masking of exact counts is measurement validation, not an actual market. Quoted totals without exact selection counts yield conditional intervals only.",
            "All widths marginal, not a joint composition. No individual probabilities, outcomes, prices, selection advice, causal or population inference.",
            "Intervals and within-cluster pairs dependent; no significance tests based on raw pair count."]}

def fixtures():
    meta={"domain":"cultural_choice","mode":"exact_counts","synthetic":True,"source_url":"fictional-fixture","rights_evidence":"fictional","roster_evidence":"fictional","clock_basis":"event_order","selection_rule":"fixed fictional intervals","predeclared":True,"monotone_stock_documented":True}
    def r(c,a,b,cluster="a"):
        ids=[str(i) for i in range(len(a))]
        return {"cluster":cluster,"cohort":c,"roster":ids,
          "before":{"event_index":sum(a),"total":sum(a),"counts":dict(zip(ids,a))},
          "after":{"event_index":sum(b),"total":sum(b),"counts":dict(zip(ids,b))}}
    data={"schema":"MARKET_EXTERNAL_REPLICATION_V1","metadata":meta,"intervals":[r("one",[100,50,25,25],[103,70,27,50]),r("two",[50,50,50,50],[56,51,80,63],"b"),r("zero",[0,40,60],[4,45,71],"b"),r("decreasing",[30,40,30],[29,60,41],"b")]}
    z=analyze(data,True)
    require(z["valid_intervals"]==3 and z["bound_intervals"]==2 and z["clusters"]==2,"FIXTURE_COVERAGE")
    require(z["hold_counts"].get("HOLD_DECREASING_COUNT")==1 and z["hold_counts"].get("HOLD_ZERO_STOCK_FOR_PRICE_MASK")==1,"FIXTURE_HOLDS")
    require(z["exact_count_descriptive"]["observed_incoming_rank_reversal"]>0,"FIXTURE_REVERSAL")
    for m in z["marginal_bounds"].values():
        for s in m.values():
            require(s["known_width"]<=s["blind_width"]+TOL and s["truth_checks"]>0,"FIXTURE_COVERAGE_BOUNDS")
    # A documented quote-total route on synthetic inputs; no claimed exact count truth.
    qm={**meta,"domain":"pari_mutuel","mode":"quoted_totals","clock_basis":"source_and_receipt","ordinary_payout_documented":True,"rounding_documented":True,"factor":.8,"tick":.1}
    x=r("q",[100,50,25,25],[103,70,27,50]);x["cutoff"]="2026-01-01T12:00:00+00:00"
    for k,t,rc in [("before","10:00","10:01"),("after","10:30","10:31")]:
        s=x[k];s["source_at"]="2026-01-01T"+t+":00+00:00";s["received_at"]="2026-01-01T"+rc+":00+00:00"
        s["quotes"]={u:math.floor((.8*s["total"]/v)/.1+1e-10)*.1 for u,v in s.pop("counts").items()}
    q=analyze({"schema":data["schema"],"metadata":qm,"intervals":[x]},True)
    require(q["bound_intervals"]==1 and not q["exact_count_descriptive"],"FIXTURE_QUOTE_ROUTE")
    return {"status":"SYNTHETIC_FIXTURES_ONLY","exact_counts":z,"quoted_totals":q}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--private-input",type=Path);p.add_argument("--aggregate-out",type=Path,required=True);p.add_argument("--synthetic-qa",action="store_true");args=p.parse_args()
    require(args.synthetic_qa != bool(args.private_input),"CHOOSE_ONE_MODE")
    if args.synthetic_qa:r=fixtures()
    else:
        # User-supplied authorized normalized data only; never fetch external raw data.
        raw=args.private_input.read_bytes();r=analyze(json.loads(raw),False);r["private_input_sha256"]=hashlib.sha256(raw).hexdigest()
    args.aggregate_out.parent.mkdir(parents=True,exist_ok=True)
    args.aggregate_out.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r,separators=(",",":"),allow_nan=False))
