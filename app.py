import streamlit as st
import requests
import pandas as pd
from streamlit_js_eval import streamlit_js_eval, get_geolocation

# 1. 페이지 설정
st.set_page_config(page_title="SkyMood - 전 세계 날씨", page_icon="🌈", layout="centered")

# CSS 스타일링
st.markdown("""
    <style>
    .main { text-align: center; }
    .stButton>button { width: 100%; border-radius: 20px; }
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 15px;
        text-align: center;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.05);
    }
    .recommendation-box {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 20px;
        border-left: 5px solid #ff4b4b;
        margin-top: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# 2. API 설정 (st.secrets 활용)
API_KEY = st.secrets["WEATHER_API_KEY"]
BASE_URL = "http://api.weatherapi.com/v1/forecast.json"

# 3. 사이드바 - 위치 입력 및 GPS 로직
with st.sidebar:
    st.title("📍 위치 설정")
    # 사용자가 검색어를 입력할 수 있는 창 (기본값 Seoul)
    city_input = st.text_input("도시 이름을 입력하세요 (영어/한글)", "Seoul")
    
    st.markdown("---")
    st.write("또는 현재 위치를 사용해보세요:")
    
    # GPS 정보 가져오기
    loc = get_geolocation()
    
    # [한국 지역 우선 검색 로직]
    if city_input != "Seoul":
        # 입력된 도시명 뒤에 ', South Korea'를 붙여 한국 지역을 먼저 찾도록 유도합니다.
        query = f"{city_input}, South Korea"
    elif loc:
        lat = loc['coords']['latitude']
        lon = loc['coords']['longitude']
        query = f"{lat},{lon}"
        st.success("📍 GPS 기반 현재 위치 날씨를 불러옵니다.")
    else:
        query = city_input

# 4. 데이터 불러오기 함수
def get_weather_data(q):
    params = {
        "key": API_KEY,
        "q": q,
        "days": 1,
        "aqi": "no",
        "alerts": "no",
        "lang": "ko"
    }
    try:
        response = requests.get(BASE_URL, params=params)
        return response.json()
    except:
        return {"error": "API 요청 실패"}

# 5. 메인 화면 구성
data = get_weather_data(query)

if "error" not in data:
    current = data['current']
    location = data['location']
    forecast = data['forecast']['forecastday'][0]['astro']
    
    temp = current['temp_c']
    condition = current['condition']['text']
    
    # 날씨 아이콘 매핑
    icon_map = {"맑음": "☀️", "흐림": "☁️", "구름 많음": "⛅", "비": "☔", "소나기": "🌧️", "눈": "☃️", "안개": "🌫️"}
    weather_emoji = icon_map.get(condition, "🌈")
    
    # 상단 헤더 표시
    st.markdown(f"## {location['name']}, {location['region']}, {location['country']} {weather_emoji}")
    st.markdown(f"### 현재 상태: **{condition}**")
    
    col_temp, col_comment = st.columns([1, 1])
    with col_temp:
        st.markdown(f"<h1 style='font-size: 70px;'>{temp}°C</h1>", unsafe_allow_html=True)
    with col_comment:
        if temp >= 30:
            st.markdown("### 🥵\n**너무 더워요!** 시원한 실내에 머무르세요.")
        elif temp <= 0:
            st.markdown("### 🥶\n**꽁꽁 얼어붙겠어요!** 따뜻하게 입으세요.")
        else:
            st.markdown("### 😊\n**활동하기 딱 좋은 날씨예요!**")

    st.markdown("---")

    # 세부 정보 카드
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"<div class='metric-card'>💧 습도<br><h3>{current['humidity']}%</h3></div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div class='metric-card'>🌡️ 체감<br><h3>{current['feelslike_c']}°C</h3></div>", unsafe_allow_html=True)
    with c3:
        st.markdown(f"<div class='metric-card'>☀️ UV 지수<br><h3>{current['uv']}</h3></div>", unsafe_allow_html=True)

    st.markdown(f"#### 🌙 오늘 밤 달의 모양: **{forecast['moon_phase']}**")

    # 6. 라이프스타일 추천 섹션
    st.markdown("### 🎯 오늘의 라이프스타일 추천")
    
    rec_place, rec_action, feeling = "", "", ""
    
    if "비" in condition or "소나기" in condition:
        rec_place = "창밖이 잘 보이는 통창 카페 ☕"
        rec_action = "따뜻한 차를 마시며 독서하기"
        feeling = "차분해지고 감수성이 풍부해질 거예요."
    elif temp >= 28:
        rec_place = "에어컨이 시원한 영화관 🎬"
        rec_action = "최신 개봉 영화 관람하기"
        feeling = "더위를 잊고 짜릿한 쾌감을 느낄 거예요."
    elif "맑음" in condition:
        rec_place = "탁 트인 근처 공원 🌳"
        rec_action = "가벼운 조깅이나 피크닉 즐기기"
        feeling = "에너지가 충전되고 활기찬 기분이 들 거예요."
    else:
        rec_place = "포근한 내 방 침대 위 🏠"
        rec_action = "좋아하는 음악 플레이리스트 듣기"
        feeling = "편안하고 안락한 휴식을 즐길 수 있어요."

    st.markdown(f"""
    <div class="recommendation-box">
        <h4>📍 추천 장소: {rec_place}</h4>
        <p><strong>💡 활동:</strong> {rec_action}</p>
        <p><strong>✨ 예상 기분:</strong> {feeling}</p>
    </div>
    """, unsafe_allow_html=True)

else:
    st.error("도시 정보를 불러올 수 없습니다. 도시 이름을 영어로 정확히 입력했는지 확인해 주세요.")

st.caption("Data provided by WeatherAPI.com | Built with Streamlit")