
# Treasury Curve Relative Value Research

A quantitative research project exploring relative-value
opportunities across the U.S. Treasury yield curve using
historical market data, statistical modeling, and
systematic trading strategies.

The project investigates yield-curve relationships,
constructs DV01-neutral butterfly positions, and evaluates
a mean-reversion trading hypothesis through historical
backtesting and chronological out-of-sample evaluation.

## Features

- Historical Treasury yield data ingestion from FRED.
- Nelson–Siegel yield-curve fitting.
- Principal Component Analysis (PCA) of daily yield changes.
- Treasury curve spread and butterfly analysis.
- DV01-neutral butterfly construction.
- Rolling z-score mean-reversion signals.
- Transaction cost modeling and risk controls.
- Chronological backtesting and out-of-sample evaluation.
- P&L, annualized P&L Sharpe, and maximum drawdown analysis.

## Strategy Performance

![Historical Strategy Performance](output/pnl.png)

## Historical Market Results

The strategy was evaluated using historical U.S. Treasury
constant-maturity yields obtained from FRED.

The final 30% of observations were evaluated separately
to examine performance outside the initial research sample.

| Metric | Full Sample | Final 30% |
|--------|------------:|----------:|
| Estimated Net P&L | $1,850 | -$71,475 |
| Annualized P&L Sharpe | 0.002 | -0.320 |
| Maximum Drawdown | -$181,325 | -$107,625 |
| Position Changes | 683 | 187 |

### Research Findings

- The baseline mean-reversion strategy failed to demonstrate
  a persistent trading edge across historical market data.
- Positive performance in the synthetic environment did not
  translate into consistent historical market performance.
- Out-of-sample results indicate that historical butterfly
  deviations do not necessarily produce profitable
  mean-reversion opportunities.
- Transaction costs and sustained yield-curve movements
  are important considerations when evaluating
  relative-value strategies.

The original strategy parameters are retained without
retrospective optimization. Negative results are reported
as part of the research findings.

## Yield Curve Analysis

### Treasury Spreads

The project examines relationships between Treasury
maturities through common curve spreads:

- 2s10s: 10-year yield minus 2-year yield.
- 5s30s: 30-year yield minus 5-year yield.

These spreads describe changes in yield-curve slope
and relative movements between maturities.

### Butterfly Analysis

Maturity-weighted butterfly structures are calculated
using three Treasury maturities:

- 2s5s10s butterfly.
- 5s10s30s butterfly.

Butterflies provide a framework for examining relative
curvature and deviations in intermediate-maturity yields
relative to shorter- and longer-maturity securities.

The trading strategy specifically uses the
2s5s10s butterfly.

### Nelson–Siegel Curve Modeling

The Nelson–Siegel model is fitted to observed Treasury
yields to describe the level, slope, and curvature
of the yield curve.

The fitted curve provides a descriptive representation
of yield relationships across maturities.

With only four observed tenors, parameter estimates
may be unstable. The fitted curve is used for
exploratory analysis rather than executable pricing
or trading signal generation.

## Principal Component Analysis

PCA is applied to daily Treasury yield changes to
investigate common sources of yield-curve variation.

The model is fitted exclusively on the first 70%
of historical yield changes.

### Explained Variance

| Principal Component | Explained Variance |
|---------------------|-------------------:|
| PC1 | 90.46% |
| PC2 | 6.64% |
| PC3 | 2.00% |
| Total | 99.11% |

The first three principal components explain approximately
99.11% of training-sample yield-change variance.

In fixed-income research, principal components are commonly
associated with level, slope, and curvature movements.
Their interpretation should be confirmed by examining
the estimated factor loadings.

PCA is descriptive in this implementation and does not
directly generate trading signals or determine hedge ratios.

## Trading Methodology

### DV01-Neutral Butterfly Construction

Butterfly weights represent signed dollar DV01 exposures,
with positive weights on the wings and negative exposure
to the intermediate maturity.

The weights are constructed to satisfy:

- Zero aggregate signed dollar DV01.
- Neutrality to yield shocks that vary linearly with maturity.

The absolute dollar DV01 exposure of the belly is
fixed at $1,000.

This construction reduces first-order exposure to parallel
and linear maturity-dependent yield movements while
retaining exposure to changes in curve curvature.

### Mean-Reversion Signals

Trading signals are generated using rolling z-scores
of the 2s5s10s butterfly.

The rolling mean and standard deviation are calculated
using the previous 60 available observations.

A positive z-score indicates that the butterfly is above
its historical rolling mean. The strategy takes signed
DV01 exposure expecting the butterfly to decline.

### Strategy Parameters

| Parameter | Value |
|-----------|------:|
| Rolling Lookback | 60 observations |
| Entry Threshold | Absolute z-score >= 2.0 |
| Exit Threshold | Absolute z-score <= 0.5 |
| Stop Threshold | Absolute z-score >= 4.0 |
| Maximum Holding Period | 20 observations |
| Execution Delay | 1 observation |
| Belly Dollar DV01 | $1,000 |
| Transaction Cost | 0.15 bp per unit of absolute DV01 traded |

Positions may also be closed when the signal reverses sign.

These parameters are fixed rather than optimized against
historical backtest performance.

## Backtesting Framework

The backtesting framework evaluates the trading hypothesis
using historical Treasury yield movements.

Key design choices:

- Rolling statistics use prior observations.
- Trading signals are executed one observation after
  generation.
- Daily P&L is calculated using previously held positions.
- Transaction costs are charged according to changes
  in signed DV01 exposure.
- The full historical sample and chronological final
  30% are reported separately.
- No retrospective strategy parameter optimization
  is performed.

### P&L Estimation

Daily market P&L is approximated using signed
dollar DV01 exposures and yield changes in basis points.

```text
Market P&L = -Sum(Signed DV01 × Yield Change in bps)

Net P&L = Market P&L - Transaction Costs
```

This is a first-order yield-based approximation rather
than a cash-bond trading simulation.

### Performance Metrics

- Cumulative estimated net P&L.
- Annualized dollar P&L Sharpe ratio.
- Maximum drawdown.
- Position changes.
- Historical and chronological holdout performance.

The annualized P&L Sharpe ratio measures the mean and
standard deviation of daily dollar P&L under constant
risk sizing. It is not a capital-return Sharpe ratio.

## Data Source

The project uses U.S. Treasury Constant Maturity Rates
from [FRED](https://fred.stlouisfed.org/).

| Maturity | FRED Series |
|----------|-------------|
| 2 Years | DGS2 |
| 5 Years | DGS5 |
| 10 Years | DGS10 |
| 30 Years | DGS30 |

Historical observations are expressed in percentage points.

The default implementation retrieves public FRED CSV
data without requiring an API key.

Local FRED-style CSV files and deterministic synthetic
data are also supported.

## Project Structure

```text
treasury-relative-value/
├── research.py
├── tests/
│   └── test_research.py
├── output/
│   ├── backtest.csv
│   ├── curve_fit.csv
│   ├── pca_loadings.csv
│   ├── spreads.csv
│   └── pnl.png
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### Installation

```bash
git clone https://github.com/Gopal3746/treasury-relative-value.git
cd treasury-relative-value

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

### Run with Historical Market Data

```bash
python research.py
```

### Run with Synthetic Data

```bash
python research.py --synthetic
```

Synthetic data is deterministic and intended for
implementation validation and demonstration.
Synthetic performance is not evidence of a trading edge.

### Run with Local Data

```bash
python research.py --csv path.csv
```

The CSV should contain dated observations with the
following columns:

```text
DGS2,DGS5,DGS10,DGS30
```

Yield observations should be expressed in percentage
points, where 4.25 represents a yield of 4.25%.

### SSL Certificate Troubleshooting

If Python encounters an SSL certificate verification
error on macOS:

```bash
pip install certifi
export SSL_CERT_FILE="$(python -m certifi)"
```

Then rerun the research script.

## Outputs

| File | Description |
|------|-------------|
| `backtest.csv` | Historical signals, positions, and estimated P&L |
| `curve_fit.csv` | Nelson–Siegel curve-fitting results |
| `pca_loadings.csv` | Principal component factor loadings |
| `spreads.csv` | Treasury curve spreads and butterfly observations |
| `pnl.png` | Cumulative strategy P&L visualization |

## Testing

Run the automated test suite:

```bash
python -m pytest -q
```

Validation results:

```text
4 passed
```

The project has been successfully executed using both
deterministic synthetic data and historical FRED
Treasury yield observations.

## Limitations

- Treasury constant-maturity par yields are not directly
  traded securities or executable bond prices.
- P&L is approximated using first-order DV01 exposure
  rather than full bond cash-flow repricing.
- Financing costs, coupon carry, convexity, and
  security-specific characteristics are excluded.
- Transaction costs use a simplified fixed-cost assumption.
- Bid/ask variation, market liquidity, and intraday
  execution effects are not modeled.
- DV01 neutrality does not eliminate nonlinear
  yield-curve risk.
- Missing observations are dropped jointly across tenors.
- Holding periods are measured in available observations
  rather than calendar days.
- Open positions are not forcibly liquidated at the
  end of the sample.
- Nelson–Siegel fitting uses only four observed maturities.
- The chronological holdout is not a substitute for
  independent prospective validation.
- No real capital or live market orders are involved.

The project is intended for quantitative research and
educational purposes rather than live trading.

## Future Research

- Walk-forward strategy evaluation.
- PCA-based hedge construction.
- Transaction cost sensitivity analysis.
- Interest-rate regime analysis.
- Trade-level P&L attribution.
- Full bond cash-flow repricing.
- Carry and financing integration.
- Comparison of alternative relative-value signals.

## Technologies

- Python
- NumPy
- pandas
- SciPy
- scikit-learn
- Matplotlib
- Pytest

## References

- [Federal Reserve Economic Data (FRED)](https://fred.stlouisfed.org/)
- [U.S. Treasury Interest Rate Statistics](https://home.treasury.gov/resource-center/data-chart-center/interest-rates)
- Nelson, C. R., & Siegel, A. F. (1987).
  Parsimonious Modeling of Yield Curves.
  Journal of Business, 60(4), 473–489.
- Litterman, R., & Scheinkman, J. (1991).
  Common Factors Affecting Bond Returns.
  Journal of Fixed Income, 1(1), 54–61.
