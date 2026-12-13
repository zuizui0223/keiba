#!/usr/bin/env python3
"""Fixed-margin synthetic family-score sensitivity; no fitted biological effect."""
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_family_opportunity_comparison import (
    receipt, R143, R151, R175, R179, same, near, require, sq, vec, audit,
    horse, bird, design, profiles, prior)
R180=("family-opportunity-comparison-20261213.json","992aa218f23d1ac3f520f9e61138cbba4f632986")
CAL=4095
NREP=1024
AMPLITUDES=(0.,.25,.5,1.,2.)
SEED=20261213
BATCH=64

# Exact original PR180 adapters with in-memory design returns; no IDs exported.
def horse_panel(path):
    refs=receipt(R143)["result"]["representation"]
    r=receipt(R151)["result"];geo=receipt(R175)["aggregate"]["results"]
    data=horse.load(path);cap={}
    p=horse.representation(data,candidate_hook=lambda c:cap.update(c=c))
    same(p["status"],refs["status"],"PR143_STATUS")
    same(p["qa"],refs["qa"],"PR143_QA")
    for sex in ("male","female"):
        for k in ("qa","status","standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            same(p["results"][sex][k],refs["results"][sex][k],"PR143")
    c=cap["c"];prof,qa=profiles(data,c)
    require(prof is not None and qa==r["source_group_audit"],"PR151_PROFILE")
    a=c.loc[c.sex.eq("female")].copy();a["W"]=a.W.gt(0).astype(int)
    a,e,ref,_,cells=design(a)
    groups=tuple(pd.factorize(a.horse.map(prof[k]),sort=True)[0] for k in ("sire","dam"))
    require(all(g.min()>=0 for g in groups),"HORSE_LABELS")
    part=prior.split(a,cells,"perf",lambda size:math.ceil(size/20))
    v=np.zeros(len(e))
    for s in part:v[s]=e[s].mean()
    original=r["all_candidates"]["female"]["nulls"]["rank20"]
    same({"strata":len(part),"movable_strata":sum(0<e[s].sum()<len(s) for s in part),
          "movable_candidates":sum(len(s) for s in part if 0<e[s].sum()<len(s)),
          "movable_positives":int(sum(e[s].sum() for s in part if 0<e[s].sum()<len(s)))},original["support"],"PR151_SUPPORT")
    require(len(e)==r["all_candidates"]["female"]["candidates"] and int(e.sum())==r["all_candidates"]["female"]["positive"],"PR151_COUNTS")
    for key,g in zip(("sire","dam"),groups):
        near(sq(vec(e/e.sum()-ref,g)),original["metrics"][key]["observed"],"PR151_G")
        near(sq(vec(v/e.sum()-ref,g)),original["analytic_group_components"][key]["mean_placement"],"PR151_B")
    hit=[x for x in geo if x["lane"]=="all" and x["sex"]=="female" and x["partition"]=="rank20"]
    require(len(hit)==3,"PR175_LANE")
    h={x["role"]:x for x in hit}
    out=audit(e,part,groups,{"T":h["combined"]["T_observed_residual_square"],"V":h["combined"]["V_null_residual_expectation"]})
    for key,x in zip(("sire","dam"),out["roles"]):
        near(x["T"],h[key]["T_observed_residual_square"],"PR175_ROLE_T")
        near(x["V"],h[key]["V_null_residual_expectation"],"PR175_ROLE_V")
    return out,(e,part,groups)

def bird_panels(root):
    old=receipt(R179)["result"]
    a,x=bird.load("descale.csv",root);p,y=bird.load("ped_data.csv",root)
    same({"descale.csv":x,"ped_data.csv":y},old["inputs"],"PR179_SOURCE")
    rows,qa=bird.candidates(a,p);same(qa,old["candidate_audit"],"PR179_CANDIDATE")
    h=[x for x in rows if x["hatch"] is not None]
    out={};designs={}
    for name,z,hatch,seed,primary in (("primary_exact_clutch",rows,False,bird.SEED,True),
            ("hatch_subset_exact_clutch_hatch_tertiles",h,True,bird.SEED+2,False),
            ("hatch_subset_exact_clutch",h,False,bird.SEED+4,False)):
        replay=bird.panel(z,hatch,seed,primary)
        same(replay,old["panels"][name],"PR179_PANEL")
        _,part=bird.partitions(z,hatch);g=bird.groupcodes(z)
        e=np.array([x["R"]>0 for x in z],dtype=float)
        prior=replay["binary_entry"]
        designs[name]=(e,part,g)
        out[name]=audit(e,part,g,{"T":prior["residual_square"],"V":prior["V"]})
        # Anonymous order by total groups, no father/mother claim.
        out[name]["roles"].sort(key=lambda x:x["groups"])
    return out,designs


def draw_scores(e,part,groups,sigma,rng,nrep):
    N=len(e)
    latent=np.zeros((nrep,N))
    for g in groups:
        latent+=rng.normal(size=(nrep,int(g.max())+1))[:,g]/math.sqrt(len(groups))
    score=sigma*latent+rng.gumbel(size=(nrep,N))
    z=np.zeros((nrep,N),dtype=float)
    for ix in part:
        m=int(e[ix].sum());n=len(ix)
        if m==n:z[:,ix]=1.
        elif m:
            k=np.argpartition(score[:,ix],n-m,axis=1)[:,n-m:]
            z[np.arange(nrep)[:,None],ix[k]]=1.
        require(np.all(z[:,ix].sum(1)==m),"SIM_MARGIN")
    return z

def simulate(e,part,groups,sigma,nrep,seed,ref):
    e=np.asarray(e,float);p=np.zeros(len(e))
    for ix in part:p[ix]=e[ix].mean()
    M=int(e.sum());V=ref["V"];L=ref["opportunity_multiplier"]
    require(V>0 and L>0 and M>0,"SIM_SUPPORT")
    rng=np.random.default_rng(seed)
    ans=[]
    for i in range(0,nrep,BATCH):
        n=min(BATCH,nrep-i)
        zz=draw_scores(e,part,groups,sigma,rng,n)-p
        vals=np.zeros(n)
        for g in groups:
            for j,row in enumerate(zz):
                vals[j]+=sq(vec(row,g))/M**2
        require(np.all(vals<=ref["T_upper_bound"]+1e-10),"SIM_UPPER")
        ans.extend((vals/V).tolist())
    a=np.array(ans)
    require(len(a)==nrep and np.isfinite(a).all(),"SIM_LENGTH")
    return a

def summary(a):
    return {"mean":float(a.mean()),"sd":float(a.std(ddof=1)),
            "quantiles_025_50_975":np.quantile(a,[.025,.5,.975]).tolist()}

def wilson(k,n):
    z=1.959963984540054;p=k/n;d=1+z*z/n
    mid=(p+z*z/(2*n))/d
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0.,mid-h),min(1.,mid+h)]

def panel(name,design,ref,idx):
    e,part,g=design
    ref=ref["combined"];seed=SEED+100000*idx
    a=simulate(e,part,g,0.,CAL,seed,ref)
    se=float(a.std(ddof=1)/math.sqrt(CAL))
    require(abs(float(a.mean())-1.)<=5*se+1e-10/ref["V"],"NULL_MEAN")
    critical=float(np.quantile(a,.95,method="higher"))
    rows=[]
    for j,s in enumerate(AMPLITUDES):
        x=simulate(e,part,g,s,NREP,seed+1000*(j+1),ref)
        k=int(np.sum(x>critical))
        rows.append({"sigma":s,"n":NREP,"exceedances":k,"exceedance_fraction":k/NREP,
                     "mc_wilson95":wilson(k,NREP),"ratio":summary(x),
                     "K":summary((x-1)/ref["opportunity_multiplier"])})
    return {"panel":name,"candidates":len(e),"positives":int(e.sum()),
            "L":ref["opportunity_multiplier"],"observed_ratio":ref["T_over_V"],
            "observed_K":ref["K"],"upper_ratio":ref["upper_over_V"],
            "calibration":{"n":CAL,"ratio":summary(a),"mc_se":se,"critical_ratio":critical,
                           "critical_K":(critical-1)/ref["opportunity_multiplier"]},
            "simulated":rows}

def self_test():
    e=np.array([1.,0.,0.,1.,1.,0.,1.,0.])
    part=[np.arange(3),np.arange(3,6),np.array([6]),np.array([7])]
    g=(np.array([0,0,1,1,2,2,3,4]),np.array([0,1,0,1,2,3,4,5]))
    z=draw_scores(e,part,g,0.,np.random.default_rng(101),12000)
    require(np.all(np.abs(z[:,:3].mean(0)-1/3)<.025),"TOY_UNIFORM_1")
    require(np.all(np.abs(z[:,3:6].mean(0)-2/3)<.025),"TOY_UNIFORM_2")
    require(np.all(z[:,6]==1) and np.all(z[:,7]==0),"TOY_FIXED")
    unique=np.arange(len(e))
    p=np.concatenate([np.full(3,1/3),np.full(3,2/3),[1.,0.]])
    V=2*float(p@(1-p))/e.sum()**2
    for s in AMPLITUDES:
        v=draw_scores(e,part,(unique,unique),s,np.random.default_rng(123),256)
        t=2*np.sum((v-p)**2,axis=1)/e.sum()**2
        require(np.allclose(t,V,atol=1e-12,rtol=0),"TOY_SINGLETON")
    print("Synthetic fixed margins, uniform null, empty/full and singleton invariance passed")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--horse-archive",type=Path)
    p.add_argument("--bird-local",type=Path,default=Path("tmp/private"))
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    require(a.horse_archive is not None and a.output is not None,"ARGS")
    old=receipt(R180)["result"]
    h,hd=horse_panel(a.horse_archive);b,bd=bird_panels(a.bird_local)
    same(h,old["horse_female_rank20"],"PR180_HORSE")
    same(b,old["great_tit"],"PR180_BIRD")
    designs=[("horse_female_rank20",hd,h),
             ("bird_exact_clutch",bd["primary_exact_clutch"],b["primary_exact_clutch"]),
             ("bird_exact_clutch_hatch",bd["hatch_subset_exact_clutch_hatch_tertiles"],b["hatch_subset_exact_clutch_hatch_tertiles"])]
    results=[panel(name,d,r,i) for i,(name,d,r) in enumerate(designs)]
    out={"status":"SYNTHETIC_FIXED_MARGIN_FAMILY_SCORE_CALIBRATION",
         "PR180_replay":"PASS","code_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         "amplitudes":list(AMPLITUDES),"panels":results,
         "limits":["Fictional score process on original designs; no estimated biological effect or new empirical p-value.",
                   "Monte Carlo intervals only; no population-level power, genetic or causal interpretation.",
                   "Different observational endpoints and label structures; preserve PR179 null and H3 HOLD."]}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,allow_nan=False))

if __name__=="__main__":main()
