#!/usr/bin/env python3
"""Independent recorded nesting-female family placement, aggregate only."""
import argparse, csv, hashlib, io, itertools, json, math, urllib.request
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

SOURCE="https://raw.githubusercontent.com/emilygsimmonds/Evolutionarily_Explicit_IPM/bfa67c5613162a36aa97a9edff2175695c7580dc/"
BLOBS={"descale.csv":"0c1d5fab8429486480b414768a7cdf75bce94c11",
       "ped_data.csv":"075062418080ae0e6d22589579c00275069fd2a3"}
UNKNOWN={"","na","nan","null","none","0","-9"}
DRAWS=1999
SEED=20261213

def require(ok,msg):
    if not ok: raise ValueError("HOLD_"+msg)

def sha(b): return hashlib.sha256(b).hexdigest()

def load(name, root):
    path=root/name
    if path.exists():
        b=path.read_bytes()
    else:
        req=urllib.request.Request(SOURCE+name,headers={"User-Agent":"Academic reproducibility audit/1.0"})
        with urllib.request.urlopen(req,timeout=30) as f: b=f.read(6*1024*1024)
    require(hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()==BLOBS[name],"BLOB_"+name)
    rows=csv.DictReader(io.StringIO(b.decode("utf-8-sig"), newline=""))
    require(rows.fieldnames and len(set(rows.fieldnames))==len(rows.fieldnames),"HEADER")
    d=list(rows)
    require(all(None not in x and all(v is not None for v in x.values()) for x in d),"CSV_SHAPE")
    return d, {"git_blob":BLOBS[name],"sha256":sha(b),"rows":len(d)}

def label(x):
    s=str(x).strip()
    return None if s.lower() in UNKNOWN else s

def numeric(x):
    try:
        y=float(x)
        return y if math.isfinite(y) else None
    except (ValueError,TypeError): return None

def whole(x):
    y=numeric(x)
    return int(y) if y is not None and y.is_integer() else None

def candidates(b,p):
    require(bool(b) and {"F_ID","Year","Age","Clutch_size","Num_recruited","April_hatch"}<=set(b[0]),"BREED_SCHEMA")
    require(bool(p) and {"ID","FATHER","MOTHER"}<=set(p[0]),"PED_SCHEMA")
    ped=defaultdict(set)
    for x in p:
        if label(x["ID"]):
            ped[label(x["ID"])].add((label(x["FATHER"]),label(x["MOTHER"])))
    groups=defaultdict(list); cnt=Counter()
    unknown_year=set()
    for x in b:
        i=label(x["F_ID"]); y=whole(x["Year"])
        if i is None:
            cnt["rows_missing_female_id"]+=1;continue
        if y is None or not 1800<=y<=2100:
            cnt["rows_missing_or_invalid_year"]+=1;unknown_year.add(i);continue
        groups[i].append((y,x))
    cnt["unique_female_ids_with_any_record"]=len(set(groups)|unknown_year)
    out=[]
    for i in sorted(set(groups)|unknown_year):
        if i in unknown_year:
            cnt["exclude_unresolved_first_year"]+=1;continue
        rows=groups[i]; year=min(x[0] for x in rows)
        first=[x for y,x in rows if y==year]
        if len(first)!=1:
            cnt["exclude_multiple_attempt_rows_first_year"]+=1;continue
        x=first[0];age=whole(x["Age"]);clutch=whole(x["Clutch_size"]);r=whole(x["Num_recruited"])
        if age not in (1,2):
            cnt["exclude_age"]+=1;continue
        if clutch is None or clutch<=0:
            cnt["exclude_clutch"]+=1;continue
        if r is None or r<0:
            cnt["exclude_recruitment_unknown_or_invalid"]+=1;continue
        if r>clutch:
            cnt["contradictory_R_gt_C"]+=1;continue
        pp=ped.get(i,set())
        if len(pp)!=1:
            cnt["exclude_missing_or_conflicting_pedigree"]+=1;continue
        f,m=next(iter(pp))
        if f is None or m is None or f==m or i in (f,m):
            cnt["exclude_incomplete_or_invalid_parent_labels"]+=1;continue
        out.append({"year":year,"age":age,"C":clutch,"R":r,"hatch":numeric(x["April_hatch"]),"parent_a":f,"parent_b":m})
    cnt["accepted"]=len(out)
    cnt["accepted_hatch_known"]=sum(x["hatch"] is not None for x in out)
    require(sum(v for k,v in cnt.items() if k.startswith("exclude_") or k=="contradictory_R_gt_C")+len(out)==cnt["unique_female_ids_with_any_record"],"DENOMINATOR")
    return out, dict(cnt)

def partitions(a,hatch=False):
    base=defaultdict(list);fine=defaultdict(list)
    for i,x in enumerate(a):
        k=(x["year"],x["age"])
        base[k].append(i);fine[k+(x["C"],)].append(i)
    b=[np.array(v,dtype=int) for _,v in sorted(base.items())]
    f=[np.array(v,dtype=int) for _,v in sorted(fine.items())]
    if not hatch:return b,f
    out=[]
    for ix in f:
        v=sorted(ix.tolist(),key=lambda j:a[j]["hatch"])
        n=len(v);lo=0;cells=defaultdict(list)
        while lo<n:
            hi=lo+1
            while hi<n and a[v[lo]]["hatch"]==a[v[hi]]["hatch"]:hi+=1
            k=min(2,3*(lo+1+hi)//(2*n))
            cells[k].extend(v[lo:hi]);lo=hi
        out.extend(np.array(x,dtype=int) for _,x in sorted(cells.items()))
    return b,out

def groupcodes(a):
    # Concatenate independent label spaces; a global swap is immaterial.
    z=[]
    for role in ("parent_a","parent_b"):
        labels=sorted(set(x[role] for x in a));m={v:i for i,v in enumerate(labels)}
        z.append(np.array([m[x[role]] for x in a],dtype=int))
    return z

def vector(x,groups):
    return np.concatenate([np.bincount(g,weights=x,minlength=int(g.max())+1) for g in groups])

def coarse(v,b):
    w=np.zeros(len(v),dtype=float)
    for s in b:w[s]=v[s].mean()
    return w

def norm(v): return float(np.dot(v,v))

def calc(v,b,p,g,seed,draws):
    N=len(v);M=float(v.sum())
    if N<100 or np.count_nonzero(v)<10 or M<=0:
        return {"status":"HOLD_ENTRY_SUPPORT"}
    ref=coarse(v,b)/M;mu=coarse(v,p)/M
    obs=vector(v/M-ref,g);a=vector(mu-ref,g)
    G=norm(obs);B=norm(a);T=norm(obs-a)
    V=0.
    mov=[]
    for s in p:
        n=len(s);w=v[s]
        if n<=1 or np.all(w==w[0]):continue
        mov.append(s)
        var=float(np.var(w))
        for gg in g:
            c=np.unique(gg[s],return_counts=True)[1]/n
            V+=n*n*var/(n-1)/M**2*float(np.sum(c*(1-c)))
    E=B+V
    support={"strata":len(p),"movable_strata":len(mov),"movable_candidates":sum(len(s) for s in mov),
             "movable_positives":sum(int(np.count_nonzero(v[s])) for s in mov)}
    result={"status":"DESCRIPTIVE_EXPECTATION","G":G,"B":B,"V":V,"expected_G":E,
            "G_over_expected":G/E if E>1e-15 else None,
            "residual_square":T,"support":support}
    if support["movable_candidates"]<100 or support["movable_positives"]<10:
        result["status"]="HOLD_MOVABLE_SUPPORT"
        return result
    if draws:
        rng=np.random.default_rng(seed);arr=[]
        for j in range(draws):
            w=v.copy()
            for s in mov:w[s]=rng.permutation(v[s])
            arr.append(norm(vector(w/M-ref,g)))
        z=np.array(arr);se=float(z.std(ddof=1)/math.sqrt(draws))
        require(abs(float(z.mean())-E)<=5*se+1e-10,"MC_EXPECTATION")
        result.update(status="CONDITIONAL_REFERENCE",draws=draws,
                      reference_tail=float((1+np.count_nonzero(z>=G-1e-14))/(draws+1)),
                      mc_mean=float(z.mean()),mc_se=se,central95=np.quantile(z,[.025,.975]).tolist())
    return result

def stage(a,g,b):
    C=np.array([x["C"] for x in a],dtype=float);R=np.array([x["R"] for x in a],dtype=float)
    if R.sum()==0:return {"status":"HOLD_NO_RECRUITS"}
    c=vector((C-coarse(C,b))/C.sum(),g);r=vector((R-coarse(R,b))/R.sum(),g);delta=r-c
    cross=2*float(np.dot(c,delta));D=norm(delta)
    require(abs(norm(r)-norm(c)-cross-D)<1e-10,"STAGE_IDENTITY")
    return {"status":"DESCRIPTIVE_COUNT_WEIGHTED_STAGE","G_clutch":norm(c),"G_recruits":norm(r),
            "aligned_cross":cross,"change_squared":D,
            "cosine":float(np.dot(c,r)/math.sqrt(norm(c)*norm(r))) if min(norm(c),norm(r))>1e-15 else None}

def panel(a,hatch,seed,primary=False):
    if not a:return {"status":"HOLD_EMPTY"}
    g=groupcodes(a);b,p=partitions(a,hatch)
    R=np.array([x["R"] for x in a],dtype=float)
    e=(R>0).astype(float)
    return {"status":"PANEL","candidates":len(a),"positive":int(e.sum()),"eggs":sum(x["C"] for x in a),
            "recruits":int(R.sum()),"year_min":min(x["year"] for x in a),"year_max":max(x["year"] for x in a),
            "years":len(set(x["year"] for x in a)),
            "recorded_label_groups":[int(x.max())+1 for x in g],
            "binary_entry":calc(e,b,p,g,seed,DRAWS if primary else 0),
            "count_weighted":calc(R,b,p,g,seed+1,0),"stage":stage(a,g,b)}

def self_test():
    a=[dict(year=2000,age=1,C=3,R=0,hatch=1,parent_a=str(i//2),parent_b=str(i%3)) for i in range(6)]
    g=groupcodes(a);b,p=partitions(a);v=np.array([2.,1.,0.,0.,1.,0.])
    ref=coarse(v,b)/v.sum();mu=coarse(v,p)/v.sum()
    vals=[norm(vector(np.array(q)/v.sum()-ref,g)) for q in set(itertools.permutations(v))]
    exp=0.
    for gg in g:
        n=len(v);z=np.unique(gg,return_counts=True)[1]/n
        exp+=n*n*np.var(v)/(n-1)/v.sum()**2*float(np.sum(z*(1-z)))
    require(abs(np.mean(vals)-exp)<1e-12 and norm(vector(mu-ref,g))==0.,"TOY_EXPECTATION")
    a2=[dict(x,parent_a=x["parent_b"],parent_b=x["parent_a"]) for x in a]
    require(abs(norm(vector(v/v.sum()-ref,g))-norm(vector(v/v.sum()-ref,groupcodes(a2))))<1e-12,"SWAP")
    print("Exact count-weighted permutation expectation and column-swap synthetic tests passed.")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    p.add_argument("--local-dir",type=Path,default=Path("tmp/private"));p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    require(a.output is not None,"OUTPUT")
    out={"status":"HOLD_SOURCE_OR_QA","source":SOURCE,"code_sha256":sha(Path(__file__).read_bytes())}
    try:
        b,s=load("descale.csv",a.local_dir);p,t=load("ped_data.csv",a.local_dir)
        out["inputs"]={"descale.csv":s,"ped_data.csv":t}
        rows,qa=candidates(b,p);out["candidate_audit"]=qa
        require(qa.get("contradictory_R_gt_C",0)==0,"COUNT_SCOPE")
        h=[x for x in rows if x["hatch"] is not None]
        out["panels"]={"primary_exact_clutch":panel(rows,False,SEED,True),
                       "hatch_subset_exact_clutch_hatch_tertiles":panel(h,True,SEED+2),
                       "hatch_subset_exact_clutch":panel(h,False,SEED+4)}
        out["status"]="RECORDED_NESTING_FEMALE_ANALYSIS"
    except (ValueError,OSError,KeyError,csv.Error) as e:
        out["error_type"]=type(e).__name__
        if isinstance(e,ValueError) and str(e).startswith("HOLD_"):out["reason"]=str(e)
        if hasattr(e,"code"):out["http_status"]=e.code
    out["limits"]=["Independent source but social parent labels, recorded nesting females and local recruitment only.",
                   "First-year single-attempt inclusion is selected; no full adult denominator or actual survival.",
                   "Conditional reference is not causal; related females and habitats can violate exchangeability.",
                   "No individual IDs or family-specific values exported."]
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(out,allow_nan=False))
if __name__=="__main__":main()
