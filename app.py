import streamlit as st
from models import SourcingInput
from data_providers import fetch_market_data
from scoring import compute_scores
from report_pdf import build_pdf
import tempfile
import os

# 페이지 설정: 다크/라이트 모드 모두 대응 가능한 깔끔한 레이아웃
st.set_page_config(page_title="Sourcing Radar v1.0", layout="wide", initial_sidebar_state="expanded")

# 커스텀 CSS로 스타일 보정
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    .status-card { padding: 20px; border-radius: 10px; border-left: 5px solid #007bff; background: white; margin-bottom: 10px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 Sourcing Radar")
st.subheader("임원 의사결정 지원을 위한 데이터 기반 소싱 분석")

# 사이드바: 입력 영역 (깔끔하게 그룹화)
with st.sidebar:
    st.header("📋 소싱 정보 입력")
    with st.expander("기본 정보", expanded=True):
        product_name = st.text_input("제품명", value="접이식 노트북 거치대")
        keyword = st.text_input("핵심 키워드", value="노트북거치대")

    with st.expander("수익성 시뮬레이션", expanded=True):
        wholesale_cost = st.number_input("도매가(원)", min_value=0, value=12000, step=500)
        expected_price = st.number_input("예상 판매가(원)", min_value=0, value=29000, step=500)
        expected_units_month = st.number_input("목표 월 판매량(개)", min_value=0, value=150, step=10)

    with st.expander("운영 리스크", expanded=False):
        moq = st.number_input("MOQ (최소주문량)", min_value=0, value=300, step=50)
        lead_time_days = st.number_input("리드타임(일)", min_value=0, value=14, step=1)

# 데이터 로드 및 계산
market = fetch_market_data(keyword)
inp = SourcingInput(
    product_name=product_name,
    keyword=keyword,
    wholesale_cost=int(wholesale_cost),
    expected_price=int(expected_price),
    expected_units_month=int(expected_units_month),
    moq=int(moq),
    lead_time_days=int(lead_time_days),
)
scores = compute_scores(inp, market)

# 메인 화면 레이아웃
col_score, col_metrics = st.columns([1, 2.5])

with col_score:
    # 점수 디자인: Verdict에 따라 색상 변경
    color = "#28a745" if scores.entry_score >= 80 else "#ffc107" if scores.entry_score >= 65 else "#dc3545"
    st.markdown(f"""
        <div style="text-align: center; padding: 30px; border-radius: 20px; background: white; border: 2px solid {color}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <h4 style="color: #666;">종합 진입 점수</h4>
            <h1 style="font-size: 72px; color: {color}; margin: 0;">{scores.entry_score}</h1>
            <h3 style="background: {color}; color: white; padding: 5px 15px; border-radius: 50px; display: inline-block;">{scores.verdict}</h3>
        </div>
    """, unsafe_allow_html=True)

    st.write("")
    if st.button("📄 임원 보고용 1페이지 PDF 생성", use_container_width=True, type="primary"):
        with tempfile.TemporaryDirectory() as td:
            pdf_path = os.path.join(td, "report.pdf")
            build_pdf(pdf_path, inp, market, scores)
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
        st.download_button(
            "📥 PDF 다운로드",
            data=pdf_bytes,
            file_name=f"Sourcing_Report_{keyword}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

with col_metrics:
    # 4분할 지표 표시
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    m_col1.metric("시장성", f"{scores.market_score}점")
    m_col2.metric("경쟁 우위", f"{scores.ease_score}점")
    m_col3.metric("가격 우위", f"{scores.price_score}점")
    m_col4.metric("수익성", f"{scores.profit_score}점")

    st.divider()

    # 탭을 활용한 상세 데이터 정리
    tab1, tab2 = st.tabs(["📊 분석 요약 (Insight)", "🔍 시장 원천 데이터"])

    with tab1:
        c1, c2, c3 = st.columns(3)
        with c1:
            st.success("✅ **강점 및 기회**")
            for h in scores.highlights or ["-"]:
                st.write(f"- {h}")
        with c2:
            st.error("⚠️ **주의 리스크**")
            for r in scores.risks or ["-"]:
                st.write(f"- {r}")
        with c3:
            st.warning("💡 **진입 조건 제안**")
            for cond in scores.conditions or ["-"]:
                st.write(f"- {cond}")

    with tab2:
        st.dataframe(
            {
                "항목": ["월 검색량", "3개월 추이", "경쟁 상품 수", "시장 평균가", "리뷰 수(Top 10)"],
                "데이터": [
                    f"{market.search_volume_month:,}",
                    f"{market.search_trend_3m*100:+.1f}%",
                    f"{market.product_count:,}개",
                    f"{market.avg_price_market:,}원",
                    f"{market.top10_avg_reviews:,}개",
                ],
            },
            use_container_width=True,
        )

st.caption("MVP는 데이터 수집부를 더미로 두고, 점수/리포트/결재 흐름부터 먼저 고정합니다.")
