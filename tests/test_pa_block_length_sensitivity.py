import numpy as np
from scripts.path_a.run_pa_block_length_sensitivity import _optimal_columns

def test_politis_white_optimal_block_length_api():
    rng=np.random.default_rng(11)
    n=1200
    x=np.zeros((n,4),dtype=float)
    for j,rho in enumerate((0.0,0.2,0.5,0.8)):
        e=rng.normal(size=n)
        for i in range(1,n):x[i,j]=rho*x[i-1,j]+e[i]
    stationary,circular=_optimal_columns(x)
    assert stationary.shape==(4,)
    assert circular.shape==(4,)
    assert np.isfinite(stationary).any()
