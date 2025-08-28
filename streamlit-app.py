# app.py
import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="个人投资总资产追踪工具", layout="wide")

st.title("📈 个人投资总资产变化追踪工具")

# 输入框
portfolio_text = st.text_area(
    "输入资产 (格式: TICKER+SHARES+AVERAGE_PRICE，每行一个)",
    value="AAPL+10+150\nTSLA+5+700",
    height=150,
)

if st.button("更新数据"):
    lines = portfolio_text.strip().split("\n")
    records = []

    for line in lines:
        try:
            ticker, shares, avg_price = line.strip().split("+")
            shares = float(shares)
            avg_price = float(avg_price)
            records.append([ticker.upper(), shares, avg_price])
        except:
            st.error(f"输入格式错误: {line}")

    if records:
        df = pd.DataFrame(records, columns=["Ticker", "Shares", "AvgPrice"])

        # 获取最新价格
        latest_prices = {}
        for ticker in df["Ticker"]:
            try:
                data = yf.Ticker(ticker).history(period="5d")
                latest_prices[ticker] = data["Close"].iloc[-1]
            except:
                latest_prices[ticker] = None

        df["LastPrice"] = df["Ticker"].map(latest_prices)
        df["Cost"] = df["Shares"] * df["AvgPrice"]
        df["Value"] = df["Shares"] * df["LastPrice"]
        df["ProfitRate"] = (df["Value"] - df["Cost"]) / df["Cost"]

        # 显示表格
        st.subheader("持仓明细")
        st.dataframe(
            df.style.format(
                {
                    "AvgPrice": "{:.2f}",
                    "LastPrice": "{:.2f}",
                    "Cost": "{:.2f}",
                    "Value": "{:.2f}",
                    "ProfitRate": "{:.2%}",
                }
            )
        )

        # 总览
        total_cost = df["Cost"].sum()
        total_value = df["Value"].sum()
        total_profit_rate = (total_value - total_cost) / total_cost

        st.subheader("总览")
        st.write(f"💰 总投资成本: **${total_cost:,.2f}**")
        st.write(f"📊 总市值: **${total_value:,.2f}**")
        st.write(f"📈 总体盈利率: **{total_profit_rate:.2%}**")
