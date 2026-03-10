"""
enki/modules/intelligence.py
Claude-powered intelligence layer: sentiment, sector pulse, deep dive reports.
Uses Claude's web_search tool for live data.
"""

import anthropic
import json
import streamlit as st


def _get_client() -> anthropic.Anthropic:
    api_key = st.session_state.get("api_key") or st.secrets.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        raise ValueError("No Anthropic API key found. Please enter your key in the sidebar.")
    return anthropic.Anthropic(api_key=api_key)


def _run_with_search(system_prompt: str, user_prompt: str, max_tokens: int = 1500) -> str:
    """Runs a Claude query with web_search tool enabled. Returns text response."""
    client = _get_client()

    tools = [{"type": "web_search_20250305", "name": "web_search"}]

    messages = [{"role": "user", "content": user_prompt}]

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=max_tokens,
        system=system_prompt,
        tools=tools,
        messages=messages,
    )

    # Handle multi-turn tool use: keep looping until stop_reason is end_turn
    while response.stop_reason == "tool_use":
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                # Web search results are returned inline by the API
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": "Search completed.",
                })

        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=max_tokens,
            system=system_prompt,
            tools=tools,
            messages=messages,
        )

    # Extract text from final response
    text_parts = [block.text for block in response.content if hasattr(block, "text")]
    return "\n".join(text_parts).strip()


def get_ticker_sentiment(ticker: str, company_name: str) -> dict:
    """
    Returns sentiment analysis for a ticker.
    Output: { score: int (-100 to 100), label: str, summary: str, signals: list[str], risks: list[str] }
    """
    system = """You are Enki, a precision market intelligence engine. 
Analyze market sentiment using live web search. Be direct, data-driven, and concise.
Respond ONLY with valid JSON — no markdown, no explanation outside the JSON.
JSON schema: { "score": <int -100 to 100>, "label": <"Very Bearish"|"Bearish"|"Neutral"|"Bullish"|"Very Bullish">, "summary": <2-3 sentence market read>, "signals": [<up to 4 bullish signals>], "risks": [<up to 4 bearish signals>], "momentum": <"Accelerating"|"Steady"|"Decelerating"|"Reversing"> }"""

    user = f"""Search for the latest news, analyst opinions, and market sentiment for {company_name} (ticker: {ticker}).
Then provide your structured sentiment analysis JSON."""

    try:
        raw = _run_with_search(system, user, max_tokens=800)
        # Strip any accidental markdown fences
        clean = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
        return json.loads(clean)
    except Exception as e:
        return {
            "score": 0,
            "label": "Neutral",
            "summary": f"Unable to retrieve sentiment: {str(e)}",
            "signals": [],
            "risks": [],
            "momentum": "Steady",
        }


def get_sector_pulse(sector: str) -> dict:
    """
    Returns macro sector intelligence brief.
    Output: { direction: str, score: int, brief: str, tailwinds: list, headwinds: list, top_picks: list, outlook: str }
    """
    system = """You are Enki, a macro sector intelligence engine.
Search for the latest news and data on the requested sector.
Respond ONLY with valid JSON — no markdown, no explanation outside the JSON.
JSON schema: { "direction": <"Bull"|"Bear"|"Neutral"|"Mixed">, "score": <int -100 to 100>, "brief": <3-4 sentence macro read>, "tailwinds": [<up to 4 tailwinds>], "headwinds": [<up to 4 headwinds>], "top_picks": [<up to 3 ticker symbols worth watching>], "outlook": <"3-6 month directional view in 1 sentence"> }"""

    user = f"""Search for the latest macro trends, news, and analyst views on the {sector} sector.
Then return your structured sector pulse JSON."""

    try:
        raw = _run_with_search(system, user, max_tokens=900)
        clean = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
        return json.loads(clean)
    except Exception as e:
        return {
            "direction": "Mixed",
            "score": 0,
            "brief": f"Sector data unavailable: {str(e)}",
            "tailwinds": [],
            "headwinds": [],
            "top_picks": [],
            "outlook": "Insufficient data.",
        }


def get_deep_dive(ticker: str, company_name: str, fundamentals: dict) -> str:
    """
    Returns a full markdown-formatted company deep dive report.
    """
    system = """You are Enki, a senior equity intelligence analyst.
Produce a thorough, structured deep-dive report in clean markdown.
Use the provided fundamentals data and supplement with live web search for latest developments.
Format: Use ## headers, bullet points, and **bold** for key figures. Be analytically direct — no fluff."""

    # Summarize fundamentals to pass as context
    fund_summary = f"""
Company: {company_name} ({ticker})
Sector: {fundamentals.get('sector', 'N/A')} | Industry: {fundamentals.get('industry', 'N/A')}
Market Cap: {fundamentals.get('market_cap', 'N/A')} | P/E: {fundamentals.get('pe_ratio', 'N/A')} | Forward P/E: {fundamentals.get('forward_pe', 'N/A')}
Revenue: {fundamentals.get('revenue', 'N/A')} | Revenue Growth: {fundamentals.get('revenue_growth', 'N/A')}
Gross Margin: {fundamentals.get('gross_margins', 'N/A')} | Operating Margin: {fundamentals.get('operating_margins', 'N/A')}
ROE: {fundamentals.get('roe', 'N/A')} | Debt/Equity: {fundamentals.get('debt_equity', 'N/A')}
Beta: {fundamentals.get('beta', 'N/A')} | Analyst Target: {fundamentals.get('analyst_target', 'N/A')}
Recommendation: {fundamentals.get('recommendation', 'N/A')} | Analysts: {fundamentals.get('analyst_count', 'N/A')}
"""

    user = f"""Search for the latest news, earnings results, strategic developments, and analyst commentary for {company_name} ({ticker}).

Here are the current fundamentals:
{fund_summary}

Produce a deep-dive report with these sections:
## Business Overview
## Financial Health (use the fundamentals data)
## Recent Developments (use your web search)
## Bull Case
## Bear Case
## Analyst Consensus
## Enki Verdict (your independent 1-paragraph assessment)"""

    try:
        return _run_with_search(system, user, max_tokens=2000)
    except Exception as e:
        return f"**Deep dive unavailable:** {str(e)}"


def get_market_brief() -> str:
    """Returns a live market brief for the dashboard header."""
    system = """You are Enki. Give a 2-sentence market pulse — what's moving today and why. 
Be direct. Use live search. No fluff."""
    user = "What are the main market themes and movers today? Search for latest."
    try:
        return _run_with_search(system, user, max_tokens=300)
    except Exception:
        return "Market data unavailable. Check API key."
