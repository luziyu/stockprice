import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Page title
st.title("Stock Price Comparison")

# Sidebar controls
tickers_input = st.sidebar.text_area(
    "Stock Tickers (one per line or comma-separated)", 
    value="VOO\nQQQ\nSPY"
)
start_date = st.sidebar.date_input("Start Date", pd.to_datetime("2015-01-01"))
end_date = st.sidebar.date_input("End Date", pd.to_datetime("today"))
run_button = st.sidebar.button("Run Analysis")

# Download data
@st.cache_data
def load_data(tickers, start, end):
    """Load data for multiple tickers and normalize to base 100"""
    all_data = {}
    
    for ticker in tickers:
        ticker = ticker.strip()
        if ticker:
            try:
                data = yf.download(ticker, start=start, end=end, progress=False)
                if not data.empty:
                    # Handle both single and multi-ticker downloads
                    if isinstance(data.columns, pd.MultiIndex):
                        close_data = data["Close"][ticker]
                    else:
                        close_data = data["Close"]
                    all_data[ticker] = close_data
            except Exception as e:
                st.warning(f"Could not load data for {ticker}: {e}")
    
    if not all_data:
        return None
    
    # Create DataFrame with all tickers using concat for proper index alignment
    df = pd.concat(all_data, axis=1)
    df.columns = list(all_data.keys())
    
    # Drop rows with any NaN values to ensure clean comparison
    df = df.dropna()
    
    if df.empty:
        return None
    
    # Normalize to base 100 (starting value = 100)
    normalized_df = df.apply(lambda x: (x / x.iloc[0]) * 100 if x.iloc[0] != 0 else x)
    
    return df, normalized_df

if run_button:
    # Parse tickers
    tickers = [t.strip() for t in tickers_input.replace(',', '\n').split('\n') if t.strip()]
    
    if not tickers:
        st.error("Please enter at least one stock ticker.")
    else:
        result = load_data(tickers, start_date, end_date)
        
        if result is None:
            st.error("No data could be loaded for the specified tickers.")
        else:
            actual_prices, normalized_prices = result
            
            # Plot normalized prices
            st.subheader("Normalized Price Comparison (Base 100)")
            fig1, ax1 = plt.subplots(figsize=(10, 6))
            for ticker in normalized_prices.columns:
                ax1.plot(normalized_prices.index, normalized_prices[ticker], label=ticker, linewidth=2)
            ax1.set_xlabel("Date")
            ax1.set_ylabel("Normalized Price (Base 100)")
            ax1.set_title("Stock Price Comparison (Normalized)")
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            st.pyplot(fig1)
            
            # Plot actual prices
            st.subheader("Actual Close Prices")
            fig2, ax2 = plt.subplots(figsize=(10, 6))
            for ticker in actual_prices.columns:
                ax2.plot(actual_prices.index, actual_prices[ticker], label=ticker, linewidth=2)
            ax2.set_xlabel("Date")
            ax2.set_ylabel("Close Price (USD)")
            ax2.set_title("Actual Stock Prices")
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            st.pyplot(fig2)
            
            # Show statistics
            st.subheader("Performance Statistics")
            stats = pd.DataFrame({
                'Ticker': normalized_prices.columns,
                'Start Price': [actual_prices[col].iloc[0] for col in actual_prices.columns],
                'End Price': [actual_prices[col].iloc[-1] for col in actual_prices.columns],
                'Total Return (%)': [(normalized_prices[col].iloc[-1] - 100) for col in normalized_prices.columns],
            })
            st.dataframe(stats.set_index('Ticker'))
            
            # Show data table
            st.subheader("Normalized Price Data")
            st.dataframe(normalized_prices.reset_index())
else:
    st.info("Click 'Run Analysis' to load and display the data.")