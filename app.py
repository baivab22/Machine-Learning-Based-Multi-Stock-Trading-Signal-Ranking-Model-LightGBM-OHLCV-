import streamlit as st
import pandas as pd
import joblib

# Load data
predictions_df = pd.read_csv("predictions_with_reasons.csv", encoding="utf-8-sig")
top5_df = pd.read_csv("top5_buy.csv", encoding="utf-8-sig")

# Title
st.title("📈 Stock Signal & Strategy App")

# Section: Top 5 Buys
st.header("🔥 Top 5 Stocks to Buy Now")
st.dataframe(top5_df[["symbol", "reason"]])

# Download button for Top 5
csv_top5 = top5_df.to_csv(index=False, encoding="utf-8-sig")
st.download_button("⬇ Download Top 5 Stocks CSV", data=csv_top5, file_name="top5_buy.csv", mime="text/csv")

# Search section
st.header("🔍 Search Stock Signal & Strategy")
search_symbol = st.text_input("Enter Stock Symbol (e.g., AAPL, TSLA):").upper()

if search_symbol:
    stock_data = predictions_df[predictions_df["symbol"].str.upper() == search_symbol]
    if not stock_data.empty:
        latest_row = stock_data.iloc[-1]
        st.subheader(f"Signal for {search_symbol}")
        st.write(f"**Signal:** {'Buy' if latest_row['signal'] == 1 else 'Sell' if latest_row['signal'] == -1 else 'Hold'}")
        st.write(f"**Reason:** {latest_row['reason']}")

        # Strategy
        def strategy_for_investor(row):
            if row["signal"] == 1:
                return {
                    "short_term": "Buy for quick gains; monitor daily charts.",
                    "long_term": "Add gradually; watch fundamentals.",
                    "trader": "Enter now with intraday targets and stop loss."
                }
            elif row["signal"] == -1:
                return {
                    "short_term": "Avoid buying; short only if skilled.",
                    "long_term": "Wait for reversal before adding.",
                    "trader": "Consider shorting but watch for reversal."
                }
            else:
                return {
                    "short_term": "Stay on sidelines.",
                    "long_term": "Hold existing positions.",
                    "trader": "Avoid new trades; market indecisive."
                }

        strategies = strategy_for_investor(latest_row)
        st.subheader("📊 Strategy Suggestions")
        st.write(f"**Short-term:** {strategies['short_term']}")
        st.write(f"**Long-term:** {strategies['long_term']}")
        st.write(f"**Trader:** {strategies['trader']}")

        # Download button for full predictions
        csv_predictions = stock_data.to_csv(index=False, encoding="utf-8-sig")
        st.download_button(f"⬇ Download Predictions for {search_symbol}",
                           data=csv_predictions,
                           file_name=f"{search_symbol}_predictions.csv",
                           mime="text/csv")
    else:
        st.warning("Symbol not found in predictions.")
