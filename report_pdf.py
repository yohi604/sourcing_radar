from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from datetime import datetime
from models import SourcingInput, MarketData
from scoring import ScoreBreakdown

def _draw_multiline(c, x, y, lines, leading=14):
    for i, line in enumerate(lines):
        c.drawString(x, y - i*leading, line)

def _draw_line(c, x1, y1, x2, y2):
    c.line(x1, y1, x2, y2)

def build_pdf(path: str, inp: SourcingInput, m: MarketData, s: ScoreBreakdown):
    c = canvas.Canvas(path, pagesize=A4)
    w, h = A4

    # 배경에 아주 연한 회색 박스를 깔아 섹션을 구분
    c.setFillColorRGB(0.96, 0.97, 0.98)
    c.rect(10*mm, 10*mm, 190*mm, 277*mm, fill=1, stroke=0)

    c.setFillColorRGB(0, 0, 0)

    # Header: 제품명과 점수 강조 (다크 네이비)
    c.setFillColorRGB(0.1, 0.2, 0.4)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(20*mm, 270*mm, f"SOURCING ANALYSIS: {inp.product_name}")
    c.setFillColorRGB(0, 0, 0)

    c.setFont("Helvetica", 10)
    c.drawString(20*mm, 262*mm, f"Keyword: {inp.keyword}  |  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    # 점수 박스 (강조) - 흰 배경 + 둥근 모서리
    c.setFillColorRGB(1, 1, 1)
    c.roundRect(140*mm, 238*mm, 50*mm, 35*mm, 5, fill=1, stroke=1)
    c.setFillColorRGB(0, 0, 0)
    c.setFont("Helvetica-Bold", 35)
    c.drawCentredString(165*mm, 253*mm, str(s.entry_score))
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(165*mm, 245*mm, s.verdict)

    # 구분선
    c.setStrokeColorRGB(0.85, 0.85, 0.88)
    _draw_line(c, 20*mm, 232*mm, 190*mm, 232*mm)
    c.setStrokeColorRGB(0, 0, 0)

    # Key metrics
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, 222*mm, "Key metrics")
    c.setFont("Helvetica", 11)
    metrics = [
        f"- Monthly search vol: {m.search_volume_month:,}",
        f"- 3M trend: {m.search_trend_3m*100:+.1f}%",
        f"- Competitor count: {m.product_count:,}",
        f"- Market avg price: {m.avg_price_market:,} KRW",
        f"- Top10 avg reviews: {m.top10_avg_reviews:,}",
        f"- New product ratio: {(m.new_product_ratio or 0)*100:.0f}%",
    ]
    _draw_multiline(c, 22*mm, 210*mm, metrics, leading=14)

    # 구분선
    _draw_line(c, 20*mm, 165*mm, 190*mm, 165*mm)

    # Financial simulation
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, 158*mm, "Revenue simulation (simple)")
    unit_margin = inp.expected_price - inp.wholesale_cost
    est_sales = inp.expected_price * inp.expected_units_month
    est_margin = unit_margin * inp.expected_units_month
    fin = [
        f"- Wholesale: {inp.wholesale_cost:,} KRW",
        f"- Expected price: {inp.expected_price:,} KRW",
        f"- Unit margin: {unit_margin:,} KRW",
        f"- Expected monthly units: {inp.expected_units_month:,}",
        f"- Expected monthly revenue: {est_sales:,} KRW",
        f"- Expected monthly margin: {est_margin:,} KRW",
        f"- MOQ: {inp.moq:,}  /  Lead time: {inp.lead_time_days} days",
    ]
    c.setFont("Helvetica", 11)
    _draw_multiline(c, 22*mm, 146*mm, fin, leading=14)

    # 구분선
    _draw_line(c, 20*mm, 108*mm, 190*mm, 108*mm)

    # Breakdown
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, 101*mm, "Score breakdown")
    c.setFont("Helvetica", 11)
    bd = [
        f"- Market: {s.market_score}  |  Ease: {s.ease_score}  |  Price: {s.price_score}  |  Profit: {s.profit_score}  |  Risk: {s.risk_score}",
    ]
    _draw_multiline(c, 22*mm, 89*mm, bd, leading=14)

    # 구분선
    _draw_line(c, 20*mm, 72*mm, 190*mm, 72*mm)

    # Highlights / Risks / Conditions (2열: 왼쪽 강점·리스크, 오른쪽 조건)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, 65*mm, "Summary")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(22*mm, 55*mm, "Highlights")
    c.setFont("Helvetica", 10)
    _draw_multiline(c, 26*mm, 43*mm, [f"* {x}" for x in (s.highlights or ["-"])], leading=10)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(22*mm, 28*mm, "Risks")
    c.setFont("Helvetica", 10)
    _draw_multiline(c, 26*mm, 16*mm, [f"* {x}" for x in (s.risks or ["-"])], leading=10)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(105*mm, 55*mm, "Conditions (for approval)")
    c.setFont("Helvetica", 10)
    _draw_multiline(c, 109*mm, 43*mm, [f"* {x}" for x in (s.conditions or ["-"])], leading=10)

    c.showPage()
    c.save()
