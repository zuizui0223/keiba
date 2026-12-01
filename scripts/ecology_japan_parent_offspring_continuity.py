#!/usr/bin/env python3
"""Conditional parent–offspring relative-performance continuity; aggregate research only."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from ecology_japan_context_representation import load,representation,SEED,DRAWS
from ecology_japan_archive_forward import SOURCE_SHA

def child_reference(old,minstarts):
    t=old.loc[old.circuit.eq("JRA")&old.age.between(2,3)&old.age.mod(1).eq(0)].copy()
    t["birth"]=t.year-t.age
    g=t.groupby("horse",observed=True)
    d=g.agg(nchild=("y","size"),rank=("y","mean"),birth=("birth","first"),
            nbirth=("birth","nunique"),sex=("sex","first"),nsex=("sex","nunique")).reset_index()
    qa={"all_age_2_3_JRA_horses":len(d)}
    d=d.loc[d.nbirth.eq(1)&d.nsex.eq(1)&d.sex.isin(["牡","牝","セン"])&
            d.birth.between(2014,2018)&d.nchild.ge(minstarts)].copy()
    d["perf_child"]=1-d["rank"]
    d["child_bin"]=pd.cut(d.nchild,[0,2,5,10,np.inf],labels=["1-2","3-5","6-10","11+"])
    keys=["birth","sex","child_bin"]
    g=d.groupby(keys,observed=True).perf_child
    n=g.transform("size");m=g.transform("mean");s=g.transform(lambda v:v.std(ddof=0))
    qa["eligible_before_reference"]=len(d)
    keep=n.ge(20)&s.gt(1e-10);d=d.loc[keep].copy()
    d["zchild"]=(d.perf_child-m.loc[keep])/s.loc[keep]
    qa["reference_supported_children"]=len(d)
    qa["reference_cells"]=int(d[keys].drop_duplicates().shape[0])
    return d[["horse","birth","zchild","nchild"]],qa

def parent_links(c,edges,child,sex):
    role={"male":"sire","female":"dam"}[sex]
    a=c.loc[c.sex.eq(sex)].copy()
    q=edges[role]
    q=q.loc[(q.birth-q.parent_birth).between(6,8)&q.horse.isin(child)&q.parent_birth.between(2008,2010)]
    q=q.loc[q.parent.isin(a.horse)].copy()
    if q.duplicated(["horse","parent"]).any() or q.horse.duplicated().any():raise ValueError("HOLD_LINK_DUP")
    count=q.groupby("parent",observed=True).horse.nunique()
    if not np.array_equal(a.horse.map(count).fillna(0).to_numpy(),a.W.to_numpy()):raise ValueError("HOLD_OFFSPRING_COUNT_PARITY")
    return a,q

def compare(a,q,ref):
    e=q.merge(ref,on="horse",how="inner",validate="many_to_one",suffixes=("_link","_child"))
    bad=int(e.birth_link.ne(e.birth_child).sum())
    e=e.loc[e.birth_link.eq(e.birth_child)]
    fam=e.groupby("parent",observed=True).agg(zfamily=("zchild","mean"),child_n=("zchild","size")).reset_index()
    z=a.merge(fam,left_on="horse",right_on="parent",how="inner",validate="one_to_one")
    qa={"all_candidates":len(a),"all_observed_positive":int(a.W.gt(0).sum()),"all_W":int(a.W.sum()),
        "JRA_eligible_child_links":len(e),"birth_disagreement":bad,"parents_with_eligible_children":len(z)}
    cells=[]
    for (b,k),g in z.groupby(["birth","bin"],observed=True):
        x=g.perf.to_numpy(float);y=g.zfamily.to_numpy(float);w=g.child_n.to_numpy(float)
        if len(g)<2 or x.std()<1e-10 or y.std()<1e-10:continue
        x=(x-x.mean())/x.std();y=(y-y.mean())/y.std()
        cells.append((int(b),x,y,w))
    n=sum(len(x) for b,x,y,w in cells);W=sum(w.sum() for b,x,y,w in cells)
    qa["supported_parents"]=n;qa["supported_cells"]=len(cells);qa["supported_children"]=int(W)
    if n<20 or len(cells)<3:return {"status":"HOLD_CONTINUITY_SUPPORT","qa":qa}
    obs=float(sum(x@y for b,x,y,w in cells)/n)
    weighted=float(sum((x*y)@w for b,x,y,w in cells)/W)
    rng=np.random.default_rng(SEED+239)
    null=np.zeros(DRAWS)
    for b,x,y,w in cells:
        null+=np.array([rng.permutation(x)@y for _ in range(DRAWS)])/n
    if abs(obs)>1+1e-10:raise ValueError("HOLD_CORRELATION")
    v=np.concatenate([x*y for b,x,y,w in cells])
    inf=(obs*n-v)/(n-1)
    co={}
    for b in sorted({c[0] for c in cells}):
        a1=[(x,y) for bb,x,y,w in cells if bb==b]
        co[str(b)]=float(sum(x@y for x,y in a1)/sum(len(x) for x,y in a1))
    return {"status":"OBSERVED_CONDITIONAL_CONTINUITY","qa":qa,"equal_parent_within_cell_correlation":obs,
        "child_count_weighted_product":weighted,"null_95":np.quantile(null,[.025,.975]).tolist(),
        "null_mean":float(null.mean()),"p_positive":float((1+(null>=obs).sum())/(DRAWS+1)),
        "p_two_sided":float((1+(np.abs(null)>=abs(obs)).sum())/(DRAWS+1)),
        "cohorts":co,"leave_one_parent_fixed_standardization_range":[float(inf.min()),float(inf.max())]}

def analyze(old,receipt):
    h={}
    def hook(c,e,child):h.update(c=c,e=e,child=child)
    a=representation(old,edge_hook=hook)
    b=json.loads(receipt.read_text())["result"]["representation"]
    if a["status"]!=b["status"] or a["qa"]!=b["qa"]:raise ValueError("HOLD_PR143_QA")
    for sex in ("male","female"):
        x=a["results"][sex];y=b["results"][sex]
        if x["qa"]!=y["qa"] or x["status"]!=y["status"]:raise ValueError("HOLD_PR143_SUPPORT")
        for k in ("standardized_differential","null_mean","null_95","p_positive","p_two_sided"):
            if not np.allclose(x[k],y[k],atol=1e-10,rtol=0):raise ValueError("HOLD_PR143_SCORE")
    out={"status":"PARENT_OFFSPRING_CONTINUITY_DIAGNOSTIC","source_sha256":SOURCE_SHA,"PR143_parity":True,"results":{}}
    links={sex:parent_links(h["c"],h["e"],h["child"],sex) for sex in ("male","female")}
    for m in (3,1):
        r,qa=child_reference(old,m)
        out["results"][str(m)]={"child_reference":qa,"sex":{sex:compare(*links[sex],r) for sex in links}}
    out["limits"]=["Relative-rank continuity conditional on observed JRA racing, not absolute-speed change.",
      "Selection into represented parents and JRA children, shared management and assortative mating remain.",
      "Conditional parent-label permutation is not genetic drift or a heritability estimate. No genetic or reproductive causal claim."]
    return out

def self_test():
    a=[];q=[];r=[]
    for b in (2008,2009,2010):
        for j in range(10):
            h=f"p{b}-{j}";k=f"c{b}-{j}"
            a.append({"horse":h,"birth":b,"bin":"3-5","perf":j/10,"W":1})
            q.append({"horse":k,"parent":h,"birth":b+6})
            r.append({"horse":k,"birth":b+6,"zchild":j/10})
    x=compare(pd.DataFrame(a),pd.DataFrame(q),pd.DataFrame(r))
    assert x["status"]=="OBSERVED_CONDITIONAL_CONTINUITY" and np.isclose(x["equal_parent_within_cell_correlation"],1.)
    print("Parent-family continuity and conditional support oracle passed")
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--archive",type=Path);p.add_argument("--receipt",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not all((a.archive,a.receipt,a.output)):p.error("required inputs missing")
    r=analyze(load(a.archive),a.receipt)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,allow_nan=False))
if __name__=="__main__":main()
