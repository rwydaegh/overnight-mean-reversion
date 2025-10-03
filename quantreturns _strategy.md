# Overnight Mean-Reversion
Oct 3, 2025
—

by

admin
in Strategy Review
Sharpe 1.9 | Why Overnight Moves Reverse During the Day

## Premise
Most people calculate a “daily return” simply using yesterday’s close to today’s close (close→close). However that single number hides what happens inside the day.

If we split the day into two return segments, the overnight return (close→open) and the intraday return (open→close), we can ask a simple question: do these returns behave the same, or differently and do they have any predictability?

Our plan is deliberately plain: Let’s create a set of different price returns (close→open, open→open, close→close etc.) from end-of-day price data and see if we can find an edge in the data.

As with every strategy we investigate, we look at the evidence first and the strategy second.

## Idea
There’s a growing body of research showing that very short-horizon returns can predict future returns. One of the oldest examples is the reversal strategy: yesterday’s close→close return helps forecast tomorrow’s return, that is, big winners tend to cool off, big losers tend to bounce. But this strategy over recent times has tended to lose it’s edge and s the alpha is no longer tradeable.

We’re going to take that idea and sharpen it. Instead of treating the day as one block, we decompose the close-to-close return into two pieces, the overnight return (close→open, CO) and the intraday return (open→close, OC). We can now ask a tighter question:

Can overnight returns reliably signal a reversal in the intraday return?

So in this article we take a look at overnight–intraday mean-reversion, denoted CO-OC. In plain terms, we buy assets with low past overnight returns and sell assets with high past overnight returns, then hold those positions during the next intraday session. If overnight moves overshoot, the day session should mean-revert them — and that’s the edge we’re testing.

## The Edge
We test this idea across a broad set of equity sectors and equity index futures. Instead of testing the CO-OC strategy in isolation, we create various different strategies to test along with the CO-OC strategy.

We keep the Notation nice and simple. Each strategy we test is written as AB–CD:

AB = the formation window we use to build the signal.
CD = the holding window where we take risk and realise P&L.
Each strategy is defined below:

| Strategy | Formation period returns | Holding period returns |
| :--- | :--- | :--- |
| **CC-CC** | close-to-close: r<sup>cc</sup><sub>i,t-1</sub> = P<sup>c</sup><sub>i,t-1</sub> / P<sup>c</sup><sub>i,t-2</sub> - 1 | close-to-close: r<sup>cc</sup><sub>i,t</sub> = P<sup>c</sup><sub>i,t</sub> / P<sup>c</sup><sub>i,t-1</sub> - 1 |
| **OO-OO** | open-to-open: r<sup>oo</sup><sub>i,t-1</sub> = P<sup>o</sup><sub>i,t-1</sub> / P<sup>o</sup><sub>i,t-2</sub> - 1 | open-to-open: r<sup>oo</sup><sub>i,t</sub> = P<sup>o</sup><sub>i,t</sub> / P<sup>o</sup><sub>i,t-1</sub> - 1 |
| **OC-OC** | open-to-close: r<sup>oc</sup><sub>i,t-1</sub> = P<sup>c</sup><sub>i,t-1</sub> / P<sup>o</sup><sub>i,t-1</sub> - 1 | open-to-close: r<sup>oc</sup><sub>i,t</sub> = P<sup>c</sup><sub>i,t</sub> / P<sup>o</sup><sub>i,t</sub> - 1 |
| **CO-OC** | close-to-open: r<sup>co</sup><sub>i,t-1</sub> = P<sup>o</sup><sub>i,t</sub> / P<sup>c</sup><sub>i,t-1</sub> - 1 | open-to-close: r<sup>oc</sup><sub>i,t</sub> = P<sup>c</sup><sub>i,t</sub> / P<sup>o</sup><sub>i,t</sub> - 1 |

### From formation returns to a market-neutral portfolio

For each day, we compute the formation returns across the universe and demean them cross-sectionally.
Demeaning has a great property: the signals sum to zero.
If we map signal → weight linearly, the weights also sum to zero.
Result: an equal-weight long/short, market-neutral portfolio with very low market risk by construction.
We then double the weight of each asset, so we invest 100% of the Portfolio Value in long and -100% short, keeping us market neutral.
We Winsorize the returns two-sided to keep outliers from dominating, then evaluate summary statistics, t-stats and annualized Sharpe for each setup.

### Strategy Stats: Equity Futures
Below are the results for the various strategies we are testing using Equity Futures (ES, YM, NQ, EMD, NKD and RTY):

| | # CC-CC | # OO-OO | # OC-OC | # CO-OC |
| :--- | :--- | :--- | :--- | :--- |
| **Mean (%/day)** | 0.0259 | 0.0657 | 0.0093 | 0.1086 |
| **t-stat** | 2.3257 | 5.3892 | 0.8553 | 9.8864 |
| **Stdev (%/day)**| 0.8193 | 0.8395 | 0.7947 | 0.7128 |
| **Skew** | 0.0401 | 0.2321 | 0.0579 | 0.1868 |
| **Kurtosis** | 4.5457 | 4.7156 | 4.5838 | 4.2992 |
| **Sharpe (ann.)**| 0.502 | 1.2419 | 0.1852 | 2.4186 |

From the above we can see that, while the standard close-to-close and open-to-open strategies show some signal, the CO–OC strategy dominates. It delivers the highest daily returns, the strongest statistical significance, and by far the best risk-adjusted performance.

### Strategy Stats: Equity Biotech Sector ETF’s
Below are the results for the strategies using Equity Biotech ETF’s (ARKG, XBI and IBB):

| | # CC-CC | # OO-OO | # OC-OC | # CO-OC |
| :--- | :--- | :--- | :--- | :--- |
| **Mean (%/day)** | 0.031 | 0.1575 | -0.0128 | 0.2914 |
| **t-stat** | 2.0186 | 8.2411 | -0.8267 | 17.2915 |
| **Stdev (%/day)**| 1.0461 | 1.2097 | 1.0523 | 1.0423 |
| **Skew** | 0.0437 | 0.1151 | 0.0206 | 0.3138 |
| **Kurtosis** | 4.4179 | 4.1026 | 4.0551 | 4.4366 |
| **Sharpe (ann.)**| 0.4712 | 2.0665 | -0.1934 | 4.4377 |

Across the four reversal strategies, the CO–OC strategy stands out again with the strongest performance: an average daily return of ~0.29%, a very high t-stat (17.3), and an annualised Sharpe ratio of 4.44. Overall, the evidence confirms that the overnight-to-intraday reversal (CO–OC) captures the most robust and statistically significant mean-reversion effect.

### Strategy Stats: Equity Financials Sector ETF’s
Below are the results for the strategies using Equity Financials ETF’s ( IYF, XLF, VFH, FNCL):

| | # CC-CC | # OO-OO | # OC-OC | # CO-OC |
| :--- | :--- | :--- | :--- | :--- |
| **Mean (%/day)** | 0.0539 | 0.091 | -0.0055 | 0.127 |
| **t-stat** | 10.6201 | 14.9332 | -1.318 | 18.7983 |
| **Stdev (%/day)**| 0.2648 | 0.326 | 0.2698 | 0.2817 |
| **Skew** | 0.8168 | 1.2221 | -0.2846 | 1.6888 |
| **Kurtosis** | 7.1071 | 8.6624 | 6.5123 | 9.6345 |
| **Sharpe (ann.)**| 3.2321 | 4.4292 | -0.3209 | 7.1558 |

When applied to financial ETFs, all four reversal strategies show clear differences in performance. The CO–OC strategy once again dominates, delivering an average daily return of ~0.13%, an extremely high t-stat (18.8), and an annualised Sharpe ratio above 9.0 — making it the strongest and most reliable signal.

At this point, the evidence is clear, across broad markets, the CO–OC strategy consistently delivers the strongest short-term reversal effect. It outperforms alternative formulations on both return and risk-adjusted bases, with Sharpe ratios that are multiple times higher than the others.

With the edge firmly established, the next natural step is to see how the strategy performs when traded. In other words, if we actually put capital behind this signal, entering at the open and exiting at the close, what kind of return profile, drawdowns, and consistency should we expect?

The CO–OC strategy consistently delivers the strongest short-term reversal effect.

## The Strategy
Below we run the CO–OC short-term reversal strategy in our back-tester across three different universes and also consider commissions:

*   US Equity Futures
*   US Biotech Sector ETFs
*   US Financials Sector ETFs

### US Equity Futures
Below is the backtest CO-OC strategy on the equity futures universe:

![Equity Futures Backtest](images/image8.jpeg)
*Two charts related to the "CO-OC" strategy for US Equity Futures. The top chart is an equity curve showing wealth growth from 2008 to 2026. The bottom chart shows the net drawdown over the same period.*

| Metric | Value |
| :--- | :--- |
| Start Date | 2007-01-01 |
| End Date | 2025-09-01 |
| Start Capital | $1,000.0 |
| End Capital | $136,915.79 |
| CAGR (net) | 30.31% |
| Annualized Stdev (net) | 13.01% |
| Net Sharpe (ann.) | 2.09 |
| Max Drawdown (net) | -19.93% |

### US Biotech Sector ETFs
Below is the backtest CO-OC strategy on the US Biotech Sector ETF universe:

![Biotech ETFs Backtest](images/image9.jpeg)
*Two charts related to the "CO-OC" strategy for US Financials ETFs. The top chart is an equity curve showing wealth growth from 2008 to 2026. The bottom chart shows the net drawdown over the same period.*

| Metric | Value |
| :--- | :--- |
| Start Date | 2007-01-01 |
| End Date | 2025-09-01 |
| Start Capital | $1,000.00 |
| End Capital | $274,858,131.11 |
| CAGR (net) | 95.69% |
| Annualized Stdev (net) | 17.60% |
| Net Sharpe (ann.) | 3.91 |
| Max Drawdown (net) | -23.80% |

### US Financials Sector ETFs
Below is the backtest CO-OC strategy on the US Financials Sector ETF universe:

![Financials ETFs Backtest](images/image9.jpeg)
*Two charts related to the "CO-OC" strategy for US Financials ETFs. The top chart is an equity curve showing wealth growth from 2008 to 2026. The bottom chart shows the net drawdown over the same period.*

| Metric | Value |
| :--- | :--- |
| Start Date | 2007-01-01 |
| End Date | 2025-09-01 |
| Start Capital | $1,000.00 |
| End Capital | $171,945.47 |
| CAGR (net) | 31.79% |
| Annualized Stdev (net) | 7.62% |
| Net Sharpe (ann.) | 3.67 |
| Max Drawdown (net) | -6.60% |

## Practical caveat
A key challenge with this strategy is that both the signal and the execution depend on the opening price. To implement it correctly, you need to know the precise open in order to size trades — but you also need to trade at that very same open. For retail investors, this is extremely difficult because access to indicative opening prices is limited.

This makes the CO–OC reversal strategy better suited to professional or well-capitalised investors who can access exchange auction data and submit trades into the opening auction with confidence of hitting the Open price.

## Conclusion
The CO-OC short-term reversal strategy demonstrates that overnight returns (close-to-open) contain strong predictive power for the following intraday session (open-to-close). By systematically shorting assets with high overnight gains and going long those with large overnight losses, the strategy captures mean-reversion dynamics in equity markets.

Backtests over 2007–2025 show:

*   High CAGR and Sharpe ratios — indicating both strong growth and efficient risk-adjusted returns.
*   Low volatility and drawdowns — suggesting robustness even during crisis periods.
*   Consistent edge across sectors and futures — not limited to a single market environment.

Overall, CO-OC appears to be one of the most robust and tradable short-term reversal strategies documented in academic literature, with performance that persists across time, markets, and data samples. While implementation costs, slippage, and liquidity constraints must always be considered, the empirical evidence suggests the strategy offers a genuine repeatable edge.

Want to see how this strategy plays out in real time and the daily strategy holdings? Head over to the QuantReturns.com strategy library, where we track the strategy’s daily performance. All performance tracking is for research purposes only and does not constitute investment advice.

## Disclaimer

This website provides an assessment of the market and economic environment at a specific point in time. It is not intended as a forecast of future events or a guarantee of future results. The content is meant to present ideas for further research and analysis and should not be interpreted as a recommendation to invest.

This material does not provide individualized advice or recommendations for any specific reader. Forward-looking statements are subject to risks and uncertainties, and not all relevant risks related to the ideas presented may be covered. Actual results, performance, or achievements may differ materially from those expressed or implied.

The information is based on data gathered from sources we believe to be reliable. However, its accuracy is not guaranteed, it does not purport to be complete, and it should not be used as a primary basis for investment decisions.

Readers are encouraged to conduct their own due diligence and consider their individual investment objectives, risk tolerance, time horizon, tax situation, liquidity needs, and portfolio concentration. Consulting with a professional adviser is recommended to determine whether the ideas presented here are suitable for your unique circumstances.

By using the information in this article, you agree that the author and publisher are not liable for any direct or indirect losses resulting from your use of the material.