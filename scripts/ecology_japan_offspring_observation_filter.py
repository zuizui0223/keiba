#!/usr/bin/env python3
"""Fixed observed-child subset sensitivity; aggregate only, no external registry."""
import argparse,json,math
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,representation,SEED
from ecology_japan_archive_forward import SOURCE_SHA
from ecology_japan_neutral_transmission import design,profiles
from ecology_japan_lineage_placement import same,expected,selection_coeff
from ecology_japan_lineage_entry_assessment import split,squares

DRAWS=999

def vectors(w,cells,groups):
    e=(w>0).astype(np.int64);M=int(e.sum())
    if not M:raise ValueError("HOLD_ZERO_ENTRY")
    r=np.zeros(len(w))
    for ix in cells:r[ix]=e[ix].sum()/(M*len(ix))
    d=e/M-r
    if not np.isclose(d.sum(),0,rtol=0,atol=1e-12):raise ValueError("HOLD_VECTOR_SUM")
    return e,r,np.concatenate([np.bincount(g,weights=d) for g in groups])

def core(a,w,cells,groups):
    e,r,v=vectors(w,cells,groups)
    n=int(groups[0].max()+1)
    x=float(v[:n]@v[:n]);y=float(v[n:]@v[n:])
    # Support follows original cell selection coefficient definition.
    def diff(z):
        try:return float(selection_coeff(a,z,cells)@z)
        except ValueError:return None
    return {"positive_parents":int(e.sum()),"child_links":int(w.sum()),
        "combined_G":x+y,"sire_G":x,"dam_G":y,
        "entry_differential":diff(e),"weighted_differential":diff(w),
        "inverse_hhi":float(w.sum()**2/(w.astype(float)@w))}

def endpoint(a,w,cells,groups,fine):
    if w.sum()==0:return {"status":"HOLD_ZERO_LINKS","child_links":0,"positive_parents":0}
    q=core(a,w,cells,groups);e,r,v=vectors(w,cells,groups)
    ex=expected(e,r,fine,groups);g=ex["sire"]["expected_group_square"]+ex["dam"]["expected_group_square"]
    q.update(status="OBSERVED_SUBSET",rank20_exact_expected_G=float(g),
             rank20_ratio=float(q["combined_G"]/g) if g>0 else None)
    return q

def lookup(parts,n):
    z=np.full(n,-1,dtype=int)
    for i,ix in enumerate(parts):
        if (z[ix]>=0).any():raise ValueError("HOLD_OVERLAPPING_PARTITION")
        z[ix]=i
    if (z<0).any():raise ValueError("HOLD_PARTITION")
    return z

def counts(parent,n,keep):
    return np.bincount(parent[keep],minlength=n).astype(np.int64)

def metric(v,o):
    z=np.asarray(v,float)
    return {"observed":float(o),"null_mean":float(z.mean()),
        "observed_minus_null_mean":float(o-z.mean()),"null_central95":np.quantile(z,[.025,.975]).tolist(),
        "lower_tail":float((1+np.sum(z<=o+1e-14))/(len(z)+1)),
        "upper_tail":float((1+np.sum(z>=o-1e-14))/(len(z)+1))}

def thin(a,q,keep,cells,groups,part,obs,seed):
    n=len(a);parent=q.parent_index.to_numpy(int)
    bins=lookup(part,n)
    # Different birth cohorts of children remain separate even for same parent.
    strata=pd.DataFrame({"block":bins[parent],"child_birth":q.child_birth.to_numpy(int)})
    chunks=[];fixed=np.zeros(n,np.int64);nstrata=0
    for ix in strata.groupby(["block","child_birth"],sort=True,observed=True).indices.values():
        ix=np.asarray(ix,int);m=int(keep[ix].sum());nstrata+=1
        if m==len(ix):fixed+=np.bincount(parent[ix],minlength=n)
        elif m>0:chunks.append((parent[ix],m))
    support={"strata":nstrata,"movable_strata":len(chunks),
             "movable_links":sum(len(p) for p,m in chunks),"movable_retained_links":sum(m for p,m in chunks)}
    if n<100 or obs["positive_parents"]<10 or support["movable_links"]<20 or len(chunks)<2:
        return {"status":"HOLD_THINNING_SUPPORT","support":support}
    names=["combined_G","sire_G","dam_G","positive_parents","entry_differential","weighted_differential","inverse_hhi"]
    vals={k:[] for k in names};rng=np.random.default_rng(seed)
    for _ in range(DRAWS):
        w=fixed.copy()
        for p,m in chunks:w+=np.bincount(p[rng.choice(len(p),size=m,replace=False)],minlength=n)
        if w.sum()!=obs["child_links"]:raise ValueError("HOLD_THINNING_TOTAL")
        x=core(a,w,cells,groups)
        for k in names:
            if x[k] is not None:vals[k].append(x[k])
    return {"status":"CONDITIONAL_OBSERVED_LINK_THINNING","support":support,
            "metrics":{k:metric(v,obs[k]) if len(v)==DRAWS and obs[k] is not None else None for k,v in vals.items()}}

def transition(a,q,b,t,cells,groups,fine,seed):
    n=len(a);q=q.loc[b].reset_index(drop=True)
    # t selected on original rows; subset after selecting baseline.
    keep=np.asarray(t,bool)[np.asarray(b,bool)]
    p=q.parent_index.to_numpy(int)
    w0=counts(p,n,np.ones(len(q),bool));w1=counts(p,n,keep)
    if (w1>w0).any():raise ValueError("HOLD_NESTED_FILTER")
    base=endpoint(a,w0,cells,groups,fine);target=endpoint(a,w1,cells,groups,fine)
    out={"base":base,"retained":target}
    if not w0.sum() or not w1.sum():return {**out,"status":"HOLD_ZERO_LINKS"}
    _,_,v0=vectors(w0,cells,groups);_,_,v1=vectors(w1,cells,groups);d=v1-v0
    change=float(v1@v1-v0@v0);cross=float(2*v0@d);sq=float(d@d)
    same(change,cross+sq,"VECTOR_IDENTITY")
    out.update(status="OBSERVED_FILTER_DIAGNOSTIC",retained_link_fraction=float(w1.sum()/w0.sum()),
        retained_parent_fraction=float((w1>0).sum()/(w0>0).sum()),
        parent_equal_child_retention=float(np.mean(w1[w0>0]/w0[w0>0])),
        vector_change={"delta_G":change,"aligned_cross_term":cross,"change_vector_squared":sq},
        thinning={name:thin(a,q,keep,cells,groups,part,target,seed+101*i) for i,(name,part) in enumerate([("birth_effort_childbirth",cells),("rank20_childbirth",fine)])})
    return out

def child_summary(old,children):
    q=old.loc[old.horse.isin(children)&old.age.between(2,3),["horse","year","age","circuit","race"]].copy()
    q["birth"]=q.year-q.age
    q["age2"]=q.age.eq(2);q["age3"]=q.age.eq(3);q["jra"]=q.circuit.eq("JRA")
    v=q.groupby("horse",observed=True).agg(child_birth=("birth","first"),birth_n=("birth","nunique"),
        age2=("age2","any"),age3=("age3","any"),jra=("jra","any"),starts=("race","size")).reset_index()
    if v.birth_n.ne(1).any() or set(v.horse)!=set(children):raise ValueError("HOLD_CHILD_PROFILE")
    return v

def analyze(old,r143,r151,placement_hook=None):
    cap={}
    def hook(c,e,ch):cap.update(c=c,edges=e,child=ch)
    p=representation(old,edge_hook=hook);prior=json.loads(r143.read_text())["result"]["representation"]
    if p["status"]!=prior["status"] or p["qa"]!=prior["qa"]:raise ValueError("HOLD_PR143_QA")
    for sex in ("male","female"):
        a=p["results"][sex];b=prior["results"][sex]
        if a["qa"]!=b["qa"] or a["status"]!=b["status"]:raise ValueError("HOLD_PR143_SUPPORT")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):same(a[k],b[k],"PR143_SCORE")
    c=cap["c"];ref=json.loads(r151.read_text())["result"];prof,qa=profiles(old,c)
    if prof is None or qa!=ref["source_group_audit"]:raise ValueError("HOLD_SOURCE_GROUPS")
    # Compute profiles only for children in the original verified, candidate-linked windows.
    links={};children=set()
    for sex,role in (("male","sire"),("female","dam")):
        e=cap["edges"][role]
        e=e.loc[e.parent.isin(c.loc[c.sex.eq(sex),"horse"])&
                (e.birth-e.parent_birth).between(6,8)&e.horse.isin(cap["child"])].copy()
        if e.duplicated(["parent","horse"]).any():raise ValueError("HOLD_CHILD_LINK_DUPLICATE")
        links[sex]=e;children.update(e.horse)
    ch=child_summary(old,children);out={}
    for i,sex in enumerate(("male","female")):
        a,w,_,_,cells=design(c.loc[c.sex.eq(sex)])
        groups=tuple(pd.factorize(a.horse.map(prof[k]),sort=True)[0] for k in ("sire","dam"))
        if any((g<0).any() for g in groups):raise ValueError("HOLD_GROUP_PROFILE")
        fine=split(a,cells,"perf",lambda n:math.ceil(n/20))
        q=links[sex].merge(ch,on="horse",how="inner",validate="many_to_one")
        if len(q)!=len(links[sex]) or not np.array_equal(q.birth.to_numpy(),q.child_birth.to_numpy()):
            raise ValueError("HOLD_CHILD_BIRTH")
        q["parent_index"]=q.parent.map(dict(zip(a.horse,range(len(a)))))
        if q.parent_index.isna().any():raise ValueError("HOLD_PARENT_KEY")
        q=q.sort_values(["parent","horse"],kind="mergesort").reset_index(drop=True)
        w0=counts(q.parent_index.to_numpy(int),len(a),np.ones(len(q),bool))
        if not np.array_equal(w0,w):raise ValueError("HOLD_PR143_LINK_COUNTS")
        original=endpoint(a,w,cells,groups,fine);r=ref["all_candidates"][sex]
        if original["positive_parents"]!=r["positive"] or original["child_links"]!=r["original_child_links"]:raise ValueError("HOLD_PR151_DENOMINATOR")
        same([original[k] for k in ("combined_G","sire_G","dam_G")],r["observed_group_squares"],"PR151_G")
        same(original["rank20_exact_expected_G"],r["nulls"]["rank20"]["metrics"]["combined"]["exact_expected"],"PR151_NULL")
        same(original["entry_differential"],r["nulls"]["base"]["metrics"]["rank_entry_differential"]["observed"],"PR151_ENTRY")
        all_=np.ones(len(q),bool);a2=q.age2.to_numpy(bool);a3=q.age3.to_numpy(bool);j=q.jra.to_numpy(bool)
        out[sex]={"candidates":len(a),"original":original,
            "child_link_scope":{"age2":int(a2.sum()),"age3":int(a3.sum()),"both_ages":int((a2&a3).sum()),"JRA":int(j.sum())},
            "transitions":{name:transition(a,q,b,t,cells,groups,fine,SEED+22000+1000*i+500*k)
               for k,(name,b,t) in enumerate([("age2_to_both",a2,a2&a3),("all_to_JRA",all_,j),("all_to_age2",all_,a2)])}}
        if placement_hook is not None:placement_hook(sex,a,w,q,cells,groups,fine,out[sex])
    return {"status":"OFFSPRING_OBSERVATION_FILTER","source_sha256":SOURCE_SHA,"PR143_PR151_parity":True,"results":out,
        "limits":["Previously observed children only, no never-raced denominator or registered reproduction.",
                  "Random thinning conditions on source observed link counts; no causal mechanism or independent validation.",
                  "Role-specific exploratory null diagnostics, no direct sex comparison."]}

def self_test():
    a=pd.DataFrame({"horse":[str(i) for i in range(120)],"birth":np.repeat([2008,2009,2010],40),
      "bin":"3-5","perf":np.tile(np.arange(40)/39,3),"W":np.ones(120,dtype=int)})
    a,w,r,bal,cells=design(a)
    groups=(np.arange(120)//10,np.arange(120)%15)
    fine=split(a,cells,"perf",lambda n:math.ceil(n/20))
    q=pd.DataFrame({"parent_index":np.arange(120),"child_birth":a.birth+6})
    b=np.ones(120,bool);t=np.tile(np.arange(40)%2==0,3)
    z=transition(a,q,b,t,cells,groups,fine,SEED)
    assert z["base"]["child_links"]==120 and z["retained"]["child_links"]==60
    assert z["retained_parent_fraction"]==.5 and z["thinning"]["birth_effort_childbirth"]["status"]=="CONDITIONAL_OBSERVED_LINK_THINNING"
    assert z["vector_change"]["delta_G"]>=-1e-10
    assert transition(a,q,b,np.zeros(120,bool),cells,groups,fine,SEED)["status"]=="HOLD_ZERO_LINKS"
    print("Nested observed-link counts, conditional thinning and lineage-vector oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for k in ("archive","receipt143","receipt151","output"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt143,a.receipt151,a.output)):p.error("required inputs")
    r=analyze(load(a.archive),a.receipt143,a.receipt151)
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
