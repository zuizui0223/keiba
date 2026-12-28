# Aggregate-only moderation of common-anchor maternal minus paternal concordance.
import json
import numpy as np
import pandas as pd
from collections import Counter

def histories(data):
    # Stable identities across entire original source, but outcomes only pre-2014.
    p=data[['horse','dam_id','dam_name']].drop_duplicates()
    p=p.loc[~p.horse.duplicated(False)&p.dam_id.astype(str).ne('')&p.dam_name.ne('')].copy()
    p['dam_id']=p.dam_id.astype(str)
    ambiguous=p[['dam_id','dam_name']].drop_duplicates()
    p=p.loc[~p.dam_id.isin(ambiguous.loc[ambiguous.dam_id.duplicated(False),'dam_id'])]
    x=data.loc[data.circuit.eq('JRA')&data.year.between(2010,2013)&data.age.between(2,30),
               ['horse','year','age','y']].copy()
    x['birth']=x.year-x.age
    x=x.loc[x.birth.lt(2008)&x.birth.mod(1).eq(0)]
    x=x.loc[~x.horse.isin(x[['horse','birth']].drop_duplicates().loc[lambda t:t.horse.duplicated(False),'horse'])]
    x=x.merge(p[['horse','dam_id']],on='horse',validate='many_to_one')
    out={}
    for cutoff in (2010,2011,2012,2014):
        h=x.loc[x.year.lt(cutoff)].groupby(['dam_id','horse'],observed=True).y.mean().reset_index()
        g=h.groupby('dam_id',observed=True).y.agg(['size','mean'])
        out[cutoff]={str(k):(int(v['size']),float(1-v['mean'])) for k,v in g.iterrows()}
    return out

def tails(obs,ref):
    ctr=ref.mean()
    return dict(observed=float(obs),null_mean=float(ctr),null95=np.quantile(ref,[.025,.975]).tolist(),
                two_sided=float((1+(np.abs(ref-ctr)>=abs(obs-ctr)-1e-12).sum())/(len(ref)+1)))

def moderate(lane,model,tri,eligible,ids,dam,year,owner,y,q,z,cache,history,perf,starts):
    size=Counter(cache[ids[h]][0] for h in eligible)
    output={'eligible':len(eligible),'breeders':len(size),'max_breeder_size':max(size.values()),
            'size_panel':'eligible external-pedigree-corroborated mares counted once; not actual farm output'}
    for kind in ('unrestricted','same'):
        rows=[r for r in tri if r[3]==kind]
        if not rows: continue
        a,b,c=np.array([r[:3] for r in rows]).T
        farms=np.array([cache[ids[h]][0] for h in a])
        nsize=np.array([size[f] for f in farms])
        r=(y[a]-q[a])*((y[b]-q[b])-(y[c]-q[c]))
        null=(z[:,a]-q[a])*((z[:,b]-q[b])-(z[:,c]-q[c]))
        raw=(y[a]==y[b]).astype(float)-(y[a]==y[c]).astype(float)
        rawn=(z[:,a]==z[:,b]).astype(float)-(z[:,a]==z[:,c]).astype(float)
        def analyze(precareer=False):
            hs=[history[int(year[h])+2 if precareer else 2014].get(str(dam[h]),(0,np.nan)) for h in a]
            count=np.array([t[0] for t in hs])
            rank=np.array([t[1] for t in hs])
            observed=count>0
            # Rank centered within observed histories. Missing is encoded by count=0 and
            # indicator, not treated as poor performance. Rank uses equal horse weight.
            score=np.where(observed,rank-np.nanmean(rank),0) if observed.any() else np.zeros(len(a))
            predictors=np.column_stack([np.log1p(nsize),np.log1p(count),observed,score,
                                       year[a]-2008,perf[a],np.log(starts[a])])
            names=['log_size','log_prior_count','history_observed','prior_rank','birth','anchor_perf','anchor_log_starts']
            def regress(mask,weights=None):
                if mask.sum()<20:return {'n':int(mask.sum()),'status':'small'}
                m=predictors[mask]
                keep=m.std(axis=0)>1e-10
                if not keep[:1].any():return {'n':int(mask.sum()),'status':'no_size_variation'}
                m=(m[:,keep]-m[:,keep].mean(axis=0))/m[:,keep].std(axis=0)
                X=np.column_stack([np.ones(len(m)),m])
                if np.linalg.matrix_rank(X)<X.shape[1]:
                    return {'n':int(mask.sum()),'status':'rank_deficient'}
                w=np.ones(len(m)) if weights is None else weights[mask]
                A=np.linalg.pinv(X*np.sqrt(w[:,None]))*np.sqrt(w)[None,:]
                cols=['intercept']+list(np.array(names)[keep])
                values=A@r[mask]; ref=null[:,mask]@A.T
                rawv=A@raw[mask]; rawref=rawn[:,mask]@A.T
                return {'n':int(mask.sum()),'farms':len(set(farms[mask])),
                        'condition':float(np.linalg.cond(X)),
                        'slopes':{k:tails(values[j],ref[:,j]) for j,k in enumerate(cols)},
                        'agreement_slopes':{k:tails(rawv[j],rawref[:,j]) for j,k in enumerate(cols[:5])}}
            def group(mask):
                if not mask.any():return {'n':0}
                return {'n':int(mask.sum()),'farms':len(set(farms[mask])),
                        'gap':tails(r[mask].mean(),null[:,mask].mean(axis=1)),
                        'raw_gap':tails(raw[mask].mean(),rawn[:,mask].mean(axis=1))}
            full=np.ones(len(a),bool)
            median=float(np.median(nsize))
            biggest=max(size,key=size.get)
            w=np.array([1/(farms==f).sum() for f in farms])
            groups={'size_low':nsize<=median,'size_high':nsize>median,
                    'history_recorded':observed,'history_unrecorded':~observed}
            if observed.any():
                ranksplit=float(np.nanmedian(rank))
                groups.update(rank_low=observed&(rank<=ranksplit),rank_high=observed&(rank>ranksplit))
            # Fixed cutoffs avoid outcomes/selection by significance.
            return {'history_n':int(observed.sum()),'history_dams':len(set(dam[a][observed])),
                    'count_max':int(count.max()),'size_median':median,
                    'size_range':[int(nsize.min()),int(nsize.max())],
                    'year_support':{str(k):[int((year[a]==k).sum()),int(((year[a]==k)&observed).sum())] for k in np.unique(year[a])},
                    'strata':{k:group(m) for k,m in groups.items()},
                    'joint':regress(full),'equal_breeder':regress(full,w),'drop_largest':regress(farms!=biggest),
                    'rank_observed_only':regress(observed)}
        output[kind]={'fixed_2010_2013':analyze(),'pre_age2':analyze(True)}
    print('MOD',lane,model,json.dumps(output,allow_nan=False),flush=True)
