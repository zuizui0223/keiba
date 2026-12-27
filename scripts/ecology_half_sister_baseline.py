"""Conditional logistic owner allocation and maternal residual dependence."""
from itertools import combinations
from math import ceil
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from ecology_maternal_management import contrast



from collections import Counter

def contrast_roles(lane, model, ids, dam, sire, owner, year, perf, starts, y, q, z, i, j, summary):
    # Both lanes draw controls only from their own focal maternal panel.
    pool = np.unique(np.r_[i,j])
    eligible = set(pool)
    def score(a,b):
        return abs(perf[a]-perf[b])/.1 + abs(np.log(starts[a]/starts[b])) + abs(year[a]-year[b])
    tri = []
    for a in sorted(eligible):
        def candidates(maternal):
            return [b for b in sorted(eligible) if owner[a]!=owner[b] and year[a]!=year[b]
                    and (dam[a]==dam[b])==maternal and (sire[a]==sire[b])!=maternal]
        mat,pat = candidates(True),candidates(False)
        for k in ('unrestricted',):
            choices = [(score(b,c),b,c) for b in mat for c in pat
                       ]
            if choices:
                dist,b,c = min(choices)
                tri.append((a,b,c,k,dist))
    def evaluate(rows):
        if not rows: return dict(n=0)
        a,b,c = np.array([t[:3] for t in rows]).T
        assert np.all(dam[a]==dam[b]) and np.all(sire[a]==sire[c])
        assert np.all(dam[a]!=dam[c]) and np.all(sire[a]!=sire[b])
        def stat(x):
            ra,rb,rc = [x[...,idx]-q[idx] for idx in (a,b,c)]
            return (ra*(rb-rc)).mean(axis=-1)
        def agree(x):
            return (x[...,a]==x[...,b]).mean(axis=-1)-(x[...,a]==x[...,c]).mean(axis=-1)
        obs,ref = stat(y),stat(z)
        delta=(y[a]-q[a])*((y[b]-q[b])-(y[c]-q[c]))
        farms=dam[a]
        def loo(labels):
            vals=[float(delta[labels!=h].mean()) for h in np.unique(labels) if np.any(labels!=h)]
            return [min(vals),max(vals)] if vals else None
        return dict(n=len(a),mares=len(np.unique(np.r_[a,b,c])),
                    dams=len(set(dam[a])),sires=len(set(sire[a])),
                    maternal=int((y[a]==y[b]).sum()),paternal=int((y[a]==y[c]).sum()),
                    m_only=int(((y[a]==y[b])&(y[a]!=y[c])).sum()),
                    p_only=int(((y[a]==y[c])&(y[a]!=y[b])).sum()),
                    m_product=float(((y[a]-q[a])*(y[b]-q[b])).mean()),
                    p_product=float(((y[a]-q[a])*(y[c]-q[c])).mean()),
                    gap=summary(obs,ref),agreement_gap=summary(agree(y),agree(z)),
                    abs_tail=float((1+(abs(ref)>=abs(obs)-1e-10).sum())/(len(ref)+1)),
                    dam_loo=loo(farms),sire_loo=loo(sire[a]),
                    largest_dam=max(Counter(farms).values()),
                    mean_perf_distance=float(abs(perf[b]-perf[c]).mean()))
    out=dict(pool=len(pool),eligible=len(eligible))
    for k in ('unrestricted',):
        rows=[r for r in tri if r[3]==k]
        out[k]=evaluate(rows)
        if k=='unrestricted':
            used=set()
            disjoint=[]
            for r in sorted(rows,key=lambda t:(t[4],t[0])):
                if used.isdisjoint(r[:3]):
                    used.update(r[:3])
                    disjoint.append(r)
            out['nonoverlap']=evaluate(disjoint)
            out['close']=evaluate([r for r in rows if abs(perf[r[1]]-perf[r[2]])<=.10])
            out['three_owners']=evaluate([r for r in rows if owner[r[1]]!=owner[r[2]]])
    print("UNLINKED",lane,model,json.dumps(out,allow_nan=False),flush=True)

def kernel(eta, m):
    # F[t,k] = log sum of weights of all size-k subsets of first t horses.
    n = len(eta)
    f = np.full((n+1,m+1),-np.inf)
    f[:,0] = 0
    for t,x in enumerate(eta,1):
        f[t,1:] = np.logaddexp(f[t-1,1:], x+f[t-1,:-1])
    prob = np.zeros_like(f)
    mask = np.isfinite(f[1:,1:])
    prob[1:,1:][mask] = np.exp((eta[:,None]+f[:-1,:-1])[mask]-f[1:,1:][mask])
    state = np.zeros(m+1)
    state[m] = 1
    q = np.zeros(n)
    for t in range(n,0,-1):
        take = state*prob[t]
        q[t-1] = take.sum()
        state -= take
        state[:-1] += take[1:]
    return f[n,m], q, prob


def sample(prob, rng, draws):
    n,m = np.array(prob.shape)-1
    k = np.full(draws,m)
    z = np.empty((draws,n),np.int8)
    for t in range(n,0,-1):
        z[:,t-1] = rng.random(draws)<prob[t,k]
        k -= z[:,t-1]
    assert np.all(k==0)
    return z


def check():
    eta = np.array([-1.,0.4,1.2,-0.2,0.7])
    for m in range(1,5):
        mat = np.array([[int(i in ss) for i in range(5)] for ss in combinations(range(5),m)])
        w = np.exp(mat@eta)
        f,q,pr = kernel(eta,m)
        assert np.isclose(f,np.log(w.sum())) and np.allclose(q,w@mat/w.sum())
        z = sample(pr,np.random.default_rng(105),30000)
        assert np.max(abs(z.mean(axis=0)-q))<0.015 and np.all(z.sum(axis=1)==m)


def fit(y, owner, pairs, different, perf, starts, year, cuts, lane, model, ids, mothers, data, sires):
    x = np.column_stack([perf, np.log(starts), year==2009, year==2010]+
                        [np.maximum(perf-k,0) for k in np.quantile(perf,cuts)])
    x = (x-x.mean(axis=0))/x.std(axis=0)
    groups = [(ix,int(y[ix].sum())) for ix in pd.Series(owner).groupby(owner).indices.values()
              if 0<y[ix].sum()<len(ix)]
    def obj(b):
        eta = x@b
        loss = 0.
        r = np.zeros(len(y))
        for ix,m in groups:
            f,q,_ = kernel(eta[ix],m)
            loss += f-y[ix]@eta[ix]
            r[ix] = q-y[ix]
        return loss,x.T@r
    opt = minimize(obj,np.zeros(x.shape[1]),jac=True,method="BFGS",options={"gtol":1e-5})
    err = float(np.max(abs(opt.jac)))
    assert err<0.001
    rng = np.random.default_rng(184019)
    draws = 9999
    z = np.tile(y.astype(np.int8),(draws,1))
    q = y.astype(float)
    free = np.zeros(len(y),bool)
    for ix,m in groups:
        _,q[ix],pr = kernel(x[ix]@opt.x,m)
        z[:,ix] = sample(pr,rng,draws)
        free[ix] = True
        assert np.all(z[:,ix].sum(axis=1)==m) and abs(q[ix].sum()-m)<1e-7
    assert np.max(abs(z.mean(axis=0)-q))<0.04
    u,v = pairs.T
    cross = different & free[u] & free[v]
    def summary(obs,ref):
        return dict(observed=float(obs),mean=float(ref.mean()),
                    interval=np.quantile(ref,[.025,.975]).tolist(),
                    upper=float((1+(ref>=obs-1e-10).sum())/(draws+1)))
    ans = dict(gradient=err,movable=int(free.sum()),owners_movable=len(groups),
               all_pairs=len(u),both=summary(y[u]@y[v],(z[:,u]*z[:,v]).sum(axis=1)))
    i,j = u[cross],v[cross]
    ans['different_pairs'] = len(i)
    ans['different_both'] = summary(y[i]@y[j],(z[:,i]*z[:,j]).sum(axis=1))
    ans['different_exact_mean'] = float(q[i]@q[j])
    obs = (y[i]-q[i])@(y[j]-q[j])/len(i)
    null = ((z[:,i]-q[i])*(z[:,j]-q[j])).mean(axis=1)
    ans['residual_product'] = summary(obs,null)
    ans['linear_excess'] = float((y[i]-q[i])@q[j]+(y[j]-q[j])@q[i])
    ans['joint_excess'] = float(obs*len(i))
    assert abs(ans['linear_excess']+ans['joint_excess']+q[i]@q[j]-y[i]@y[j])<1e-7
    contrast_roles(lane,model,ids.index,mothers,sires,owner,year,perf,starts,y,q,z,i,j,summary)
    return ans

def analyze():
    import zipfile
    import ecology_family_opportunity_comparison as old
    import ecology_japan_selection_speed_stability as bridge
    path = Path("tmp/private/old.zip")
    second = Path("tmp/private/new.zip")
    data = old.horse.load(path)
    cap = {}
    old.horse.representation(data, candidate_hook=lambda c: cap.update(c=c))
    c = cap["c"]
    prof, qa = old.profiles(data, c)
    ref = old.receipt(old.R151)["result"]
    assert qa == ref["source_group_audit"]
    new, _ = bridge.read_new(second)
    x, join = bridge.join_candidates(data,c,path,new)
    assert join == ref["join_audit"]
    with zipfile.ZipFile(second) as z, z.open(bridge.MEMBER) as f:
        names = pd.read_csv(f,usecols=["レースID","馬番","馬主"],dtype=str,
                            keep_default_na=False,encoding="utf-8-sig")
    names["raceid"] = names["レースID"].str.strip()
    names["runner"] = bridge.integer(names["馬番"].str.strip(),1,30)
    names["owner"] = bridge.norm_name(names["馬主"])
    names = names.loc[names.raceid.isin(new.raceid)&names.runner.notna()]
    assert not names.duplicated(["raceid","runner"]).any()
    keys = new[bridge.KEY+["raceid"]].merge(names[["raceid","runner","owner"]],
                on=["raceid","runner"],how="left",validate="one_to_one")
    z = x.merge(keys,on=bridge.KEY,how="left",validate="one_to_one")
    z = z.loc[z.owner.notna() & ~z.owner.isin(["","-","不明","なし","nan","null","0","未定"])]
    z = z.sort_values("date")
    a = c.loc[c.sex.eq("female")].copy()
    a["W"] = a.W.gt(0).astype(int)
    a,e,_,_,cells = old.design(a)
    part = old.prior.split(a,cells,"perf",lambda n:ceil(n/20))
    rank = np.empty(len(e),int)
    for k, ix in enumerate(part):
        rank[ix] = k
    dam = a.horse.map(prof["dam"]).to_numpy()
    sire = a.horse.map(prof["sire"]).to_numpy()
    pairs = np.array([p for g in pd.Series(dam).groupby(dam).groups.values()
                      for p in combinations(g,2)])
    assert len(e)==4981 and e.sum()==1863 and len(pairs)==973
    base = contrast(e,pairs,[rank])
    assert base["observed"]==246 and abs(base["expected"]-156.03761615819)<1e-7
    og = z.groupby("horse").owner
    nowner = a.horse.map(og.nunique()).fillna(0).to_numpy()
    out = dict(base=base, missing=int((nowner==0).sum()), changes=int((nowner>1).sum()))
    for lane, o, ok in [("last",og.last(),nowner>0),("stable",og.last(),nowner==1)]:
        owner = a.horse.map(o).to_numpy()[ok]
        ix = np.cumsum(ok)-1
        pp = ix[pairs[ok[pairs].all(axis=1)]]
        u,v = pp.T
        diff = owner[u]!=owner[v]
        other = diff & (sire[ok][u]!=sire[ok][v])
        assert len(pp)==(953 if lane=="last" else 884)
        for model,cuts in [('main',[.25,.5,.75]),('fine',np.arange(1,10)/10)]:
            ans = fit(e[ok].astype(int),owner,pp,other,a.perf.to_numpy(float)[ok],
                      a.n.to_numpy(float)[ok],a.birth.to_numpy()[ok],cuts,lane,model,a.loc[ok].set_index("horse").birth,dam[ok],data,sire[ok])
            print("FIT",lane,model,json.dumps(ans,allow_nan=False),flush=True)


if __name__ == "__main__":
    check()
    analyze()
