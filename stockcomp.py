import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# Page title
st.title("VOO Close Price vs Time")

# Sidebar controls
start_date = st.sidebar.date_input("Start Date", pd.to_datetime("2015-01-01"))
end_date = st.sidebar.date_input("End Date", pd.to_datetime("today"))

# Rerun button
if st.sidebar.button("Rerun"):
    st.rerun()

# Download data
@st.cache_data
def load_data(start, end):
    data = yf.download("VOO", start=start, end=end)
    return data

data = load_data(start_date, end_date)

# Extract Close price
close_price = data["Close"]

# Plot
fig, ax = plt.subplots()
ax.plot(close_price.index, close_price.values)
ax.set_xlabel("Date")
ax.set_ylabel("Close Price (USD)")
ax.set_title("VOO Close Price Over Time")
ax.grid(True)

st.pyplot(fig)

# Show data table
st.subheader("VOO Close Price Data")
st.dataframe(close_price.reset_index())
