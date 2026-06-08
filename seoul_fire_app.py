import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# 1. 페이지 설정
st.set_page_config(page_title="서울시 소방 인프라 맞춤 진단", layout="wide")

# 2. UI 스타일 세련되게 다듬기 (CSS)
st.markdown("""
    <style>
    /* 부담스러운 배너를 없애고 세련된 대시보드 헤더로 변경 */
    .header-box {
        background-color: #ffffff;
        padding: 30px 20px;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border-bottom: 5px solid #FF4B4B; /* 하단에만 핵심 포인트 라인 */
        margin-bottom: 25px;
    }
    .main-title {
        color: #1e293b;
        font-size: 42px !important; /* 너무 과하지 않으면서 명확한 크기 */
        font-weight: 800 !important;
        margin-bottom: 5px;
    }
    .main-subtitle {
        color: #64748b;
        font-size: 16px !important;
        font-weight: 400;
    }
    
    /* 자치구 선택창(Selectbox) 레이벨과 폰트 크기 키우기 */
    div[data-testid="stSelectbox"] label p {
        font-size: 20px !important;
        font-weight: bold !important;
        color: #ff4b4b !important;
        margin-bottom: 8px;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] {
        font-size: 18px !important;
        font-weight: 500 !important;
    }
    
    /* 탭 디자인 */
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] {
        height: 48px;
        background-color: #f8fafc;
        border-radius: 8px 8px 0px 0px;
        font-weight: bold;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background-color: #FF4B4B !important;
        color: white !important;
    }
    </style>
    """, unsafe_allow_html=True)

# 3. 데이터 준비 (서울시 25개 구 전체)
seoul_all_data = {
    '자치구': [
        '강남구', '강동구', '강북구', '강서구', '관악구', '광진구', '구로구', '금천구', '노원구', '도봉구',
        '동대문구', '동작구', '마포구', '서대문구', '서초구', '성동구', '성북구', '송파구', '양천구', '영등포구',
        '용산구', '은평구', '종로구', '중구', '중랑구'
    ],
    '도시지역 면적': [
        39490000, 24590000, 23600000, 41430000, 29570000, 17060000, 20120000, 13020000, 35440000, 20650000,
        14210000, 16350000, 23850000, 17630000, 46980000, 16860000, 24580000, 33870000, 17410000, 24550000,
        21870000, 29710000, 23910000, 9960000, 18500000
    ],
    '비상소화장치_수': [
        65, 45, 50, 70, 55, 40, 48, 30, 60, 35, 42, 38, 52, 41, 58, 39, 47, 62, 36, 50, 55, 49, 120, 115, 44
    ]
}
df_e = pd.DataFrame(seoul_all_data)

# --- 깔끔하고 세련된 헤더 영역 ---
st.markdown("""
    <div class="header-box">
        <p class="main-title">🚒 서울시 소방 인프라 맞춤 진단 시스템</p>
        <p class="main-subtitle">25개 자치구 전수 데이터 기반 실시간 분석 대시보드</p>
    </div>
    """, unsafe_allow_html=True)

# --- 큼직하게 강조된 자치구 선택창 ---
selected_district = st.selectbox("📢 진단할 자치구를 선택해 주세요", df_e['자치구'].sort_values())

st.markdown("<br>", unsafe_allow_html=True)

# 데이터 계산
dist_data = df_e[df_e['자치구'] == selected_district].iloc[0]
area = dist_data['도시지역 면적']
count = dist_data['비상소화장치_수']
density = count / (area / 1000000)
seoul_avg_density = df_e['비상소화장치_수'].sum() / (df_e['도시지역 면적'].sum() / 1000000)
gauge_val = min(int((density / seoul_avg_density) * 100), 100)

# --- 탭 구성 ---
tab1, tab2, tab3 = st.tabs(["🔍 자치구 정밀 진단", "📊 서울시 통계 비교", "📄 원본 데이터 조회"])

with tab1:
    col1, col2 = st.columns([1, 1], gap="large")
    with col1:
        st.subheader(f"📍 [{selected_district}] 리포트")
        if gauge_val < 60:
            st.error(f"**🚨 1단계 (최우선 확충 필요)**\n\n면적 대비 설치율이 매우 낮습니다.")
        elif gauge_val < 90:
            st.warning(f"**⚠️ 2단계 (우선 확충 필요)**\n\n평균 수준에 도달하지 못했습니다.")
        else:
            st.success(f"**✅ 3단계 (적정 관리 구역)**\n\n인프라가 충분히 구축되어 있습니다.")
            
        c1, c2 = st.columns(2)
        c1.metric("도시지역 면적", f"{area:,} m²")
        
        # 서울시 평균(53개) 기준 마이너스 기호 처리 수정
        diff = count - 53
        delta_label = f"평균대비 {'+' if diff >= 0 else ''}{diff}"
        c2.metric("설치 개수", f"{count} 개", delta=delta_label)

    with col2:
        st.subheader("📊 인프라 충족도 게이지")
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = gauge_val,
            number = {'suffix': "%"},
            gauge = {
                'axis': {'range': [0, 100]},
                'bar': {'color': "#FF4B4B"},
                'steps': [
                    {'range': [0, 60], 'color': "#fce4ec"},
                    {'range': [60, 90], 'color': "#fff3e0"},
                    {'range': [90, 100], 'color': "#e8f5e9"}
                ],
            }
        ))
        fig.update_layout(height=300, margin=dict(t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("📈 자치구별 설치 밀도 (1km²당 개수)")
    df_e['밀도'] = df_e['비상소화장치_수'] / (df_e['도시지역 면적'] / 1000000)
    st.bar_chart(df_e.sort_values('밀도', ascending=False).set_index('자치구')['밀도'], color="#FF4B4B")

with tab3:
    st.subheader("📄 전수 조사 데이터")
    st.dataframe(df_e, use_container_width=True)
