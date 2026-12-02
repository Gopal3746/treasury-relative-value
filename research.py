"""Daily constant-maturity yield research; all yields in decimal units."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from sklearn.decomposition import PCA

TENORS = np.array([2., 5., 10., 30.])
SERIES = ['DGS2','DGS5','DGS10','DGS30']

def load_data(path=None):
    if path:
        df = pd.read_csv(path, index_col=0, parse_dates=True)
    else:
        url = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=' + ','.join(SERIES)
        df = pd.read_csv(url, index_col=0, parse_dates=True)
    df = df[SERIES].apply(pd.to_numeric, errors='coerce').dropna().sort_index()
    return df[~df.index.duplicated(keep='last')] / 100

def synthetic():
    rng = np.random.default_rng(42)
    n = 900
    level = .035 + np.cumsum(rng.normal(0,.00035,n))
    slope = .008 + np.cumsum(rng.normal(0,.00015,n))
    curve = np.zeros(n)
    for i in range(1,n):
        curve[i] = .94*curve[i-1] + rng.normal(0,.00025)
    return pd.DataFrame(level[:,None] + slope[:,None]*np.array([-1,-.4,.2,.8]) + curve[:,None]*np.array([0,1,0,-.2]), index=pd.bdate_range('2020-01-01',periods=n), columns=SERIES)

def nelson_siegel(y):
    def fit(tau):
        x = TENORS/tau
        a = -np.expm1(-x)/x
        X = np.column_stack([np.ones(4),a,a-np.exp(-x)])
        fitted = X @ np.linalg.lstsq(X,y,rcond=None)[0]
        return fitted, np.sum((y-fitted)**2)
    tau = minimize_scalar(lambda t: fit(t)[1],bounds=(.2,30),method='bounded').x
    return fit(tau)[0]

def hedge(left, middle, right):
    """Signed dollar DV01 weights; neutral to parallel and linear maturity shocks."""
    return np.array([(right-middle)/(right-left),-1.,(middle-left)/(right-left)])

def backtest(yields, window=60, entry=2., exit=.5, cost=.15, dv01=1000., stop=4., max_hold=20):
    # Positive butterfly = wings' weighted yield minus belly yield.
    w = hedge(2,5,10)
    s = yields.iloc[:,:3] @ w * 10000
    mu = s.shift(1).rolling(window).mean()
    sigma = s.shift(1).rolling(window).std().replace(0,np.nan)
    z = (s-mu)/sigma
    pos = 0; age = 0; positions=[]
    for value in z:
        if not np.isfinite(value): pos=0; age=0
        elif pos:
            age += 1
            if abs(value)<=exit or abs(value)>=stop or age>=max_hold or np.sign(value)!=pos:
                pos=0; age=0
        elif entry<=abs(value)<stop:
            pos=int(np.sign(value)); age=0
        positions.append(pos)
    target=pd.Series(positions,index=s.index,dtype=float)
    # Signal at close t, execution at close t+1; earn from t+1 to t+2.
    held=target.shift(1).fillna(0)
    turnover=held.diff().abs().fillna(held.abs())
    pnl=-held.shift(1).fillna(0)*s.diff().fillna(0)*dv01 - turnover*cost*np.abs(w).sum()*dv01
    return pd.DataFrame({'fly_bps':s,'z':z,'target':target,'held':held,'turnover':turnover,'pnl':pnl,'cumulative_pnl':pnl.cumsum()})

def metrics(result):
    p=result.pnl; equity=p.cumsum(); sd=p.std()
    return {'pnl_usd':float(p.sum()),'annualized_pnl_sharpe':float(p.mean()/sd*np.sqrt(252)) if sd>0 else 0.,'max_drawdown_usd':float((equity-equity.cummax().clip(lower=0)).min()),'position_changes':int((result.turnover>0).sum())}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--csv'); ap.add_argument('--synthetic',action='store_true'); ap.add_argument('--output',default='output'); args=ap.parse_args()
    y=synthetic() if args.synthetic else load_data(args.csv)
    if len(y)<100: raise ValueError('Need at least 100 observations')
    out=Path(args.output); out.mkdir(exist_ok=True,parents=True)
    r=backtest(y); r.to_csv(out/'backtest.csv')
    changes=y.diff().dropna(); split=int(len(changes)*.7)
    pca=PCA(n_components=3).fit(changes.iloc[:split]); print('Training PCA explained variance:',pca.explained_variance_ratio_)
    pd.DataFrame(pca.components_,columns=SERIES,index=['PC1','PC2','PC3']).to_csv(out/'pca_loadings.csv')
    pd.DataFrame({'observed':y.iloc[-1].values,'fitted':nelson_siegel(y.iloc[-1].values)},index=TENORS).to_csv(out/'curve_fit.csv')
    spreads=pd.DataFrame({'2s10s_bps':(y.DGS10-y.DGS2)*10000,'5s30s_bps':(y.DGS30-y.DGS5)*10000,'2s5s10s_bps':y.iloc[:,:3]@hedge(2,5,10)*10000,'5s10s30s_bps':y.iloc[:,1:]@hedge(5,10,30)*10000}); spreads.to_csv(out/'spreads.csv')
    print('SYNTHETIC DEMO' if args.synthetic else 'FRED yield research'); print('Final 30% metrics:',metrics(r.iloc[int(len(r)*.7):])); print('Full sample:',metrics(r))
    import matplotlib.pyplot as plt
    r.cumulative_pnl.plot(title='Estimated cumulative P&L (USD)'); plt.ylabel('USD'); plt.tight_layout(); plt.savefig(out/'pnl.png'); plt.close()
if __name__=='__main__': main()
