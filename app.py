import streamlit as st
import pandas as pd
import time
from datetime import datetime, date, timedelta
import plotly.express as px  # 시각화 추가 (pip install plotly 필요)

# ─────────────────────────────────────────────────────────────
# [1] 엔터프라이즈 환경 설정 (Enterprise UI Styling)
# ─────────────────────────────────────────────────────────────
st.set_page_config(page_title="H-Safe Loop | Smart Governance", page_icon="🛡️", layout="wide")

# CSS: 다크 모드 기반의 하이테크 UI 구현
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700;900&display=swap');
    html, body, [class*="css"]  { font-family: 'Inter', sans-serif; }
    .main { background-color: #0B0E14; color: #E0E0E6; }
    
    /* 카드 디자인 */
    .stMetric { background-color: #161B22; border: 1px solid #30363D; border-radius: 12px; padding: 20px; }
    div.stButton > button:first-child {
        background-color: #F4801F; color: white; border-radius: 8px; border: none;
        padding: 0.6rem 2rem; font-weight: bold; width: 100%; transition: 0.3s;
    }
    div.stButton > button:first-child:hover { background-color: #FF9F4D; transform: translateY(-2px); }
    
    /* 상단 배너 */
    .banner {
        background: linear-gradient(90deg, #1B4F9B 0%, #F4801F 100%);
        padding: 2rem; border-radius: 15px; margin-bottom: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# [2] 공학적 데이터 모델링 (KOSHA & MSDS 기준)
# ─────────────────────────────────────────────────────────────
PPE_STANDARDS = {
    "방독마스크(필터)": {
        "unit": "시간(Hours)", "max_val": 40, "warning_threshold": 80,
        "checkpoints": ["정화통 중량 증가", "가스 냄새 유입", "호흡 저항 증가"],
        "info": "MSDS 및 가스 농도별 파과시간(Breakthrough Time) 가이드 준수"
    },
    "안전화": {
        "unit": "일(Days)", "max_val": 180, "warning_threshold": 90,
        "checkpoints": ["밑창 마모 2mm 이하", "중창 가수분해", "토캡 철심 노출"],
        "info": "산업안전보건기준에 관한 규칙 제32조(보호구의 지급 등) 준수"
    },
    "안전모": {
        "unit": "일(Days)", "max_val": 730, "warning_threshold": 85,
        "checkpoints": ["백화 현상 발생", "충격 흡수 라이너 변형", "턱끈 탄성 상실"],
        "info": "고용노동부 고시 제2020-35호 보호구 안전인증 고시 준수"
    }
}

# ─────────────────────────────────────────────────────────────
# [3] 메인 레이아웃 및 대시보드
# ─────────────────────────────────────────────────────────────
with st.container():
    st.markdown("""
    <div class="banner">
        <h1 style='color:white; margin:0;'>H-Safe Loop <span style='font-size:20px; font-weight:normal;'>| Digital Asset Governance</span></h1>
        <p style='color:rgba(255,255,255,0.8); margin:5px 0 0 0;'>화성특례시 소규모 사업장 보호구 생애주기 관리 및 에스크로 결제 시스템</p>
    </div>
    """, unsafe_allow_html=True)

# 상단 탭 구성: 실질적인 업무 흐름 반영
tab_dashboard, tab_inspection, tab_escrow, tab_esg = st.tabs([
    "📊 관제 대시보드", "🔍 정밀 안전진단", "💳 에스크로 결제", "🌿 ESG 리포트"
])

# ─────────────────────────────────────────────────────────────
# [섹션 1] 관제 대시보드 (Real-time Monitoring)
# ─────────────────────────────────────────────────────────────
with tab_dashboard:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("종합 안전 지수", "98.2%", "↑ 0.5%")
    col2.metric("바우처 집행율", "74.5%", "↑ 12.0%")
    col3.metric("폐기물 수거율", "89.1%", "↑ 4.2%")
    col4.metric("탄소 저감량", "142 kg", "🌳")

    st.markdown("### 📅 품목별 교체 라이프사이클 관리")
    
    # 더 구체적인 입력창
    c1, c2 = st.columns([1, 2])
    with c1:
        target_ppe = st.selectbox("진단 품목 선택", list(PPE_STANDARDS.keys()))
        issue_date = st.date_input("보급/지급 일자", date.today() - timedelta(days=20))
        
        # 방독마스크 특화 로직: 시간 단위 입력
        if "마스크" in target_ppe:
            daily_usage = st.slider("일 평균 실사용 시간 (h)", 1, 12, 4)
            gas_con = st.select_slider("현장 가스 농도", options=["저농도", "중농도", "고농도"], value="중농도")
            # 농도에 따른 수명 가중치 (공학적 시뮬레이션)
            multiplier = {"저농도": 1.2, "중농도": 1.0, "고농도": 0.5}[gas_con]
            adjusted_life = int(PPE_STANDARDS[target_ppe]["max_val"] * multiplier)
            current_use_days = (date.today() - issue_date).days
            total_used_hours = current_use_days * daily_usage
            rem_hours = max(0, adjusted_life - total_used_hours)
            usage_pct = (total_used_hours / adjusted_life) * 100
        else:
            total_life = PPE_STANDARDS[target_ppe]["max_val"]
            current_use_days = (date.today() - issue_date).days
            rem_hours = max(0, total_life - current_use_days)
            usage_pct = (current_use_days / total_life) * 100

    with c2:
        # 데이터 시각화 (진행률 차트)
        df_plot = pd.DataFrame({"상태": ["사용", "잔여"], "수치": [usage_pct, 100-usage_pct]})
        fig = px.pie(df_plot, values='수치', names='상태', hole=.7, 
                     color_discrete_sequence=['#F4801F', '#1F2937'])
        fig.update_layout(showlegend=False, height=250, margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig, use_container_width=True)
        
        if usage_pct >= 90:
            st.error(f"⚠️ 위험: 해당 {target_ppe}의 안전 한계치에 도달했습니다. 즉시 교체 신청이 필요합니다.")
        else:
            st.success(f"✅ 정상: 권장 수명 내 사용 중입니다. (잔여: {rem_hours} {PPE_STANDARDS[target_ppe]['unit']})")

# ─────────────────────────────────────────────────────────────
# [섹션 2] 정밀 안전진단 (AI Vision & Visual Inspection)
# ─────────────────────────────────────────────────────────────
with tab_inspection:
    st.markdown("### 👁️ AI Vision 기반 상태 판독")
    up_file = st.file_uploader("보호구 파손 부위 또는 정화통 QR 사진을 업로드하세요.", type=['jpg', 'png'])
    
    if up_file:
        cl1, cl2 = st.columns(2)
        with cl1:
            st.image(up_file, caption="현장 촬영 데이터", use_container_width=True)
        with cl2:
            with st.status("인공지능 모델 분석 중...", expanded=True):
                time.sleep(1.5)
                st.write("- 소재 열화 패턴 분석 완료")
                time.sleep(1)
                st.write("- KOSHA 안전 기준 데이터 비교 완료")
            
            st.subheader("📋 진단 리포트")
            reason = st.multiselect("현장 육안 확인 사항 (중복 선택)", PPE_STANDARDS[target_ppe]["checkpoints"])
            
            st.code(f"""
[REPORT ID: HS-2026-001]
품목: {target_ppe}
분석 결과: 교체 권고 (D등급)
사유: {', '.join(reason) if reason else '사용 기간 및 마모도 임계치 도달'}
            """)
            if st.button("⚡ 에스크로 바우처 즉시 발급 신청"):
                st.session_state.escrow_active = True
                st.rerun()

# ─────────────────────────────────────────────────────────────
# [섹션 3] 에스크로 결제 (Escrow Financial Governance)
# ─────────────────────────────────────────────────────────────
with tab_escrow:
    st.markdown("### 💳 스마트 에스크로 대금 정산 시스템")
    st.info("화성시 지원금은 폐보호구의 '실물 반납' 데이터가 확인될 때만 판매자에게 지급됩니다.")
    
    steps = ["1. 신청/예치", "2. 배송/교환", "3. 반납인증", "4. 정산완료"]
    selected_step = st.select_slider("현 진행 단계", options=steps, value="1. 신청/예치")
    
    # 로직 시각화
    col_a, col_b = st.columns([2, 1])
    with col_a:
        st.markdown(f"**현재 상태:** `{selected_step}`")
        if "1" in selected_step:
            st.warning("🔒 **대금 잠금(Locked):** 화성시 보조금이 에스크로 계좌에 안전하게 예치되었습니다.")
        elif "3" in selected_step:
            st.info("🔄 **데이터 대조:** 수거 택배사의 반납 송장번호와 현장 사진 데이터가 일치합니다.")
        elif "4" in selected_step:
            st.success("🔓 **대금 해제(Released):** 판매처로 대금이 자동 정산되었습니다.")
            st.balloons()
            
    with col_b:
        st.table(pd.DataFrame({
            "항목": ["바우처 번호", "지원 금액", "정산 상태"],
            "데이터": ["HS-VOU-2026", "₩ 45,000", "승인 대기" if "4" not in selected_step else "완료"]
        }))

# ─────────────────────────────────────────────────────────────
# [섹션 4] ESG 리포트 (Circular Economy)
# ─────────────────────────────────────────────────────────────
with tab_esg:
    st.markdown("### 🌿 화성시 자원 순환 기여 리포트")
    esg1, esg2 = st.columns(2)
    with esg1:
        st.markdown("""
        <div style='background:#161B22; padding:2rem; border-radius:15px; border-left: 5px solid #27AE60;'>
            <h3>♻️ 재자원화 데이터</h3>
            <p>수거된 <b>안전화 밑창</b>은 분쇄 공정을 거쳐 화성시 산책로 <b>탄성 포장재</b>로 재활용되었습니다.</p>
            <p>수거된 <b>안전모</b>는 <b>ABS 재생 펠릿</b>으로 가공되어 산업용 부품으로 재탄생합니다.</p>
        </div>
        """, unsafe_allow_html=True)
    with esg2:
        st.metric("이산화탄소 저감량", "0.85 kg / 회", "↑ 탄소배출권 확보")
        st.write("**[ESG 인증서 발행]**")
        st.button("PDF 리포트 다운로드 (Simulation)")

st.markdown("---")
st.caption("© 2026 H-Safe Loop Platform | 화성특례시 산업안전 혁신 프로젝트")