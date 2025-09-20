import streamlit as st
import requests
import time
import json
import random

# --- 세션 상태 초기화 ---
if "game_state" not in st.session_state:
    st.session_state.game_state = "main_menu"
if "player_state" not in st.session_state:
    st.session_state.player_state = {
        'x': 0, 'y': 0, 'y_crouched': 50,
        'is_jumping': False, 'jump_velocity': 0,
        'is_crouching': False
    }
else:
    # 키 오류 방지를 위한 방어 로직
    if 'x' not in st.session_state.player_state: st.session_state.player_state['x'] = 0
    if 'y' not in st.session_state.player_state: st.session_state.player_state['y'] = 0
    if 'y_crouched' not in st.session_state.player_state: st.session_state.player_state['y_crouched'] = 50
    if 'is_jumping' not in st.session_state.player_state: st.session_state.player_state['is_jumping'] = False
    if 'jump_velocity' not in st.session_state.player_state: st.session_state.player_state['jump_velocity'] = 0
    if 'is_crouching' not in st.session_state.player_state: st.session_state.player_state['is_crouching'] = False

if "current_weather" not in st.session_state:
    st.session_state.current_weather = "Normal"
if "temperature" not in st.session_state:
    st.session_state.temperature = None
if "last_weather_check" not in st.session_state:
    st.session_state.last_weather_check = 0
if "achievements" not in st.session_state:
    st.session_state.achievements = {
        "첫 등교": {"desc": "게임을 처음 시작했습니다.", "unlocked": False},
        "한파 전문가": {"desc": "한파 속에서 10초 이상 등교했습니다.", "unlocked": False},
        "폭염 전문가": {"desc": "폭염 속에서 10초 이상 등교했습니다.", "unlocked": False},
        "번개 전문가": {"desc": "번개 날씨를 겪었습니다.", "unlocked": False},
        "미세먼지 전문가": {"desc": "미세먼지 날씨를 겪었습니다.", "unlocked": False},
        "소나기 전문가": {"desc": "소나기 날씨를 겪었습니다.", "unlocked": False},
        "홍수 전문가": {"desc": "홍수 날씨를 겪었습니다.", "unlocked": False},
        "태풍 전문가": {"desc": "태풍 날씨를 겪었습니다.", "unlocked": False},
        "지진 전문가": {"desc": "지진 날씨를 겪었습니다.", "unlocked": False},
        "평범한 등교": {"desc": "평범한 날씨에 등교를 마쳤습니다.", "unlocked": False}
    }
if "time_in_weather" not in st.session_state:
    st.session_state.time_in_weather = 0
if "current_weather_start_time" not in st.session_state:
    st.session_state.current_weather_start_time = time.time()
if "weather_types" not in st.session_state:
    st.session_state.weather_types = ["Heatwave", "Extreme Cold", "Thunderstorm", "Dust Storm", "Heavy Rain", "Flood", "Typhoon"]


# --- JavaScript 키 입력 감지 스크립트 ---
js_script = """
<script>
    const streamlit = window.parent.document.querySelector('.stApp');
    const state = window.parent.streamlit_session_state.player_state;

    streamlit.addEventListener('keydown', (event) => {
        const key = event.key;
        let newX = state.x;
        let newY = state.y;

        if (key === 'w' || key === 'ArrowUp') { newY -= 10; }
        else if (key === 's' || key === 'ArrowDown') { newY += 10; }
        else if (key === 'a' || key === 'ArrowLeft') { newX -= 10; }
        else if (key === 'd' || key === 'ArrowRight') { newX += 10; }
        else if (key === ' ' && !state.is_jumping) { state.is_jumping = true; }
        else if (key === 'Shift') { state.is_crouching = true; }

        state.x = newX;
        state.y = newY;
        window.parent.streamlit_rerun();
    });

    streamlit.addEventListener('keyup', (event) => {
        const key = event.key;
        if (key === 'Shift') { state.is_crouching = false; }
        window.parent.streamlit_rerun();
    });
</script>
"""
st.components.v1.html(js_script, height=0)

# --- API 설정 ---
try:
    OPENWEATHERMAP_API_KEY = st.secrets["openweathermap"]["api_key"]
except KeyError:
    st.error("🚨 API 키를 찾을 수 없습니다! .streamlit/secrets.toml 파일을 확인해주세요.")
    st.stop()
SEOUL_LAT, SEOUL_LON = 37.5665, 126.9780
WEATHER_API_URL = f"https://api.openweathermap.org/data/2.5/weather?lat={SEOUL_LAT}&lon={SEOUL_LON}&appid={OPENWEATHERMAP_API_KEY}&units=metric"

# --- 유틸리티 함수 ---
def get_weather_data():
    if time.time() - st.session_state.last_weather_check < 600:
        return
    try:
        response = requests.get(WEATHER_API_URL)
        response.raise_for_status()
        weather_data = response.json()
        temp_celsius = weather_data['main']['temp']
        st.session_state.temperature = temp_celsius

        # 실제 날씨 데이터가 아닌, 게임 내 자연재해 목록에서 무작위로 선택하도록 수정
        # 이 부분을 주석 처리하고 아래 무작위 선택을 활성화하면 테스트하기 편합니다.
        # if temp_celsius >= 30:
        #     st.session_state.current_weather = "Heatwave"
        # elif temp_celsius <= -5:
        #     st.session_state.current_weather = "Extreme Cold"
        # else:
        #     st.session_state.current_weather = "Normal"
        
        # 임시: 게임 테스트를 위해 무작위 날씨로 설정
        st.session_state.current_weather = random.choice(st.session_state.weather_types + ["Normal"])

        st.session_state.last_weather_check = time.time()
    except Exception as e:
        st.error(f"날씨 정보를 가져오는 데 실패했습니다: {e}")

def update_player_state():
    if st.session_state.player_state['is_jumping']:
        if st.session_state.player_state['jump_velocity'] == 0:
            st.session_state.player_state['jump_velocity'] = 20
        st.session_state.player_state['y'] -= st.session_state.player_state['jump_velocity']
        st.session_state.player_state['jump_velocity'] -= 2
        if st.session_state.player_state['y'] >= 0:
            st.session_state.player_state['y'] = 0
            st.session_state.player_state['is_jumping'] = False
            st.session_state.player_state['jump_velocity'] = 0

    if st.session_state.player_state['is_crouching']:
        st.session_state.player_state['y'] = st.session_state.player_state['y_crouched']
    elif not st.session_state.player_state['is_jumping']:
        st.session_state.player_state['y'] = 0

def start_game():
    st.session_state.game_state = "playing"
    st.session_state.game_time_left = 600
    st.session_state.current_weather_start_time = time.time()
    # "첫 등교" 업적 달성
    if not st.session_state.achievements["첫 등교"]["unlocked"]:
        st.session_state.achievements["첫 등교"]["unlocked"] = True
        st.balloons()
        st.toast("🎉 업적 달성: 첫 등교")

def return_to_main_menu():
    st.session_state.game_state = "main_menu"

# --- 화면 렌더링 함수 ---
def main_menu():
    st.title("절대 평범하지 않은 등교")
    st.write("당신의 평범한 등교를 방해하는 모든 것들로부터 살아남으세요!")
    get_weather_data()
    st.write(f"--- 오늘의 서울 날씨 ---")
    st.write(f"현재 온도: {st.session_state.temperature}°C")
    st.write(f"날씨 상태: **{st.session_state.current_weather}**")
    st.write("")
    st.button("게임 시작", on_click=start_game, use_container_width=True)
    st.button("업적 보기", on_click=show_achievements, use_container_width=True)
    st.write("---")
    st.write("조작법: W,A,S,D/방향키 (이동), Space (점프), Shift (숙이기)")

def game_play():
    st.title("등교 중...")
    update_player_state()
    st.write(f"현재 플레이어 위치: X={st.session_state.player_state['x']}, Y={st.session_state.player_state['y']}")
    st.write(f"점프 상태: {'점프 중' if st.session_state.player_state['is_jumping'] else '일반'}")
    st.write(f"숙이기 상태: {'숙이는 중' if st.session_state.player_state['is_crouching'] else '일반'}")
    st.write(f"현재 날씨: **{st.session_state.current_weather}**")

    # 날씨 기반 업적 달성 로직 (시간 기준은 임시로 10초)
    elapsed_time = time.time() - st.session_state.current_weather_start_time
    if st.session_state.current_weather == "Heatwave" and elapsed_time >= 10 and not st.session_state.achievements["폭염 전문가"]["unlocked"]:
        st.session_state.achievements["폭염 전문가"]["unlocked"] = True
        st.balloons()
        st.toast("🎉 업적 달성: 폭염 전문가")
    elif st.session_state.current_weather == "Extreme Cold" and elapsed_time >= 10 and not st.session_state.achievements["한파 전문가"]["unlocked"]:
        st.session_state.achievements["한파 전문가"]["unlocked"] = True
        st.balloons()
        st.toast("🎉 업적 달성: 한파 전문가")
    # 다른 자연재해 업적 추가 (나머지는 아직 로직 미구현, 추후 추가 예정)

    # 날씨에 따른 시각적 효과
    weather_effects = {
        "Heatwave": "🥵 폭염! 일사병에 조심하세요!",
        "Extreme Cold": "🥶 한파! 동상에 조심하세요!",
        "Thunderstorm": "⚡️ 번개와 천둥! 건물 아래로 피하세요!",
        "Dust Storm": "😷 미세먼지! 마스크를 착용하세요!",
        "Heavy Rain": "☔️ 소나기! 우산을 챙기세요!",
        "Flood": "🌊 홍수! 물을 피해 높은 곳으로 올라가세요!",
        "Typhoon": "🌪️ 태풍! 실내로 대피하세요!"
    }
    if st.session_state.current_weather in weather_effects:
        st.warning(weather_effects[st.session_state.current_weather])
    else:
        st.write("☀️ 평범한 날입니다.")
    
    if st.button("메인 메뉴로 돌아가기", on_click=return_to_main_menu, use_container_width=True):
        pass

def show_achievements():
    st.session_state.game_state = "achievements"

def achievements_screen():
    st.title("업적 목록")
    st.write("달성한 업적들을 확인해 보세요!")
    for key, value in st.session_state.achievements.items():
        if value["unlocked"]:
            st.success(f"✅ **{key}**")
            st.write(f"  - {value['desc']}")
        else:
            st.info(f"◻️ **{key}**")
            st.write(f"  - {value['desc']}")
    
    st.write("")
    if st.button("돌아가기", on_click=return_to_main_menu, use_container_width=True):
        pass

# --- 앱 실행 루프 ---
if __name__ == "__main__":
    if st.session_state.game_state == "main_menu":
        main_menu()
    elif st.session_state.game_state == "playing":
        game_play()
    elif st.session_state.game_state == "achievements":
        achievements_screen()