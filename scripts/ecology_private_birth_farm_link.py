"""Private local linkage of TARGET pedigree export to archived female candidates.

Requires verified breeder-label to physical birth-farm crosswalk. No fuzzy match.
Keep all three input/output files outside version control.
"""
from pathlib import Path
import sys
import pandas as pd
import unicodedata


def norm(v):
    return ''.join(unicodedata.normalize('NFKC',str(v)).casefold().split())


def link(horses, register, crosswalk):
    keys = ['name','birth','sire_name','dam_name']
    h = horses[['horse']+keys].copy()
    r = register.loc[register['性別'].map(norm).eq('牝')].copy()
    date = r['生年月日'].map(norm)
    date = date.where(~date.str.fullmatch(r'\d{6}'), '20'+date)
    r['birth'] = pd.to_datetime(date.where(date.str.fullmatch(r'\d{8}')),
                                format='%Y%m%d',errors='coerce').dt.year
    r = r.rename(columns={'馬名':'name','父名':'sire_name','母名':'dam_name'})
    for df in [h,r]:
        for k in ['name','sire_name','dam_name']:
            df[k] = df[k].fillna('').map(norm)
    r['label'] = r['生産者'].map(norm)
    r['reg'] = r['血統登録番号'].map(norm)
    r = r[keys+['reg','label']].drop_duplicates()
    r = r.loc[~r.duplicated('reg',False)&~r.duplicated(keys,False)&r.reg.str.fullmatch(r'\d{10}')&r.reg.ne('0000000000')]
    h = h.drop_duplicates()
    h = h.loc[~h.duplicated('horse',False)&~h.duplicated(keys,False)]
    x = h.merge(r,on=keys,validate='one_to_one')
    x = x.loc[x.birth.between(2008,2010)&~x[keys+['label']].isin(['','0','不明','-','nan']).any(axis=1)]
    w = crosswalk.copy()
    w['label'] = w['生産者'].map(norm)
    assert w.label.is_unique and w.birth_farm_id.str.strip().ne('').all()
    return x.merge(w[['label','birth_farm_id']],on='label',validate='many_to_one')[['horse','birth_farm_id']]


def test():
    h = pd.DataFrame([['a','ア',2008,'イ','ウ']],columns=['horse','name','birth','sire_name','dam_name'])
    r = pd.DataFrame([['牝','080101','ア','イ','ウ','X','2008000001']],
                     columns=['性別','生年月日','馬名','父名','母名','生産者','血統登録番号'])
    w = pd.DataFrame({'生産者':['X'],'birth_farm_id':['F']})
    assert link(h,r,w).values.tolist()==[['a','F']]
    assert link(h,r.assign(生年月日='20090201'),w).empty
    assert link(h,r.assign(母名='別'),w).empty
    assert link(h,pd.concat([r,r.assign(血統登録番号='2008000002')]),w).empty
    assert link(h,r,w.iloc[:0]).empty


if __name__ == '__main__':
    test()
    if len(sys.argv)>1:
        import ecology_japan_context_representation as old
        p = Path('tmp/private')
        d = old.load(p/'old.zip')
        cap = {}
        old.representation(d,candidate_hook=lambda c:cap.update(c=c))
        c = cap['c']
        h = c.loc[c.sex.eq('female'),['horse','birth']].merge(
            d[['horse','name','sire_name','dam_name']].drop_duplicates(),on='horse')
        def read(path):
            for enc in ['utf-8-sig','cp932']:
                try:
                    return pd.read_csv(path,encoding=enc,dtype=str,keep_default_na=False)
                except UnicodeDecodeError:
                    continue
            raise ValueError('encoding')
        result = link(h,read(sys.argv[1]),read(sys.argv[2]))
        assert len(result)>0
        target = p/'verified_birth_farms.csv'
        with target.open('x') as f:
            target.chmod(0o600)
            result.to_csv(f,index=False)
        print('Verified candidates',len(result))
