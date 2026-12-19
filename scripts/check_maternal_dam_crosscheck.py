"""Offline synthetic checks for externally corroborated maternal pairs."""
import json
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from ecology_maternal_dam_crosscheck import cache, parents, compare


def verify():
    # Original, additional, failed sire, failed dam, shared code, alias.
    cache.clear()
    parents.clear()
    for h in range(12):
        cache[h] = (h+1,str(h),'region')
        parents[h] = (h<2,str(h),'dam'+str(h//2),h!=4)
    parents[6] = (False,'6','mismatch',True)
    cache[9] = cache[8]
    cache[11] = (12,'10','region')
    t = StringIO()
    with redirect_stdout(t):
        compare('synthetic','check',range(12),np.arange(12)//2,
                np.arange(12)%2,np.full(12,.5),np.zeros((5,12)),
                np.arange(0,12,2),np.arange(1,12,2),lambda x,r:float(x))
    a = json.loads(t.getvalue().split(' ',3)[-1])
    assert a['different']['n']==2 and a['original_diff']['n']==1
    assert a['new_diff']['n']==1 and a['different']['product']==-.25
    assert a['support']==dict(different_other=2,unknown=2,same=1,ambiguous=1)
    cache.clear()
    parents.clear()


if __name__=='__main__':
    verify()
