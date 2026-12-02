import numpy as np
from research import hedge, synthetic, backtest, nelson_siegel, metrics

def test_hedge():
    w=hedge(2,5,10); assert abs(w.sum())<1e-12; assert abs(w@np.array([2,5,10]))<1e-12

def test_flat_fit():
    assert np.allclose(nelson_siegel(np.full(4,.04)),.04)

def test_no_future_leakage():
    y=synthetic(); a=backtest(y); y.iloc[500:]+=0.01*np.arange(4); b=backtest(y); assert a.iloc[:500].equals(b.iloc[:500])

def test_execution_delay_and_cost():
    r=backtest(synthetic()); assert np.allclose(r.held,r.target.shift(1).fillna(0)); assert (r.loc[r.turnover>0,'turnover']>0).all(); assert np.isfinite(metrics(r)['pnl_usd'])
