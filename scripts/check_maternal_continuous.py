"""Synthetic checks for conditional owner allocation, with no race files."""
from itertools import combinations
import numpy as np
from ecology_maternal_continuous import check, kernel, sample


def verify():
    check()
    rng = np.random.default_rng(1899)
    count = 0
    for n in range(2,10):
        eta = rng.normal(size=n)*2
        direction = rng.normal(size=n)
        for m in range(1,n):
            f, q, _ = kernel(eta,m)
            mat = np.zeros((len(list(combinations(range(n),m))),n))
            for i, subset in enumerate(combinations(range(n),m)):
                mat[i,list(subset)] = 1
            w = np.exp(mat@eta)
            assert abs(f-np.log(w.sum()))<1e-10
            assert np.allclose(q,w@mat/w.sum(),atol=1e-11,rtol=0)
            eps = 1e-5
            change = kernel(eta+eps*direction,m)[0]-kernel(eta-eps*direction,m)[0]
            assert abs(change/(2*eps)-q@direction)<1e-7
            shifted, p, _ = kernel(eta+30,m)
            assert abs(shifted-f-30*m)<1e-9 and np.allclose(q,p)
            count += 1
    # Distinct owners. Double positives factor across groups even though
    # different pairs reusing either owner are not independent.
    q1 = kernel(np.array([-1.,1.,0.]),1)
    q2 = kernel(np.array([.4,.1,.6]),2)
    a = sample(q1[2],rng,50000)
    b = sample(q2[2],rng,50000)
    cov = ((a-q1[1])*(b-q2[1])).mean(axis=0)
    assert max(abs(cov))<.01
    print(count,"exhaustive partitions plus across-owner simulation passed")


if __name__=="__main__":
    verify()
