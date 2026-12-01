#!/usr/bin/env python3
"""Synthetic neutral transmission conditional on observed racing-offspring counts."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,representation,SEED,DRAWS
from ecology_japan_archive_forward import SOURCE_SHA

P=.5
REPS=8192
CHUNK=128

def exact(w,r,groups=None):
    w=np.asarray(w,dtype=np.int64);M=int(w.sum())
    if M<=0:raise ValueError("HOLD_ZERO_REPRESENTATION")
    d=w/M-r
    if not np.isclose(d.sum(),0.,atol=1e-12,rtol=0):raise ValueError("HOLD_WEIGHT_SUM")
    h=float(d@d);between=P*(1-P)/2*h
    extra={}
    if groups is not None:
        s,m=groups
        hs=float(np.sum(np.bincount(s,weights=d)**2))
        hm=float(np.sum(np.bincount(m,weights=d)**2))
        between=P*(1-P)/8*(2*h+hs+hm)
        extra={"sire_group_delta_square":hs,"dam_group_delta_square":hm}
    seg=P*(1-P)/(2*M)
    return {"representation_variance":between,"segregation_variance":seg,
            "total_variance":between+seg,"sd":float(np.sqrt(between+seg)),
            "candidate_delta_square":h,**extra}

def design(a):
    a=a.sort_values("horse",kind="mergesort").reset_index(drop=True)
    w=a.W.to_numpy(np.int64)
    if (w<0).any() or not np.array_equal(w,a.W.to_numpy()):raise ValueError("HOLD_W")
    M=int(w.sum())
    if M<=0:raise ValueError("HOLD_W")
    r=np.zeros(len(a))
    bal=np.zeros(len(a),dtype=np.int64);cells=[]
    for _,g in a.groupby(["birth","bin"],sort=True,observed=True):
        ix=g.index.to_numpy();tot=int(w[ix].sum());n=len(ix)
        r[ix]=tot/(M*n)
        q,rem=divmod(tot,n);bal[ix]=q
        order=sorted(ix,key=lambda i:hashlib.sha256(str(a.horse.iloc[i]).encode()).hexdigest())
        bal[order[:rem]]+=1
        if bal[ix].sum()!=tot:raise ValueError("HOLD_BALANCED_CELL")
        cells.append(ix)
    if not np.isclose(r.sum(),1,atol=1e-12,rtol=0) or int(bal.sum())!=M:
        raise ValueError("HOLD_CELL_REFERENCE")
    return a,w,r,bal,cells

def profiles(old,c):
    ids=set(c.horse);qa={};out={};valid=True
    for role in ("sire","dam"):
        pid=role+"_id";name=role+"_name"
        q=old[["horse",pid,name]].copy()
        q[pid]=q[pid].astype(str)
        q=q.drop_duplicates()
        a=q.loc[q.horse.isin(ids)]
        n=a.groupby("horse",observed=True).size()
        bad=set(n.index[n.ne(1)])
        bad.update(a.loc[a[pid].eq("")|a[name].eq(""),"horse"])
        stable=a.loc[~a.horse.isin(bad)].copy()
        relevant=set(stable[pid])
        b=q.loc[q[pid].isin(relevant)&q[name].ne(""),[pid,name]].drop_duplicates()
        conflict=int(b[pid].duplicated(False).groupby(b[pid]).any().sum())
        missing=len(ids-set(stable.horse))
        overlap=len(relevant&ids)
        qa[role]={"candidate_missing_or_conflicting":missing,"relevant_parent_ids":len(relevant),
                  "parent_id_name_conflicts":conflict,"candidate_parent_overlap":overlap}
        if missing or conflict or overlap:valid=False
        out[role]=stable.set_index("horse")[pid].to_dict()
    shared=len(set(out["sire"].values())&set(out["dam"].values()))
    qa["cross_role_id_overlap"]=shared
    return (out if valid and not shared else None),qa

def simulate(w,bal,r,groups,seed):
    rng=np.random.default_rng(seed);n=len(w);M=int(w.sum())
    allv={"observed":[],"balanced":[]}
    for j in range(0,REPS,CHUNK):
        b=min(CHUNK,REPS-j)
        if groups is None:
            G=rng.binomial(2,P,size=(b,n))/2.
        else:
            s,m=groups
            fs=rng.binomial(2,P,size=(b,int(s.max())+1))/2.
            fm=rng.binomial(2,P,size=(b,int(m.max())+1))/2.
            G=(rng.binomial(1,fs[:,s])+rng.binomial(1,fm[:,m]))/2.
        base=G@r
        for key,v in (("observed",w),("balanced",bal)):
            q=rng.binomial(v[None,:],G).sum(axis=1)/M-base
            allv[key].append(q)
    out={}
    for key,v in (("observed",w),("balanced",bal)):
        z=np.concatenate(allv[key]);e=exact(v,r,groups)
        ratio=float(z.var(ddof=1)/e["total_variance"])
        mean=float(z.mean());mean_se=abs(mean)/np.sqrt(e["total_variance"]/REPS)
        if not .85<=ratio<=1.15 or mean_se>5:raise ValueError("HOLD_SIMULATION_QA")
        out[key]={"replicates":REPS,"mean":mean,"sd":float(z.std(ddof=1)),
                  "central_95":np.quantile(z,[.025,.975]).tolist(),
                  "variance_ratio_to_exact":ratio,"mean_abs_mc_se":float(mean_se)}
    return out

def permutation(w,bal,r,cells,groups,seed):
    rng=np.random.default_rng(seed)
    obs=exact(w,r,groups);values=[];balanced=[]
    for _ in range(DRAWS):
        x=w.copy();b=np.zeros(len(w),dtype=np.int64)
        for ix in cells:
            x[ix]=rng.permutation(w[ix])
            q,rem=divmod(int(w[ix].sum()),len(ix));b[ix]=q
            if rem:b[rng.choice(ix,rem,replace=False)]+=1
        e=exact(x,r,groups)
        if not np.isclose(e["candidate_delta_square"],obs["candidate_delta_square"],atol=1e-12,rtol=0):
            raise ValueError("HOLD_PERMUTED_CONCENTRATION")
        values.append(e["representation_variance"])
        balanced.append(exact(b,r,groups)["total_variance"])
    v=np.asarray(values);b=np.asarray(balanced);o=obs["representation_variance"]
    med=float(np.median(v));tol=1e-15
    if groups is None and not np.allclose(v,o,atol=tol,rtol=0):raise ValueError("HOLD_UNRELATED_PERMUTATION")
    return {"draws":DRAWS,"observed_representation_variance":o,
            "permuted_representation_mean":float(v.mean()),
            "permuted_representation_central_95":np.quantile(v,[.025,.975]).tolist(),
            "positive_tail":float((1+np.sum(v>=o-tol))/(DRAWS+1)),
            "two_sided_about_null_median":float((1+np.sum(np.abs(v-med)>=abs(o-med)-tol))/(DRAWS+1)),
            "random_balanced_total_variance_mean":float(b.mean()),
            "random_balanced_total_variance_central_95":np.quantile(b,[.025,.975]).tolist(),
            "observed_to_random_balanced_variance":float(obs["total_variance"]/b.mean())}

def analyze_role(a,prof,seed):
    a,w,r,bal,cells=design(a)
    q=w[w>0]/w.sum()
    out={"candidates":len(a),"observed_positive":int((w>0).sum()),"observed_child_links":int(w.sum()),
         "cells":len(cells),"positive_total_cells":sum(int(w[ix].sum()>0) for ix in cells),
         "inverse_hhi_observed":float(1/(q@q)),"models":{}}
    groups=None
    if prof is not None:
        s,_=pd.factorize(a.horse.map(prof["sire"]),sort=True)
        m,_=pd.factorize(a.horse.map(prof["dam"]),sort=True)
        if (s<0).any() or (m<0).any():raise ValueError("HOLD_PROFILE_JOIN")
        groups=(s,m)
        out["source_parent_groups"]={"sire":int(s.max()+1),"dam":int(m.max()+1)}
    for k,g in (("unrelated",None),("one_level_source_groups",groups)):
        if k!="unrelated" and g is None:
            out["models"][k]={"status":"HOLD_SOURCE_GROUPS"};continue
        a1=exact(w,r,g);b=exact(bal,r,g)
        out["models"][k]={"status":"SYNTHETIC_CONDITIONAL_TRANSMISSION",
            "observed":a1,"fixed_balanced":b,
            "observed_to_balanced_variance":a1["total_variance"]/b["total_variance"],
            "observed_representation_fraction":a1["representation_variance"]/a1["total_variance"],
            "conditional_allocation_null":permutation(w,bal,r,cells,g,seed+3),
            "simulation":simulate(w,bal,r,g,seed+5)}
    return out

def analyze(old,receipt):
    cap={}
    def hook(c):cap["c"]=c
    a=representation(old,candidate_hook=hook)
    b=json.loads(receipt.read_text())["result"]["representation"]
    if a["status"]!=b["status"] or a["qa"]!=b["qa"]:raise ValueError("HOLD_PR143_QA")
    for sex in ("male","female"):
        x=a["results"][sex];y=b["results"][sex]
        if x["qa"]!=y["qa"] or x["status"]!=y["status"]:raise ValueError("HOLD_PR143_SUPPORT")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            if not np.allclose(x[k],y[k],atol=1e-10,rtol=0):raise ValueError("HOLD_PR143_SCORE")
    c=cap["c"];prof,qa=profiles(old,c)
    return {"status":"CONDITIONAL_NEUTRAL_TRANSMISSION","source_sha256":SOURCE_SHA,"PR143_parity":True,
            "founder_allele_probability":P,"source_group_audit":qa,
            "results":{sex:analyze_role(c.loc[c.sex.eq(sex)],prof,SEED+20*i) for i,sex in enumerate(("male","female"))},
            "limits":["Synthetic p=.5 alleles; no genotype or complete pedigree; observed racing offspring not fertility.",
                      "Fixed observed counts; conditional variance not actual genetic drift or effective population size.",
                      "One source parent level, hypothetical unrelated founders, no deeper relatedness/linkage/selection on loci."]}

def self_test():
    a=pd.DataFrame({"horse":["a","b","c","d"],"birth":[2008]*4,"bin":["3-5"]*4,"W":[4,0,4,0]})
    _,w,r,bal,cells=design(a)
    assert np.array_equal(bal,[2,2,2,2])
    unique=np.arange(4)
    x=exact(w,r);y=exact(w,r,(unique,unique))
    assert np.isclose(x["total_variance"],y["total_variance"])
    same=np.zeros(4,dtype=int)
    z=exact(w,r,(same,same))
    assert z["representation_variance"]<x["representation_variance"]
    assert np.isclose(exact(bal,r)["representation_variance"],0.)
    assert np.isclose(x["representation_variance"],.03125)
    print("Unrelated/grouped variance, within-cell reference and balancing oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--receipt",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt,a.output)):p.error("archive/receipt/output required")
    r=analyze(load(a.archive),a.receipt)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
