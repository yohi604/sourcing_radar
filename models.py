from dataclasses import dataclass
from typing import Optional

@dataclass
class MarketData:
    keyword: str
    search_volume_month: int
    search_trend_3m: float          # e.g. +0.12 means +12%
    product_count: int
    avg_price_market: int
    top10_avg_reviews: int
    new_product_ratio: Optional[float] = None   # 0~1
    seasonality_index: Optional[float] = 1.0    # 1.0 = neutral

@dataclass
class SourcingInput:
    product_name: str
    keyword: str
    wholesale_cost: int
    expected_price: int
    expected_units_month: int
    moq: int = 0
    lead_time_days: int = 0
