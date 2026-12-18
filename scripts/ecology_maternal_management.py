"""Fixed-margin maternal co-entry contrasts, aggregate outputs only."""
from itertools import combinations
from math import ceil
from pathlib import Path
import json
import numpy as np
import pandas as pd


def contrast(e, pairs, labels, draws=9999):
    # Condition on observed counts in every cell, including fixed cells.
    codes, _ = pd.factorize(pd.MultiIndex.from_arrays(labels))
    n = np.bincount(codes)
    m = np.bincount(codes, weights=e).astype(int)
    u, v = pairs.T
    i, j = codes[u], codes[v]
    q = m/n
    mu = q[i]*q[j]
    same = i == j
    h = i[same]
    mu[same] = m[h]*(m[h]-1)/(n[h]*(n[h]-1))
    variable = (mu > 0) & (mu < 1)
    movable = (q > 0) & (q < 1)
    obs = e[u]*e[v]
    rng = np.random.default_rng(183018)
    # Uniform fixed-count draws by ranking independent keys in each block.
    sims = []
    blocks = [np.flatnonzero(codes == k) for k in np.unique(codes[pairs[variable]]) if movable[k]]
    for start in range(0, draws, 250):
        b = min(250, draws-start)
        z = np.tile(e, (b, 1))
        for ix in blocks:
            k = m[codes[ix[0]]]
            chosen = np.argpartition(rng.random((b,len(ix))), k-1, axis=1)[:, :k]
            z[:, ix] = 0
            z[np.arange(b)[:, None], ix[chosen]] = 1
        sims.extend((z[:, u]*z[:, v]).sum(axis=1))
    s = np.asarray(sims)
    # Pairwise upper envelope with unchanged marginal probabilities.
    head = np.sort(np.minimum(q[i],q[j])-mu)[::-1]
    delta = float(obs.sum()-mu.sum())
    cap = float(head.sum())
    lower = int(np.searchsorted(head.cumsum(),delta)+1) if 0 < delta <= cap else None
    return dict(pair_cap=cap, min_linked_pairs=lower, excess=delta, cells=len(n), movable_horses=int(movable[codes].sum()),
                pairs=len(u), both_movable=int((movable[i]&movable[j]).sum()),
                variable_pairs=int(variable.sum()), observed=int(obs.sum()),
                expected=float(mu.sum()), variable_observed=int(obs[variable].sum()),
                variable_expected=float(mu[variable].sum()), sd=float(s.std()),
                reference95=np.quantile(s,[.025,.975]).tolist(),
                upper=float((1+(s>=obs.sum()).sum())/(1+draws)) if s.std() else None)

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
        block = rank[ok]
        quart = np.asarray(pd.qcut(a.perf,4,labels=False,duplicates="drop"))[ok]
        starts = a["bin"].astype(str).to_numpy()[ok]
        birth = a.birth.to_numpy()[ok]
        y = e[ok]
        ans = dict(n=len(y),positive=int(y.sum()),owners=int(pd.Series(owner).nunique()),
                   same_owner_pairs=int((~diff).sum()),same_owner_both=int((y[u]*y[v])[~diff].sum()))
        for key, labs in dict(rank20=[block],rank20_owner=[block,owner],
                              owner=[owner],owner_quartile=[owner,quart],
                              owner_quartile_starts_birth=[owner,quart,starts,birth]).items():
            ans[key] = contrast(y,pp,labs)
            if key in ("rank20","owner_quartile","owner_quartile_starts_birth"):
                ans[key+"_different"] = contrast(y,pp[diff],labs)
                ans[key+"_different_sire_owner"] = contrast(y,pp[other],labs)
        labels = [owner,quart,starts,birth]
        codes = pd.factorize(pd.MultiIndex.from_arrays(labels))[0]
        q = np.bincount(codes,weights=y)/np.bincount(codes)
        free = (q[codes]>0)&(q[codes]<1)
        ans["both_free"] = contrast(y,pp[free[u]&free[v]],labels)
        # Only accept verified, privately supplied focal-horse birth-farm IDs.
        farmfile = Path("tmp/private/verified_birth_farms.csv")
        if farmfile.exists():
            tab = pd.read_csv(farmfile, dtype=str,keep_default_na=False)
            assert tab.horse.is_unique and tab.horse.str.strip().ne("").all()
            mapping = tab.set_index("horse").birth_farm_id.str.strip()
            farm = a.horse[ok].map(mapping)
            valid = (farm.notna() & ~farm.str.lower().isin(["","0","-","unknown","不明","na","nan"])).to_numpy()
            sub = (valid.cumsum()-1)[pp[valid[pp].all(axis=1)]]
            assert len(sub)>0
            labs = [l[valid] for l in labels]
            f = farm.to_numpy()[valid]
            ans["farm_coverage"] = int(valid.sum())
            ans["matched_owner_only"] = contrast(y[valid],sub,labs)
            ans["matched_owner_farm"] = contrast(y[valid],sub,labs+[f])
            ans["different_farms"] = contrast(y[valid],sub[f[sub[:,0]]!=f[sub[:,1]]],labs+[f])
        out[lane] = ans
        print("LANE",lane,json.dumps(ans, allow_nan=False),flush=True)
    print("AUDIT",json.dumps({k:v for k,v in out.items() if k not in ["last","stable"]}))


if __name__ == "__main__":
    analyze()
