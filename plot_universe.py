import yfinance as yf
import matplotlib.pyplot as plt
import pandas as pd
import argparse

# --- Ticker Definitions ---
TICKERS = {
    "Biotech": ["ARKG", "XBI", "IBB"],
    "Financials": ["IYF", "XLF", "VFH", "FNCL"],
    "Futures": ["ES=F", "YM=F", "NQ=F", "RTY=F"], # Removed EMD=F and NKD=F due to very different histories for plotting
}

def plot_universe_performance(universe_name):
    """
    Downloads and plots the normalized closing prices for a given ETF universe.
    """
    if universe_name not in TICKERS:
        print(f"Error: Universe '{universe_name}' not recognized. Please choose from {list(TICKERS.keys())}.")
        return

    tickers_to_plot = TICKERS[universe_name]
    print(f"Downloading data for {universe_name} universe: {', '.join(tickers_to_plot)}")
    
    # Download historical data
    data = yf.download(tickers_to_plot, start="2007-01-01")['Close']
    
    if data.empty:
        print("Could not download data. Please check tickers and network connection.")
        return
        
    # Normalize each ticker individually
    normalized_data = pd.DataFrame(index=data.index)
    for ticker in data.columns:
        first_valid_price = data[ticker].dropna().iloc[0]
        normalized_data[ticker] = data[ticker] / first_valid_price
    
    # Plotting
    plt.figure(figsize=(14, 8))
    for ticker in normalized_data.columns:
        plt.plot(normalized_data.index, normalized_data[ticker], label=ticker)
        
    plt.title(f"{universe_name} Universe: Normalized Performance")
    plt.xlabel("Date")
    plt.ylabel("Normalized Price (starting at 1)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    
    # Ensure plots directory exists
    if not os.path.exists("plots"):
        os.makedirs("plots")

    # Save the plot
    output_filename = f"plots/{universe_name.lower()}_performance.png"
    plt.savefig(output_filename)
    
    print(f"Plot saved successfully as '{output_filename}'")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Plot normalized performance for a given ETF/Futures universe.")
    parser.add_argument("universe", type=str, help=f"The universe to plot. Choices: {list(TICKERS.keys())}")
    args = parser.parse_args()
    
    plot_universe_performance(args.universe)