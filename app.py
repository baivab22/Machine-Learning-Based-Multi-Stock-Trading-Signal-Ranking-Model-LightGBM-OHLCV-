import streamlit as st
import pandas as pd
import joblib

# Load saved model, scaler, and features
model = joblib.load("lgb_model.pkl")
scaler = joblib.load("scaler.pkl")
features = joblib.load("features.pkl")

# Load the latest data (must be same preprocessed file from Colab)
df = pd.read_csv("merged_csv.csv")
df.columns = [c.strip().lower() for c in df.columns]
df.sort_values(by=['symbol', 'date'], inplace=True)

# Feature engineering (same as in Colab)
df['return_1d'] = df.groupby('symbol')['close'].pct_change()
df['ma_5'] = df.groupby('symbol')['close'].transform(lambda x: x.rolling(5).mean())
df['ma_20'] = df.groupby('symbol')['close'].transform(lambda x: x.rolling(20).mean())

gain = df.groupby('symbol')['close'].diff().clip(lower=0)
loss = -df.groupby('symbol')['close'].diff().clip(upper=0)
avg_gain = gain.rolling(14).mean()
avg_loss = loss.rolling(14).mean()
df['rsi_14'] = 100 - (100 / (1 + (avg_gain / avg_loss.replace(0, pd.NA))))

df.replace([float('inf'), float('-inf')], pd.NA, inplace=True)
df.dropna(inplace=True)

# Latest data per symbol
latest_df = df.groupby('symbol').tail(1).copy()

# Predict signals
latest_X = scaler.transform(latest_df[features])
pred_probs = model.predict_proba(latest_X)[:, 1]
latest_df['signal'] = ["Buy" if p > 0.6 else "Sell" if p < 0.4 else "Hold" for p in pred_probs]

# Simple reasons
def simple_reason(row):
    if row['signal'] == 'Buy':
        if row['rsi_14'] < 70 and row['ma_5'] > row['ma_20']:
            return "Uptrend with healthy momentum, price above short-term average."
        else:
            return "Uptrend detected, likely to continue."
    elif row['signal'] == 'Sell':
        if row['rsi_14'] > 70:
            return "Overbought conditions, possible pullback."
        else:
            return "Downtrend signs appearing."
    else:
        return "No strong movement expected, hold position."

latest_df['reason'] = latest_df.apply(simple_reason, axis=1)

# Top 5 Buy Picks
top_buys = latest_df[latest_df['signal'] == 'Buy'].copy()
top_buys['score'] = pred_probs
top_buys = top_buys.sort_values(by='score', ascending=False).head(5)

# Strategy suggestions
strategies = {
    "Short-Term": "Look for quick gains within days to weeks. Set stop-loss 3-5% below entry.",
    "Long-Term": "Focus on fundamentally strong companies and hold for months/years.",
    "Trader": "Trade the volatility; enter and exit based on intraday or short swing setups."
}

# ==============================
# Streamlit UI
# ==============================
st.set_page_config(page_title="Stock Signal Dashboard", layout="wide")
st.title("📈 Multi-Stock Signal & Recommendation Dashboard")

# Search bar
search_stock = st.text_input("🔍 Search Stock Symbol", value="AAPL").upper()

if search_stock in latest_df['symbol'].values:
    stock_info = latest_df[latest_df['symbol'] == search_stock].iloc[0]
    st.subheader(f"Signal for {search_stock}")
    st.metric(label="Signal", value=stock_info['signal'])
    st.write(f"**Reason:** {stock_info['reason']}")
else:
    st.warning("Stock symbol not found in data.")

# Top 5 buys
st.subheader("🔥 Top 5 Stocks to Buy Now")
st.table(top_buys[['symbol', 'close', 'signal', 'reason']])

# Strategy suggestions
st.subheader("📌 Strategy Suggestions")
for k, v in strategies.items():
    st.markdown(f"**{k}:** {v}")
