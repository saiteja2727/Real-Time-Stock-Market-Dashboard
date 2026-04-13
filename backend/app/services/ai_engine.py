"""
AI Recommendation Engine
Explainable, rule-based scoring — no hallucination, human-friendly output.
"""
from typing import Optional
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ─── Benchmark constants ──────────────────────────────────────────────────────
SECTOR_AVG_PE = {
    "Technology": 28, "Financial Services": 18, "Energy": 14,
    "Consumer Goods": 40, "Healthcare": 32, "Automobiles": 22,
    "Infrastructure": 20, "Materials": 16, "Consumer Cyclical": 35,
    "Conglomerate": 25,
}
ROE_GOOD = 0.15        # 15%
DE_SAFE = 1.0          # D/E < 1 is healthy
NM_GOOD = 0.12         # Net margin > 12% is excellent
REVENUE_GROWTH_GOOD = 0.12  # 12% YoY


def _clamp(val: float, lo: float = 0, hi: float = 100) -> float:
    return max(lo, min(hi, val))


def analyze_fundamentals(stock_info: dict, financials: list) -> dict:
    """
    Score fundamentals 0–100.
    Returns score + granular component scores + strengths/weaknesses.
    """
    strengths, weaknesses = [], []
    scores = {}

    # — PE Score —
    pe = stock_info.get("pe_ratio")
    sector = stock_info.get("sector", "Technology")
    avg_pe = SECTOR_AVG_PE.get(sector, 22)
    if pe and pe > 0:
        if pe < avg_pe * 0.8:
            scores["pe"] = 80
            strengths.append(f"Valuation is attractive — PE ({pe:.1f}x) is well below the sector average ({avg_pe}x).")
        elif pe < avg_pe * 1.1:
            scores["pe"] = 60
        elif pe < avg_pe * 1.5:
            scores["pe"] = 40
            weaknesses.append(f"PE ratio ({pe:.1f}x) is above sector average ({avg_pe}x) — priced for high growth.")
        else:
            scores["pe"] = 20
            weaknesses.append(f"High PE of {pe:.1f}x relative to sector average of {avg_pe}x signals potential overvaluation.")
    else:
        scores["pe"] = 50

    # — ROE Score —
    roe = stock_info.get("roe") or 0
    if roe >= ROE_GOOD * 1.5:
        scores["roe"] = 90
        strengths.append(f"Outstanding Return on Equity of {roe*100:.1f}% — management creates strong shareholder value.")
    elif roe >= ROE_GOOD:
        scores["roe"] = 70
        strengths.append(f"Healthy ROE of {roe*100:.1f}% — above the 15% benchmark.")
    elif roe >= ROE_GOOD * 0.5:
        scores["roe"] = 45
    else:
        scores["roe"] = 20
        weaknesses.append(f"Low ROE of {roe*100:.1f}% — capital is not being deployed efficiently.")

    # — Debt Score —
    de = stock_info.get("debt_to_equity") or 0
    if de <= 0.3:
        scores["debt"] = 95
        strengths.append(f"Near debt-free balance sheet (D/E: {de:.1f}) — very strong financial position.")
    elif de <= DE_SAFE:
        scores["debt"] = 70
        strengths.append(f"Manageable debt levels (D/E: {de:.1f}).")
    elif de <= 2.0:
        scores["debt"] = 40
        weaknesses.append(f"Elevated debt level (D/E: {de:.1f}) — monitor interest coverage.")
    else:
        scores["debt"] = 15
        weaknesses.append(f"High leverage (D/E: {de:.1f}) — significant financial risk in downturns.")

    # — Margin Score —
    nm = stock_info.get("net_margin") or 0
    if nm >= NM_GOOD:
        scores["margin"] = 80
        strengths.append(f"Strong net margin of {nm*100:.1f}% — efficient cost control.")
    elif nm >= 0.07:
        scores["margin"] = 60
    elif nm >= 0.03:
        scores["margin"] = 40
        weaknesses.append(f"Thin net margins of {nm*100:.1f}% — limited buffer against cost headwinds.")
    else:
        scores["margin"] = 20
        weaknesses.append(f"Very low net margin ({nm*100:.1f}%) — profitability is a concern.")

    # — Revenue Growth Score —
    if financials and len(financials) >= 2:
        recent = financials[0]
        prev = financials[1]
        rev_now = recent.get("revenue") or 0
        rev_old = prev.get("revenue") or 0
        if rev_old > 0:
            growth = (rev_now - rev_old) / rev_old
            if growth >= REVENUE_GROWTH_GOOD * 1.5:
                scores["growth"] = 90
                strengths.append(f"Impressive revenue growth of {growth*100:.1f}% YoY — strong business momentum.")
            elif growth >= REVENUE_GROWTH_GOOD:
                scores["growth"] = 70
                strengths.append(f"Consistent revenue growth of {growth*100:.1f}% YoY.")
            elif growth >= 0:
                scores["growth"] = 45
            else:
                scores["growth"] = 20
                weaknesses.append(f"Revenue declined {growth*100:.1f}% YoY — business facing headwinds.")
        else:
            scores["growth"] = 50
    else:
        scores["growth"] = 50

    fundamental_score = round(
        scores.get("pe", 50) * 0.25 +
        scores.get("roe", 50) * 0.25 +
        scores.get("debt", 50) * 0.20 +
        scores.get("margin", 50) * 0.15 +
        scores.get("growth", 50) * 0.15, 2
    )

    return {
        "fundamental_score": fundamental_score,
        "component_scores": scores,
        "strengths": strengths,
        "weaknesses": weaknesses,
    }


def analyze_momentum(stock_info: dict) -> dict:
    """
    Score price momentum 0–100 based on 52w position.
    """
    price = stock_info.get("current_price") or 0
    high = stock_info.get("week_52_high") or price * 1.2
    low = stock_info.get("week_52_low") or price * 0.8
    change_pct = stock_info.get("change_percent") or 0

    position = 0.5
    if high > low and price > 0:
        position = (price - low) / (high - low)

    if position > 0.8:
        momentum_score = 75 + change_pct * 2
    elif position > 0.6:
        momentum_score = 60 + change_pct
    elif position > 0.4:
        momentum_score = 50
    elif position > 0.2:
        momentum_score = 40
    else:
        momentum_score = 25

    return {
        "momentum_score": round(_clamp(momentum_score), 2),
        "52w_position": round(position * 100, 1),
        "change_today": round(change_pct, 2),
    }


def generate_recommendation(stock_info: dict, financials: list, sentiment_data: Optional[dict] = None) -> dict:
    """
    Core AI engine: generates buy/hold/sell for all three horizons.
    """
    fund = analyze_fundamentals(stock_info, financials)
    mom = analyze_momentum(stock_info)

    sentiment_score = 50.0
    if sentiment_data:
        raw = sentiment_data.get("sentiment_score", 0.5)
        sentiment_score = raw * 100

    # Weighted overall score
    overall_score = round(
        fund["fundamental_score"] * 0.50 +
        sentiment_score * 0.25 +
        mom["momentum_score"] * 0.25, 2
    )

    def score_to_action(score: float) -> str:
        if score >= 68:
            return "Buy"
        elif score >= 42:
            return "Hold"
        return "Sell"

    # Horizon adjustments
    # Short-term: momentum dominant
    st_score = fund["fundamental_score"] * 0.20 + sentiment_score * 0.35 + mom["momentum_score"] * 0.45
    # Mid-term: balanced
    mt_score = fund["fundamental_score"] * 0.45 + sentiment_score * 0.30 + mom["momentum_score"] * 0.25
    # Long-term: fundamentals dominant
    lt_score = fund["fundamental_score"] * 0.70 + sentiment_score * 0.15 + mom["momentum_score"] * 0.15

    short_term = score_to_action(st_score)
    mid_term = score_to_action(mt_score)
    long_term = score_to_action(lt_score)

    # Risk Level
    de = stock_info.get("debt_to_equity") or 0
    beta = stock_info.get("beta") or 1.0
    cap_cat = stock_info.get("market_cap_category", "Mid-Cap")
    risk_factors = []

    risk_points = 0
    if de > 2: risk_points += 2; risk_factors.append("High leverage")
    elif de > 1: risk_points += 1; risk_factors.append("Moderate leverage")
    if beta > 1.5: risk_points += 2; risk_factors.append("High market sensitivity (beta)")
    elif beta > 1.2: risk_points += 1
    if cap_cat == "Small-Cap": risk_points += 2; risk_factors.append("Small-cap liquidity risk")
    elif cap_cat == "Mid-Cap": risk_points += 1

    risk_level = "High" if risk_points >= 4 else ("Low" if risk_points <= 1 else "Medium")

    # Entry / Exit Zones
    price = stock_info.get("current_price") or 100
    low_52 = stock_info.get("week_52_low") or price * 0.75
    high_52 = stock_info.get("week_52_high") or price * 1.25

    entry_low = round(price * 0.94, 2)
    entry_high = round(price * 1.02, 2)
    exit_low = round(price * 1.08, 2)
    exit_high = round(price * 1.22, 2)
    stop_loss = round(max(entry_low * 0.93, low_52 * 1.02), 2)

    # Future direction
    if overall_score >= 65:
        direction = "Up"
    elif overall_score <= 38:
        direction = "Down"
    else:
        direction = "Sideways"

    # Human-friendly reasoning
    name = stock_info.get("name", "This stock")
    strengths = fund["strengths"]
    weaknesses = fund["weaknesses"]

    reasoning = _build_reasoning(name, overall_score, fund, mom, sentiment_score, cap_cat)
    st_outlook = _build_outlook("short-term", name, short_term, st_score, mom)
    mt_outlook = _build_outlook("mid-term", name, mid_term, mt_score, fund)
    lt_outlook = _build_outlook("long-term", name, long_term, lt_score, fund)

    return {
        "overall_score": overall_score,
        "fundamental_score": round(fund["fundamental_score"], 2),
        "sentiment_score": round(sentiment_score, 2),
        "momentum_score": mom["momentum_score"],
        "short_term": short_term,
        "mid_term": mid_term,
        "long_term": long_term,
        "risk_level": risk_level,
        "risk_factors": risk_factors,
        "entry_zone_low": entry_low,
        "entry_zone_high": entry_high,
        "exit_zone_low": exit_low,
        "exit_zone_high": exit_high,
        "stop_loss": stop_loss,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "reasoning": reasoning,
        "short_term_outlook": st_outlook,
        "mid_term_outlook": mt_outlook,
        "long_term_outlook": lt_outlook,
        "future_direction": direction,
    }


def _build_reasoning(name, score, fund, mom, sentiment_score, cap_cat) -> str:
    tone = "strong" if score >= 65 else ("moderate" if score >= 45 else "weak")
    pos_52 = mom["52w_position"]
    pos_str = "near its 52-week high" if pos_52 > 75 else ("near its 52-week low" if pos_52 < 25 else "in the middle of its 52-week range")

    lines = [
        f"{name} shows {tone} overall investment characteristics with a composite score of {score}/100.",
        f"The stock is currently {pos_str}.",
    ]
    if fund["strengths"]:
        lines.append("Key strengths: " + " ".join(fund["strengths"][:2]))
    if fund["weaknesses"]:
        lines.append("Areas of concern: " + fund["weaknesses"][0])
    if sentiment_score >= 60:
        lines.append("Market sentiment is positive, which supports near-term price stability.")
    elif sentiment_score <= 40:
        lines.append("Cautious market sentiment may create short-term price pressure.")
    if cap_cat == "Large-Cap":
        lines.append("As a large-cap stock, this offers relatively lower risk with institutional backing.")
    elif cap_cat == "Small-Cap":
        lines.append("This is a small-cap stock — higher growth potential but comes with elevated volatility.")
    return " ".join(lines)


def _build_outlook(horizon: str, name: str, action: str, score: float, data: dict) -> str:
    action_map = {"Buy": "favorable entry opportunity", "Hold": "hold and monitor closely", "Sell": "consider booking profits or exiting"}
    suggestion = action_map.get(action, "monitor")

    if horizon == "short-term":
        momentum = data.get("momentum_score", 50)
        if momentum > 65:
            return f"Near-term price momentum is positive. Traders may find a {suggestion}. Watch for market-wide triggers."
        elif momentum > 40:
            return f"Short-term direction is uncertain — {suggestion}. Avoid aggressive bets without confirmation."
        else:
            return f"Near-term momentum is weak. This is a {suggestion} from a short-term trading standpoint."
    elif horizon == "mid-term":
        fs = data.get("fundamental_score", 50) if isinstance(data, dict) else score
        return (f"Over the next 3-12 months, fundamentals {'support upside' if fs > 60 else 'suggest caution'}. "
                f"The recommendation is to {suggestion}. Re-evaluate on quarterly results.")
    else:
        fs = data.get("fundamental_score", 50) if isinstance(data, dict) else score
        return (f"Long-term (2-5 years) outlook is {'positive' if fs > 60 else 'mixed'} based on business fundamentals. "
                f"For long-horizon investors, this is a {suggestion}. Stay updated on industry tailwinds.")
