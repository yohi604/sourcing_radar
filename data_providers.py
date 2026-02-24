from models import MarketData

def fetch_market_data(keyword: str) -> MarketData:
    """
    TODO: 실제 구현 포인트
    - 네이버 키워드 도구/내부 데이터/제휴 API/크롤링 결과로 교체
    - 쿠팡/스마트스토어 경쟁상품수, 평균가, 리뷰수는 별도 수집 로직 필요
    """
    # MVP: 더미 값 (키워드별로 임시 분기)
    base = {
        "모니터": (45000, 0.08, 28000, 189000, 1200, 0.22, 1.05),
        "노트북거치대": (12000, -0.03, 14000, 29000, 650, 0.35, 1.00),
        "무선청소기": (38000, 0.02, 52000, 179000, 2200, 0.18, 1.15),
    }
    sv, tr, pc, ap, rv, nr, si = base.get(keyword, (9000, 0.01, 8000, 59000, 320, 0.30, 1.0))

    return MarketData(
        keyword=keyword,
        search_volume_month=sv,
        search_trend_3m=tr,
        product_count=pc,
        avg_price_market=ap,
        top10_avg_reviews=rv,
        new_product_ratio=nr,
        seasonality_index=si
    )
