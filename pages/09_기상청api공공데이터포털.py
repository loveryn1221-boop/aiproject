

import html
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote

import requests
import streamlit as st

st.set_page_config(
    page_title="별빛 날씨 정원 | 전국 3일 예보",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

KST = ZoneInfo("Asia/Seoul")
BASE_URL = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0"

# 전국 17개 시·도 대표 예보 지점
REGIONS = {
    "서울특별시": {"nx": 60, "ny": 127, "spot": "서울"},
    "부산광역시": {"nx": 98, "ny": 76, "spot": "부산"},
    "대구광역시": {"nx": 89, "ny": 90, "spot": "대구"},
    "인천광역시": {"nx": 55, "ny": 124, "spot": "인천"},
    "광주광역시": {"nx": 58, "ny": 74, "spot": "광주"},
    "대전광역시": {"nx": 67, "ny": 100, "spot": "대전"},
    "울산광역시": {"nx": 102, "ny": 84, "spot": "울산"},
    "세종특별자치시": {"nx": 66, "ny": 103, "spot": "세종"},
    "경기도": {"nx": 60, "ny": 121, "spot": "수원"},
    "강원특별자치도": {"nx": 73, "ny": 134, "spot": "춘천"},
    "충청북도": {"nx": 69, "ny": 106, "spot": "청주"},
    "충청남도": {"nx": 55, "ny": 106, "spot": "홍성"},
    "전북특별자치도": {"nx": 63, "ny": 89, "spot": "전주"},
    "전라남도": {"nx": 51, "ny": 67, "spot": "무안"},
    "경상북도": {"nx": 91, "ny": 106, "spot": "안동"},
    "경상남도": {"nx": 90, "ny": 77, "spot": "창원"},
    "제주특별자치도": {"nx": 53, "ny": 38, "spot": "제주"},
}


# ---------------------------------
# 1. 기상청 API 발표 시각 계산
# ---------------------------------

def latest_forecast_base(now):
    """단기예보의 최신 발표 시각 계산"""

    reference = now - timedelta(minutes=10)

    for hour in (23, 20, 17, 14, 11, 8, 5, 2):
        candidate = reference.replace(
            hour=hour,
            minute=0,
            second=0,
            microsecond=0
        )

        if candidate <= reference:
            return candidate

    previous_day = reference - timedelta(days=1)

    return previous_day.replace(
        hour=23,
        minute=0,
        second=0,
        microsecond=0
    )


def latest_observation_base(now):
    """최신 초단기실황 발표 시각 계산"""

    reference = now - timedelta(minutes=10)

    return reference.replace(
        minute=0,
        second=0,
        microsecond=0
    )


# ---------------------------------
# 2. 기상청 API 데이터 요청
# ---------------------------------

@st.cache_data(ttl=600, show_spinner=False)
def request_kma(endpoint, params, api_key):

    safe_key = unquote(str(api_key).strip())

    request_params = dict(params)
    request_params["serviceKey"] = safe_key

    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        params=request_params,
        timeout=20
    )

    response.raise_for_status()

    payload = response.json()

    header = payload.get(
        "response", {}
    ).get("header", {})

    result_code = str(
        header.get("resultCode", "00")
    )

    if result_code not in ("00", "0"):
        message = header.get(
            "resultMsg",
            "기상청 API 오류"
        )

        raise RuntimeError(
            f"기상청 API 오류 ({result_code}): {message}"
        )

    body = payload.get(
        "response", {}
    ).get("body", {})

    return body.get(
        "items", {}
    ).get("item", []) or []


# ---------------------------------
# 3. 3일간 단기예보 가져오기
# ---------------------------------

def get_forecast(api_key, nx, ny, now):

    base = latest_forecast_base(now)

    params = {
        "pageNo": 1,
        "numOfRows": 1000,
        "dataType": "JSON",
        "base_date": base.strftime("%Y%m%d"),
        "base_time": base.strftime("%H%M"),
        "nx": nx,
        "ny": ny,
    }

    items = request_kma(
        "getVilageFcst",
        params,
        api_key
    )

    if not items:
        raise RuntimeError(
            "예보 데이터가 비어 있습니다."
        )

    return items, base


# ---------------------------------
# 4. 현재 기온 실황 가져오기
# ---------------------------------

def get_current_observation(
    api_key, nx, ny, now
):

    base = latest_observation_base(now)

    params = {
        "pageNo": 1,
        "numOfRows": 100,
        "dataType": "JSON",
        "base_date": base.strftime("%Y%m%d"),
        "base_time": base.strftime("%H%M"),
        "nx": nx,
        "ny": ny,
    }

    items = request_kma(
        "getUltraSrtNcst",
        params,
        api_key
    )

    return {
        item.get("category"): item.get("obsrValue")
        for item in items
    }, base


# ---------------------------------
# 5. 날씨 설명 및 이모지
# ---------------------------------

def weather_description(sky, pty):

    pty_text = {
        "0": "강수 없음",
        "1": "비",
        "2": "비 또는 눈",
        "3": "눈",
        "4": "소나기",
        "5": "빗방울",
        "6": "빗방울 또는 눈날림",
        "7": "눈날림",
    }

    sky_text = {
        "1": "맑음",
        "3": "구름 조금",
        "4": "흐림",
    }

    pty = str(pty or "0")
    sky = str(sky or "1")

    if pty != "0":
        return pty_text.get(pty, "강수")

    return sky_text.get(
        sky, "날씨 정보 확인 중"
    )


def weather_emoji(sky, pty):

    pty = str(pty or "0")

    if pty in ("1", "4", "5"):
        return "🌧️"

    if pty in ("2", "6"):
        return "🌨️"

    if pty in ("3", "7"):
        return "❄️"

    sky = str(sky or "1")

    return {
        "1": "☀️",
        "3": "🌤️",
        "4": "☁️",
    }.get(sky, "🌈")


# ---------------------------------
# 6. 예보 데이터 정리
# ---------------------------------

def make_forecast_lookup(items):

    lookup = {}
    daily = {}

    for item in items:

        date_key = str(
            item.get("fcstDate", "")
        )

        time_key = str(
            item.get("fcstTime", "")
        )

        category = item.get("category")
        value = item.get("fcstValue")

        if not date_key or not time_key or not category:
            continue

        lookup.setdefault(
            (date_key, time_key), {}
        )[category] = value

        daily.setdefault(
            date_key, {}
        )[category] = (
            daily.setdefault(
                date_key, {}
            ).get(category, []) + [value]
        )

    return lookup, daily


# ---------------------------------
# 7. 체감온도 간이 계산
# ---------------------------------

def estimate_feels_like(
    temp_c, humidity, wind_ms
):

    if temp_c is None:
        return None

    t = float(temp_c)

    rh = (
        float(humidity)
        if humidity not in (None, "")
        else 50.0
    )

    wind_kmh = (
        float(wind_ms) * 3.6
        if wind_ms not in (None, "")
        else 0.0
    )

    # 추운 날의 풍속을 고려한 체감온도
    if t <= 10 and wind_kmh > 4.8:

        feels = (
            13.12
            + 0.6215 * t
            - 11.37 * (wind_kmh ** 0.16)
            + 0.3965 * t * (wind_kmh ** 0.16)
        )

        return round(feels, 1)

    # 더운 날의 열지수
    if t >= 27 and rh >= 40:

        tf = t * 9 / 5 + 32

        hi = (
            -42.379
            + 2.04901523 * tf
            + 10.14333127 * rh
            - 0.22475541 * tf * rh
            - 0.00683783 * tf * tf
            - 0.05481717 * rh * rh
            + 0.00122874 * tf * tf * rh
            + 0.00085282 * tf * rh * rh
            - 0.00000199 * tf * tf * rh * rh
        )

        return round((hi - 32) * 5 / 9, 1)

    return round(t, 1)


def fmt_temp(value):

    try:
        return f"{float(value):.1f}°C"

    except (TypeError, ValueError):
        return "정보 없음"


def get_day_label(day):

    weekdays = [
        "월", "화", "수", "목",
        "금", "토", "일"
    ]

    return (
        f"{day.month}월 {day.day}일 "
        f"({weekdays[day.weekday()]})"
    )


# ---------------------------------
# 8. 판타지 디자인 CSS
# ---------------------------------

st.markdown("""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=Gowun+Dodum&family=Jua&display=swap'
);

html, body, [class*="css"] {
    font-family: 'Gowun Dodum', sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at 12% 8%,
            rgba(255,210,232,.88),
            transparent 28%
        ),
        radial-gradient(
            circle at 88% 12%,
            rgba(194,220,255,.75),
            transparent 30%
        ),
        linear-gradient(
            145deg,
            #fff1f7 0%,
            #eaf3ff 48%,
            #f4eaff 100%
        );

    color: #30264b;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* 메인 제목 */

.hero {
    position: relative;
    overflow: hidden;
    padding: 2.1rem 2rem;
    border-radius: 30px;

    background:
        linear-gradient(
            120deg,
            rgba(255,255,255,.82),
            rgba(255,238,248,.70)
        );

    border: 1px solid rgba(255,255,255,.9);

    box-shadow:
        0 18px 55px rgba(125,94,160,.16);

    text-align: center;
}

.hero h1 {
    font-family: 'Jua', sans-serif;
    font-size: clamp(2.1rem, 5vw, 3.7rem);
    margin: 0;
    color: #704a9c;
}

.hero p {
    font-size: 1.05rem;
    color: #78658f;
    margin: .55rem 0 0;
}

/* 반짝이는 장식 */

.hero-sparkle {
    position: absolute;
    font-size: 1.8rem;
    animation: twinkle 2.2s ease-in-out infinite alternate;
}

@keyframes twinkle {
    from {
        transform: scale(.75) rotate(-10deg);
        opacity: .45;
    }

    to {
        transform: scale(1.18) rotate(12deg);
        opacity: 1;
    }
}

/* 날아가는 새 */

@keyframes drift {
    0% {
        transform: translateX(-12vw) translateY(0) rotate(-5deg);
    }

    100% {
        transform: translateX(110vw) translateY(-18px) rotate(8deg);
    }
}

.sky-decor {
    position: fixed;
    top: 13%;
    left: -12%;
    z-index: 0;
    pointer-events: none;
    font-size: 1.7rem;
    opacity: .52;
    animation: drift 28s linear infinite;
}

/* 떠다니는 아이콘 */

@keyframes floaty {
    0%, 100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-13px);
    }
}

/* 현재 기온 */

.current-card {
    padding: 1.6rem;
    border-radius: 28px;
    text-align: center;
    color: white;

    background:
        linear-gradient(
            135deg,
            #8d73d8,
            #ee8fbd 55%,
            #ffbd92
        );

    box-shadow:
        0 16px 40px rgba(160,104,183,.28);

    border: 1px solid rgba(255,255,255,.65);
}

.current-temp {
    font-family: 'Jua', sans-serif;
    font-size: clamp(3.5rem, 9vw, 6rem);
    line-height: 1.05;

    text-shadow:
        0 5px 20px rgba(75,35,100,.18);
}

.current-sub {
    font-size: 1rem;
    opacity: .95;
}

.stat-pill {
    display: inline-block;
    padding: .55rem .9rem;
    margin: .3rem .18rem 0;
    border-radius: 999px;

    background: rgba(255,255,255,.2);
    border: 1px solid rgba(255,255,255,.35);

    font-size: .95rem;
}

/* 제목 */

.section-title {
    font-family: 'Jua', sans-serif;
    color: #694b91;
    font-size: 1.75rem;
    margin: 1.2rem 0 .8rem;
}

/* 예보 카드 */

.forecast-card {
    min-height: 260px;
    padding: 1.25rem 1rem;
    border-radius: 24px;
    text-align: center;
    position: relative;
    overflow: hidden;

    box-shadow:
        0 12px 28px rgba(87,75,120,.13);

    border: 1px solid rgba(255,255,255,.78);
}

.forecast-card .time-icon {
    font-size: 2.2rem;
    animation: floaty 3s ease-in-out infinite;
}

.forecast-card .temp {
    font-family: 'Jua', sans-serif;
    font-size: 2.35rem;
    margin: .35rem 0;
}

.forecast-card .condition {
    font-size: 1rem;
    font-weight: 700;
}

.forecast-card .small {
    font-size: .88rem;
    opacity: .85;
    line-height: 1.7;
}

/* 아침 */

.morning {
    background:
        linear-gradient(
            155deg,
            #fff0c9,
            #ffc8d9 58%,
            #e8caff
        );

    color: #71466d;
}

/* 정오 */

.noon {
    background:
        linear-gradient(
            155deg,
            #a7e6ff,
            #fff3bd 58%,
            #b8e6d1
        );

    color: #285b79;
}

/* 저녁 */

.evening {
    background:
        linear-gradient(
            155deg,
            #373b78,
            #8b70b8 60%,
            #e2a6cf
        );

    color: white;
}

/* 안내문 */

.note {
    padding: 1rem 1.2rem;
    border-radius: 18px;

    background: rgba(255,255,255,.68);
    border: 1px solid rgba(255,255,255,.9);

    color: #665477;
}

footer {
    visibility: hidden;
}

[data-testid="stSelectbox"] label {
    font-weight: 700;
    color: #60447f;
}

.stButton>button {
    border-radius: 14px;
    border: 0;

    background:
        linear-gradient(
            90deg,
            #b18ce8,
            #ef9fc6
        );

    color: white;
    font-weight: 700;
}

</style>

<div class="sky-decor">🕊️ ✨ 🕊️</div>

<div class="hero">

    <span class="hero-sparkle"
          style="top:16px;left:8%">✨</span>

    <span class="hero-sparkle"
          style="top:25px;right:10%;animation-delay:.7s">🌸</span>

    <span class="hero-sparkle"
          style="bottom:18px;left:18%;animation-delay:1.1s">⭐</span>

    <h1>별빛 날씨 정원</h1>

    <p>
        오늘의 하늘부터 앞으로 3일의
        마법 같은 날씨까지 🌈
    </p>

</div>

""", unsafe_allow_html=True)


# ---------------------------------
# 9. 사용자가 직접 지역 선택
# ---------------------------------

st.write("")

col_region, col_info = st.columns([1, 2])

with col_region:

    selected_region = st.selectbox(
        "🗺️ 날씨를 확인할 시·도를 선택해 주세요",
        list(REGIONS.keys())
    )

with col_info:

    st.markdown(
        f"""
        <div class='note' style='margin-top:1.85rem'>

        📍 선택한 지역:
        <b>{html.escape(selected_region)}</b>

        · 대표 예보 지점:
        <b>{html.escape(REGIONS[selected_region]['spot'])}</b>

        <br>

        시·도별 대표 지점의 예보이며,
        같은 시·도 안에서도 실제 날씨는
        지역에 따라 다를 수 있어요.

        </div>
        """,
        unsafe_allow_html=True
    )


# ---------------------------------
# 10. API 키 불러오기
# ---------------------------------

api_key = st.secrets.get("kma_api", "")

if not api_key:

    st.error(
        "API 키를 찾을 수 없어요. "
        "Streamlit Cloud의 Settings → Secrets에 "
        "kma_api를 등록해 주세요."
    )

    st.code(
        'kma_api = "공공데이터포털에서 발급받은 일반 인증키(Decoding)"',
        language="toml"
    )

    st.stop()


now = datetime.now(KST)

region = REGIONS[selected_region]


# ---------------------------------
# 11. 날씨 데이터 불러오기
# ---------------------------------

with st.spinner(
    f"✨ {selected_region}의 날씨 정보를 불러오는 중이에요..."
):

    try:

        forecast_items, forecast_base = get_forecast(
            api_key,
            region["nx"],
            region["ny"],
            now
        )

        current_data, observation_base = get_current_observation(
            api_key,
            region["nx"],
            region["ny"],
            now
        )

    except requests.exceptions.Timeout:

        st.error(
            "기상청 서버 응답 시간이 초과되었어요. "
            "잠시 후 다시 시도해 주세요."
        )

        st.stop()

    except requests.exceptions.HTTPError as exc:

        st.error(
            f"기상청 API HTTP 오류가 발생했어요: {exc}"
        )

        st.info(
            "API 활용 신청 승인 여부와 서비스 주소, "
            "인증키를 확인해 주세요."
        )

        st.stop()

    except (
        requests.exceptions.RequestException,
        ValueError,
        RuntimeError,
        KeyError
    ) as exc:

        st.error(
            f"날씨 정보를 가져오지 못했어요: {exc}"
        )

        st.info(
            "공공데이터포털의 단기예보 조회서비스 "
            "활용 신청과 API 키 설정을 확인해 주세요."
        )

        st.stop()


lookup, daily = make_forecast_lookup(
    forecast_items
)


# ---------------------------------
# 12. 현재 기온 및 날씨 계산
# ---------------------------------

current_temp = current_data.get("T1H")

current_source = "기상청 초단기실황 관측"

today_key = now.strftime("%Y%m%d")

nearest_today = []

for (date_key, time_key), values in lookup.items():

    if date_key == today_key:

        try:

            forecast_dt = datetime.strptime(
                date_key + time_key,
                "%Y%m%d%H%M"
            ).replace(tzinfo=KST)

            nearest_today.append(
                (
                    abs((forecast_dt - now).total_seconds()),
                    forecast_dt,
                    values
                )
            )

        except ValueError:
            continue


nearest_values = (
    min(nearest_today, key=lambda row: row[0])[2]
    if nearest_today
    else {}
)


# 실황 기온이 없을 때 가장 가까운 예보 기온 사용

if current_temp in (None, ""):

    future_candidates = [
        row for row in nearest_today
        if row[1] >= now
        and row[2].get("TMP") not in (None, "")
    ]

    if future_candidates:

        current_temp = min(
            future_candidates,
            key=lambda row: row[1]
        )[2].get("TMP")

        current_source = "가장 가까운 단기예보(실황 대체)"


humidity_now = (
    current_data.get("REH")
    or nearest_values.get("REH")
)

wind_now = (
    current_data.get("WSD")
    or nearest_values.get("WSD")
)

feels_like = estimate_feels_like(
    current_temp,
    humidity_now,
    wind_now
)


# ---------------------------------
# 13. 오늘의 최저 및 최고기온
# ---------------------------------

today_daily = daily.get(today_key, {})

mins = []
maxs = []

for raw in today_daily.get("TMN", []):

    try:
        mins.append(float(raw))
    except (TypeError, ValueError):
        pass


for raw in today_daily.get("TMX", []):

    try:
        maxs.append(float(raw))
    except (TypeError, ValueError):
        pass


forecast_temps = []

for (date_key, _time_key), values in lookup.items():

    if (
        date_key == today_key
        and values.get("TMP") not in (None, "")
    ):

        try:
            forecast_temps.append(
                float(values["TMP"])
            )
        except (TypeError, ValueError):
            pass


min_temp = (
    min(mins)
    if mins
    else (
        min(forecast_temps)
        if forecast_temps
        else None
    )
)

max_temp = (
    max(maxs)
    if maxs
    else (
        max(forecast_temps)
        if forecast_temps
        else None
    )
)


# ---------------------------------
# 14. 현재 날씨 크게 표시
# ---------------------------------

st.markdown(
    "<div class='section-title'>"
    "💖 오늘의 날씨 한눈에 보기"
    "</div>",
    unsafe_allow_html=True
)

current_display = fmt_temp(current_temp)
min_display = fmt_temp(min_temp)
max_display = fmt_temp(max_temp)
feels_display = fmt_temp(feels_like)

current_sky = nearest_values.get("SKY", "1")

current_pty = current_data.get(
    "PTY",
    nearest_values.get("PTY", "0")
)

current_weather = weather_description(
    current_sky,
    current_pty
)

current_icon = weather_emoji(
    current_sky,
    current_pty
)


st.markdown(
    f"""
    <div class='current-card'>

        <div style='font-size:1.1rem'>
            {html.escape(selected_region)}
            · {now.strftime('%Y년 %m월 %d일')}
        </div>

        <div style='font-size:3rem;margin:.2rem'>
            {current_icon}
        </div>

        <div class='current-temp'>
            {current_display}
        </div>

        <div class='current-sub'>
            {html.escape(current_weather)}
            · 현재 기온
        </div>

        <div style='margin-top:1rem'>

            <span class='stat-pill'>
                🌡️ 최저 {min_display}
            </span>

            <span class='stat-pill'>
                🔥 최고 {max_display}
            </span>

            <span class='stat-pill'>
                🍃 체감 {feels_display}
            </span>

        </div>

        <div style='font-size:.78rem;margin-top:.85rem;opacity:.85'>
            기온 출처: {html.escape(current_source)}
            · 체감온도는 기온·습도·풍속 기반 간이 추정치
        </div>

    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------------
# 15. 3일간 시간대별 예보
# ---------------------------------

st.markdown(
    "<div class='section-title'>"
    "🌈 앞으로 3일, 시간대별 하늘 이야기"
    "</div>",
    unsafe_allow_html=True
)

st.caption(
    "🌅 아침 06:00 · ☀️ 정오 12:00 · 🌙 저녁 18:00 "
    "| 각 카드의 배경과 분위기는 시간대별 테마로 표현했어요."
)


slots = [

    (
        "06:00",
        "🌅",
        "아침",
        "morning",
        "🐦 🕊️",
        "새들이 아침 하늘을 날아요"
    ),

    (
        "12:00",
        "☀️",
        "정오",
        "noon",
        "☁️ ✨",
        "햇살이 구름 사이로 반짝여요"
    ),

    (
        "18:00",
        "🌙",
        "저녁",
        "evening",
        "⭐ 🌌",
        "달과 별이 밤하늘을 밝혀요"
    ),

]


for day_offset in range(3):

    day = (
        now + timedelta(days=day_offset)
    ).date()

    date_key = day.strftime("%Y%m%d")

    st.markdown(
        f"""
        <div class='section-title'
             style='font-size:1.35rem'>

            📅 {get_day_label(day)}

        </div>
        """,
        unsafe_allow_html=True
    )

    cols = st.columns(3, gap="medium")

    for col, (
        time_key,
        time_icon,
        label,
        theme,
        decoration,
        tagline
    ) in zip(cols, slots):

        with col:

            values = lookup.get(
                (
                    date_key,
                    time_key.replace(":", "")
                ),
                {}
            )

            target_dt = datetime.strptime(
                date_key + time_key.replace(":", ""),
                "%Y%m%d%H%M"
            ).replace(tzinfo=KST)


            # 오늘 이미 지나간 시간

            if (
                day_offset == 0
                and target_dt < now - timedelta(minutes=30)
            ):

                temp_text = "시간 경과"

                condition_text = "지나간 시간대예요"

                icon = time_icon

                detail = "다음 시간대의 예보를 확인해 주세요"


            # 예보 데이터 없음

            elif not values:

                temp_text = "정보 없음"

                condition_text = "예보 데이터 준비 중"

                icon = time_icon

                detail = "잠시 후 새로고침해 주세요"


            # 정상 예보 표시

            else:

                temp_text = fmt_temp(
                    values.get("TMP")
                )

                condition_text = weather_description(
                    values.get("SKY"),
                    values.get("PTY")
                )

                icon = weather_emoji(
                    values.get("SKY"),
                    values.get("PTY")
                )

                pop = values.get("POP")
                reh = values.get("REH")
                wsd = values.get("WSD")

                detail_parts = []

                if pop not in (None, ""):
                    detail_parts.append(
                        f"강수확률 {pop}%"
                    )

                if reh not in (None, ""):
                    detail_parts.append(
                        f"습도 {reh}%"
                    )

                if wsd not in (None, ""):
                    detail_parts.append(
                        f"풍속 {wsd}m/s"
                    )

                detail = (
                    " · ".join(detail_parts)
                    if detail_parts
                    else "시간대별 예보"
                )


            # 시간대별 디자인 카드

            st.markdown(
                f"""
                <div class='forecast-card {theme}'>

                    <div class='time-icon'>
                        {time_icon} {html.escape(label)}
                    </div>

                    <div style='font-size:.9rem;margin:.3rem 0'>
                        {time_key}
                    </div>

                    <div style='font-size:2.4rem;margin:.25rem'>
                        {icon}
                    </div>

                    <div class='temp'>
                        {html.escape(temp_text)}
                    </div>

                    <div class='condition'>
                        {html.escape(condition_text)}
                    </div>

                    <div class='small' style='margin-top:.65rem'>
                        {html.escape(detail)}
                    </div>

                    <div class='small' style='margin-top:.7rem'>
                        {decoration}
                        <br>
                        {tagline}
                    </div>

                </div>
                """,
                unsafe_allow_html=True
            )


# ---------------------------------
# 16. 사용 안내
# ---------------------------------

st.write("")

st.markdown(
    """
    <div class='note'>

        💡 <b>알아두세요!</b>

        <br>

        ① 오늘의 현재 기온은 초단기실황 관측값을
        우선 사용합니다.
        실황값을 받을 수 없으면 가장 가까운
        단기예보 기온으로 대체합니다.

        <br>

        ② 체감온도는 앱에서 기온·습도·풍속을
        이용해 계산한 참고용 추정치이며,
        기상청 공식 체감온도와 다를 수 있습니다.

        <br>

        ③ 시·도 선택 시 해당 지역의 대표 지점
        예보를 표시합니다.
        시·도 안의 모든 시·군·구 날씨를
        평균한 값은 아닙니다.

        <br>

        ④ 데이터 제공:
        기상청 단기예보 조회서비스
        (공공데이터포털)

    </div>
    """,
    unsafe_allow_html=True
)


st.caption(
    f"마지막 화면 갱신: {now.strftime('%Y-%m-%d %H:%M')} "
    f"(한국 표준시) · "
    f"예보 발표 기준: {forecast_base.strftime('%Y-%m-%d %H:%M')}"
)


# ---------------------------------
# 17. 새로고침
# ---------------------------------

if st.button(
    "🔄 날씨 새로고침",
    use_container_width=True
):

    st.cache_data.clear()

    st.rerun()
