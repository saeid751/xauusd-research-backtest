import numpy as np
from scripts.path_a.run_pa_robustness_diagnostics import estimate_effective_trials, deflated_sharpe

def test_effective_trials_detects_duplicate_strategies():
    rng=np.random.default_rng(7)
    x=rng.normal(0.01,0.1,(1,500))
    r=np.repeat(x,8,axis=0)
    e=estimate_effective_trials(r)
    assert e["active_candidates"]==8
    assert abs(e["n_eff_used"]-1.0)<1e-8

def test_effective_trials_near_candidate_count_for_independent_series():
    rng=np.random.default_rng(8)
    r=rng.normal(0,1,(10,3000))
    e=estimate_effective_trials(r)
    assert 7.0<e["n_eff_used"]<=10.0

def test_dsr_uses_neff_and_retains_raw_count_sensitivity():
    rng=np.random.default_rng(9)
    base=rng.normal(0.02,0.1,(1,250))
    r=np.repeat(base,4,axis=0)
    n=np.full_like(r,2.0)
    candidates=[("same",1.0),("same",2.0),("same",3.0),("same",4.0)]
    d,e=deflated_sharpe(candidates,r,n,n_trials=4)
    assert abs(e["n_eff_used"]-1.0)<1e-8
    assert (d["dsr"]>=d["dsr_raw_registered_count"]).all()
    assert (d["registered_trials"]==4).all()
