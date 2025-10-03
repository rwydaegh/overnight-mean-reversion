# Overnight Mean-Reversion Strategy Backtest

This project contains a Python-based implementation and analysis of the "Overnight Mean-Reversion" (CO-OC) trading strategy, as described in the `strat.md` article.

It includes a full backtest of the strategy, performance analysis across different asset universes, and visualization of the results.

## Files

-   `strategy.py`: The main script to run the backtest for all universes. It calculates performance statistics, annualized turnover, and generates equity curve plots, including a version with estimated transaction costs.
-   `plot_universe.py`: A utility script to plot the normalized historical performance of assets within a specific universe.
-   `comparison.md`: A markdown file comparing the results of this implementation with the original `strat.md` article.
-   `requirements.txt`: A list of the necessary Python packages to run the scripts.
-   `plots/`: A directory where all generated charts are saved.
-   `data_cache/`: A directory where downloaded price data is cached to speed up subsequent runs.

## How to Run

### 1. Install Dependencies

First, ensure you have the required Python packages installed.

```bash
pip install -r requirements.txt
```

### 2. Run the Full Strategy Backtest

To run the complete analysis across all universes (Biotech, Financials, and Futures), execute the `strategy.py` script.

```bash
python strategy.py
```

This will print the performance statistics to the console and save all generated plots to the `plots/` directory.

### 3. Plot Performance for a Specific Universe

To generate a normalized performance plot for a single universe, run the `plot_universe.py` script with the universe name as an argument.

**Example for the Biotech universe:**

```bash
python plot_universe.py Biotech
```

**Example for the Financials universe:**

```bash
python plot_universe.py Financials
```

## Configuration

You can modify the behavior of the main backtest in `strategy.py` by changing the boolean flags at the top of the file:

-   `USE_CACHE`: Set to `True` to use cached data; `False` to re-download.
-   `ADJUST_FOR_DIVIDENDS`: Set to `True` to use dividend-adjusted prices.
-   `USE_COMMON_START_DATE`: Set to `True` to run the backtest only over the period where all assets in a universe have data. Set to `False` to use the full history of each asset.