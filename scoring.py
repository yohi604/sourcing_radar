import math
from dataclasses import dataclass
from typing import Dict, List, Tuple
from models import MarketData, SourcingInput

def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))

def log_norm(value: float, vmin: float, vmax: float) -> float:
    """
    Log-scale normalize value into 0~1 using vmin~vmax bounds.
    """
    value = max(value, 0.0)
    a = math.log10(vmin + 1.0)
    b = math.log10(vmax + 1.0)
    v = math.log10(value + 1.0)
    return clamp((v - a) / (b - a))

@dataclass
class ScoreBreakdown:
    entry_score: int
    market_score: int
    ease_score: int
    price_score: int
    profit_score: int
    risk_score: int
    verdict: str
    conditions: List[str]
    risks: List[str]
    highlights: List[str]

def compute_scores(inp: SourcingInput, m: MarketData) -> ScoreBreakdown:
    # 1) Market
    size_norm = log_norm(m.search_volume_month, vmin=1000, vmax=100000)
    trend_norm = clamp((m.search_trend_3m + 0.20) / 0.40)  # -20% -> 0, +20% -> 1
    market = 0.7 * size_norm + 0.3 * trend_norm

    # 2) Ease (competition inverse)
    product_norm = log_norm(m.product_count, vmin=500, vmax=50000)
    review_norm = log_norm(m.top10_avg_reviews, vmin=50, vmax=2000)
    ease = 1.0 - (0.6 * product_norm + 0.4 * review_norm)

    # 3) Price advantage
    if m.avg_price_market <= 0:
        price_norm = 0.5
    else:
        price_delta = (m.avg_price_market - inp.expected_price) / m.avg_price_market
        price_norm = clamp((price_delta + 0.10) / 0.25)  # -10% =>0, +15%=>1
    price = price_norm

    # 4) Profitability
    if inp.expected_price <= 0:
        profit_norm = 0.0
        margin_rate = 0.0
    else:
        unit_margin = inp.expected_price - inp.wholesale_cost
        margin_rate = unit_margin / inp.expected_price
        profit_norm = clamp((margin_rate - 0.05) / 0.20)  # 5%=>0, 25%=>1
    profit = profit_norm

    # 5) Risk (0~1)
    risks: List[str] = []
    risk = 0.0

    # review barrier risk
    if m.top10_avg_reviews >= 1000:
        risk += 0.25
        risks.append("상위권 리뷰 장벽이 높음(상위10 평균 리뷰 1,000+).")
    elif m.top10_avg_reviews >= 500:
        risk += 0.15
        risks.append("상위권 리뷰 장벽이 다소 있음(상위10 평균 리뷰 500+).")

    # negative trend risk
    if m.search_trend_3m <= -0.10:
        risk += 0.25
        risks.append("최근 3개월 검색량 하락(-10% 이하)으로 수요 둔화 가능성.")
    elif m.search_trend_3m < 0:
        risk += 0.15
        risks.append("최근 3개월 검색량 소폭 하락으로 수요 변동성 존재.")

    # seasonality risk
    season = (m.seasonality_index or 1.0)
    if season >= 1.35:
        risk += 0.20
        risks.append("시즌성 강함(비수기 매출 급감 리스크).")
    elif season >= 1.20:
        risk += 0.12
        risks.append("시즌성 존재(성수기/비수기 편차 고려 필요).")

    # MOQ risk (inventory cashflow)
    if inp.moq >= 1000:
        risk += 0.20
        risks.append("MOQ가 높아 재고/현금흐름 리스크가 큼(1000+).")
    elif inp.moq >= 500:
        risk += 0.12
        risks.append("MOQ가 다소 높음(500+): 초기 재고 부담 고려 필요.")

    # competitive price risk (if we are more expensive)
    if m.avg_price_market > 0:
        if inp.expected_price > m.avg_price_market * 1.05:
            risk += 0.20
            risks.append("예상 판매가가 시장 평균 대비 5% 이상 높아 가격 경쟁 불리.")
        elif inp.expected_price > m.avg_price_market:
            risk += 0.10
            risks.append("예상 판매가가 시장 평균보다 높음: 차별 요소 필요.")

    risk = clamp(risk, 0.0, 1.0)

    # Final weighted score
    entry = (
        0.28 * market +
        0.27 * ease +
        0.18 * price +
        0.27 * profit
    )
    entry_score = int(round(100 * entry - 15 * risk))
    entry_score = max(0, min(100, entry_score))

    market_score = int(round(100 * market))
    ease_score = int(round(100 * ease))
    price_score = int(round(100 * price))
    profit_score = int(round(100 * profit))
    risk_score = int(round(100 * risk))

    # Verdict + conditions
    conditions: List[str] = []
    highlights: List[str] = []

    # highlights
    if market_score >= 70:
        highlights.append("시장 수요가 충분함(검색량 기준).")
    if price_score >= 70:
        highlights.append("시장 평균 대비 가격 우위 확보 가능.")
    if profit_score >= 70:
        highlights.append("마진 구조가 우수한 편.")

    # conditions
    if ease_score < 45:
        conditions.append("경쟁 강도 높음 → 초기 진입은 소량/테스트 물량 권장.")
    if price_score < 45:
        conditions.append("가격 우위 부족 → 구성/스펙/AS 등 차별 포인트 확보 필요.")
    if profit_score < 45:
        conditions.append("수익성 낮음 → 도매가 재협상 또는 판매가 재설계 필요.")
    if risk_score >= 60:
        conditions.append("리스크 높음 → 2주/4주 단위로 빠른 철수 기준 설정 권장.")

    if entry_score >= 80:
        verdict = "강력 추천"
    elif entry_score >= 65:
        verdict = "조건부 진입"
    elif entry_score >= 50:
        verdict = "보류(추가 검증)"
    else:
        verdict = "비추천"

    return ScoreBreakdown(
        entry_score=entry_score,
        market_score=market_score,
        ease_score=ease_score,
        price_score=price_score,
        profit_score=profit_score,
        risk_score=risk_score,
        verdict=verdict,
        conditions=conditions[:3],
        risks=risks[:4],
        highlights=highlights[:3],
    )
