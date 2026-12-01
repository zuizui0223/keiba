#!/usr/bin/env python3
"""Cross-source parent-family speed continuity on common support, research only."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,representation,SEED,DRAWS
from ecology_japan_parent_offspring_continuity import child_reference,parent_links,compare
from ecology_japan_selection_speed_stability import read_new,join_candidates,KEY,download_new,CSV,SOURCE_SHA
from ecology_japan_selection_coverage import add_class,pooled

def aggregate(x,c,mode,full):
    z=x.loc[x[mode].notna()]
    g=z.groupby("horse",observed=True).agg(matched=("y","size"),rank=("y","mean"),speed=(mode,"mean")).reset_index()
    g["rank"]=1-g["rank"]
    a=c.merge(g,on="horse",how="left",validate="one_to_one")
    a["matched"]=a.matched.fillna(0)
    keep=a.matched.eq(a.n) if full else a.matched.ge(3)&a.matched.ge(.8*a.n)
    return a.loc[keep].copy()

def standard_child(a):
    a=a.copy()
    a["child_bin"]=pd.cut(a.n,[0,2,5,10,np.inf],labels=["1-2","3-5","6-10","11+"])
    keys=["birth","sex","child_bin"]
    g=a.groupby(keys,observed=True)
    n=g["rank"].transform("size")
    keep=n.ge(20)
    for k in ("rank","speed"):
        m=g[k].transform("mean");s=g[k].transform(lambda x:x.std(ddof=0))
        keep &= s.gt(1e-10)
        a["z_"+k]=(a[k]-m)/s.where(s.gt(1e-10))
    return a.loc[keep,["horse","birth","z_rank","z_speed"]].copy()

def scores(x):
    x=np.asarray(x,dtype=float)
    if not np.isfinite(x).all() or (x.std(0)<1e-10).any():return None
    z=(x-x.mean(0))/x.std(0)
    e=z[:,1]-z[:,0]*np.dot(z[:,0],z[:,1])/np.dot(z[:,0],z[:,0])
    if e.std()<1e-10:return None
    return np.column_stack([z,(e-e.mean())/e.std()])

def continuity(a,q,ref):
    e=q.merge(ref,on="horse",how="inner",validate="many_to_one",suffixes=("_link","_ref"))
    mismatch=int(e.birth_link.ne(e.birth_ref).sum())
    e=e.loc[e.birth_link.eq(e.birth_ref)].copy()
    fam=e.groupby("parent",observed=True).agg(child_rank=("z_rank","mean"),child_speed=("z_speed","mean"),child_n=("z_rank","size")).reset_index()
    p=a.merge(fam,left_on="horse",right_on="parent",how="inner",validate="one_to_one")
    qa={"parent_coverage":len(a),"covered_parents_with_children":len(p),"covered_child_links_before_parent_gate":len(e),"birth_disagreement":mismatch,
        "covered_child_links_after_parent_gate":int(p.child_n.sum())}
    cells=[]
    for (b,k),g in p.groupby(["birth","bin"],observed=True):
        if len(g)<5:continue
        x=scores(g[["rank","speed"]]);y=scores(g[["child_rank","child_speed"]])
        if x is not None and y is not None:cells.append((int(b),x,y,g.child_n.to_numpy()))
    n=sum(len(x) for _,x,y,w in cells)
    qa.update(supported_parents=n,supported_cells=len(cells),supported_child_links=sum(int(w.sum()) for _,x,y,w in cells))
    if n<20 or len(cells)<3:return {"status":"HOLD_COMMON_SUPPORT","qa":qa}
    idx=[(0,0),(1,1),(2,2),(0,1),(1,0)]
    names=["rank_rank","speed_speed","speed_residual_speed_residual","rank_speed","speed_rank"]
    def products(x,y):return np.column_stack([x[:,i]*y[:,j] for i,j in idx])
    obs=sum(products(x,y).sum(0) for _,x,y,w in cells)/n
    rng=np.random.default_rng(SEED+411);null=np.zeros((DRAWS,len(names)))
    for _,x,y,w in cells:
        null+=np.array([products(x[rng.permutation(len(x))],y).sum(0) for _ in range(DRAWS)])/n
    v=np.concatenate([products(x,y) for _,x,y,w in cells],axis=0)
    inf=(obs*n-v)/(n-1)
    out={}
    for j,k in enumerate(names):
        o=obs[j];h=null[:,j]
        if abs(o)>1+1e-10:raise ValueError("HOLD_CORRELATION")
        co={}
        for b in sorted({c[0] for c in cells}):
            cc=[products(x,y)[:,j] for bb,x,y,w in cells if bb==b]
            co[str(b)]=float(np.concatenate(cc).mean())
        out[k]={"r":float(o),"null_95":np.quantile(h,[.025,.975]).tolist(),
            "p_two_sided":float((1+(abs(h)>=abs(o)).sum())/(DRAWS+1)),
            "p_positive":float((1+(h>=o).sum())/(DRAWS+1)),
            "cohort":co,"leave_one_fixed_standardization":[float(inf[:,j].min()),float(inf[:,j].max())]}
    return {"status":"OBSERVED_CONDITIONAL_CONTINUITY","qa":qa,"traits":out}

def analyze(archive,newzip,r143,r145,r147):
    old=load(archive);cap={}
    def hook(c,e,child):cap.update(c=c,e=e,child=child)
    prior=representation(old,edge_hook=hook)
    ref=json.loads(r143.read_text())["result"]["representation"]
    if prior["status"]!=ref["status"] or prior["qa"]!=ref["qa"]:raise ValueError("HOLD_PR143_QA")
    links={}
    for sex in ("male","female"):
        a=prior["results"][sex];b=ref["results"][sex]
        if a["qa"]!=b["qa"] or a["status"]!=b["status"]:raise ValueError("HOLD_PR143_SUPPORT")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            if not np.allclose(a[k],b[k],atol=1e-10,rtol=0):raise ValueError("HOLD_PR143_SCORE")
        links[sex]=parent_links(cap["c"],cap["e"],cap["child"],sex)
    p147=json.loads(r147.read_text())["result"]
    for m in (3,1):
        child,qa=child_reference(old,m);r=p147["results"][str(m)]
        if qa!=r["child_reference"]:raise ValueError("HOLD_PR147_REFERENCE")
        for sex in links:
            x=compare(*links[sex],child);y=r["sex"][sex]
            if x["status"]!=y["status"] or x["qa"]!=y["qa"]:raise ValueError("HOLD_PR147_SUPPORT")
            for k in ("equal_parent_within_cell_correlation","null_95","p_two_sided","p_positive"):
                if not np.allclose(x[k],y[k],atol=1e-10,rtol=0):raise ValueError("HOLD_PR147_SCORE")
    c=cap["c"]
    s0,qa0=read_new(newzip);p0,j0=join_candidates(old,c,archive,s0)
    old145=json.loads(r145.read_text())["result"]
    if qa0!=old145["reference_audit"] or j0!=old145["join_audit"]:raise ValueError("HOLD_PR145_PARITY")
    del s0,p0
    s,qa=read_new(newzip,2010,2020)
    px,pqa=join_candidates(old,c,archive,s)
    if pqa!=j0:raise ValueError("HOLD_PARENT_EXTENDED_JOIN")
    ch,_=child_reference(old,3)
    ch=ch.loc[ch.birth.between(2014,2017)].rename(columns={"nchild":"n"}).copy()
    sx=old.loc[old.circuit.eq("JRA")&old.horse.isin(ch.horse)&old.age.between(2,3)&old.age.mod(1).eq(0),["horse","sex"]].drop_duplicates()
    if sx.horse.duplicated().any():raise ValueError("HOLD_CHILD_SEX")
    ch=ch.merge(sx,on="horse",how="left",validate="one_to_one")
    if ch.sex.isna().any():raise ValueError("HOLD_CHILD_SEX")
    cx,cqa=join_candidates(old,ch,archive,s,age_lo=2,age_hi=3,birth_lo=2014,birth_hi=2017,year_lo=2016,year_hi=2020)
    del old
    s,diag=pooled(add_class(s,newzip))
    k=KEY+["pool","pool_class"]
    def attach(x):
        q=x.merge(s[k],on=KEY,how="left",validate="one_to_one",indicator=True)
        if len(q)!=len(x) or not q["_merge"].eq("both").all():raise ValueError("HOLD_REFERENCE_JOIN")
        return q.drop(columns="_merge")
    px=attach(px);cx=attach(cx)
    out={}
    for mode in ("pool_class","pool"):
        for full in (True,False):
            a=aggregate(px,c,mode,full);b=aggregate(cx,ch,mode,full);z=standard_child(b)
            result={"parent_coverage":len(a),"child_coverage":len(b),"child_reference_support":len(z),"sex":{}}
            for sex,(pc,edges) in links.items():
                e=edges.loc[edges.birth.between(2014,2017)]
                p=a.loc[a.sex.eq(sex)]
                q=continuity(p,e,z)
                q["qa"].update(original_candidates=len(pc),original_W=int(pc.W.sum()),eligible_birth_links=len(e),
                   original_positive_parents=int(pc.W.gt(0).sum()),covered_observed_positive=int(p.W.gt(0).sum()))
                result["sex"][sex]=q
            out[mode+"/"+("full" if full else "partial80")]=result
    return {"status":"CONTEXTUAL_SPEED_CONTINUITY","source_sha256":SOURCE_SHA,"second_csv_sha256":CSV,
            "PR143_PR145_PR147_parity":True,"source_audit":qa,"parent_join":pqa,"child_join":cqa,
            "child_reference_candidates":len(ch),"reference_folds":diag,"results":out,
            "limits":["Context-adjusted realized speed standardized within cohorts, not secular speed gain.",
             "Selected represented families, shared management and other parent not controlled; no genetic causal or heritability claim.",
             "Same-source secondary tests; conditional parent-label null not genetic drift."]}

def self_test():
    a=[];q=[];r=[]
    for b in (2008,2009,2010):
        for j in range(10):
            p=f"p{b}-{j}";h=f"c{b}-{j}"
            a.append({"horse":p,"birth":b,"bin":"3-5","rank":j/10,"speed":(j/10)**2})
            q.append({"horse":h,"parent":p,"birth":b+6})
            r.append({"horse":h,"birth":b+6,"z_rank":j/10,"z_speed":(j/10)**2})
    x=continuity(pd.DataFrame(a),pd.DataFrame(q),pd.DataFrame(r))
    assert x["status"]=="OBSERVED_CONDITIONAL_CONTINUITY"
    for k in ("rank_rank","speed_speed","speed_residual_speed_residual"):
        assert np.isclose(x["traits"][k]["r"],1)
    # Exercise the actual child standardization path, including rank column.
    child=pd.DataFrame({"horse":[f"c{i}" for i in range(20)],"birth":2014,
                        "sex":"牝","n":3,"rank":np.arange(20,dtype=float)/20,
                        "speed":np.arange(20,dtype=float)**2})
    z=standard_child(child)
    assert len(z)==20 and np.isclose(z.z_rank.mean(),0.) and np.isclose(z.z_speed.std(ddof=0),1.)
    print("Same-family joint rank/speed/residual continuity and child standardization oracles passed")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for k in ("archive","receipt143","receipt145","receipt147","output"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt143,a.receipt145,a.receipt147,a.output)):p.error("required inputs missing")
    with tempfile.TemporaryDirectory() as d:
        q=Path(d)/"source.zip";download_new(q)
        r=analyze(a.archive,q,a.receipt143,a.receipt145,a.receipt147)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
