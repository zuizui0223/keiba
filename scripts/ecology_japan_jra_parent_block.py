#!/usr/bin/env python3
"""Count-preserving parent-block null for observed JRA child links."""
import argparse,itertools,json
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,SEED
from ecology_japan_archive_forward import SOURCE_SHA
from ecology_japan_lineage_placement import expected,same
from ecology_japan_offspring_observation_filter import analyze,core,vectors,lookup,metric

DRAWS=999

def parity(a,b,path="root"):
    if isinstance(a,dict) and isinstance(b,dict):
        if set(a)!=set(b):raise ValueError("HOLD_REPLAY_KEYS_"+path)
        for k in a:parity(a[k],b[k],path+"/"+k)
    elif isinstance(a,list) and isinstance(b,list):
        if len(a)!=len(b):raise ValueError("HOLD_REPLAY_LENGTH_"+path)
        for i,(x,y) in enumerate(zip(a,b)):parity(x,y,path+"/"+str(i))
    elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
        if not np.isclose(a,b,rtol=0,atol=1e-10):
            print(json.dumps({"status":"HOLD_PR165_REPLAY_DETAIL","path":path,"actual":a,"prior":b}),flush=True)
            raise ValueError("HOLD_REPLAY_"+path)
    elif a!=b:raise ValueError("HOLD_REPLAY_"+path)

def profiles(a,q,w):
    n=len(a);p=q.parent_index.to_numpy(int);year=q.child_birth.to_numpy(int)-a.birth.to_numpy(int)[p]-6
    if ((year<0)|(year>2)).any():raise ValueError("HOLD_CHILD_AGE")
    B=np.zeros((n,3),np.int64);R=B.copy()
    np.add.at(B,(p,year),1)
    j=q.jra.to_numpy(bool)
    np.add.at(R,(p[j],year[j]),1)
    if (R>B).any() or not np.array_equal(B.sum(1),w):raise ValueError("HOLD_CHILD_COUNT")
    return B,R

def blocks(B,part):
    n=len(B);z=lookup(part,n);p=pd.DataFrame({"block":z,"age6":B[:,0],"age7":B[:,1],"age8":B[:,2]})
    out=[np.asarray(ix,int) for ix in p.groupby(["block","age6","age7","age8"],sort=True,observed=True).indices.values()]
    if not np.array_equal(np.sort(np.concatenate(out)),np.arange(n)):raise ValueError("HOLD_BLOCKS")
    return out

def permute(R,part,rng):
    v=R.copy()
    for ix in part:
        v[ix]=R[rng.permutation(ix)]
    return v

def placement(a,B,R,cells,groups,part,seed):
    w=R.sum(1);e,r,v=vectors(w,cells,groups)
    obs=core(a,w,cells,groups)
    ex=expected(e,r,part,groups)
    exp=np.array([ex["sire"]["expected_group_square"]+ex["dam"]["expected_group_square"],ex["sire"]["expected_group_square"],ex["dam"]["expected_group_square"]])
    mixed=[ix for ix in part if 0<e[ix].sum()<len(ix)]
    movable=[ix for ix in part if len(ix)>1 and np.unique(R[ix],axis=0).shape[0]>1]
    mi=np.concatenate(mixed) if mixed else np.array([],int)
    qa={"strata":len(part),"mixed_binary_strata":len(mixed),"mixed_binary_parents":len(mi),
        "mixed_binary_positive":int(e[mi].sum()),"mixed_binary_zero":int(len(mi)-e[mi].sum()),
        "mixed_binary_sire_groups":int(len(np.unique(groups[0][mi]))),
        "movable_vector_strata":len(movable),"movable_vector_parents":sum(len(ix) for ix in movable)}
    result={"support":qa,"observed":obs,"exact_expected_G":dict(zip(("combined_G","sire_G","dam_G"),exp.tolist()))}
    if len(mi)<100 or qa["mixed_binary_positive"]<20 or qa["mixed_binary_zero"]<20 or len(mixed)<10 or qa["mixed_binary_sire_groups"]<10:
        return {**result,"status":"HOLD_PARENT_BLOCK_SUPPORT"}
    names=("combined_G","sire_G","dam_G","entry_differential","weighted_differential","inverse_hhi")
    vals={k:[] for k in names};rng=np.random.default_rng(seed)
    sortw=np.sort(w)
    celltot=[R[ix].sum(0) for ix in cells]
    for j in range(DRAWS):
        z=permute(R,movable,rng);u=z.sum(1)
        if (z>B).any() or not np.array_equal(np.sort(u),sortw):raise ValueError("HOLD_COUNTS")
        if not all(np.array_equal(z[ix].sum(0),t) for ix,t in zip(cells,celltot)):raise ValueError("HOLD_CELL_TOTAL")
        x=core(a,u,cells,groups)
        if x["positive_parents"]!=obs["positive_parents"] or x["child_links"]!=obs["child_links"]:raise ValueError("HOLD_POSITIVE_COUNT")
        same(x["inverse_hhi"],obs["inverse_hhi"],"INVARIANT_HHI")
        for k in names:
            if x[k] is not None:vals[k].append(x[k])
    for i,k in enumerate(names[:3]):
        v=np.asarray(vals[k])
        if abs(v.mean()-exp[i])>5*v.std(ddof=1)/np.sqrt(DRAWS)+1e-11:raise ValueError("HOLD_EXACT_EXPECTATION")
    out={}
    for k in names:
        x=np.asarray(vals[k])
        if len(x)!=DRAWS or obs[k] is None:out[k]=None;continue
        out[k]={**metric(x,obs[k]),"degenerate":bool(np.ptp(x)<1e-14)}
    return {**result,"status":"CONDITIONAL_PARENT_BLOCK_PLACEMENT","metrics":out}

def check(a,w,q,cells,groups,fine,prior,sex):
    B,R=profiles(a,q,w)
    old=prior["transitions"]["all_to_JRA"]["retained"]
    z=core(a,R.sum(1),cells,groups)
    for k,v in z.items():parity(v,old[k],"JRA_endpoint/"+k)
    return {"base_child_links":int(B.sum()),"retained_child_links":int(R.sum()),
        "retained_parents":int((R.sum(1)>0).sum()),
        "nulls":{name:placement(a,B,R,cells,groups,blocks(B,part),SEED+25000+101*i+(0 if sex=="male" else 1000))
           for i,(name,part) in enumerate([("birth_effort_exact_B",cells),("rank20_exact_B",fine)])}}

def self_test():
    # Verify each allocation preserves joint counts and exact group expectation.
    a=pd.DataFrame({"horse":["a","b","c","d"],"birth":[2008]*4,"bin":["3-5"]*4,"perf":[.1,.2,.4,.8]})
    B=np.array([[1,1,0],[1,1,0],[1,1,0],[1,1,0]])
    R=np.array([[1,0,0],[0,0,0],[1,1,0],[0,0,0]])
    cells=[np.arange(4)];g=(np.array([0,0,1,1]),np.array([0,1,0,1]));parts=blocks(B,cells)
    e,r,_=vectors(R.sum(1),cells,g);ex=expected(e,r,parts,g)
    vals=[]
    for ix in itertools.permutations(range(4)):
        v=R[list(ix)];assert np.array_equal(v.sum(0),R.sum(0)) and (v<=B).all()
        assert np.array_equal(np.sort(v.sum(1)),np.sort(R.sum(1)))
        _,_,z=vectors(v.sum(1),cells,g);vals.append(float(z@z))
    same(np.mean(vals),ex["sire"]["expected_group_square"]+ex["dam"]["expected_group_square"],"ENUMERATION")
    assert placement(a,B,R,cells,g,parts,SEED)["status"]=="HOLD_PARENT_BLOCK_SUPPORT"
    rng=np.random.default_rng(SEED)
    for _ in range(10):
        z=permute(R,parts,rng)
        assert (z<=B).all() and np.array_equal(np.sort(z.sum(1)),np.sort(R.sum(1)))
    print("Exact parent-block enumeration, vector preservation and sparse support guards passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for k in ("archive","receipt143","receipt151","receipt165","output"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt143,a.receipt151,a.receipt165,a.output)):p.error("required inputs")
    prior=json.loads(a.receipt165.read_text())["result"];out={}
    def hook(sex,c,w,q,cells,groups,fine,r):
        parity(r,prior["results"][sex],sex)
        out[sex]=check(c,w,q,cells,groups,fine,r,sex)
    r=analyze(load(a.archive),a.receipt143,a.receipt151,placement_hook=hook)
    parity(r,prior)
    v={"status":"JRA_PARENT_BLOCK_PLACEMENT","source_sha256":SOURCE_SHA,"PR165_replay":True,"results":out,
        "limits":["Conditional placement of observed retained counts, not biological survival or reproduction.",
        "Secondary follow-up, same source, no independent validation or causal genetics."]}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(v,indent=2,allow_nan=False)+"\n")
    print(json.dumps(v,allow_nan=False))
if __name__=="__main__":main()
