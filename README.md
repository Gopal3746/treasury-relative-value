# Treasury Curve Relative Value Research
Research prototype using public FRED constant-maturity Treasury par yields (DGS2, DGS5, DGS10, DGS30). Studies curve spreads, maturity-weighted butterflies, Nelson–Siegel fitting and PCA of daily yield changes. The trading rule is a rolling mean-reversion signal on the 2/5/10 butterfly, not a claim of a profitable strategy.

## Run
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python research.py --synthetic
python research.py
```
Alternatively `python research.py --csv path.csv` accepts a dated CSV with columns DGS2,DGS5,DGS10,DGS30 in percentage points (4.25 means 4.25%). Default downloads FRED CSV; no key needed for this endpoint. Synthetic mode is deterministic and is NOT market evidence. Outputs: backtest, curve fit, spreads, PCA loadings, P&L chart.

## Research design
Butterfly weights are signed dollar DV01, with wings positive and belly negative; weights sum to zero and cancel a linear maturity shock. Dollar DV01 of the belly is $1,000. Positive z-score implies positive signed DV01 exposure to the fly, expecting the fly to fall. Signals use 60 prior observations, enter at absolute z >= 2, exit at <= 0.5, stop at >= 4 or sign reversal, and time exit after 20 observations. Execute one observation after signal; mark P&L using prior held positions. Cost is 0.15 bp per unit absolute DV01 traded. No parameter optimization; report full sample and chronological last 30% separately. PCA fits only the first 70% of changes and is descriptive, not part of the signal. Nelson–Siegel fit is descriptive with only four tenors and can be unstable.

## Limitations
Constant-maturity par yields are not traded bonds. P&L is a first-order proxy, not executable returns: ignores financing, carry, convexity, security selection, bid/ask variation, liquidity and intraday execution. No forced liquidation at sample end. Missing observations are dropped jointly; holding periods are observations, not calendar days. Sharpe is annualized dollar P&L mean/std under constant risk sizing, not a capital-return Sharpe. No real capital or live orders. A strategy can fail; report negative results without tuning them away.
