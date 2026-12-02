#!/usr/bin/env python3
"""Binary observed representation entry and source-family alignment, aggregate only."""
import argparse,itertools,json,math,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,representation,SEED
from ecology_japan_neutral_transmission import design,profiles,exact
from ecology_japan_lineage_placement import expected,selection_coeff,same
from ecology_japan_selection_speed_stability import read_new,join_candidates,download_new,SOURCE_SHA,CSV
from ecology_japan_selection_coverage import aggregate,coverage

DRAWS=1999

def split(a,part,col,num):
    out=[]
    for ix in part:
        n=int(num(len(ix))) if callable(num) else int(num)
        n=max(1,n)
        v=a[col].iloc[ix]
        if not np.isfinite(v.to_numpy(float)).all():raise ValueError("HOLD_PARTITION_NONFINITE")
        q=np.minimum((n*v.rank(method="average",pct=True).to_numpy()).astype(int),n-1)
        for k in np.unique(q):out.append(ix[q==k])
    if not np.array_equal(np.sort(np.concatenate(out)),np.arange(len(a))):
        raise ValueError("HOLD_PARTITION")
    return out

def squares(v,r,groups):
    d=v/v.sum()-r
    x=np.array([np.sum(np.bincount(g,weights=d)**2) for g in groups])
    return np.r_[x.sum(),x]

def coeff_for(a,e,cells,col):
    z=a.copy()
    z["perf"]=z[col]
    # A constant assessment in every supported cell is unresolved, not imputed.
    try:return selection_coeff(z,e,cells)
    except ValueError:return None

def metric(obs,null):
    return {"observed":float(obs),"null_mean":float(null.mean()),
            "null_central95":np.quantile(null,[.025,.975]).tolist(),
            "upper_tail":float((1+np.sum(null>=obs-1e-14))/(len(null)+1))}

def evaluate(a,e,r,part,groups,coeffs,seed):
    if not np.array_equal(np.sort(np.concatenate(part)),np.arange(len(a))):
        raise ValueError("HOLD_PARTITION")
    ex=expected(e,r,part,groups)
    targets=np.array([ex["sire"]["expected_group_square"]+ex["dam"]["expected_group_square"],
                      ex["sire"]["expected_group_square"],ex["dam"]["expected_group_square"]])
    ob=squares(e,r,groups)
    mov=[ix for ix in part if 0<e[ix].sum()<len(ix)]
    counts=[int(e[ix].sum()) for ix in mov]
    support={"strata":len(part),"movable_strata":len(mov),
             "movable_candidates":sum(len(ix) for ix in mov),"movable_positives":sum(counts)}
    v=np.empty((DRAWS,3+len(coeffs)));rng=np.random.default_rng(seed)
    for j in range(DRAWS):
        z=e.copy()
        for ix,n in zip(mov,counts):
            z[ix]=0;z[rng.choice(ix,size=n,replace=False)]=1
        v[j,:3]=squares(z,r,groups)
        for k,co in enumerate(coeffs.values()):v[j,3+k]=co@z
    if not np.all(np.abs(v[:,:3].mean(0)-targets)<=5*v[:,:3].std(0,ddof=1)/np.sqrt(DRAWS)+1e-11):
        raise ValueError("HOLD_EXACT_EXPECTATION")
    out={}
    for k,name in enumerate(("combined","sire","dam")):
        out[name]={**metric(ob[k],v[:,k]),"exact_expected":float(targets[k]),
                   "observed_to_expected":float(ob[k]/targets[k]) if targets[k]>0 else None}
    for k,(name,co) in enumerate(coeffs.items()):out[name]=metric(co@e,v[:,3+k])
    return {"status":"CONDITIONAL_ENTRY_NULL" if mov else "DEGENERATE_NULL",
            "support":support,"metrics":out,
            "analytic_group_components":{k:ex[k] for k in ("sire","dam")}}

def role(a,prof,quoted,seed):
    orig=a.W.to_numpy()
    a=a.copy();a["W"]=a.W.gt(0).astype(int)
    if len(a)<100 or a.W.sum()<10:return {"status":"HOLD_ENTRY_SUPPORT","candidates":len(a),"positive":int(a.W.sum())}
    a,e,r,b,cells=design(a)
    s,_=pd.factorize(a.horse.map(prof["sire"]),sort=True)
    m,_=pd.factorize(a.horse.map(prof["dam"]),sort=True)
    if (s<0).any() or (m<0).any():raise ValueError("HOLD_GROUP_PROFILE")
    groups=(s,m)
    coeffs={"rank_entry_differential":coeff_for(a,e,cells,"perf")}
    if quoted:coeffs["assessment_entry_differential"]=coeff_for(a,e,cells,"evaluation")
    if any(x is None for x in coeffs.values()):raise ValueError("HOLD_SCORE_SUPPORT")
    part={"base":cells}
    for n in ([100,50] if quoted else [100,50,20]):
        p=split(a,cells,"perf",lambda size:math.ceil(size/n))
        part[f"rank{n}"]=p
        if quoted:part[f"rank{n}_assessment3"]=split(a,p,"evaluation",3)
    return {"status":"OBSERVED_ENTRY_ALIGNMENT","candidates":len(a),"positive":int(e.sum()),
            "original_child_links":int(orig.sum()),"observed_group_squares":squares(e,r,groups).tolist(),
            "nulls":{k:evaluate(a,e,r,v,groups,coeffs,seed+101*j) for j,(k,v) in enumerate(part.items())}}

def analyze(old,archive,newzip,r143,r144,r145,r149,r150):
    cap={}
    def hook(c):cap["c"]=c
    p=representation(old,candidate_hook=hook)
    q=json.loads(r143.read_text())["result"]["representation"]
    if p["status"]!=q["status"] or p["qa"]!=q["qa"]:raise ValueError("HOLD_PR143_QA")
    for sex in ("male","female"):
        a=p["results"][sex];b=q["results"][sex]
        if a["qa"]!=b["qa"] or a["status"]!=b["status"]:raise ValueError("HOLD_PR143_SUPPORT")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            same(a[k],b[k],"PR143_SCORE")
    c=cap["c"];prof,qa=profiles(old,c)
    prior149=json.loads(r149.read_text())["result"];prior150=json.loads(r150.read_text())["result"]
    prior144=json.loads(r144.read_text())["result"]
    if prof is None or qa!=prior149["source_group_audit"] or qa!=prior150["source_group_audit"]:
        raise ValueError("HOLD_PROFILE_PARITY")
    allresults={}
    for i,sex in enumerate(("male","female")):
        a=c.loc[c.sex.eq(sex)].copy()
        sorted_a,w,r,bal,cell=design(a)
        s,_=pd.factorize(sorted_a.horse.map(prof["sire"]),sort=True)
        m,_=pd.factorize(sorted_a.horse.map(prof["dam"]),sort=True)
        ex=exact(w,r,(s,m))
        for k,v in ex.items():same(v,prior149["results"][sex]["models"]["one_level_source_groups"]["observed"][k],"PR149_EXACT")
        same(selection_coeff(sorted_a,w,cell)@w,prior150["results"][sex]["selection_differential"],"PR150_SELECTION")
        z=role(a,prof,False,SEED+20*i)
        same(z["nulls"]["base"]["metrics"]["rank_entry_differential"]["observed"],
             prior144["representation"][sex]["observed"]["entry"],"PR144_ENTRY")
        allresults[sex]=z
    s,sa=read_new(newzip);x,jqa=join_candidates(old,c,archive,s)
    ref145=json.loads(r145.read_text())["result"]
    if sa!=ref145["reference_audit"] or jqa!=ref145["join_audit"]:raise ValueError("HOLD_PR145_PARITY")
    pinned={"full":{"male":(5438,31,2626),"female":(4686,1705,3174)},
            "partial80":{"male":(5621,31,2626),"female":(4833,1765,3270)}}
    quote={}
    for j,full in enumerate((True,False)):
        name="full" if full else "partial80"
        a,keep=aggregate(x,c,None,full);out={}
        for i,sex in enumerate(("male","female")):
            b=a.loc[a.sex.eq(sex)&keep].copy()
            counts=(len(b),int(b.W.gt(0).sum()),int(b.W.sum()))
            if counts!=pinned[name][sex]:raise ValueError("HOLD_PR146_QUOTE_COVERAGE")
            out[sex]={"coverage":coverage(a.loc[a.sex.eq(sex)],keep.loc[a.sex.eq(sex)]),
                      "entry_alignment":role(b,prof,True,SEED+10000+1000*j+20*i)}
        quote[name]=out
    return {"status":"BINARY_ENTRY_LINEAGE_ALIGNMENT","source_sha256":SOURCE_SHA,
        "second_csv_sha256":CSV,"PR143_144_145_146coverage_149_150_parity":True,
        "source_group_audit":qa,"join_audit":jqa,"all_candidates":allresults,"quote_coverage":quote,
        "limits":["Binary observed offspring entry is not actual breeding participation.",
                  "Source parent-group alignment, not genetic drift or effective population size.",
                  "Continuous score balance remains approximate; conditional diagnostics not causal. Same source, unadjusted exploratory tests."]}

def self_test():
    a=pd.DataFrame({"horse":["a","b","c","d"],"birth":[2008]*4,"bin":["3-5"]*4,
                    "W":[1,0,1,0],"perf":[.1,.4,.4,.9],"evaluation":[.5,.1,.3,.2]})
    a,e,r,b,c=design(a);groups=(np.array([0,0,1,1]),np.array([0,1,0,1]))
    ex=expected(e,r,c,groups)
    vals=[]
    for ix in itertools.combinations(range(4),2):
        q=np.zeros(4,dtype=int);q[list(ix)]=1;vals.append(squares(q,r,groups))
    same(np.mean(vals,axis=0),[ex["sire"]["expected_group_square"]+ex["dam"]["expected_group_square"],
         ex["sire"]["expected_group_square"],ex["dam"]["expected_group_square"]],"EXHAUSTIVE_BINARY")
    p=split(a,c,"perf",4)
    assert any(1 in ix and 2 in ix for ix in p)
    assert np.array_equal(np.sort(np.concatenate(split(a,p,"evaluation",3))),np.arange(4))
    print("Exact binary entry expectation and tie-preserving nested partitions passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for k in ("archive","receipt143","receipt144","receipt145","receipt149","receipt150","output"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt143,a.receipt144,a.receipt145,a.receipt149,a.receipt150,a.output)):
        p.error("required inputs missing")
    with tempfile.TemporaryDirectory() as d:
        q=Path(d)/"source.zip";download_new(q)
        r=analyze(load(a.archive),a.archive,q,a.receipt143,a.receipt144,a.receipt145,a.receipt149,a.receipt150)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
