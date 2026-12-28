"""Stage-specific association on verified mare cohorts. No external data in CI."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from ecology_registered_production_stage import load_bundle,features,require
from ecology_half_sister_history_navi import kernel,sample

def stages(panel,bundle,root):
    meta,f,b,c,service=bundle
    require(meta.get("eligible_roster_complete") is True,"ELIGIBLE_ROSTER")
    require(meta.get("birth_service_link_complete") is True,"BIRTH_SERVICE_LINK")
    require(meta.get("race_scope")=="JRA_AND_NAR" and meta.get("race_history_complete_through",0)>=2021,"RACE_FOLLOWUP")
    require(service is not None,"SERVICE_CENSUS")
    p=features(panel,bundle)
    roster=pd.read_csv(Path(root)/"eligible_mare_year.csv",dtype={"mare_id":str},keep_default_na=False)
    links=pd.read_csv(Path(root)/"birth_service_link.csv",dtype={"mare_id":str,"foal_id":str},keep_default_na=False)
    require(not roster.duplicated(["mare_id","service_year"]).any() and roster.eligible.isin([0,1]).all(),"ROSTER_ID")
    require(links.foal_id.is_unique and links.foal_id.ne("").all(),"LINK_ID")
    sr=service[["dam_id","service_year"]].drop_duplicates()
    sl=links.merge(sr,left_on=["mare_id","service_year"],right_on=["dam_id","service_year"],how="left",indicator=True)
    require(sl._merge.eq("both").all(),"LINK_NO_SERVICE")
    q=links.merge(f,on="foal_id",how="left",validate="one_to_one")
    require(q.mare_id.eq(q.dam_id).all() and q.birth_year.eq(q.service_year+1).all(),"LINK_BIRTH_ID_YEAR")
    # Require complete linkage of domestic births in the focal service windows.
    ids=set(p.registered_id); years=dict(zip(p.registered_id,p.birth))
    focal=f[f.dam_id.isin(ids)]
    expected=focal
    expected=expected[(expected.birth_year-expected.dam_id.map(years)).between(6,8)]
    require(set(expected.foal_id)<=set(q.foal_id),"UNLINKED_FOCAL_BIRTH")
    r=roster.set_index(["mare_id","service_year"]).eligible
    serv=set(zip(sr.dam_id,sr.service_year))
    q["first_race_year"]=pd.to_numeric(q.first_race_year,errors="coerce")
    require((q.first_race_year.isna() | q.first_race_year.ge(q.birth_year+2)).all(),"RACE_YEAR")
    offspring={k:v for k,v in q.groupby("mare_id")}
    rows=[];excluded=0
    for t in p.itertuples():
        keys=[(t.registered_id,t.birth+a) for a in (5,6,7)]
        require(all(k in r.index for k in keys),"ROSTER_MISSING")
        if not all(r.loc[k]==1 for k in keys):
            excluded+=1;continue
        ns=sum(k in serv for k in keys)
        h=offspring.get(t.registered_id,q.iloc[:0])
        h=h[h.service_year.between(t.birth+5,t.birth+7)]
        nl=len(h);nr=int(h.first_race_year.le(h.birth_year+3).sum())
        require((nl==0 or ns>0) and nr<=nl,"NESTING")
        rows.append((t.Index,ns,nl,nr))
    counts=pd.DataFrame(rows,columns=["i","n_service_years","n_live","n_raced"]).set_index("i")
    p=p.join(counts,how="inner")
    for src,dst in [("n_service_years","service"),("n_live","live"),("n_raced","race")]:
        p[dst]=p[src].gt(0).astype(int)
    return p,excluded

def triples(p):
    a=[];b=[];c=[];lane=[]
    for i,t in p.iterrows():
        pool=p[p.owner.ne(t.owner)&p.birth.ne(t.birth)]
        m=pool[pool.dam_id.eq(t.dam_id)&pool.sire_id.ne(t.sire_id)]
        n=pool[pool.sire_id.eq(t.sire_id)&pool.dam_id.ne(t.dam_id)]
        for same in [False,True]:
            mm=m[m.breeder_id.eq(t.breeder_id)] if same else m
            nn=n[n.breeder_id.eq(t.breeder_id)] if same else n
            if len(mm) and len(nn):
                def dist(j,k):
                    return abs(p.perf[j]-p.perf[k])/.1+abs(np.log(p.starts[j]/p.starts[k]))+abs(p.birth[j]-p.birth[k])
                _,j,k=min((dist(j,k),j,k) for j in mm.index for k in nn.index)
                a.append(i);b.append(j);c.append(k);lane.append(same)
    return tuple(np.asarray(x,dtype=bool if j==3 else int) for j,x in enumerate((a,b,c,lane)))

def analyze(p,draws=9999):
    p=p.reset_index(drop=True)
    require((p.race<=p.live).all() and (p.live<=p.service).all(),"NESTED")
    a,b,c,same=triples(p)
    if len(a)==0:return {"status":"HOLD_NO_TRIPLES"}
    base=np.column_stack([p.perf,np.log(p.starts),p.birth,p.log_actual_scale,p.log_prior_live,p.prior_live.gt(0),p.prior_raced_fraction.fillna(0)])
    out={}
    for kind,stage,risk,extra in [
        ("cumulative_service","service",np.ones(len(p),bool),None),
        ("cumulative_live","live",np.ones(len(p),bool),None),
        ("cumulative_race","race",np.ones(len(p),bool),None),
        ("live_given_service","live",p.service.eq(1).to_numpy(),p.n_service_years),
        ("race_given_live","race",p.live.eq(1).to_numpy(),p.n_live)]:
        y=p[stage].to_numpy(int);risk=np.asarray(risk,dtype=bool)
        X=base.copy()
        if extra is not None:X=np.column_stack([X,np.log1p(extra)])
        if risk.sum()<20:
            out[kind]={"status":"HOLD_RISK_SUPPORT","n_risk":int(risk.sum())};continue
        X=X[:,X[risk].std(0)>1e-10];X=(X-X[risk].mean(0))/X[risk].std(0)
        groups=[(ix[risk[ix]],int(y[ix[risk[ix]]].sum())) for ix in p.groupby("owner").indices.values()]
        groups=[(ix,m) for ix,m in groups if 0<m<len(ix)]
        if not groups:
            out[kind]={"status":"HOLD_NO_OWNER_OVERLAP","n_risk":int(risk.sum())};continue
        def obj(beta):
            eta=X@beta;loss=.0005*(beta@beta);r=np.zeros(len(y))
            for ix,m in groups:
                f,q,_=kernel(eta[ix],m);loss+=f-y[ix]@eta[ix];r[ix]=q-y[ix]
            return loss,X.T@r+.001*beta
        opt=minimize(obj,np.zeros(X.shape[1]),jac=True,method="BFGS") if X.shape[1] else None
        if opt is not None:require(np.max(np.abs(opt.jac))<.001,"CONDITIONAL_FIT")
        eta=X@opt.x if opt is not None else np.zeros(len(y))
        q=y.astype(float);z=np.tile(y.astype(np.int8),(draws,1));rng=np.random.default_rng(3482);free=np.zeros(len(y),bool)
        for ix,m in groups:
            _,q[ix],pr=kernel(eta[ix],m);z[:,ix]=sample(pr,rng,draws);free[ix]=True
            require(np.all(z[:,ix].sum(1)==m),"OWNER_TOTAL")
        # Standardized Bernoulli residuals: avoid raw agreement driven by prevalence.
        valid=free&(q>=.05)&(q<=.95)
        sd=np.sqrt(np.where(valid,q*(1-q),1.))
        e=(y-q)/sd;ez=(z-q)/sd
        obs=e[a]*(e[b]-e[c]);sim=ez[:,a]*(ez[:,b]-ez[:,c])
        ok=risk[a]&risk[b]&risk[c];mov=ok&valid[a]&valid[b]&valid[c]
        def summarize(mask):
            n=int(mask.sum())
            if n<20:return {"status":"HOLD_TRIPLE_SUPPORT","n":n}
            v=float(obs[mask].mean());s=sim[:,mask].mean(1);center=s.mean()
            raw=float((y[a[mask]]==y[b[mask]]).mean()-(y[a[mask]]==y[c[mask]]).mean())
            tail=float((1+(np.abs(s-center)>=abs(v-center)-1e-12).sum())/(draws+1))
            return dict(n=n,distinct_mares=int(len(set(np.concatenate([a[mask],b[mask],c[mask]])))),raw_agreement_gap=raw,standardized_gap=v,null_center=float(center),null95=np.quantile(s,[.025,.975]).tolist(),p=tail,p_bonferroni_10=min(1.,10*tail))
        out[kind]={"n_risk":int(risk.sum()),"positive":int(y[risk].sum()),"eligible_triples":int(ok.sum()),"unrestricted":summarize(mov&~same),"same_origin_breeder":summarize(mov&same)}
    return out

def benchmark(root=None):
    # Fawcett et al. 2021 Table 1; JAIRS mating data, DOI 10.1294/jes.32.31.
    annual=[(2013,15781,9253,.728),(2014,15757,9209,.727),(2015,16031,9348,.724),(2016,16065,9439,.736),(2017,16232,9554,.735)]
    n=sum(x[2] for x in annual)
    result={"source":"https://doi.org/10.1294/jes.32.31","scope":"JAIRS national mating-season aggregate; not kinship data","mating_events":sum(x[1] for x in annual),"mare_seasons":n,"weighted_live_birth_rate_approx":sum(x[2]*x[3] for x in annual)/n,"annual":annual,"race_scope":"not available for 2013-2017 in table"}
    return result

def selftest():
    rows=[]
    for i in range(100):
        for j in range(3):
            ns=(i+j)%4;nl=int(ns>0 and (i+j*2)%5!=0);nr=int(nl and (i+j)%3!=0)
            rows.append(dict(owner="O"+str(j),birth=2008+j,dam_id=f"D{i}" if j!=2 else f"E{i}",sire_id=f"S{i}" if j!=1 else f"T{i}",breeder_id="B"+str(i%3),perf=(i%10)/10,starts=3+i%5,log_actual_scale=np.log1p(i%12+1),log_prior_live=np.log1p(i%4),prior_live=i%4,prior_raced_fraction=.5 if i%4 else np.nan,n_service_years=ns,n_live=nl,n_raced=nr,service=int(ns>0),live=nl,race=nr))
    p=pd.DataFrame(rows);out=analyze(p,199)
    assert set(out)=={"cumulative_service","cumulative_live","cumulative_race","live_given_service","race_given_live"}
    assert out["live_given_service"]["n_risk"]==p.service.sum() and out["race_given_live"]["n_risk"]==p.live.sum()
    assert out["cumulative_service"]["unrestricted"]["n"]>=20
    p.loc[0,"race"]=1
    try:analyze(p,19)
    except ValueError as e:assert "NESTED" in str(e)
    else:raise AssertionError("nonnested stage accepted")
    print("SYNTHETIC_RISKSET_PASS")
    print("PUBLISHED_JAIRS_AGGREGATE",json.dumps(benchmark()))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--self-test",action="store_true");ap.add_argument("--bundle");ap.add_argument("--panel");args=ap.parse_args()
    if args.self_test:selftest()
    elif args.bundle and args.panel:
        panel=pd.read_csv(args.panel,dtype={"source_id":str,"dam_id":str,"sire_id":str,"owner":str})
        p,excluded=stages(panel,load_bundle(args.bundle),args.bundle)
        print("AUTHORIZED_STAGE_RISKSETS",json.dumps(dict(n=len(p),excluded_not_eligible=excluded,results=analyze(p)),allow_nan=False))
    else:raise SystemExit("HOLD_AUTHORIZED_CENSUS_REQUIRED")
