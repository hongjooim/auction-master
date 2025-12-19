
import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="17년차 전문가의 경매 분석기", layout="wide")

st.title("🏛️ 17년차 경매 전문가의 [위클리 추천 & 분석]")
st.markdown("---")

# =========================================================
# [관리자 영역] 사이드바에서 데이터 업로드
# =========================================================
with st.sidebar:
    st.header("📂 관리자 메뉴")
    st.info("매주 새로운 물건 리스트(CSV)를 여기에 올리세요.")
    
    # 1. 파일 업로더
    uploaded_file = st.file_uploader("추천 물건 파일 업로드", type=['csv'])
    
    # 2. 데이터 로딩 (파일이 없으면 기본 예시 데이터 사용)
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.success("✅ 새로운 물건 리스트 반영 완료!")
        except:
            st.error("파일 형식이 잘못되었습니다. CSV 파일을 확인하세요.")
            df = pd.DataFrame()
    else:
        # 파일이 없을 때 보여줄 기본 예시 데이터
        data = {
            '물건명': ['[예시] 강남 역삼 오피스텔', '[예시] 수원 인계 상가'],
            '감정가': [500000000, 450000000],
            '시세': [480000000, 420000000],
            '보증금': [30000000, 25000000],
            '월세': [1600000, 1300000],
            '안전여부': ['안전', '안전'],
            '코멘트': ['공실 걱정 없는 알짜배기', '현재 미용실 성업 중']
        }
        df = pd.DataFrame(data)

# =========================================================
# [메인 기능] 물건 선택 및 분석
# =========================================================

# 물건 리스트 만들기
item_list = ["직접 입력하기"] + df['물건명'].tolist()

# 선택 박스
selected_item_name = st.selectbox("👉 분석할 물건을 선택하세요 (매주 업데이트)", item_list)

# 선택된 데이터 찾기
if selected_item_name != "직접 입력하기":
    # 선택한 물건의 행(Row) 가져오기
    selected_row = df[df['물건명'] == selected_item_name].iloc[0]
    
    # 변수에 담기
    market_price = int(selected_row['시세'])
    deposit = int(selected_row['보증금'])
    monthly_rent = int(selected_row['월세'])
    safety_status = selected_row['안전여부']
    comment = selected_row['코멘트']
    
    st.info(f"💡 전문가 코멘트: {comment}")
else:
    # 직접 입력시 기본값 0
    market_price = 0
    deposit = 0
    monthly_rent = 0
    safety_status = "미확인"

st.markdown("---")

# 1. 권리분석 표시
st.header("1️⃣ 권리분석 안전진단")

safe_score = "FAIL"

if selected_item_name != "직접 입력하기":
    if safety_status == "안전":
        st.success("🟢 **[안전]** 전문가 권리분석 완료. 입찰 가능합니다.")
        safe_score = "PASS"
    else:
        st.error("🔴 **[위험]** 특이사항이 있습니다. 초보자 입찰 금지.")
        safe_score = "FAIL"
else:
    q = st.radio("살고 있는 임차인이 있나요?", ["아니오", "예"])
    if q == "아니오":
        st.success("🟢 안전합니다.")
        safe_score = "PASS"
    else:
        st.warning("⚠️ 임차인이 있다면 전입일자 확인이 필수입니다.")
        safe_score = "PASS" # 실습을 위해 일단 PASS 처리

# 2. 수익률 계산기
if safe_score == "PASS":
    st.header("2️⃣ 수익률 시뮬레이션")
    c1, c2 = st.columns(2)
    
    with c1:
        input_price = st.number_input("실제 시세 (원)", value=market_price, step=1000000)
        target_ratio = st.slider("낙찰가율 (%)", 80, 100, 90) / 100
    with c2:
        input_deposit = st.number_input("보증금 (원)", value=deposit, step=1000000)
        input_rent = st.number_input("월세 (원)", value=monthly_rent, step=10000)
        
    if st.button("📊 수익률 계산하기"):
        bid = input_price * target_ratio
        loan = bid * 0.8
        real_invest = bid - loan - input_deposit
        interest = loan * 0.05
        net_income = (input_rent * 12) - interest
        
        if real_invest > 0:
            yield_rate = (net_income / real_invest) * 100
        else:
            yield_rate = 0
            
        st.metric("예상 수익률", f"{yield_rate:.1f}%")
        st.write(f"실투자금: {int(real_invest):,}원 / 월 순수익: {int(net_income/12):,}원")
        
        if yield_rate >= 10:
            st.balloons()
            st.write("🏆 아주 훌륭한 물건입니다!")
