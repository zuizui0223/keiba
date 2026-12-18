"""Synthetic checks of breeder crosswalk rejection and sample membership."""
from contextlib import redirect_stdout
from io import StringIO
import json
import numpy as np
from ecology_maternal_farm_link import cache, compare, extract


def test():
    page = ('テスト（2009年03月01日生まれ、牝馬、父テスト父、母テスト母）'
            '<th>生産者/産地</th><td><a href="/db/breeder/000123/">'
            '有限会社Ａ牧場</a>/町甲</td>')
    assert extract(page,'テスト',2009,'テスト母')==('ok',(123,'a牧場','町甲'))
    for h,year,d in [('別',2009,'テスト母'),('テスト',2010,'テスト母'),
                     ('テスト',2009,'別'),('テスト',2009,'')]:
        assert extract(page,h,year,d)[1] is None
    assert extract(page.replace('000123','000000'),'テスト',2009,'テスト母')[1] is None
    cache.clear()
    cache.update({0:(1,'a','町甲'),1:(2,'b','町乙'),2:(3,'c','町甲'),
                  3:(1,'a','町甲'),4:(4,'a','町甲')})
    buf = StringIO()
    def summarize(obs,ref):
        return float(obs)
    with redirect_stdout(buf):
        compare('test','main',range(6),np.zeros(6),np.array([1,1,0,0,0,1]),
                np.full(6,.5),np.zeros((3,6)),np.zeros(5,int),np.arange(1,6),summarize)
    r = json.loads(buf.getvalue().split(' ',3)[-1])
    assert r['different']['n']==2 and r['different']['dams']==1
    assert r['different']['agreement']==1 and r['different']['both']==1
    assert r['different']['product']==0 and r['different_area']['product']==.25
    assert r['support']==dict(different_area=1,different_other=1,same=1,ambiguous=1,unknown=1)
    cache.clear()


if __name__=='__main__':
    test()
