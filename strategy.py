import yfinance as yf
import pandas as pd
import os
import numpy as np
from scipy.stats import ttest_1samp, skew, kurtosis
import matplotlib.pyplot as plt

# --- Settings ---
USE_CACHE = True
ADJUST_FOR_DIVIDENDS = True
USE_COMMON_START_DATE = False # If True, starts backtest on the date common to all assets
CACHE_DIR = "data_cache"

# --- Tickers ---
UNIVERSE = "Biotech" # This will be overwritten by the main loop
TICKERS = {
    "Futures": ["ES=F", "YM=F", "NQ=F", "EMD=F", "NKD=F", "RTY=F"],
    "Biotech": ["ARKG", "XBI", "IBB"],
    "Financials": ["IYF", "XLF", "VFH", "FNCL"],
}
ticker_universe = TICKERS[UNIVERSE]

# --- QuantReturns Data for Comparison ---
QUANTRETURNS_DATA = {
    "Futures": {
        "stats": {
            "CC-CC": {"Mean (%/day)": 0.0259, "t-stat": 2.3257, "Stdev (%/day)": 0.8193, "Sharpe (ann.)": 0.502},
            "OO-OO": {"Mean (%/day)": 0.0657, "t-stat": 5.3892, "Stdev (%/day)": 0.8395, "Sharpe (ann.)": 1.2419},
            "OC-OC": {"Mean (%/day)": 0.0093, "t-stat": 0.8553, "Stdev (%/day)": 0.7947, "Sharpe (ann.)": 0.1852},
            "CO-OC": {"Mean (%/day)": 0.1086, "t-stat": 9.8864, "Stdev (%/day)": 0.7128, "Sharpe (ann.)": 2.4186},
        }
    },
    "Biotech": {
        "stats": {
            "CC-CC": {"Mean (%/day)": 0.031, "t-stat": 2.0186, "Stdev (%/day)": 1.0461, "Sharpe (ann.)": 0.4712},
            "OO-OO": {"Mean (%/day)": 0.1575, "t-stat": 8.2411, "Stdev (%/day)": 1.2097, "Sharpe (ann.)": 2.0665},
            "OC-OC": {"Mean (%/day)": -0.0128, "t-stat": -0.8267, "Stdev (%/day)": 1.0523, "Sharpe (ann.)": -0.1934},
            "CO-OC": {"Mean (%/day)": 0.2914, "t-stat": 17.2915, "Stdev (%/day)": 1.0423, "Sharpe (ann.)": 4.4377},
        }
    },
    "Financials": {
        "stats": {
            "CC-CC": {"Mean (%/day)": 0.0539, "t-stat": 10.6201, "Stdev (%/day)": 0.2648, "Sharpe (ann.)": 3.2321},
            "OO-OO": {"Mean (%/day)": 0.091, "t-stat": 14.9332, "Stdev (%/day)": 0.326, "Sharpe (ann.)": 4.4292},
            "OC-OC": {"Mean (%/day)": -0.0055, "t-stat": -1.318, "Stdev (%/day)": 0.2698, "Sharpe (ann.)": -0.3209},
            "CO-OC": {"Mean (%/day)": 0.127, "t-stat": 18.7983, "Stdev (%/day)": 0.2817, "Sharpe (ann.)": 7.1558},
        }
    }
}

# --- Functions ---

def download_data(tickers, adjust_for_dividends=True):
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)
    all_data = {}
    for ticker in tickers:
        cache_path = os.path.join(CACHE_DIR, f"{ticker}.csv")
        if USE_CACHE and os.path.exists(cache_path):
            df = pd.read_csv(cache_path, index_col=0, parse_dates=True)
            all_data[ticker] = df
        else:
            data = yf.download(ticker, start="2007-01-01", auto_adjust=adjust_for_dividends, group_by='ticker')
            if not data.empty:
                if len(tickers) > 1 and isinstance(data.columns, pd.MultiIndex):
                    single_ticker_data = data.loc[:, ticker]
                else:
                    single_ticker_data = data
                single_ticker_data.to_csv(cache_path, index=True)
                all_data[ticker] = single_ticker_data
    start_dates = {ticker: data.index.min() for ticker, data in all_data.items() if not data.empty}
    if not start_dates:
        print("No data downloaded for any tickers.")
        return {}
    if USE_COMMON_START_DATE:
        common_start_date = max(start_dates.values())
        print(f"Using common start date: {common_start_date.date()}")
        truncated_data = {ticker: df.loc[common_start_date:] for ticker, df in all_data.items()}
        return truncated_data
    else:
        earliest_ticker = min(start_dates, key=start_dates.get)
        print(f"Earliest data starts from {start_dates[earliest_ticker].date()} due to {earliest_ticker}")
        return all_data

def calculate_returns(data):
    df = data.copy()
    df['Close_prev'] = df['Close'].shift(1)
    df['Open_prev'] = df['Open'].shift(1)
    df['Close_prev_2'] = df['Close'].shift(2)
    df['Open_prev_2'] = df['Open'].shift(2)
    df['r_cc_form'] = (df['Close_prev'] / df['Close_prev_2']) - 1
    df['r_oo_form'] = (df['Open_prev'] / df['Open_prev_2']) - 1
    df['r_oc_form'] = (df['Close_prev'] / df['Open_prev']) - 1
    df['r_co_form'] = (df['Open'] / df['Close_prev']) - 1
    df['r_cc_hold'] = (df['Close'] / df['Close_prev']) - 1
    df['r_oo_hold'] = (df['Open'] / df['Open_prev']) - 1
    df['r_oc_hold'] = (df['Close'] / df['Open']) - 1
    return df

def get_strategy_returns(all_data):
    processed_data = {ticker: calculate_returns(df) for ticker, df in all_data.items()}
    signals = {}
    holding_returns = {}
    for strategy in ['CC-CC', 'OO-OO', 'OC-OC', 'CO-OC']:
        form_key = f"r_{strategy.split('-')[0].lower()}_form"
        hold_key = f"r_{strategy.split('-')[1].lower()}_hold"
        if strategy == 'CO-OC':
            hold_key = 'r_oc_hold'
        signals[strategy] = pd.DataFrame({ticker: data[form_key] for ticker, data in processed_data.items()})
        holding_returns[strategy] = pd.DataFrame({ticker: data[hold_key] for ticker, data in processed_data.items()})
    return signals, holding_returns

def run_backtest(signals, holding_returns):
    results = {}
    all_weights = {}
    for strategy_name in signals:
        signal = signals[strategy_name]
        holding = holding_returns[strategy_name]
        demeaned_signal = signal.sub(signal.mean(axis=1), axis=0)
        weights = -demeaned_signal
        weights = weights.mul(2)
        holding_winsorized = holding.clip(lower=holding.quantile(0.01, axis=1), upper=holding.quantile(0.99, axis=1), axis=0)
        portfolio_returns = (weights * holding_winsorized).sum(axis=1, skipna=True)
        results[strategy_name] = portfolio_returns[portfolio_returns != 0].dropna()
        all_weights[strategy_name] = weights
    return results, all_weights

def analyze_results(strategy_returns):
    summary = {}
    for name, returns in strategy_returns.items():
        if returns.empty:
            mean_ret, std_dev, t_stat, sharpe = (np.nan,) * 4
        else:
            mean_ret = returns.mean() * 100
            std_dev = returns.std() * 100
            t_stat, _ = ttest_1samp(returns, 0, nan_policy='omit')
            sharpe = (returns.mean() / returns.std()) * np.sqrt(252)
        summary[name] = {
            "Mean (%/day)": mean_ret, "t-stat": t_stat,
            "Stdev (%/day)": std_dev, "Sharpe (ann.)": sharpe
        }
    return pd.DataFrame(summary).T

def get_backtest_metrics(returns, weights, start_capital=1000):
    co_oc_returns = returns.get('CO-OC')
    if co_oc_returns is None or co_oc_returns.empty:
        return { "Result": "Insufficient data for backtest metrics." }
    equity_curve = (1 + co_oc_returns).cumprod()
    end_capital = start_capital * equity_curve.iloc[-1]
    years = (equity_curve.index[-1] - equity_curve.index[0]).days / 365.25
    cagr = ((end_capital / start_capital) ** (1 / years)) - 1
    annualized_vol = co_oc_returns.std() * np.sqrt(252)
    sharpe = (co_oc_returns.mean() / co_oc_returns.std()) * np.sqrt(252)
    previous_peaks = equity_curve.cummax()
    drawdown = (equity_curve - previous_peaks) / previous_peaks
    max_drawdown = drawdown.min()
    turnover = calculate_turnover(weights)
    return {
        "Start Date": co_oc_returns.index[0].date(), "End Date": co_oc_returns.index[-1].date(),
        "CAGR (net)": f"{cagr:.2%}", "Annualized Stdev (net)": f"{annualized_vol:.2%}",
        "Net Sharpe (ann.)": f"{sharpe:.2f}", "Max Drawdown (net)": f"{max_drawdown:.2%}",
        "Annualized Turnover": f"{turnover:.2%}"
    }

def calculate_turnover(weights):
    if weights is None or weights.empty:
        return np.nan
    turnover_df = pd.DataFrame(index=weights.index)
    for ticker in weights.columns:
        turnover_df[ticker] = (weights[ticker].fillna(0) - weights[ticker].shift(1).fillna(0)).abs()
    total_daily_turnover = turnover_df.sum(axis=1)
    return total_daily_turnover.mean() * 252

def generate_comparison_file(universe_name, backtest_stats, co_oc_metrics):
    if not os.path.exists("results"):
        os.makedirs("results")
    output_filename = f"results/{universe_name.lower()}_comparison.txt"
    qr_stats = QUANTRETURNS_DATA[universe_name]["stats"]
    with open(output_filename, "w") as f:
        f.write(f"# {universe_name} Universe: Results Comparison\n\n")
        f.write("## All Strategy Statistics\n\n")
        f.write("{:<15} | {:<15} | {:<15}\n".format("Strategy", "My Sharpe", "QuantReturns Sharpe"))
        f.write("-" * 52 + "\n")
        for strategy in ['CC-CC', 'OO-OO', 'OC-OC', 'CO-OC']:
            my_sharpe = backtest_stats.loc[strategy, "Sharpe (ann.)"] if strategy in backtest_stats.index else "N/A"
            qr_sharpe = qr_stats[strategy]["Sharpe (ann.)"]
            my_sharpe_str = f"{my_sharpe:.4f}" if isinstance(my_sharpe, (int, float)) else "N/A"
            f.write("{:<15} | {:<15} | {:<15.4f}\n".format(strategy, my_sharpe_str, qr_sharpe))
        f.write("\n## CO-OC Backtest Metrics\n\n")
        for key, value in co_oc_metrics.items():
            f.write(f"- {key}: {value}\n")
    print(f"Comparison file saved to {output_filename}")

def plot_backtest(returns, universe_name):
    co_oc_returns = returns['CO-OC']
    equity_curve = (1 + co_oc_returns).cumprod()
    previous_peaks = equity_curve.cummax()
    drawdown = (equity_curve - previous_peaks) / previous_peaks
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(10, 8))
    ax1.plot(equity_curve.index, equity_curve, label="Equity Curve")
    ax1.set_title(f"CO-OC Strategy Backtest: {universe_name}")
    ax1.set_ylabel("Cumulative Returns")
    ax1.grid(True)
    ax2.plot(drawdown.index, drawdown, label="Drawdown", color='red')
    ax2.fill_between(drawdown.index, drawdown, 0, color='red', alpha=0.3)
    ax2.set_ylabel("Drawdown")
    ax2.set_xlabel("Date")
    ax2.grid(True)
    plt.tight_layout()
    if not os.path.exists("plots"):
        os.makedirs("plots")
    output_filename = f"plots/backtest_{universe_name.lower()}.png"
    plt.savefig(output_filename)
    plt.close()

def plot_backtest_with_fees(returns, weights, universe_name):
    co_oc_returns = returns['CO-OC']
    turnover_df = pd.DataFrame(index=weights.index)
    for ticker in weights.columns:
        turnover_df[ticker] = (weights[ticker].fillna(0) - weights[ticker].shift(1).fillna(0)).abs()
    daily_turnover = turnover_df.sum(axis=1)
    fee_assumptions = {'Low (1bps)': 0.0001, 'Medium (5bps)': 0.0005, 'High (10bps)': 0.0010}
    plt.figure(figsize=(10, 6))
    equity_curve_no_fees = (1 + co_oc_returns).cumprod()
    plt.plot(equity_curve_no_fees.index, equity_curve_no_fees, label="Net Returns (No Fees)")
    for name, fee in fee_assumptions.items():
        daily_cost = daily_turnover * fee
        returns_after_fees = co_oc_returns - daily_cost
        equity_curve = (1 + returns_after_fees).cumprod()
        plt.plot(equity_curve.index, equity_curve, label=f"Net Returns - {name}")
    plt.title(f"CO-OC Strategy with Transaction Costs: {universe_name}")
    plt.ylabel("Cumulative Returns")
    plt.xlabel("Date")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    if not os.path.exists("plots"):
        os.makedirs("plots")
    output_filename = f"plots/backtest_fees_{universe_name.lower()}.png"
    plt.savefig(output_filename)
    plt.close()

def main():
    print(f"--- Running Analysis for {UNIVERSE} Universe ---")
    raw_data = download_data(ticker_universe, adjust_for_dividends=ADJUST_FOR_DIVIDENDS)
    if not raw_data or len(next(iter(raw_data.values()))) < 50:
        print(f"Skipping analysis for {UNIVERSE} universe: Insufficient data history.")
        generate_comparison_file(UNIVERSE, pd.DataFrame(), { "Result": "Insufficient data for backtest." })
        return
    signals, holding_returns = get_strategy_returns(raw_data)
    strategy_returns, all_weights = run_backtest(signals, holding_returns)
    stats_df = analyze_results(strategy_returns)
    co_oc_metrics = get_backtest_metrics(strategy_returns, all_weights.get('CO-OC'))
    generate_comparison_file(UNIVERSE, stats_df, co_oc_metrics)
    if 'CO-OC' in strategy_returns and not strategy_returns['CO-OC'].empty:
        plot_backtest(strategy_returns, UNIVERSE)
        plot_backtest_with_fees(strategy_returns, all_weights['CO-OC'], UNIVERSE)

if __name__ == "__main__":
    universes_to_run = ["Biotech", "Financials", "Futures"]
    for universe in universes_to_run:
        UNIVERSE = universe
        ticker_universe = TICKERS[UNIVERSE]
        main()