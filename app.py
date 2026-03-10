"""
ENKI INTELLIGENCE V1
Market Intelligence Dashboard — powered by Claude + yfinance
By Kaiser | uncrownedkaiser
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from modules.market_data import (
    get_price_history, get_fundamentals, get_recent_news,
    format_large_number, format_pct, format_ratio
)
from modules.intelligence import (
    get_ticker_sentiment, get_sector_pulse, get_deep_dive
)

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Enki Intelligence V1",
    page_icon="𒀭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── GLOBAL CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600;900&family=Share+Tech+Mono&family=Crimson+Pro:ital,wght@0,300;0,400;1,400&display=swap');

html, body, [class*="css"] {
    background-color: #06060D !important;
    color: #B8B8D0 !important;
    font-family: 'Share Tech Mono', monospace !important;
}
.stApp { background-color: #06060D !important; }
.block-container { padding-top: 1.5rem !important; max-width: 1400px !important; }

section[data-testid="stSidebar"] {
    background-color: #0B0B14 !important;
    border-right: 1px solid #1E1E2E !important;
}
section[data-testid="stSidebar"] * { color: #B8B8D0 !important; }

.stTextInput > div > div > input,
.stSelectbox > div > div > div {
    background-color: #10101A !important;
    border: 1px solid #1E1E2E !important;
    color: #E8E8F4 !important;
    border-radius: 0 !important;
}

.stButton > button {
    background-color: #10101A !important;
    border: 1px solid #C9A84C !important;
    color: #C9A84C !important;
    border-radius: 0 !important;
    font-family: 'Share Tech Mono', monospace !important;
    letter-spacing: 2px !important;
    font-size: 11px !important;
}
.stButton > button:hover {
    background-color: #C9A84C !important;
    color: #06060D !important;
}

.stTabs [data-baseweb="tab-list"] {
    background-color: #0B0B14 !important;
    border-bottom: 1px solid #1E1E2E !important;
    gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    background-color: transparent !important;
    color: #4A4A68 !important;
    border-radius: 0 !important;
    padding: 10px 24px !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 11px !important;
    letter-spacing: 2px !important;
}
.stTabs [aria-selected="true"] {
    background-color: #10101A !important;
    color: #C9A84C !important;
    border-bottom: 2px solid #C9A84C !important;
}

[data-testid="metric-container"] {
    background-color: #10101A !important;
    border: 1px solid #1E1E2E !important;
    padding: 16px !important;
    border-radius: 0 !important;
}
[data-testid="metric-container"] label {
    color: #4A4A68 !important;
    font-size: 10px !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
}
[data-testid="stMetricValue"] { color: #C9A84C !important; font-family: 'Cinzel', serif !important; }

hr { border-color: #1E1E2E !important; }
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: #06060D; }
::-webkit-scrollbar-thumb { background: #2A2A3E; }

.section-hdr {
    font-size: 10px;
    letter-spacing: 4px;
    color: #C9A84C;
    text-transform: uppercase;
    padding-bottom: 10px;
    border-bottom: 1px solid #1E1E2E;
    margin-bottom: 14px;
}
.signal-item {
    padding: 8px 12px;
    margin: 4px 0;
    background: #0B0B14;
    border-left: 2px solid #3DB87A;
    font-size: 12px;
}
.risk-item {
    padding: 8px 12px;
    margin: 4px 0;
    background: #0B0B14;
    border-left: 2px solid #C84C4C;
    font-size: 12px;
}
.news-card {
    padding: 12px 16px;
    margin: 6px 0;
    background: #10101A;
    border: 1px solid #1E1E2E;
}
.fund-table { width: 100%; border-collapse: collapse; }
.fund-table td { padding: 8px 12px; border-bottom: 1px solid #1E1E2E; font-size: 12px; }
.fund-table td:first-child { color: #4A4A68; }
.fund-table td:last-child { color: #E8E8F4; text-align: right; }
.badge { display: inline-block; padding: 2px 10px; font-size: 10px; letter-spacing: 2px; text-transform: uppercase; }
.badge-bull { background: rgba(61,184,122,0.1); color: #3DB87A; border: 1px solid #3DB87A; }
.badge-bear { background: rgba(200,76,76,0.1); color: #C84C4C; border: 1px solid #C84C4C; }
.badge-neutral { background: rgba(201,168,76,0.1); color: #C9A84C; border: 1px solid #C9A84C; }
.badge-mixed { background: rgba(200,124,61,0.1); color: #C87C3D; border: 1px solid #C87C3D; }
</style>
""", unsafe_allow_html=True)


# ── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:16px 0 24px;'>
        <div style='font-size:9px;letter-spacing:4px;color:#6B4E1A;text-transform:uppercase;margin-bottom:4px;'>𒀭𒂗𒆠</div>
        <div style='font-family:Cinzel,serif;font-size:1.4rem;font-weight:900;color:#E8E8F4;letter-spacing:3px;'>ENKI</div>
        <div style='font-size:9px;letter-spacing:3px;color:#4A4A68;text-transform:uppercase;'>Intelligence V1</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='font-size:9px;letter-spacing:3px;color:#C9A84C;text-transform:uppercase;margin-bottom:6px;'>API KEY</div>", unsafe_allow_html=True)
    api_key_input = st.text_input("API Key", type="password", placeholder="sk-ant-...", label_visibility="collapsed")
    if api_key_input:
        st.session_state["api_key"] = api_key_input
        st.markdown("<div style='font-size:10px;color:#3DB87A;'>✓ Key active</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div style='font-size:10px;color:#4A4A68;'>Enter key to enable AI</div>", unsafe_allow_html=True)

    st.divider()
    st.markdown("<div style='font-size:9px;letter-spacing:3px;color:#C9A84C;text-transform:uppercase;margin-bottom:8px;'>QUICK TICKERS</div>", unsafe_allow_html=True)
    quick = ["NVDA", "MSFT", "AAPL", "TSLA", "META", "AMZN", "GOOG", "AMD"]
    c1, c2 = st.columns(2)
    for i, t in enumerate(quick):
        with (c1 if i % 2 == 0 else c2):
            if st.button(t, key=f"q_{t}"):
                st.session_state["active_ticker"] = t

    st.divider()
    st.markdown("""
    <div style='font-size:9px;color:#2A2A3E;line-height:2;'>
    Enki held all knowledge in the deep water beneath reality. Depth is the moat.<br><br>
    Built by Kaiser · uncrownedkaiser<br>
    Not financial advice.
    </div>
    """, unsafe_allow_html=True)


# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='padding:0 0 20px;border-bottom:1px solid #2A2A3E;margin-bottom:24px;'>
    <div style='font-size:9px;letter-spacing:5px;color:#6B4E1A;text-transform:uppercase;margin-bottom:6px;'>𒀭𒂗𒆠 · KAISER MARKET INTELLIGENCE</div>
    <div style='font-family:Cinzel,serif;font-size:2.4rem;font-weight:900;color:#E8E8F4;letter-spacing:4px;line-height:1;'>
        ENKI <span style='color:#C9A84C;'>INTELLIGENCE</span>
    </div>
    <div style='font-family:Crimson Pro,serif;font-style:italic;font-size:1rem;color:#4A4A68;margin-top:4px;'>
        Live market signals. Sector pulse. Deep equity analysis.
    </div>
</div>
""", unsafe_allow_html=True)

# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📡  TICKER INTEL", "🌐  SECTOR PULSE", "🔬  DEEP DIVE"])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1: TICKER INTEL
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    col_i, col_b = st.columns([5, 1])
    with col_i:
        default_t = st.session_state.get("active_ticker", "NVDA")
        ticker = st.text_input("Ticker", value=default_t, placeholder="e.g. NVDA", label_visibility="collapsed").upper().strip()
    with col_b:
        analyze = st.button("ANALYZE", use_container_width=True, key="btn_analyze")

    if analyze and ticker:
        with st.spinner(f"Loading {ticker}..."):
            fund = get_fundamentals(ticker)
            price_df = get_price_history(ticker, "6mo")
            news = get_recent_news(ticker)

        company_name = fund.get("name", ticker)
        st.markdown(f"<div class='section-hdr'>— {company_name} · {ticker}</div>", unsafe_allow_html=True)

        # Metrics row
        m1, m2, m3, m4, m5 = st.columns(5)
        curr = fund.get("current_price", "N/A")
        prev = fund.get("previous_close", "N/A")
        try:
            chg = float(curr) - float(prev)
            chg_pct = chg / float(prev) * 100
            delta = f"{chg:+.2f} ({chg_pct:+.2f}%)"
        except Exception:
            delta = None
        m1.metric("Price", f"${curr}" if curr != "N/A" else "N/A", delta)
        m2.metric("Market Cap", format_large_number(fund.get("market_cap")))
        m3.metric("P/E", format_ratio(fund.get("pe_ratio"), 1))
        m4.metric("52W High", f"${fund.get('52w_high','N/A')}")
        m5.metric("52W Low", f"${fund.get('52w_low','N/A')}")

        st.markdown("<br>", unsafe_allow_html=True)
        col_chart, col_sent = st.columns([3, 2])

        # Price chart
        with col_chart:
            st.markdown("<div class='section-hdr'>— Price History (6M)</div>", unsafe_allow_html=True)
            if not price_df.empty:
                fig = go.Figure()
                fig.add_trace(go.Candlestick(
                    x=price_df.index, open=price_df["Open"], high=price_df["High"],
                    low=price_df["Low"], close=price_df["Close"],
                    increasing_line_color="#3DB87A", decreasing_line_color="#C84C4C", name=ticker,
                ))
                fig.add_trace(go.Bar(
                    x=price_df.index, y=price_df["Volume"],
                    marker_color="rgba(201,168,76,0.12)", name="Volume", yaxis="y2",
                ))
                fig.update_layout(
                    paper_bgcolor="#10101A", plot_bgcolor="#10101A",
                    font=dict(family="Share Tech Mono", color="#B8B8D0", size=10),
                    xaxis=dict(gridcolor="#1E1E2E", rangeslider_visible=False),
                    yaxis=dict(gridcolor="#1E1E2E", side="right"),
                    yaxis2=dict(overlaying="y", side="left", showgrid=False, showticklabels=False),
                    legend=dict(bgcolor="rgba(0,0,0,0)"),
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=300,
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("Price data unavailable.")

        # Sentiment
        with col_sent:
            st.markdown("<div class='section-hdr'>— AI Sentiment</div>", unsafe_allow_html=True)
            if st.session_state.get("api_key"):
                with st.spinner("Analyzing..."):
                    sent = get_ticker_sentiment(ticker, company_name)
                score = sent.get("score", 0)
                label = sent.get("label", "Neutral")
                momentum = sent.get("momentum", "Steady")
                sc = "#3DB87A" if score > 30 else ("#C84C4C" if score < -30 else "#C9A84C")
                gauge = (score + 100) / 200 * 100
                st.markdown(f"""
                <div style='text-align:center;padding:16px;background:#10101A;border:1px solid #1E1E2E;margin-bottom:10px;'>
                    <div style='font-family:Cinzel,serif;font-size:3rem;font-weight:900;color:{sc};line-height:1;'>{score:+d}</div>
                    <div style='font-size:9px;letter-spacing:3px;color:#4A4A68;margin-top:4px;'>{label} · {momentum}</div>
                </div>
                <div style='background:#0B0B14;height:3px;margin-bottom:12px;'>
                    <div style='background:{sc};height:3px;width:{gauge}%;'></div>
                </div>
                <div style='font-size:11px;color:#B8B8D0;margin-bottom:10px;line-height:1.6;'>{sent.get("summary","")}</div>
                """, unsafe_allow_html=True)
                if sent.get("signals"):
                    st.markdown("<div style='font-size:9px;letter-spacing:2px;color:#3DB87A;margin-bottom:6px;'>BULLISH SIGNALS</div>", unsafe_allow_html=True)
                    for s in sent["signals"]:
                        st.markdown(f"<div class='signal-item'>▲ {s}</div>", unsafe_allow_html=True)
                if sent.get("risks"):
                    st.markdown("<div style='font-size:9px;letter-spacing:2px;color:#C84C4C;margin:10px 0 6px;'>RISK FACTORS</div>", unsafe_allow_html=True)
                    for r in sent["risks"]:
                        st.markdown(f"<div class='risk-item'>▼ {r}</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div style='background:#10101A;border:1px solid #1E1E2E;padding:24px;text-align:center;color:#4A4A68;font-size:11px;'>Enter API key in sidebar<br>to enable AI sentiment</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        col_f, col_n = st.columns(2)

        # Fundamentals
        with col_f:
            st.markdown("<div class='section-hdr'>— Fundamentals</div>", unsafe_allow_html=True)
            rows = [
                ("Sector", fund.get("sector","N/A")),
                ("Industry", fund.get("industry","N/A")),
                ("Revenue", format_large_number(fund.get("revenue"))),
                ("Revenue Growth", format_pct(fund.get("revenue_growth"))),
                ("Gross Margin", format_pct(fund.get("gross_margins"))),
                ("Operating Margin", format_pct(fund.get("operating_margins"))),
                ("Net Margin", format_pct(fund.get("profit_margins"))),
                ("ROE", format_pct(fund.get("roe"))),
                ("Debt / Equity", format_ratio(fund.get("debt_equity"))),
                ("Free Cash Flow", format_large_number(fund.get("free_cashflow"))),
                ("EV / EBITDA", format_ratio(fund.get("ev_ebitda"))),
                ("P/S", format_ratio(fund.get("ps_ratio"))),
                ("P/B", format_ratio(fund.get("pb_ratio"))),
                ("Beta", str(fund.get("beta","N/A"))),
                ("Div Yield", format_pct(fund.get("dividend_yield"))),
                ("Employees", f"{fund.get('employees','N/A'):,}" if isinstance(fund.get("employees"), int) else "N/A"),
            ]
            html = "<table class='fund-table'>"
            for l, v in rows:
                html += f"<tr><td>{l}</td><td>{v}</td></tr>"
            html += "</table>"
            st.markdown(html, unsafe_allow_html=True)

        # News + Analyst
        with col_n:
            st.markdown("<div class='section-hdr'>— Latest News</div>", unsafe_allow_html=True)
            for item in news[:6]:
                title = item.get("title","")
                pub = item.get("publisher","")
                url = item.get("url","#")
                link = f'<a href="{url}" target="_blank" style="color:#E8E8F4;text-decoration:none;">{title}</a>'
                summary = item.get("summary","")
                st.markdown(f"""
                <div class='news-card'>
                    <div style='color:#E8E8F4;font-size:13px;margin-bottom:4px;'>{link}</div>
                    <div style='color:#4A4A68;font-size:10px;letter-spacing:1px;'>{pub}</div>
                    {"<div style='font-size:11px;color:#4A4A68;margin-top:6px;'>"+summary[:120]+"...</div>" if summary else ""}
                </div>
                """, unsafe_allow_html=True)

            rec = str(fund.get("recommendation","")).upper()
            if rec and rec != "N/A":
                st.markdown("<br><div class='section-hdr'>— Analyst Consensus</div>", unsafe_allow_html=True)
                bc = "badge-bull" if "buy" in rec.lower() else ("badge-bear" if "sell" in rec.lower() else "badge-neutral")
                st.markdown(f"""
                <div style='padding:12px;background:#10101A;border:1px solid #1E1E2E;'>
                    <span class='badge {bc}'>{rec}</span>
                    <span style='color:#4A4A68;font-size:10px;margin-left:12px;'>{fund.get("analyst_count","N/A")} analysts</span>
                    <div style='margin-top:8px;font-size:12px;'>Target: <span style='color:#C9A84C;'>${fund.get("analyst_target","N/A")}</span></div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='background:#10101A;border:1px solid #1E1E2E;padding:40px;text-align:center;margin-top:16px;'>
            <div style='font-size:11px;color:#4A4A68;'>Enter a ticker above and click ANALYZE</div>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2: SECTOR PULSE
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    SECTORS = [
        "Technology", "Semiconductors", "Artificial Intelligence",
        "Energy", "Healthcare & Biotech", "Financials",
        "Consumer Discretionary", "Industrials", "Real Estate",
        "Defense & Aerospace", "Clean Energy", "Cloud Computing", "Cybersecurity",
    ]
    col_s, col_sb = st.columns([5, 1])
    with col_s:
        sector = st.selectbox("Sector", SECTORS, label_visibility="collapsed")
    with col_sb:
        run_sector = st.button("ANALYZE", use_container_width=True, key="btn_sector")

    if run_sector:
        if not st.session_state.get("api_key"):
            st.error("API key required. Enter in sidebar.")
        else:
            with st.spinner(f"Analyzing {sector} sector..."):
                pulse = get_sector_pulse(sector)

            direction = pulse.get("direction", "Mixed")
            score = pulse.get("score", 0)
            dc = {"Bull":"#3DB87A","Bear":"#C84C4C","Neutral":"#C9A84C","Mixed":"#C87C3D"}.get(direction,"#C9A84C")
            bmap = {"Bull":"badge-bull","Bear":"badge-bear","Neutral":"badge-neutral","Mixed":"badge-mixed"}

            col_sc, col_br = st.columns([1, 3])
            with col_sc:
                st.markdown(f"""
                <div style='background:#10101A;border:1px solid #1E1E2E;padding:24px;text-align:center;'>
                    <div style='font-size:9px;letter-spacing:3px;color:#4A4A68;text-transform:uppercase;margin-bottom:8px;'>{sector}</div>
                    <div style='font-family:Cinzel,serif;font-size:3.5rem;font-weight:900;color:{dc};line-height:1;'>{score:+d}</div>
                    <div style='margin-top:10px;'><span class='badge {bmap.get(direction,"badge-neutral")}'>{direction}</span></div>
                </div>
                """, unsafe_allow_html=True)
            with col_br:
                st.markdown(f"""
                <div style='background:#10101A;border:1px solid #1E1E2E;border-left:3px solid {dc};padding:20px;'>
                    <div style='font-size:9px;letter-spacing:3px;color:#4A4A68;text-transform:uppercase;margin-bottom:8px;'>MACRO READ</div>
                    <div style='font-size:13px;color:#B8B8D0;line-height:1.7;'>{pulse.get("brief","")}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            ct, ch = st.columns(2)
            with ct:
                st.markdown("<div class='section-hdr'>— Tailwinds</div>", unsafe_allow_html=True)
                for t in pulse.get("tailwinds", []):
                    st.markdown(f"<div class='signal-item'>▲ {t}</div>", unsafe_allow_html=True)
            with ch:
                st.markdown("<div class='section-hdr'>— Headwinds</div>", unsafe_allow_html=True)
                for h in pulse.get("headwinds", []):
                    st.markdown(f"<div class='risk-item'>▼ {h}</div>", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            co, cp = st.columns([3, 1])
            with co:
                st.markdown("<div class='section-hdr'>— 3–6 Month Outlook</div>", unsafe_allow_html=True)
                st.markdown(f"<div style='background:#10101A;border:1px solid #1E1E2E;padding:16px;font-size:13px;color:#B8B8D0;'>{pulse.get('outlook','N/A')}</div>", unsafe_allow_html=True)
            with cp:
                st.markdown("<div class='section-hdr'>— Tickers to Watch</div>", unsafe_allow_html=True)
                for p in pulse.get("top_picks", []):
                    st.markdown(f"<div style='background:#10101A;border:1px solid #1E1E2E;padding:10px 14px;margin:4px 0;font-family:Cinzel,serif;font-size:14px;color:#C9A84C;letter-spacing:2px;'>{p}</div>", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='background:#10101A;border:1px solid #1E1E2E;padding:40px;text-align:center;margin-top:16px;'>
            <div style='font-size:11px;color:#4A4A68;'>Select a sector and click ANALYZE</div>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3: DEEP DIVE
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    col_dd, col_ddb = st.columns([5, 1])
    with col_dd:
        dd_ticker = st.text_input("Deep Dive Ticker", value="NVDA", placeholder="e.g. MSFT", label_visibility="collapsed").upper().strip()
    with col_ddb:
        run_dive = st.button("DEEP DIVE", use_container_width=True, key="btn_dive")

    if run_dive:
        if not st.session_state.get("api_key"):
            st.error("API key required. Enter in sidebar.")
        elif dd_ticker:
            with st.spinner(f"Running full deep dive on {dd_ticker}... (~20–30s)"):
                fund = get_fundamentals(dd_ticker)
                company_name = fund.get("name", dd_ticker)
                report = get_deep_dive(dd_ticker, company_name, fund)

            st.markdown(f"<div class='section-hdr'>— {company_name} · {dd_ticker} · Full Analysis</div>", unsafe_allow_html=True)

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Market Cap", format_large_number(fund.get("market_cap")))
            m2.metric("P/E Ratio", format_ratio(fund.get("pe_ratio"), 1))
            m3.metric("Rev Growth", format_pct(fund.get("revenue_growth")))
            m4.metric("Analyst Target", f"${fund.get('analyst_target','N/A')}")

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"""
            <div style='background:#0F0F1A;border:1px solid #1E1E2E;padding:28px 32px;line-height:1.9;font-size:13px;'>
            {report.replace(chr(10), "<br>")}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='background:#10101A;border:1px solid #1E1E2E;padding:40px;text-align:center;margin-top:16px;'>
            <div style='font-size:11px;color:#4A4A68;'>Enter a ticker and click DEEP DIVE<br>to generate a full AI-powered equity report</div>
        </div>
        """, unsafe_allow_html=True)


# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown("""
<hr style='margin-top:40px;'>
<div style='font-size:9px;letter-spacing:3px;color:#2A2A3E;text-align:center;padding:16px 0;text-transform:uppercase;'>
𒀭𒂗𒆠 · Enki Intelligence V1 · Powered by Claude + yfinance · Built by Kaiser · Not financial advice
</div>
""", unsafe_allow_html=True)
