"""Synthetic same-anchor comparison. Run from the repository root."""
import json
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from ecology_half_sister_yuma import contrast_roles, parents, cache


def verify():
    from ecology_half_sister_yuma import extract
    page = ('<h2>テスト 血統</h2><th>生年月日</th><td>2009年1月2日 (牝17歳)</td>'
            '<td rowspan="4"><a href="/db/brd/1/">父例</a></td>'
            '<td rowspan="4"><a href="/db/brd/2/">母例</a></td>'
            '<th>生産者/産地</th><td><a href="/db/brdr/000003/">例牧場</a>/町</td>')
    assert extract(page,'テスト',2009,'母例')==('ok',(3,'例牧場','町'),'父例','母例')
    assert extract(page,'テスト',2010,'母例')[0]=='identity'
    assert extract(page,'テスト',2009,'別名')[0]=='mother'
    assert extract(page.replace('rowspan','other'),'テスト',2009,'母例')[0]=='pedigree'
    ids = np.arange(4)
    for t in ids:
        parents[t] = (True,'','',False)
        cache[t] = (1,'farm','town')
    def trial(y,owners):
        log = StringIO()
        with redirect_stdout(log):
            contrast_roles('toy','test',ids,np.array([0,0,1,1]),
                           np.array([0,1,0,2]),owners,np.array([2008,2009,2010,2008]),
                           np.full(4,.4),np.full(4,6),np.array(y),np.full(4,.5),
                           np.array([y]),np.array([0,2]),np.array([1,3]),
                           lambda obs,ref:float(obs))
        return json.loads(log.getvalue().split(' ',3)[3])
    r = trial([1,1,0,0],ids)
    assert r['same']['n']==2 and r['same']['gap']==.5
    assert r['same']['m_only']==2 and r['nonoverlap']['n']==1
    assert trial([1,0,1,0],ids)['same']['gap']==-.5
    assert trial([1,1,0,0],np.array([0,1,0,2]))['same']['n']==0
    cache[1]=(2,'other','town')
    assert trial([1,1,0,0],ids)['same']['n']==1
    assert trial([1,1,0,0],ids)['unrestricted']['n']==2
    cache.clear()
    parents.clear()


if __name__=='__main__':
    verify()
