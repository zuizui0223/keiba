#!/usr/bin/env python3
"""Research only: timing diagnostics and synthetic positive controls on rating counts.
No real social influence identification or participant/item outputs.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from ecology_market_movielens_external_counts import read,series,evaluate,combine,fractions,DAY,WEEK,BURN
SEED=20261129; NULL=499; SIM=128; CONTROL_SEED=20261203
ALPHAS=(-1.,0.,.5,1.,2.)
def req(x,msg):
    if not x: raise ValueError(msg)
def near(a,b,tol=1e-10):
    req(np.allclose(a,b,atol=tol,rtol=0), "HOLD_PARITY")
def setup(x):
    start=int(x[:,3].min())//DAY*DAY+BURN
    stop=start+((int(x[:,3].max())//DAY*DAY-start)//WEEK)*WEEK
    cnt=np.bincount(x[x[:,3]<start,1],minlength=int(x[:,1].max())+1)
    roster=np.lexsort((np.arange(len(cnt)),-cnt))[:48]
    base,inc,u,item,w=series(x,roster,start,stop,1)
    uid,ui=np.unique(u,return_inverse=True)
    n=len(uid);nt=len(inc);k=len(roster)
    R=np.zeros((n,k),bool);R[ui,item]=1
    req(int(R.sum())==len(u),"HOLD_DUP_USER_ITEM")
    K=np.zeros((nt,n),np.int64);np.add.at(K,(w,ui),1)
    obs=np.zeros((nt,n,k),bool);obs[w,ui,item]=1
    req(np.array_equal(obs.sum(axis=2),K) and np.array_equal(obs.sum(axis=0),R),"HOLD_CHOICE_COUNTS")
    return base,inc,u,ui,item,w,R,K,obs
def score_step(R,C,k,lognow,logbase):
    # Uniform k-subset conditional on remaining ultimately-rated items.
    # Exact finite-population covariance; no current exposure/eligibility claim.
    m=R.sum(axis=1).astype(float);safe=np.maximum(m,1)
    req(np.all(k<=m),"HOLD_K")
    frac=k/safe
    expected=frac[:,None]*R
    err=C.astype(float)-expected
    sc=np.array([np.sum(err*lognow),np.sum(err*logbase)])
    u=(R@lognow)/safe;v=(R@logbase)/safe
    vx=(R@(lognow**2))/safe-u*u;vb=(R@(logbase**2))/safe-v*v
    cov=(R@(lognow*logbase))/safe-u*v
    f=np.divide(k*(m-k),m-1,out=np.zeros_like(m),where=m>1)
    V=np.array([[f@vx,f@cov],[f@cov,f@vb]])
    return sc,V,int(k[(k>0)&(k<m)].sum()),int(np.sum((k>0)&(k<m)))
def diagnostics(base,R,K,choices):
    rem=R.copy();stock=base.astype(float).copy();b=np.log(base.astype(float)+1)
    S=np.zeros(2);V=np.zeros((2,2));movable=groups=0;inc=[]
    for t,k in enumerate(K):
        C=choices[t]
        req(np.all(~C|rem) and np.array_equal(C.sum(axis=1),k),"HOLD_REMAINING")
        x=np.log(stock+1)
        s,v,m,g=score_step(rem,C,k,x,b);S+=s;V+=v;movable+=m;groups+=g
        flow=C.sum(axis=0);inc.append(flow);stock+=flow;rem&=~C
    req(not rem.any(),"HOLD_UNASSIGNED")
    inc=np.array(inc)
    near(inc.sum(axis=0),R.sum(axis=0));near(inc.sum(axis=1),K.sum(axis=1))
    req(V[0,0]>1e-10 and V[1,1]>1e-10,"HOLD_NO_INFORMATION")
    cov=V[0,1]/V[1,1]
    residual_variance=V[0,0]-V[0,1]**2/V[1,1]
    req(residual_variance>1e-10,"HOLD_NO_DYNAMIC_INFORMATION")
    metrics=fractions(evaluate(base,inc))
    return np.array([S[0]/np.sqrt(V[0,0]),S[1]/np.sqrt(V[1,1]),(S[0]-cov*S[1])/np.sqrt(residual_variance),metrics[0],metrics[1]]),{"movable_events":movable,"movable_user_weeks":groups,"total_events":int(K.sum()),"total_active_user_weeks":int((K>0).sum()),"score_variance":V.tolist(),"dynamic_residual_variance":float(residual_variance)},inc
def shuffle_choices(ui,item,w,R,K,rng,groups):
    labels=item.copy()
    for g in groups:labels[g]=rng.permutation(item[g])
    out=np.zeros((len(K),*R.shape),bool);out[w,ui,labels]=1
    return out
def simulate(base,R,K,seed,kind,alpha):
    # All controls retain exact user-specific multiset and activity schedule.
    # Gumbel top-k gives weighted sampling without replacement, simultaneous
    # pre-week stock, no within-week causality.
    rng=np.random.default_rng(seed);rem=R.copy();stock=base.astype(float).copy()
    baseline=np.log(base+1);baseline-=baseline.mean()
    # Independent persistent attractiveness innovation; same draws for all controls.
    news=rng.normal(size=R.shape[1]);out=[]
    for t,k in enumerate(K):
        news=.85*news+np.sqrt(1-.85**2)*rng.normal(size=len(news))
        g=rng.gumbel(size=R.shape)
        if kind=="feedback":z=np.log(stock+1)
        elif kind=="fixed_baseline":z=baseline
        elif kind=="exogenous_news":z=news
        else:raise ValueError("CONTROL_KIND")
        utility=np.where(rem,g+alpha*z,-np.inf)
        order=np.argsort(-utility,axis=1,kind="stable")
        ranks=np.arange(R.shape[1])[None,:]<k[:,None]
        C=np.zeros_like(rem);np.put_along_axis(C,order,ranks,axis=1)
        req(np.all(~C|rem) and np.array_equal(C.sum(axis=1),k),"HOLD_CONTROL")
        out.append(C);stock+=C.sum(axis=0);rem&=~C
    req(not rem.any(),"HOLD_CONTROL_UNASSIGNED")
    return np.asarray(out)
NAMES=("current_stock_score","baseline_stock_score","dynamic_orthogonal_score","rank_reversal_fraction","absolute_gap_nonalignment_fraction")
def describe(a):
    return {k:{"mean":float(a[:,i].mean()),"q025_q975":np.quantile(a[:,i],[.025,.975]).tolist()} for i,k in enumerate(NAMES)}
def tests():
    # One user's 2-of-4 uniform subset exact score covariance oracle.
    from itertools import combinations
    R=np.ones((1,4),bool);x=np.array([0.,.2,1.,2.]);b=np.array([1.,2.,.3,.8])
    s=[]
    for ix in combinations(range(4),2):
        C=np.zeros_like(R);C[0,list(ix)]=1
        a,v,m,g=score_step(R,C,np.array([2]),x,b);s.append(a);req(m==2 and g==1,"HOLD_MOVABLE_ORACLE")
    near(np.mean(s,axis=0),0);near(np.asarray(s).T@np.asarray(s)/6,v)
    return True
def run(data,readme,parent):
    tests();raw=data.read_bytes();lic=readme.read_bytes()
    req(hashlib.sha256(raw).hexdigest()==parent["source"]["data_sha256"] and hashlib.sha256(lic).hexdigest()==parent["source"]["readme_sha256"],"HOLD_SOURCE_HASH")
    x=read(data);base,inc,u,ui,item,w,R,K,obs=setup(x)
    actual,info,observed_inc=diagnostics(base,R,K,obs)
    near(observed_inc,inc)
    p=parent["panels"]["all_ratings"];req(int(base.sum())==p["baseline_events"] and int(inc.sum())==p["heldout_events"] and len(inc)==p["complete_weeks"],"HOLD_PANEL")
    req(combine(evaluate(base,inc))==p["totals"],"HOLD_PARENT_TOTALS")
    near(actual[3:],p["equal_week_fractions"])
    order=np.argsort(u,kind="stable");groups=np.split(order,np.flatnonzero(np.diff(u[order]))+1)
    rng=np.random.default_rng(SEED);null=[]
    for r in range(NULL):
        ch=shuffle_choices(ui,item,w,R,K,rng,groups)
        v,_,_=diagnostics(base,R,K,ch);null.append(v)
    null=np.asarray(null)
    # Prior null means and empirical quantiles must exactly reproduce.
    for i,key in enumerate(("equal_week_rank_reversal_fraction","equal_week_absolute_gap_nonalignment_fraction")):
        near(null[:,i+3].mean(),p["within_user_null"][key]["null_mean"])
        near(np.quantile(null[:,i+3],[.025,.975]),p["within_user_null"][key]["null_q025_q975"])
    crit=np.quantile(null,[.025,.975],axis=0)
    real={}
    for i,k in enumerate(NAMES):
        real[k]={"observed":float(actual[i]),"null_mean":float(null[:,i].mean()),"null_q025_q975":crit[:,i].tolist(),"upper_tail_mc_p":float((1+np.sum(null[:,i]>=actual[i]-1e-12))/(NULL+1)),"lower_tail_mc_p":float((1+np.sum(null[:,i]<=actual[i]+1e-12))/(NULL+1))}
    conditions=[("feedback",a) for a in ALPHAS]+[("fixed_baseline",1.),("exogenous_news",1.)]
    controls=[];samples={}
    for kind,a in conditions:
        rows=[]
        for r in range(SIM):
            ch=simulate(base,R,K,CONTROL_SEED+r,kind,a);v,_,_=diagnostics(base,R,K,ch);rows.append(v)
        x=np.array(rows);samples[(kind,a)]=x
        controls.append({"kind":kind,"alpha":a,"replicates":SIM,"stats":describe(x),"upper_rejection":dict(zip(NAMES,np.mean(x>crit[1],axis=0).tolist())),"lower_rejection":dict(zip(NAMES,np.mean(x<crit[0],axis=0).tolist()))})
    # Same exogenous shocks, no outcome-dependent selection of conditions.
    contrasts=[]
    for kind,a in conditions:
        v=samples[(kind,a)]-samples[("feedback",0.)]
        contrasts.append({"kind":kind,"alpha":a,"paired_change":describe(v)})
    return {"status":"MOVIELENS_TIMING_DIAGNOSTICS_AND_SYNTHETIC_CONTROLS","source_sha256":hashlib.sha256(raw).hexdigest(),"design":{"weeks":len(K),"roster":len(base),"null_reps":NULL,"control_reps":SIM,"conditions":len(conditions),"null_seed":SEED,"control_seed":CONTROL_SEED},"qa":{"source_parity":True,"PR130_totals_and_null_parity":True,"finite_population_score_oracle":True,"user_item_and_week_margins":True},"support":info,"observed":real,"controls":controls,"contrasts":contrasts,"limits":["Conditional timing within each user's ultimately rated set; future item membership conditioned on, not actual opportunity or exposure. Ratings are not observed choices from known menus.","Score is a diagnostic under uniform within-user ordering null, not a fitted causal parameter. Orthogonal score removes linear baseline score covariance only, not every fixed preference or time-varying confound.","Controls are artificial sequences using same actual item sets and timing counts; current-stock coefficient, fixed baseline attractiveness and exogenous AR1 news are imposed, not estimates. Rejection rates conditional on chosen controls, not population power or independent tests.","Pairs and weeks dependent; one rating archive, no inference about actual horse-market participants or information display. No independent experimental intervention."]}
if __name__=="__main__":
    prior=json.loads(Path(sys.argv[3]).read_text())["result"]
    z=run(Path(sys.argv[1]),Path(sys.argv[2]),prior)
    out=Path(sys.argv[4]);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(z,indent=2,allow_nan=False)+"\n")
    print(json.dumps(z,separators=(",",":"),allow_nan=False))
