"""Independent 2002–2007 graded-runner history, not a foal census."""
import json,hashlib,zipfile,unicodedata,re
from pathlib import Path
from urllib.request import urlopen,Request
import numpy as np
import pandas as pd

def norm(x):
    return re.sub(r"\s+","",unicodedata.normalize("NFKC",str(x))).casefold()
def load_external(data):
    path=Path("tmp/private/graded.zip")
    with urlopen(Request("https://zenodo.org/api/records/24487902",headers={"User-Agent":"KeibaResearch/1.0"}),timeout=90) as f:
        m=json.load(f)
    assert m["metadata"]["license"]["id"]=="cc-by-4.0"
    h=hashlib.md5();n=0
    with urlopen(Request(m["files"][0]["links"]["self"],headers={"User-Agent":"KeibaResearch/1.0"}),timeout=90) as r,path.open("wb") as f:
        while chunk:=r.read(1048576):
            n+=len(chunk);assert n<40000000;h.update(chunk);f.write(chunk)
    assert h.hexdigest()=="ebe5a7c26a4851e62c563a9851c8cf1e"
    with zipfile.ZipFile(path) as z:
        def table(s):
            names=[p for p in z.namelist() if p.endswith("/data/"+s+".csv")]
            assert len(names)==1
            with z.open(names[0]) as f:return pd.read_csv(f,dtype=str,keep_default_na=False)
        h=table("csv/horses");p=table("csv/pedigree");en=table("csv_en/pedigree");e=table("csv/race_entries");r=table("csv/races")
    for frame in (h,p,en):assert not frame.horse_id.duplicated().any()
    assert not r.race_id.duplicated().any()
    x=h[["horse_id","name","birth_year"]].merge(p[["horse_id","sire_name","dam_name","dam_id"]],on="horse_id",validate="one_to_one").merge(en[["horse_id","sire_name","dam_name"]],on="horse_id",suffixes=("_jp","_en"),validate="one_to_one")
    x["name"]=x.name.map(norm)
    x["birth"]=pd.to_numeric(x.birth_year,errors="coerce")
    x=x.loc[x.birth.notna()&x.name.ne("")&x.dam_id.ne("")]
    x=x.loc[~x.duplicated(["name","birth"],False)]
    for col in ("sire_name_jp","dam_name_jp","sire_name_en","dam_name_en"):x[col]=x[col].map(norm)
    d=data.loc[data.age.between(2,30),["horse","year","age","name","sire_name","dam_name","dam_id"]].copy()
    d["birth"]=d.year-d.age
    d=d[["horse","birth","name","sire_name","dam_name","dam_id"]].drop_duplicates()
    d=d.loc[~d.horse.duplicated(False)&~d.duplicated(["name","birth"],False)&d.dam_id.astype(str).ne("")]
    d["name"]=d.name.map(norm);d["sire_name"]=d.sire_name.map(norm);d["dam_name"]=d.dam_name.map(norm)
    d=d.loc[~d.duplicated(["name","birth"],False)]
    x=x.rename(columns={"dam_id":"external_dam"})
    j=d.merge(x,on=["name","birth"],validate="one_to_one")
    js=j.loc[j.dam_name.ne("")&j.sire_name.ne("")&((j.dam_name==j.dam_name_jp)|(j.dam_name==j.dam_name_en))&((j.sire_name==j.sire_name_jp)|(j.sire_name==j.sire_name_en))]
    xw=js[["dam_id","external_dam"]].drop_duplicates()
    xw=xw.loc[~xw.dam_id.duplicated(False)&~xw.external_dam.duplicated(False)]
    r["year"]=pd.to_numeric(r.year,errors="coerce")
    rr=r.loc[r.year.between(2002,2007),["race_id","year","num_runners"]]
    er=e[["race_id","horse_id","position"]].merge(rr,on="race_id",validate="many_to_one")
    assert not er.duplicated(["race_id","horse_id"]).any()
    er["position"]=pd.to_numeric(er.position,errors="coerce")
    er["num_runners"]=pd.to_numeric(er.num_runners,errors="coerce")
    er=er.loc[er.position.ge(1)&er.position.le(er.num_runners)&er.num_runners.gt(1)].copy()
    er["rank"]=1-(er.position-1)/(er.num_runners-1)
    er=er.merge(h[["horse_id","birth_year"]],on="horse_id",validate="many_to_one")
    er["birth"]=pd.to_numeric(er.birth_year,errors="coerce")
    er=er.loc[er.birth.lt(2008)&(er.year-er.birth).between(2,30)]
    er=er.merge(p[["horse_id","dam_id"]],on="horse_id",validate="many_to_one")
    er=er.loc[er.dam_id.ne("")]
    per=er.groupby(["dam_id","horse_id"],observed=True).rank if False else er.groupby(["dam_id","horse_id"],observed=True)["rank"].mean().reset_index()
    gr=per.groupby("dam_id")["rank"].agg(["size","mean"])
    g={k:(int(v["size"]),float(v["mean"])) for k,v in gr.iterrows()}
    out={str(a):g.get(b,(0,None)) for a,b in xw.itertuples(index=False,name=None)}
    print("EXT_HIST_AUDIT",json.dumps(dict(external_horses=len(h),external_parent_profiles=len(p),name_birth_matches=len(j),both_parent_agreement=len(js),unique_dams=len(out),dams_with_graded_prior=sum(v[0]>0 for v in out.values()),prior_races_by_year=rr.year.value_counts().sort_index().to_dict(),prior_rank_entries=len(er),prior_dams=len(gr)),ensure_ascii=False),flush=True)
    return out

def arrays(dam,ext):
    known=np.array([str(k) in ext for k in dam])
    raw=[ext.get(str(k),(0,None)) for k in dam]
    count=np.array([x[0] for x in raw])
    rank=np.array([np.nan if x[1] is None else x[1] for x in raw])
    # Missing lineage linkage distinct from mapped no prior graded runner.
    score=np.where(np.isfinite(rank),rank-np.nanmean(rank),0) if np.isfinite(rank).any() else np.zeros(len(dam))
    return known,count,score

def stats(obs,ref):
    return dict(observed=float(obs),null_mean=float(ref.mean()),null95=np.quantile(ref,[.025,.975]).tolist(),
                tail=float((1+(np.abs(ref-ref.mean())>=abs(obs-ref.mean())-1e-12).sum())/(len(ref)+1)))
def evaluate(lane,model,tri,dam,y,q,z,ext):
    known,count,score=arrays(dam,ext)
    res={"known_mares":int(known.sum()),"graded_prior_mares":int((count>0).sum())}
    for k in ("unrestricted","same","different"):
        rows=[r for r in tri if r[3]==k]
        if not rows:continue
        a,b,c=np.array([r[:3] for r in rows]).T
        rr=(y[a]-q[a])*((y[b]-q[b])-(y[c]-q[c]))
        zz=(z[:,a]-q[a])*((z[:,b]-q[b])-(z[:,c]-q[c]))
        raw=(y[a]==y[b]).astype(float)-(y[a]==y[c]).astype(float)
        nr=(z[:,a]==z[:,b]).astype(float)-(z[:,a]==z[:,c]).astype(float)
        def group(m):
            if not m.any():return {"n":0}
            return dict(n=int(m.sum()),dams=len(set(dam[a[m]])),gap=stats(rr[m].mean(),zz[:,m].mean(1)),agreement=stats(raw[m].mean(),nr[:,m].mean(1)))
        res[k]={"all":group(np.ones(len(a),bool)),"all_dams_mapped":group(known[a]&known[b]&known[c]),"anchor_dam_mapped":group(known[a]),"anchor_dam_unmapped":group(~known[a]),"prior_graded":group(known[a]&(count[a]>0)),"no_prior_graded":group(known[a]&(count[a]==0))}
        m=known[a]
        if m.sum()>=30:
            X=np.column_stack([np.log1p(count[a[m]]),score[a[m]]])
            ok=X.std(0)>1e-10
            if ok.any():
                X=(X[:,ok]-X[:,ok].mean(0))/X[:,ok].std(0)
                X=np.column_stack([np.ones(len(X)),X])
                if np.linalg.matrix_rank(X)==X.shape[1]:
                    A=np.linalg.pinv(X);sl=A@rr[m];ref=zz[:,m]@A.T
                    res[k]["moderation"]={n:stats(sl[i],ref[:,i]) for i,n in enumerate(["intercept"]+list(np.array(["log_prior_graded_count","prior_grade_rank"])[ok]))}
    print("EXT_HIST",lane,model,json.dumps(res,allow_nan=False),flush=True)
