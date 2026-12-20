import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import anthropic
from openai import OpenAI
import os

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="India Stocks AI Desk",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for smooth Google Finance-like dark theme
st.markdown("""
<style>
    .stApp { background-color: #0E1117; color: #FAFAFA; }
    .metric-card {
        background-color: #1A1D29;
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #2A2D3A;
        margin-bottom: 12px;
    }
    .positive { color: #00C853; }
    .negative { color: #FF5252; }
    .index-title { font-size: 14px; color: #9CA3AF; margin-bottom: 4px; }
    .index-value { font-size: 24px; font-weight: 600; }
    .index-change { font-size: 14px; }
    h1, h2, h3 { color: #FAFAFA !important; }
</style>
""", unsafe_allow_html=True)

# ==================== SIDEBAR ====================
with st.sidebar:
    st.title("⚙️ Settings")
    st.markdown("### AI Model")
    ai_model = st.selectbox(
        "Choose AI Brain",
        ["Grok", "Claude", "ChatGPT"],
        index=0
    )
    
    st.markdown("---")
    st.markdown("### API Keys")
    st.caption("Keys are used only for this session and not stored.")
    
    grok_key = st.text_input("xAI Grok API Key", type="password", help="Get from https://console.x.ai")
    claude_key = st.text_input("Anthropic Claude API Key", type="password", help="Get from https://console.anthropic.com")
    openai_key = st.text_input("OpenAI API Key", type="password", help="Get from https://platform.openai.com")
    
    st.markdown("---")
    st.markdown("### Watchlist")
    default_watchlist = "RELIANCE.NS, TCS.NS, HDFCBANK.NS, INFY.NS, ICICIBANK.NS, BHARTIARTL.NS, SBIN.NS, ITC.NS, LT.NS, HINDUNILVR.NS"
    watchlist_input = st.text_area("NSE Tickers (comma separated)", value=default_watchlist, height=100)
    watchlist = [s.strip().upper() for s in watchlist_input.split(",") if s.strip()]

# ==================== HELPER FUNCTIONS ====================
@st.cache_data(ttl=300)
def get_quote(ticker):
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        hist = stock.history(period="2d")
        if hist.empty:
            return None
        current = hist['Close'].iloc[-1]
        prev = hist['Close'].iloc[-2] if len(hist) > 1 else current
        change = current - prev
        change_pct = (change / prev) * 100 if prev != 0 else 0
        return {
            "price": round(current, 2),
            "change": round(change, 2),
            "change_pct": round(change_pct, 2),
            "name": info.get("shortName", ticker.replace(".NS", ""))
        }
    except:
        return None

def get_index_card(ticker, name):
    data = get_quote(ticker)
    if not data:
        return f"**{name}** — Data unavailable"
    color = "positive" if data["change"] >= 0 else "negative"
    sign = "+" if data["change"] >= 0 else ""
    return f"""
    <div class="metric-card">
        <div class="index-title">{name}</div>
        <div class="index-value">{data['price']:,.2f}</div>
        <div class="index-change {color}">{sign}{data['change']:,.2f} ({sign}{data['change_pct']:.2f}%)</div>
    </div>
    """

def call_ai(model, prompt, system="You are a helpful Indian stock market research assistant. Be clear, accurate, and educational. Use simple language."):
    try:
        if model == "Grok":
            if not grok_key:
                return "Please enter your Grok API key in the sidebar."
            client = OpenAI(api_key=grok_key, base_url="https://api.x.ai/v1")
            response = client.chat.completions.create(
                model="grok-4",
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4
            )
            return response.choices[0].message.content

        elif model == "Claude":
            if not claude_key:
                return "Please enter your Claude API key in the sidebar."
            client = anthropic.Anthropic(api_key=claude_key)
            response = client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=1500,
                system=system,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text

        elif model == "ChatGPT":
            if not openai_key:
                return "Please enter your OpenAI API key in the sidebar."
            client = OpenAI(api_key=openai_key)
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4
            )
            return response.choices[0].message.content
    except Exception as e:
        return f"Error calling {model}: {str(e)}"

# ==================== MAIN DASHBOARD ====================
st.title("📈 India Stocks AI Desk")
st.caption("Smooth monitoring + multi-AI research (Claude • ChatGPT • Grok)")

# ----- Market Overview -----
st.subheader("Market Overview")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(get_index_card("^NSEI", "Nifty 50"), unsafe_allow_html=True)
with col2:
    st.markdown(get_index_card("^NSEBANK", "Nifty Bank"), unsafe_allow_html=True)
with col3:
    st.markdown(get_index_card("^CNXIT", "Nifty IT"), unsafe_allow_html=True)
with col4:
    st.markdown(get_index_card("^BSESN", "Sensex"), unsafe_allow_html=True)

# ----- Watchlist -----
st.subheader("My Watchlist")
if watchlist:
    quotes = []
    for t in watchlist:
        q = get_quote(t)
        if q:
            quotes.append({
                "Ticker": t.replace(".NS", ""),
                "Name": q["name"][:25],
                "Price": q["price"],
                "Change": q["change"],
                "Change %": q["change_pct"]
            })
    if quotes:
        df = pd.DataFrame(quotes)
        def color_change(val):
            color = '#00C853' if val >= 0 else '#FF5252'
            return f'color: {color}'
        styled = df.style.format({
            "Price": "{:.2f}",
            "Change": "{:+.2f}",
            "Change %": "{:+.2f}%"
        }).applymap(color_change, subset=["Change", "Change %"])
        st.dataframe(styled, use_container_width=True, hide_index=True)
    else:
        st.info("No valid tickers found in watchlist.")
else:
    st.info("Add tickers in the sidebar.")

# ----- AI Research Chat -----
st.subheader("AI Research Assistant")
st.caption(f"Currently using **{ai_model}**")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Ask about any Indian stock, sector, or market move..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner(f"{ai_model} is thinking..."):
            # Add market context to the prompt
            context = f"Current Indian market context (as of now):\n"
            for idx_ticker, idx_name in [("^NSEI", "Nifty 50"), ("^NSEBANK", "Bank Nifty")]:
                q = get_quote(idx_ticker)
                if q:
                    context += f"- {idx_name}: {q['price']} ({q['change_pct']:+.2f}%)\n"
            
            full_prompt = f"{context}\n\nUser question: {prompt}"
            response = call_ai(ai_model, full_prompt)
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})

# ----- Quick Research Buttons -----
st.markdown("---")
st.markdown("**Quick Research**")
qcol1, qcol2, qcol3 = st.columns(3)
with qcol1:
    if st.button("Why is the market moving today?"):
        st.session_state.quick = "Summarize today's key drivers for the Indian stock market (Nifty/Bank Nifty). Include any major news or FII/DII flows if known."
with qcol2:
    if st.button("Explain Nifty Bank move"):
        st.session_state.quick = "Explain the recent movement in Nifty Bank. What are the main reasons and what should a beginner watch?"
with qcol3:
    if st.button("Top sectors right now"):
        st.session_state.quick = "Which sectors are leading and lagging in the Indian market today? Give a simple overview."

if "quick" in st.session_state:
    with st.spinner(f"{ai_model} researching..."):
        response = call_ai(ai_model, st.session_state.quick)
        st.markdown(response)
    del st.session_state.quick

# Footer
st.markdown("---")
st.caption("Data via Yahoo Finance • AI responses are for research & learning only • Not financial advice")
