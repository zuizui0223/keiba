#!/usr/bin/env python3
"""MovieLens 100K research-only exact-count and artificial-mask validation.
No ratings or user/item IDs exported. No actual market/choice-set inference.
"""
import hashlib, itertools, json, sys
from pathlib import Path
import numpy as np
from ecology_market_independent_replication_gate import append_summary, initial_stats, known, add, box, Poly, vec, TOL

DAY=86400; WEEK=7*DAY; BURN=28*DAY; REPS=499; SEED=20261129
def require(b,msg):
    if not b:raise ValueError(msg)
def read(path):
    x=np.loadtxt(path,dtype=np.int64,delimiter="\t")
    require(x.shape==(100000,4),"HOLD_SIZE")
    require(len(np.unique(x[:,0]))==943 and len(np.unique(x[:,1]))==1682,"HOLD_IDS")
    require(np.all((x[:,2]>=1)&(x[:,2]<=5)),"HOLD_SCORE")
    require(len(np.unique(x[:,:2],axis=0))==len(x),"HOLD_DUP_USER_ITEM")
    return x
def series(x,roster,start,stop,threshold=1):
    ids=np.full(int(x[:,1].max())+1,-1,int)
    ids[roster]=np.arange(len(roster))
    ix=ids[x[:,1]]
    keep=(ix>=0)&(x[:,3]<stop)&(x[:,2]>=threshold)
    y=x[keep];j=ix[keep]
    baseline=np.bincount(j[y[:,3]<start],minlength=len(roster))
    n=(stop-start)//WEEK
    post=y[:,3]>=start
    ixp=j[post]; w=(y[post,3]-start)//WEEK
    inc=np.zeros((n,len(roster)),dtype=np.int64)
    np.add.at(inc,(w,ixp),1)
    require(int(baseline.sum()+inc.sum())==len(y),"HOLD_COUNT_ACCOUNT")
    return baseline,inc,y[post,0],ixp,w
def evaluate(base,inc):
    n=len(base);i,j=np.triu_indices(n,k=1)
    stocks=np.vstack((base,base+np.cumsum(inc,axis=0)))
    out=[]
    for t,flow in enumerate(inc):
        p,q=stocks[t],stocks[t+1]
        T0,T1,N=int(p.sum()),int(q.sum()),int(flow.sum())
        require(T1-T0==N and np.all(q-p==flow),"HOLD_MASS")
        z={"pairs":len(i),"stable":0,"reversal":0,"nonaligned":0,"all_three_positive":0,"oriented_attention_internal_opposed":0,"individual_count":n,"individual_changed":0,"zero_incoming_pair":0}
        if min(T0,T1,N)==0:
            out.append({"status":"HOLD_ZERO_TOTAL","counts":z});continue
        x=p/T0;y=q/T1;a=flow/N
        m0=x[i]+x[j];m1=y[i]+y[j];ma=a[i]+a[j];d0=x[i]-x[j];d1=y[i]-y[j];da=a[i]-a[j]
        ok=(m0>0)&(m1>0);active=ok&(ma>0)
        r0=np.divide(d0,m0,out=np.zeros_like(d0),where=m0>0);r1=np.divide(d1,m1,out=np.zeros_like(d1),where=m1>0)
        ra=np.divide(da,ma,out=np.zeros_like(da),where=ma>0)
        require(np.max(np.abs((T0*x+N*a)/T1-y))<1e-12,"HOLD_STOCK_FLOW_IDENTITY")
        require(np.max(np.abs((T0*m0*r0+N*ma*ra)-T1*m1*r1))<1e-9,"HOLD_PAIR_IDENTITY")
        stable=active&(np.sign(p[i]-p[j])==np.sign(q[i]-q[j]))&(p[i]!=p[j])
        rev=stable&(np.sign(flow[i]-flow[j])==-np.sign(p[i]-p[j]))
        dd=np.abs(d1)-np.abs(d0);dr=np.abs(r1)-np.abs(r0)
        z.update(stable=int(stable.sum()),reversal=int(rev.sum()),nonaligned=int((ok&((dd>1e-12)&(dr< -1e-12)|(dd< -1e-12)&(dr>1e-12))).sum()),all_three_positive=int(active.sum()),oriented_attention_internal_opposed=int((stable&((m1-m0)*np.sign(d0)*(r1-r0)< -1e-12)).sum()),individual_changed=int((np.abs(y-x)>1e-12).sum()),zero_incoming_pair=int((ok&~active).sum()))
        out.append({"status":"OBSERVED","counts":z,"before_total":T0,"new_events":N,"reversal_fraction":z["reversal"]/z["stable"] if z["stable"] else None,"nonalignment_fraction":z["nonaligned"]/int(ok.sum()) if ok.sum() else None})
    return out
def combine(rows):
    return {k:sum(r["counts"][k] for r in rows) for k in rows[0]["counts"]}
def fractions(rows):
    keys=["reversal_fraction","nonalignment_fraction"]
    return np.array([np.mean([r[k] for r in rows if r.get(k) is not None]) for k in keys])
def permutation(base,inc,users,items,w,observed):
    # Within-user exchangeability conditional on the same selected roster
    # events and same event timestamps after the baseline. No exposure claims.
    rng=np.random.default_rng(SEED)
    order=np.argsort(users,kind="stable")
    groups=np.split(order,np.flatnonzero(np.diff(users[order]))+1)
    null=[];y=items.copy()
    for k in range(REPS):
        for g in groups:y[g]=rng.permutation(items[g])
        z=np.zeros_like(inc);np.add.at(z,(w,y),1)
        require(np.array_equal(z.sum(axis=0),inc.sum(axis=0)) and np.array_equal(z.sum(axis=1),inc.sum(axis=1)),"HOLD_NULL_MARGINS")
        null.append(fractions(evaluate(base,z)))
    null=np.array(null)
    return {key:{"observed":float(observed[i]),"null_mean":float(null[:,i].mean()),"null_q025_q975":np.quantile(null[:,i],[.025,.975]).tolist(),"upper_tail_mc_p":float((1+np.sum(null[:,i]>=observed[i]-1e-12))/(REPS+1)),"lower_tail_mc_p":float((1+np.sum(null[:,i]<=observed[i]+1e-12))/(REPS+1))} for i,key in enumerate(["equal_week_rank_reversal_fraction","equal_week_absolute_gap_nonalignment_fraction"])}
def check_masked_external(p,q,T0,T1,meta):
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
    result={};unbounded=[]
    for label,w in [("floor",0.),("widened",.05)]:
        P,Q=box(x,factor,tick,w),box(y,factor,tick,w)
        if truth is not None:
            require(np.all(p/T0>=P[0]-TOL) and np.all(p/T0<=P[1]+TOL) and np.all(q/T1>=Q[0]-TOL) and np.all(q/T1<=Q[1]+TOL),"HOLD_MASK_TRUTH")
        m=Poly(P,Q);fixed=known(Poly(P,Q),h)
        # h=1/(g-1) may be unbounded if quote boxes overlap.
        # Require the known-stock polytope to be feasible separately.
        try:
            require(m.max_h()>=h-TOL,"HOLD_TOTAL_INFEASIBLE")
        except ValueError as exc:
            if str(exc)!="HOLD_LP:3":raise
            unbounded.append(label)
        fixed.solve(np.zeros(fixed.k))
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
    return {"status":"ELIGIBLE_CONDITIONAL_BOUNDS","measurement":"artificial_mask" if truth is not None else "documented_quote_assumptions","models":result,"unbounded_h_models":unbounded}

def mask_validation(base,inc):
    # Six disjoint baseline-rank octets, four-week nonoverlapping increments.
    # Same real events; artificially rounded quotes, not real displayed odds.
    blocks=len(inc)//4;meta={"mode":"exact_counts"}
    aggregate={};nrows=0;holds={};raw_truth_checks=0;unbounded={"floor":0,"widened":0}
    for group in range(6):
        sl=slice(group*8,(group+1)*8)
        p=base[sl].copy()
        for t in range(blocks):
            q=p+inc[4*t:4*t+4,sl].sum(axis=0)
            nrows+=1
            if q.sum()<=p.sum():ans={"status":"HOLD_ZERO_INCREMENT"}
            else:ans=check_masked_external(p.astype(float),q.astype(float),int(p.sum()),int(q.sum()),meta)
            if ans["status"]!="ELIGIBLE_CONDITIONAL_BOUNDS":holds[ans["status"]]=holds.get(ans["status"],0)+1
            else:
                for model in ans["unbounded_h_models"]:unbounded[model]+=1
                for model,metrics in ans["models"].items():
                    for key,s in metrics.items():
                        dest=aggregate.setdefault(model,{}).setdefault(key,initial_stats());append_summary(dest,s)
                        raw_truth_checks+=s["truth_checks"]
            p=q
    for m in aggregate.values():
        for s in m.values():
            if s["metrics"]:s["blind_width"]/=s["metrics"];s["known_width"]/=s["metrics"]
    return {"declared_octet_intervals":nrows,"eligible":nrows-sum(holds.values()),"holds":holds,"truth_checks":raw_truth_checks,"unbounded_h_intervals":unbounded,"models":aggregate}
def run(path,readme):
    # User-supplied/retrieved original public source; no demographic file read.
    license_text=readme.read_text(encoding="utf-8").lower()
    require("may be used for any research" in license_text and "may not redistribute" in license_text,"HOLD_LICENSE_TEXT")
    x=read(path);first_day=int(x[:,3].min())//DAY*DAY;start=first_day+BURN
    # Exclude incomplete final day/week; cutoffs fixed before outcomes.
    last_complete_day=int(x[:,3].max())//DAY*DAY
    stop=start+((last_complete_day-start)//WEEK)*WEEK
    require(stop>start,"HOLD_WINDOW")
    early=x[x[:,3]<start]
    cnt=np.bincount(early[:,1],minlength=int(x[:,1].max())+1);roster=np.lexsort((np.arange(len(cnt)),-cnt))[:48]
    require(np.all(cnt[roster]>0) and np.all(roster>0),"HOLD_BASELINE_ROSTER")
    panels={}
    for threshold in [1,4]:
        base,inc,users,items,w=series(x,roster,start,stop,threshold)
        rows=evaluate(base,inc);obs=fractions(rows)
        out={"baseline_events":int(base.sum()),"heldout_events":int(inc.sum()),"complete_weeks":len(rows),"observed_week_count":sum(r["status"]=="OBSERVED" for r in rows),"totals":combine(rows),"equal_week_fractions":obs.tolist(),"weeks":rows}
        if threshold==1:
            out["within_user_null"]=permutation(base,inc,users,items,w,obs)
            out["artificial_mask_known_stock_validation"]=mask_validation(base,inc)
        panels["all_ratings" if threshold==1 else "ratings_4_or_5"]=out
    from datetime import datetime,timezone
    fmt=lambda t:datetime.fromtimestamp(int(t),timezone.utc).isoformat()
    return {"status":"MOVIELENS_EXTERNAL_OBSERVED_RATING_COUNTS","source":{"url":"https://files.grouplens.org/datasets/movielens/ml-100k/u.data","readme_url":"https://files.grouplens.org/datasets/movielens/ml-100k/README","data_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"readme_sha256":hashlib.sha256(readme.read_bytes()).hexdigest(),"rows":len(x),"users":943,"items":1682,"first_timestamp":fmt(x[:,3].min()),"last_timestamp":fmt(x[:,3].max())},"design":{"baseline_start":fmt(first_day),"analysis_start":fmt(start),"analysis_end_exclusive":fmt(stop),"baseline_days":28,"weeks":(stop-start)//WEEK,"roster_size":48,"null_reps":REPS,"seed":SEED,"mask_octets":6,"mask_window_weeks":4},"panels":panels,"limits":["Observed archived rating-event counts, not viewing decisions, displayed popularity, purchase preferences or actual market shares. Fixed top48 baseline subset, dataset-selected users, cumulative stock only since archive starts.","Within-user permutation tests timing under exchangeability conditional on user activity and rated items in selected roster; does not model exposure, item release or social information; not a causal social influence test. Weekly intervals and pairs dependent.","Mask prices are artificial; known-stock coverage tests solver and information loss, not empirical odds rounding. No source identifiers or ratings exported; no race data or betting advice."]}
if __name__=="__main__":
    result=run(Path(sys.argv[1]),Path(sys.argv[2]));out=Path(sys.argv[3]);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n");print(json.dumps(result,separators=(",",":"),allow_nan=False))
