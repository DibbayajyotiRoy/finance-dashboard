"""AI management commentary using Google Gemini, with rule-based fallback.

Calls are cached by payload hash so a demo viewer clicking around does not
burn the free-tier rate limit. If GEMINI_API_KEY is absent or the call
fails, falls back to a deterministic rule-based template — the app stays
fully demonstrable without any external API.
"""
from __future__ import annotations

import json
import os

import pandas as pd
import streamlit as st

SYSTEM_PROMPT = """You are a senior FP&A analyst at a SaaS company writing the management commentary section of a monthly board pack.

Style requirements:
- Concise, executive-grade, no fluff.
- Lead with the headline (revenue, EBITDA, margin), then the most material variance driver, then two supporting drivers.
- Use specific numbers and percentages from the data — no rounding to "approximately".
- 120-180 words, prose paragraphs (not bullets) unless the user asks otherwise.
- Don't repeat the data, explain it. Where reasonable, hypothesize causality
  (e.g., "marketing overspend reflects an accelerated Q3 campaign push").
- Close with a forward-looking sentence: what management should watch or
  reforecast next.
"""


def _get_api_key() -> str | None:
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def _gemini_call(prompt: str, key: str) -> str:
    import google.generativeai as genai

    genai.configure(api_key=key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    resp = model.generate_content(SYSTEM_PROMPT + "\n\n" + prompt)
    return resp.text.strip()


def _rule_based(payload: dict) -> str:
    rev_var_pct = payload["revenue_var_pct"] * 100
    rev_yoy = payload.get("revenue_yoy_pct", 0.0) * 100
    ebitda_a = payload["ebitda_actual"] / 1_000_000
    ebitda_b = payload["ebitda_budget"] / 1_000_000
    em_a = payload["ebitda_margin_actual"] * 100
    em_b = payload["ebitda_margin_budget"] * 100
    top = payload["top_variance"]
    rev_dir = "exceeded" if rev_var_pct >= 0 else "fell short of"
    ebitda_dir = "ahead of" if ebitda_a >= ebitda_b else "below"
    return (
        f"Revenue {rev_dir} budget by {abs(rev_var_pct):.1f}% "
        f"({rev_yoy:+.1f}% year-on-year), while EBITDA came in at "
        f"${ebitda_a:.1f}M ({em_a:.1f}% margin), {ebitda_dir} the budgeted "
        f"${ebitda_b:.1f}M ({em_b:.1f}% margin). The most material driver of "
        f"the variance was {top['name']}, with a {top['variance']/1e6:+.2f}M USD "
        f"swing versus plan ({top['variance_pct']*100:+.1f}%). "
        f"Cost discipline in the lower-variance categories partially "
        f"offset the impact, but margin pressure is meaningful and warrants "
        f"a reforecast for the remainder of the year. Management should review "
        f"pacing on the largest variance line and confirm whether the run-rate "
        f"is structural or one-time before locking in next-quarter guidance."
    )


def build_payload(kpi_summary_d: dict, variance_df: pd.DataFrame) -> dict:
    top = variance_df.iloc[0]
    by_col = variance_df.columns[0]
    return {
        **{k: (float(v) if isinstance(v, (int, float)) else v) for k, v in kpi_summary_d.items()},
        "top_variance": {
            "name": str(top[by_col]),
            "variance": float(top["variance"]),
            "variance_pct": float(top["variance_pct"]) if pd.notna(top["variance_pct"]) else 0.0,
        },
        "all_variances": [
            {k: (float(v) if isinstance(v, (int, float)) else v) for k, v in r.items()}
            for r in variance_df.head(8).to_dict("records")
        ],
    }


def generate_commentary(
    payload: dict, force_rule_based: bool = False
) -> tuple[str, str]:
    """Return (commentary_text, source) where source is 'gemini' or 'rule-based'."""
    key = _get_api_key()
    if force_rule_based or not key:
        return _rule_based(payload), "rule-based"
    try:
        prompt = (
            "Generate management commentary from these results:\n\n"
            + json.dumps(payload, indent=2, default=str)
        )
        text = _gemini_call(prompt, key)
        return text, "gemini"
    except Exception as e:
        fallback = _rule_based(payload)
        return f"{fallback}\n\n_(Gemini unavailable, fell back to rule-based: {e})_", "rule-based"
