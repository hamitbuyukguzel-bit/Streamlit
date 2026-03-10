import streamlit as st
import yfinance as yf
import pandas as pd
import pandas_ta as ta
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Page Configuration
st.set_page_config(page_title="EcoRisk Sentinel", layout="wide")

class EcoRiskApp:
    def __init__(self):
        self.tickers = {
            "Equities": "^GSPC",    # S&P 500
            "Volatility": "^VIX",   # Fear Index
            "Currency": "EURUSD=X", 
            "Yield (10Y)": "^TNX",  # US 10-Year Treasury
            "Gold": "GC=F"
        }

    def fetch_data(self, ticker, period="1mo"):
        data = yf.download(ticker, period=period, interval="1d")
        return data

    def calculate_risk_score(self, v_index, spy_data):
        """Simple Logic: Higher VIX + Negative Momentum = High Risk"""
        latest_vix = v_index['Close'].iloc[-1]
        
        # Calculate RSI for S&P 500
        spy_data.ta.rsi(append=True)
        latest_rsi = spy_data['RSI_14'].iloc[-1]
        
        # Risk Scoring (0-100)
        risk_score = (latest_vix * 2) + (100 - latest_rsi) / 2
        return min(max(risk_score, 0), 100)

    def run(self):
        st.title("🌐 EcoRisk Sentinel: Real-Time Economic Risk Monitor")
        st.markdown("---")

        # Sidebar for Asset Selection
        st.sidebar.header("Market Parameters")
        asset_class = st.sidebar.selectbox("Select Benchmark", list(self.tickers.keys()))
        
        # Data Retrieval
        with st.spinner('Fetching real-time market data...'):
            benchmark_data = self.fetch_data(self.tickers[asset_class])
            vix_data = self.fetch_data(self.tickers["Volatility"])
            
            risk_val = self.calculate_risk_score(vix_data, benchmark_data)

        # Layout Columns
        col1, col2 = st.columns([1, 2])

        with col1:
            st.metric("System Risk Index", f"{risk_val:.2f}/100")
            if risk_val > 60:
                st.error("⚠️ HIGH RISK: Defensive Posture Recommended")
            elif risk_val > 40:
                st.warning("⚖️ NEUTRAL: Monitor Volatility")
            else:
                st.success("✅ LOW RISK: Risk-On Environment")

            st.write("### Component Drivers")
            st.info(f"VIX Level: {vix_data['Close'].iloc[-1]:.2f}")
            st.info(f"Asset RSI: {benchmark_data['RSI_14'].iloc[-1]:.2f}")

        with col2:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=benchmark_data.index, y=benchmark_data['Close'], name='Price'))
            fig.update_layout(title=f"{asset_class} Performance", template="plotly_dark")
            st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    app = EcoRiskApp()
    app.run()
