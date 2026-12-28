"""Authorized complete registration/production data adapter.

No data are fabricated outside the self-test. Fields and coverage are explicit;
a registration roster cannot be substituted for a live-foal census.
"""
import json, argparse
from pathlib import Path
import pandas as pd
import numpy as np

def require(ok,label):
    if not ok:raise ValueError("HOLD_"+label)
def load_bundle(root):
    root=Path(root)
    meta=json.loads((root/"manifest.json").read_text())
    require(meta.get("permission_confirmed") is True and bool(meta.get("source_reference")),"PERMISSION")
    start,end=meta["live_birth_coverage"]
    require(start<=1990 and end>=2018 and meta.get("live_birth_census_complete") is True,"BIRTH_COVERAGE")
    require(meta.get("breeder_year_census_complete") is True,"BREEDER_DENOMINATOR")
    require(meta.get("race_history_complete_through",0)>=2009,"PRIOR_RACE_COVERAGE")
    f=pd.read_csv(root/"live_foals.csv",dtype={"foal_id":str,"dam_id":str,"sire_id":str,"breeder_id":str},keep_default_na=False)
    b=pd.read_csv(root/"breeder_year.csv",dtype={"breeder_id":str},keep_default_na=False)
    c=pd.read_csv(root/"crosswalk.csv",dtype=str,keep_default_na=False)
    require(c.verified.eq("1").all() and c.source_id.is_unique and c.registered_id.is_unique,"CROSSWALK")
    require(f.foal_id.is_unique and f[["foal_id","dam_id","sire_id","breeder_id"]].ne("").all().all(),"FOAL_ID")
    require(not b.duplicated(["breeder_id","year"]).any() and b.live_births.ge(0).all(),"BREEDER_COUNTS")
    require(f.birth_year.between(start,end).all(),"FOAL_YEAR")
    # Reconcile distinct actual live foals to independent breeder totals by year.
    tally=f.groupby(["breeder_id","birth_year"]).size().rename("roster_count").reset_index().rename(columns={"birth_year":"year"})
    check=b.merge(tally,on=["breeder_id","year"],how="outer",validate="one_to_one")
    require(check.live_births.fillna(-1).eq(check.roster_count.fillna(0)).all(),"BREEDER_CENSUS_PARITY")
    service=None
    if meta.get("service_census_complete") is True:
        lo,hi=meta["service_coverage"]
        require(lo<=2013 and hi>=2017,"SERVICE_COVERAGE")
        service=pd.read_csv(root/"services.csv",dtype={"dam_id":str},keep_default_na=False)
        require(service.dam_id.ne("").all() and service.service_year.between(lo,hi).all(),"SERVICE_ID_YEAR")
    return meta,f,b,c,service

def features(panel, bundle):
    meta,f,b,c,service=bundle
    # panel comes from the original race-data pipeline, not the registry provider.
    # Verify birth and parent ID parity from the externally reviewed crosswalk.
    p=panel.merge(c,on="source_id",how="left",validate="one_to_one",indicator=True)
    require(p._merge.eq("both").all(),"FOCAL_LINK_COVERAGE")
    require(p.birth.astype(str).eq(p.external_birth).all() and p.dam_id.eq(p.source_dam_id).all() and p.sire_id.eq(p.source_sire_id).all(),"FOCAL_IDENTITY")
    require(not p.registered_id.duplicated().any(),"FOCAL_DUPLICATE")
    p=p.merge(f[["foal_id","birth_year","breeder_id","dam_id","sire_id"]].rename(columns={"foal_id":"registered_id","birth_year":"registry_birth","dam_id":"registry_dam","sire_id":"registry_sire"}),on="registered_id",how="left",validate="one_to_one")
    require(p.registry_birth.eq(p.birth).all() and p.registry_dam.eq(p.external_dam_id).all() and p.registry_sire.eq(p.external_sire_id).all(),"REGISTRY_PEDIGREE")
    p=p.merge(b,left_on=["breeder_id","birth"],right_on=["breeder_id","year"],how="left",validate="many_to_one")
    require(p.live_births.notna().all() and p.live_births.gt(0).all(),"ACTUAL_SIZE")
    prior=f[["dam_id","birth_year","foal_id","first_race_year"]].copy()
    prior["first_race_year"]=pd.to_numeric(prior.first_race_year,errors="coerce")
    bydam={k:v for k,v in prior.groupby("dam_id")}
    history=[];stage=[]
    for t in p.itertuples():
        h=bydam.get(t.registry_dam,prior.iloc[:0])
        h=h.loc[h.birth_year.lt(t.birth)]
        n=len(h);r=int((h.first_race_year.lt(t.birth)&h.first_race_year.ge(h.birth_year+2)).sum())
        history.append((n,r))
        off=bydam.get(t.registered_id,prior.iloc[:0])
        live=bool(off.birth_year.between(t.birth+6,t.birth+8).any())
        served=None if service is None else bool((service.dam_id.eq(t.registered_id)&service.service_year.between(t.birth+5,t.birth+7)).any())
        stage.append((live,served))
    p[["prior_live","prior_raced"]]=pd.DataFrame(history,index=p.index)
    p[["live_6_8","served_5_7"]]=pd.DataFrame(stage,index=p.index)
    require((~p.y.astype(bool)|p.live_6_8).all(),"RACED_WITHOUT_LIVE_FOAL")
    # When mating and live birth are both available, investigate mismatches rather than force nesting.
    p["log_actual_scale"]=np.log1p(p.live_births)
    p["log_prior_live"]=np.log1p(p.prior_live)
    p["prior_raced_fraction"]=p.prior_raced/p.prior_live.replace(0,np.nan)
    return p

def matched_stage(p):
    # Same focal pairs and conditionally identical support across marginal stages.
    # Production/entry contrasts alone are not a causal genetic decomposition.
    p=p.reset_index(drop=True)
    y=p.y.astype(bool).to_numpy();live=p.live_6_8.to_numpy(bool)
    tri=[]
    for a in range(len(p)):
        t=p.iloc[a]
        pool=p.loc[p.owner.ne(t.owner)&p.birth.ne(t.birth)]
        m=pool.loc[pool.dam_id.eq(t.dam_id)&pool.sire_id.ne(t.sire_id)]
        n=pool.loc[pool.sire_id.eq(t.sire_id)&pool.dam_id.ne(t.dam_id)]
        def score(b,c):
            return abs(p.perf.iloc[b]-p.perf.iloc[c])/.1+abs(np.log(p.starts.iloc[b]/p.starts.iloc[c]))+abs(p.birth.iloc[b]-p.birth.iloc[c])
        if not m.empty and not n.empty:
            _,b,c=min((score(i,j),i,j) for i in m.index for j in n.index)
            tri.append((a,b,c))
    if not tri:return dict(n=0)
    a,b,c=np.array(tri).T
    def gap(x,mask):
        return float((x[a[mask]]==x[b[mask]]).mean()-(x[a[mask]]==x[c[mask]]).mean()) if mask.any() else None
    full=np.ones(len(a),bool);produced=live[a]&live[b]&live[c]
    out=dict(n=len(a),live_gap=gap(live,full),racing_gap=gap(y,full),all_three_produced=int(produced.sum()),racing_given_all_three_produced_gap=gap(y,produced))
    if p.served_5_7.notna().all():
        served=p.served_5_7.to_numpy(bool);out["service_gap"]=gap(served,full)
    else:out["service_gap"]=None
    return out

def adjusted_stages(p,draws=9999):
    """Owner-fixed marginal stage contrasts on common anchors, not causal mediation."""
    from scipy.optimize import minimize
    from ecology_half_sister_history_navi import kernel,sample
    p=p.reset_index(drop=True)
    a=[];b=[];c=[];same=[]
    for i,t in p.iterrows():
        pool=p.loc[p.owner.ne(t.owner)&p.birth.ne(t.birth)]
        m=pool.loc[pool.dam_id.eq(t.dam_id)&pool.sire_id.ne(t.sire_id)]
        n=pool.loc[pool.sire_id.eq(t.sire_id)&pool.dam_id.ne(t.dam_id)]
        def score(j,k):
            return abs(p.perf.iloc[j]-p.perf.iloc[k])/.1+abs(np.log(p.starts.iloc[j]/p.starts.iloc[k]))+abs(p.birth.iloc[j]-p.birth.iloc[k])
        for k in (False,True):
            mm=m.loc[m.breeder_id.eq(t.breeder_id)] if k else m
            nn=n.loc[n.breeder_id.eq(t.breeder_id)] if k else n
            if len(mm) and len(nn):
                _,j,l=min((score(j,l),j,l) for j in mm.index for l in nn.index)
                a.append(i);b.append(j);c.append(l);same.append(k)
    if not a:return {"status":"HOLD_NO_TRIPLES"}
    a,b,c,same=map(np.asarray,(a,b,c,same))
    historical=p.prior_raced_fraction.fillna(0).to_numpy()
    cols=[p.perf,np.log(p.starts),p.birth==2009,p.birth==2010,p.log_actual_scale,p.log_prior_live,p.prior_live.gt(0),historical]
    X=np.column_stack(cols).astype(float)
    X=X[:,X.std(0)>1e-10];X=(X-X.mean(0))/X.std(0)
    # Ridge only stabilizes nuisance coefficients; fixed owner-total reference stays exact.
    out={}
    stages={"live":p.live_6_8,"racing":p.y}
    if p.served_5_7.notna().all():stages["service"]=p.served_5_7
    for stage,vals in stages.items():
        y=vals.to_numpy(int)
        groups=[(ix,int(y[ix].sum())) for ix in p.groupby("owner").indices.values() if 0<y[ix].sum()<len(ix)]
        if not groups:
            out[stage]={"status":"HOLD_NO_MOVABLE_OWNER"};continue
        def obj(beta):
            eta=X@beta;loss=.0005*(beta@beta);r=np.zeros(len(y))
            for ix,m in groups:
                f,q,_=kernel(eta[ix],m);loss+=f-y[ix]@eta[ix];r[ix]=q-y[ix]
            return loss,X.T@r+.001*beta
        opt=minimize(obj,np.zeros(X.shape[1]),jac=True,method="BFGS",options={"gtol":1e-5})
        require(float(np.max(abs(opt.jac)))<.001,"STAGE_FIT")
        q=y.astype(float);z=np.tile(y.astype(np.int8),(draws,1));rng=np.random.default_rng(184019);free=np.zeros(len(y),bool)
        for ix,m in groups:
            _,q[ix],pr=kernel(X[ix]@opt.x,m);z[:,ix]=sample(pr,rng,draws);free[ix]=True
            require(np.all(z[:,ix].sum(1)==m),"OWNER_TOTAL")
        r=(y[a]-q[a])*((y[b]-q[b])-(y[c]-q[c]))
        ref=(z[:,a]-q[a])*((z[:,b]-q[b])-(z[:,c]-q[c]))
        def run(mask):
            if mask.sum()<20:return {"n":int(mask.sum()),"status":"HOLD_SUPPORT"}
            obs=r[mask].mean();sim=ref[:,mask].mean(1)
            return dict(n=int(mask.sum()),gap=float(obs),null95=np.quantile(sim,[.025,.975]).tolist(),tail=float((1+(np.abs(sim-sim.mean())>=abs(obs-sim.mean())-1e-12).sum())/(draws+1)))
        out[stage]={"all_unrestricted":run(~same),"same_breeder":run(same),"movable_unrestricted":run(~same&free[a]&free[b]&free[c]),"movable_same_breeder":run(same&free[a]&free[b]&free[c])}
    return out

def selftest():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as d:
        d=Path(d)
        (d/"manifest.json").write_text(json.dumps(dict(permission_confirmed=True,source_reference="SYNTHETIC",live_birth_census_complete=True,breeder_year_census_complete=True,live_birth_coverage=[1990,2018],race_history_complete_through=2009,service_census_complete=True,service_coverage=[2013,2017])))
        f=pd.DataFrame([
        ("A","D","S1","B",2008,2010),("B","D","S2","B",2009,2011),("C","E","S1","B",2010,2012),
        ("old","D","S3","B",1998,2000),("future","D","S4","B",2007,2009),
        ("offspring","A","S5","B",2014,2016),("nonracing","B","S5","B",2015,"")],
        columns=["foal_id","dam_id","sire_id","breeder_id","birth_year","first_race_year"])
        f.to_csv(d/"live_foals.csv",index=False)
        f.groupby(["breeder_id","birth_year"]).size().rename("live_births").reset_index().rename(columns={"birth_year":"year"}).to_csv(d/"breeder_year.csv",index=False)
        c=pd.DataFrame([("a","A","D","S1","2008","D","S1","1"),("b","B","D","S2","2009","D","S2","1"),("c","C","E","S1","2010","E","S1","1")],columns=["source_id","registered_id","source_dam_id","source_sire_id","external_birth","external_dam_id","external_sire_id","verified"])
        c.to_csv(d/"crosswalk.csv",index=False)
        pd.DataFrame([("A",2013),("B",2014)],columns=["dam_id","service_year"]).to_csv(d/"services.csv",index=False)
        p=pd.DataFrame([("a","D","S1",2008,"O1",.5,3,1),("b","D","S2",2009,"O2",.5,3,0),("c","E","S1",2010,"O3",.5,3,0)],columns=["source_id","dam_id","sire_id","birth","owner","perf","starts","y"])
        q=features(p,load_bundle(d))
        assert q.loc[0,"prior_live"]==2 and q.loc[0,"prior_raced"]==1
        assert q.loc[1,"live_6_8"] and q.loc[1,"y"]==0
        assert matched_stage(q)["n"]==1
        rep=[]
        for k in range(24):
            z=q.copy();z["dam_id"]=z.dam_id+str(k);z["sire_id"]=z.sire_id+str(k)
            z["live_6_8"]=[True,k%2==0,k%3==0];z["y"]=[k%2==0,k%4==0,k%6==0];z["served_5_7"]=[True,k%3!=0,k%2==0]
            rep.append(z)
        adj=adjusted_stages(pd.concat(rep,ignore_index=True),draws=199)
        assert adj["racing"]["all_unrestricted"]["n"]==24 and adj["racing"]["same_breeder"]["n"]==24
        f.iloc[:-1].to_csv(d/"live_foals.csv",index=False)
        try:load_bundle(d)
        except ValueError as ex:assert "PARITY" in str(ex)
        else:raise AssertionError("missing non-racing foal not detected")
        print("SYNTHETIC_STAGE_GATE_PASS",flush=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--self-test",action="store_true")
    parser.add_argument("--bundle");parser.add_argument("--panel");args=parser.parse_args()
    if args.self_test:selftest()
    elif args.bundle and args.panel:
        panel=pd.read_csv(args.panel,dtype={"source_id":str,"dam_id":str,"sire_id":str,"owner":str})
        p=features(panel,load_bundle(args.bundle));print("AUTHORIZED_STAGE_DESCRIPTIVE",json.dumps(matched_stage(p),allow_nan=False));print("AUTHORIZED_STAGE_ADJUSTED",json.dumps(adjusted_stages(p),allow_nan=False))
    else:raise SystemExit("HOLD_AUTHORIZED_CENSUS_REQUIRED")
