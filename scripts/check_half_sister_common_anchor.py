"""Synthetic common-anchor tests."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
import json
from ecology_half_sister_common_anchor import cache, parents, contrast_roles
def verify():
    # Three maternal families, two paternal families; anchor 0 has same-farm
    # and different-farm paternal options. A matching maternal peer exists
    # in each farm for anchor 0. Outcome never chooses partners.
    ids=np.arange(6)
    dam=np.array([0,0,0,1,1,1])
    sire=np.array([0,1,1,0,0,2])
    farm=[1,1,2,1,2,2]
    for i in ids:
        parents[i]=(True,'','',False)
        cache[i]=(farm[i],str(farm[i]),'town')
    def run(y):
        buf=StringIO()
        with redirect_stdout(buf):
            contrast_roles('test','test',ids,dam,sire,ids,np.array([2008,2009,2010,2009,2010,2008]),
                          np.array([.5,.4,.6,.7,.6,.5]),np.full(6,5),np.array(y),np.full(6,.5),
                          np.array([y]),np.array([0,0,3,4]),np.array([1,2,5,5]),
                          lambda o,r:float(o))
        return json.loads(buf.getvalue().split(' ',3)[3])
    a=run([1,1,0,1,0,1])
    b=run([1,0,1,0,1,0])
    for key in ['common_unrestricted_same','common_different_same']:
        x=a[key];v=b[key]
        assert x['n']>0 and x['n']==v['n']
        assert x['maternal_switches']==v['maternal_switches']
        assert x['paternal_switches']==v['paternal_switches']
        assert abs(x['replacement']-x['maternal_part']-x['paternal_part'])<1e-10
        assert abs(x['left_all']['gap']-x['right']['gap']-x['selection']-x['replacement'])<1e-10
    cache.clear();parents.clear()
if __name__=='__main__':verify()
