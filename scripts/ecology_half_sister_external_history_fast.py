"""Conditional logistic owner allocation and maternal residual dependence."""
from itertools import combinations
from math import ceil
from pathlib import Path
import json
from ecology_half_sister_history import histories, moderate
from ecology_half_sister_external_history import load_external, arrays, evaluate as evaluate_external
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from ecology_maternal_management import contrast



import time, re, html, unicodedata, hashlib
from collections import Counter
from urllib.request import urlopen, Request
from urllib.robotparser import RobotFileParser
from urllib.error import HTTPError

ROOT = 'https://sports.yahoo.co.jp'
UA = 'KeibaResearch/1.0'
cache = {}
audit = Counter()
parents = {}


def norm(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC',str(s))).casefold()


def extract(s, name, year, dam):
    page=norm(html.unescape(s))
    def field(label):
        m=re.search(r'>'+label+r'</dt><dd[^>]*>(.*?)</dd>',page)
        return re.sub('<[^>]+>','',m[1]) if m else ''
    if '>競馬-'+norm(name)+'データベース-スポーツナビ</title>' not in page:
        return 'identity',None,'',''
    if not re.match(str(int(year))+r'年\d+月\d+日',field('生年月日')) or not field('性齢').startswith('牝'):
        return 'identity',None,'',''
    def parent(role):
        hits=set(re.sub('<[^>]+>','',v) for v in re.findall(r'gen1st--'+role+r'">(.*?)</div>',page))
        return next(iter(hits)) if len(hits)==1 else ''
    father,mother=parent('sire'),parent('dam')
    if not father or not mother:
        return 'pedigree',None,'',''
    label=re.sub(r'\(株\)|\(有\)|株式会社|有限会社|・','',field('生産者'))
    loc=field('産地')
    if label in ('','-','不明','なし') or loc in ('','-','不明','なし'):
        return 'no_code',None,'',''
    return ('ok' if norm(dam)==mother else 'mother'),(label+'|'+loc,label,loc),father,mother


def register():
    import tempfile,zipfile
    with tempfile.TemporaryFile() as p:
        link='https://www.kaggle.com/api/v1/datasets/download/noriyukifurufuru/japan-horse-racing-2010-2025'
        digest=hashlib.sha256()
        with urlopen(Request(link,headers={'User-Agent':UA}),timeout=90) as f:
            while chunk:=f.read(1048576):
                p.write(chunk)
                digest.update(chunk)
                if p.tell()>400000000: raise ValueError("size")
        assert digest.hexdigest()=='d520706123c42b92b256c406c8edbb9898150ddfe38457e26a8c579e323cb0c1'
        print("CHECK archive",digest.hexdigest(),flush=True)
        with zipfile.ZipFile(p) as z,z.open('keiba_results.csv') as f:
            r=pd.read_csv(f,usecols=['race_id','horse_id','horse_name'],dtype=str,keep_default_na=False)
    r=r[r.horse_id.str.fullmatch(r'20(?:08|09|10)\d{6}')].copy()
    r['year']=r.horse_id.str[:4].astype(int)
    r=r.loc[(pd.to_numeric(r.race_id.str[:4],errors='coerce')-r.year).between(2,4)]
    r['name']=r.horse_name.map(norm)
    r=r[['name','year','horse_id']].drop_duplicates()
    r=r.loc[~r.duplicated(['name','year'],False)&~r.duplicated('horse_id',False)]
    return r.set_index(['name','year']).horse_id.to_dict()

def acquire(ids, data):
    if all(h in cache for h in ids): return
    import http.client
    rp = RobotFileParser()
    try:
        for attempt in range(4):
            try:
                with urlopen(Request(ROOT+'/robots.txt',headers={'User-Agent':UA}),timeout=10) as r:
                    rp.parse(r.read().decode().splitlines())
                break
            except HTTPError: raise
            except OSError:
                if attempt==3: raise
                time.sleep(4)
    except HTTPError as err:
        if err.code!=404: raise
        rp.parse([])
    meta = data.loc[data.horse.isin(ids),['horse','name','dam_name','sire_name']].drop_duplicates()
    meta = meta.loc[~meta.horse.duplicated(False)].set_index('horse')
    if all(h in cache for h in ids): return
    reg = register()
    conn = http.client.HTTPSConnection('sports.yahoo.co.jp',timeout=10)
    last = 0
    failures = 0
    for h,year in ids.items():
        if h in cache: continue
        cache[h] = None
        hid = reg.get((norm(meta.at[h,'name']),int(year))) if h in meta.index else None
        if not hid:
            audit['id_format_or_metadata']+=1
            continue
        path = '/keiba/directory/horse/'+hid
        if not rp.can_fetch(UA,path): raise RuntimeError('robots')
        time.sleep(max(0,last+max(1,rp.crawl_delay(UA) or 0)-time.monotonic()))
        last = time.monotonic()
        try:
            conn.request('GET',path,headers={'User-Agent':UA})
            with conn.getresponse() as r:
                if r.status in (403,429): raise RuntimeError('access stop')
                s = r.read().decode('utf8','replace')
            status,cache[h],father,mother = extract(s,meta.at[h,'name'],year,meta.at[h,'dam_name'])
            if cache[h]:
                sire_ok = bool(father and father==norm(meta.at[h,'sire_name']))
                parents[h] = (status=='ok',father,mother,sire_ok)
                if status=='mother':
                    audit['parsed' if mother else 'unparsed']+=1
                    audit['sire_verified' if sire_ok else 'sire_unverified']+=1
                    audit['latin_source' if re.search('[a-z]',norm(meta.at[h,'dam_name'])) else 'other_source']+=1
        except HTTPError as err:
            if err.code in (403,429): raise RuntimeError('access stop') from None
            status = 'http'+str(err.code)
        except (OSError,ValueError,http.client.HTTPException):
            conn.close()
            status = 'network'
        audit[status]+=1
        failures = 0 if status in ('ok','mother','no_code','no_label','pedigree','identity') else failures+1
        if failures>=15:
            print("CHECK",dict(audit),flush=True)
            raise RuntimeError('linkage hold')
    conn.close()
    print("CHECK",len(ids),dict(audit),flush=True)


def compare(lane, model, ids, dam, y, q, z, i, j, summary):
    links = [cache.get(h) for h in ids]
    group = []
    original = []
    strong = []
    for a,b in zip(i,j):
        l,r = [parents.get(ids[t],(False,'','',False)) for t in (a,b)]
        original.append(l[0] and r[0])
        strong.append(bool(l[2] and l[2]==r[2] and l[2] not in ('不明','-','なし') and l[1]!=r[1] and l[3] and r[3]))
    original = np.array(original)
    strong = np.array(strong)
    for a,b in zip(i,j):
        x,w = links[a],links[b]
        if not x or not w: g = 'unknown'
        elif x[0]==w[0]: g = 'same'
        elif x[1]==w[1]: g = 'ambiguous'
        elif x[2]!=w[2] and all(t not in ('','-','不明') for t in (x[2],w[2])): g='different_area'
        else: g='different_other'
        group.append(g)
    g = np.array(group)
    valid = original | strong
    orig_diff = original & np.isin(g,['different_area','different_other'])
    g[~valid] = 'unknown'
    d = np.isin(g,['different_area','different_other'])
    ans = {'support':dict(Counter(g)), 'original':int(original.sum()),'strong':int(strong.sum()),
           'added':int((strong & ~original).sum())}
    if d.any() and (g=='same').any():
        def delta(mask):
            a,b=i[mask],j[mask]
            return ((y[a]-q[a])*(y[b]-q[b])).mean(), ((z[:,a]-q[a])*(z[:,b]-q[b])).mean(axis=1)
        x,v = delta(d)
        t,w = delta(g=='same')
        ans['contrast'] = dict(delta=float(x-t),null95=np.quantile(v-w,[.025,.975]).tolist(),
            abs_tail=float((1+(np.abs(v-w)>=abs(x-t)-1e-10).sum())/(len(v)+1)))
    for k,mask in [('original_diff',orig_diff),('strong_diff',strong & d),('new_diff',d & ~original),('unknown',g=='unknown'),('different',np.isin(g,['different_area','different_other'])),
                   ('different_area',g=='different_area'),('same',g=='same'),('all',g!='')]:
        a,b = i[mask],j[mask]
        if len(a)==0: continue
        val = (y[a]-q[a])*(y[b]-q[b])
        ref = (z[:,a]-q[a])*(z[:,b]-q[b])
        agree = summary((y[a]==y[b]).sum(),(z[:,a]==z[:,b]).sum(axis=1))
        both = summary(y[a]@y[b],(z[:,a]*z[:,b]).sum(axis=1))
        unique,first = np.unique(dam[a],return_index=True)
        ans[k] = dict(n=len(a),dams=len(unique),agreement=agree,both=both,
                      expected=float(q[a]@q[b]),product=summary(val.mean(),ref.mean(axis=1)),
                      one_per_dam=summary(val[first].mean(),ref[:,first].mean(axis=1)))
    print("RESULT",lane,model,json.dumps(ans,allow_nan=False),flush=True)

def contrast_roles(lane, model, ids, dam, sire, owner, year, perf, starts, y, q, z, i, j, summary, history):
    # Both lanes draw controls only from their own focal maternal panel.
    pool = np.unique(np.r_[i,j])
    eligible = set()
    for a,b in zip(i,j):
        l,r = [parents.get(ids[t],(False,'','',False)) for t in (a,b)]
        if (l[0] and r[0]) or (l[2] and l[2]==r[2] and l[2] not in ('不明','-','なし')
                               and l[1]!=r[1] and l[3] and r[3]):
            eligible.update([a,b])
    def breeder(a,b):
        x,w = cache[ids[a]],cache[ids[b]]
        if x[0]==w[0]: return 'same'
        return 'different' if x[1]!=w[1] else 'ambiguous'
    def score(a,b):
        return abs(perf[a]-perf[b])/.1 + abs(np.log(starts[a]/starts[b])) + abs(year[a]-year[b])
    tri = []
    for a in sorted(eligible):
        def candidates(maternal):
            return [b for b in sorted(eligible) if owner[a]!=owner[b] and year[a]!=year[b]
                    and (dam[a]==dam[b])==maternal and (sire[a]==sire[b])!=maternal]
        mat,pat = candidates(True),candidates(False)
        for k in ('same','different','unrestricted'):
            choices = [(score(b,c),b,c) for b in mat for c in pat
                       if k=='unrestricted' or breeder(a,b)==breeder(a,c)==k]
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
        farms=np.array([cache[ids[h]][0] for h in a])
        def loo(labels):
            vals=[float(delta[labels!=h].mean()) for h in np.unique(labels) if np.any(labels!=h)]
            return [min(vals),max(vals)] if vals else None
        return dict(n=len(a),mares=len(np.unique(np.r_[a,b,c])),farms=len(set(farms)),
                    dams=len(set(dam[a])),sires=len(set(sire[a])),
                    maternal=int((y[a]==y[b]).sum()),paternal=int((y[a]==y[c]).sum()),
                    m_only=int(((y[a]==y[b])&(y[a]!=y[c])).sum()),
                    p_only=int(((y[a]==y[c])&(y[a]!=y[b])).sum()),
                    m_product=float(((y[a]-q[a])*(y[b]-q[b])).mean()),
                    p_product=float(((y[a]-q[a])*(y[c]-q[c])).mean()),
                    gap=summary(obs,ref),agreement_gap=summary(agree(y),agree(z)),
                    abs_tail=float((1+(abs(ref)>=abs(obs)-1e-10).sum())/(len(ref)+1)),
                    farm_loo=loo(farms),sire_loo=loo(sire[a]),
                    largest_farm=max(Counter(farms).values()),
                    mean_perf_distance=float(abs(perf[b]-perf[c]).mean()))
    out=dict(pool=len(pool),eligible=len(eligible))
    for k in ('same','different','unrestricted'):
        rows=[r for r in tri if r[3]==k]
        out[k]=evaluate(rows)
        if k=='same':
            used=set()
            disjoint=[]
            for r in sorted(rows,key=lambda t:(t[4],t[0])):
                if used.isdisjoint(r[:3]):
                    used.update(r[:3])
                    disjoint.append(r)
            out['nonoverlap']=evaluate(disjoint)
            out['close']=evaluate([r for r in rows if abs(perf[r[1]]-perf[r[2]])<=.10])
            out['three_owners']=evaluate([r for r in rows if owner[r[1]]!=owner[r[2]]])
    if out['same']['n']:
        same_rows=[r for r in tri if r[3]=='same']
        out['same_town']=evaluate([r for r in same_rows if len({cache[ids[h]][2] for h in r[:3]})==1 and cache[ids[r[0]]][2] not in ('','-','不明')])
        out['equal_breeder_weight'] = None
        farms=np.array([cache[ids[r[0]]][0] for r in same_rows])
        a,b,c=np.array([r[:3] for r in same_rows]).T
        weights=np.array([1/(farms==f).sum() for f in farms])
        weights/=weights.sum()
        def weighted(x):
            return ((x[...,a]-q[a])*((x[...,b]-q[b])-(x[...,c]-q[c])))@weights
        out['equal_breeder_weight']=summary(weighted(y),weighted(z))
    # Common focal mare decomposition: same reference draws and exact same anchors.
    table = {k:{r[0]:r for r in tri if r[3]==k} for k in ('same','different','unrestricted')}
    def vals(rows,x):
        a,b,c=np.array([r[:3] for r in rows]).T
        return (x[...,a]-q[a])*((x[...,b]-q[b])-(x[...,c]-q[c]))
    def compare_common(k1,k2):
        common=sorted(set(table[k1]) & set(table[k2]))
        if not common: return {'n':0}
        left=[table[k1][h] for h in common]
        right=[table[k2][h] for h in common]
        l,r=vals(left,y),vals(right,y)
        zl,zr=vals(left,z),vals(right,z)
        delta=l-r
        null=(zl-zr).mean(axis=1)
        farms=np.array([cache[ids[h]][0] for h in common])
        w=np.array([1/(farms==f).sum() for f in farms])
        w/=w.sum()
        a,b,c=np.array([t[:3] for t in left]).T
        _,e,f=np.array([t[:3] for t in right]).T
        # exact identity: left minus right splits into maternal and paternal substitutions.
        m=(y[a]-q[a])*((y[b]-q[b])-(y[e]-q[e]))
        p=(y[a]-q[a])*((y[f]-q[f])-(y[c]-q[c]))
        assert np.allclose(delta,m+p)
        return dict(n=len(common),left=evaluate(left),right=evaluate(right),
                    left_all=evaluate(list(table[k1].values())),
                    selection=float(vals(list(table[k1].values()),y).mean()-l.mean()),
                    replacement=summary(delta.mean(),null),
                    abs_tail=float((1+(abs(null)>=abs(delta.mean())-1e-10).sum())/(len(null)+1)),
                    maternal_switches=int((b!=e).sum()),paternal_switches=int((c!=f).sum()),
                    switched_both=int(((b!=e)&(c!=f)).sum()),
                    maternal_part=float(m.mean()),paternal_part=float(p.mean()),
                    equal_breeder=summary(delta@w,(zl-zr)@w),
                    farms=len(set(farms)),largest=max(Counter(farms).values()))
    out['common_unrestricted_same']=compare_common('unrestricted','same')
    out['common_different_same']=compare_common('different','same')
    evaluate_external(lane,model,tri,dam,y,q,z,history["external"])
    print("ROLES",lane,model,json.dumps(out,allow_nan=False),flush=True)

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


def fit(y, owner, pairs, different, perf, starts, year, cuts, lane, model, ids, mothers, data, sires, history):
    x = np.column_stack([perf, np.log(starts), year==2009, year==2010]+
                        [np.maximum(perf-k,0) for k in np.quantile(perf,cuts)])
    if model.endswith("_linkage") or model.endswith("_external"):
        known,count,score=arrays(mothers,history["external"])
        x=np.column_stack([x,known])
        if model.endswith("_external"):x=np.column_stack([x,np.log1p(count),score])
    x=x[:,x.std(axis=0)>1e-10]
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
    eligible=set(np.unique(np.r_[i,j]))
    def score(a,b):
        return abs(perf[a]-perf[b])/.1 + abs(np.log(starts[a]/starts[b])) + abs(year[a]-year[b])
    tri=[]
    for a in sorted(eligible):
        mat=[b for b in eligible if mothers[a]==mothers[b] and sires[a]!=sires[b] and owner[a]!=owner[b] and year[a]!=year[b]]
        pat=[b for b in eligible if mothers[a]!=mothers[b] and sires[a]==sires[b] and owner[a]!=owner[b] and year[a]!=year[b]]
        if mat and pat:
            dist,b,c=min((score(b,c),b,c) for b in mat for c in pat)
            tri.append((a,b,c,"unrestricted",dist))
    evaluate_external(lane,model,tri,mothers,y,q,z,history["external"])
    return ans

def analyze():
    import zipfile
    import ecology_family_opportunity_comparison as old
    import ecology_japan_selection_speed_stability as bridge
    path = Path("tmp/private/old.zip")
    second = Path("tmp/private/new.zip")
    data = old.horse.load(path)
    history = histories(data)
    history['external'] = load_external(data)
    print("CHECK history dams", {k:len(v) for k,v in history.items()},flush=True)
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
        for model,cuts in [('main',[.25,.5,.75]),('main_linkage',[.25,.5,.75]),('main_external',[.25,.5,.75])]:
            ans = fit(e[ok].astype(int),owner,pp,other,a.perf.to_numpy(float)[ok],
                      a.n.to_numpy(float)[ok],a.birth.to_numpy()[ok],cuts,lane,model,a.loc[ok].set_index("horse").birth,dam[ok],data,sire[ok],history)
            print("FIT",lane,model,json.dumps(ans,allow_nan=False),flush=True)


if __name__ == "__main__":
    check()
    analyze()
