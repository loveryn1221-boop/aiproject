
import streamlit as st
import html

# ==========================================
# 1. 페이지 설정
# ==========================================

st.set_page_config(
    page_title="숲속 동물원 소감문 작성소",
    page_icon="🦁",
    layout="wide"
)

# ==========================================
# 2. 동물원 디자인
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Jua&family=Noto+Sans+KR:wght@400;500;700;900&display=swap');

.stApp {
    background: linear-gradient(
        180deg,
        #dff5dc 0%,
        #eff9df 35%,
        #fff5d9 70%,
        #e4f5dc 100%
    );
    font-family: 'Noto Sans KR', sans-serif;
}

.main .block-container {
    position: relative;
    z-index: 2;
    padding-top: 2rem;
    padding-bottom: 5rem;
    max-width: 1050px;
}

.zoo-background {
    position: fixed;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
    z-index: 0;
}

.animal {
    position: absolute;
    font-size: 40px;
    white-space: nowrap;
    opacity: 0.8;
}

.walk1 {
    bottom: 7%;
    left: -150px;
    animation: walkRight 25s linear infinite;
}

.walk2 {
    bottom: 15%;
    left: -150px;
    animation: walkRight 35s linear infinite;
    animation-delay: -12s;
}

.walk3 {
    bottom: 4%;
    right: -150px;
    animation: walkLeft 29s linear infinite;
}

.walk4 {
    bottom: 20%;
    right: -150px;
    animation: walkLeft 37s linear infinite;
    animation-delay: -8s;
}

.fly1 {
    top: 16%;
    left: -100px;
    animation: flyRight 18s linear infinite;
}

.fly2 {
    top: 33%;
    right: -100px;
    animation: flyLeft 22s linear infinite;
    animation-delay: -6s;
}

.fly3 {
    top: 55%;
    left: -100px;
    animation: flyRight 27s linear infinite;
    animation-delay: -10s;
}

.crawl1 {
    bottom: 30%;
    left: -100px;
    animation: walkRight 45s linear infinite;
}

.crawl2 {
    bottom: 12%;
    right: -100px;
    animation: walkLeft 40s linear infinite;
}

.tree1 {
    position: absolute;
    bottom: 0;
    left: 3%;
    font-size: 90px;
    animation: sway 4s ease-in-out infinite;
}

.tree2 {
    position: absolute;
    bottom: 0;
    right: 4%;
    font-size: 100px;
    animation: sway 5s ease-in-out infinite;
}

.tree3 {
    position: absolute;
    bottom: 1%;
    left: 45%;
    font-size: 65px;
}

@keyframes walkRight {
    from { transform: translateX(0); }
    to { transform: translateX(calc(100vw + 200px)); }
}

@keyframes walkLeft {
    from { transform: translateX(0); }
    to { transform: translateX(calc(-100vw - 200px)); }
}

@keyframes flyRight {
    0% { transform: translate(0, 0); }
    25% { transform: translate(25vw, -35px); }
    50% { transform: translate(50vw, 15px); }
    75% { transform: translate(75vw, -30px); }
    100% { transform: translate(calc(100vw + 200px), 0); }
}

@keyframes flyLeft {
    0% { transform: translate(0, 0); }
    50% { transform: translate(-50vw, -35px); }
    100% { transform: translate(calc(-100vw - 200px), 0); }
}

@keyframes sway {
    0%, 100% { transform: rotate(-3deg); }
    50% { transform: rotate(3deg); }
}

.main-title {
    text-align: center;
    font-family: 'Jua', sans-serif;
    color: #285c38;
    font-size: clamp(30px, 5vw, 48px);
    margin-bottom: 8px;
}

.sub-title {
    text-align: center;
    color: #527653;
    font-size: 17px;
    margin-bottom: 28px;
}

.animal-banner {
    text-align: center;
    font-size: 40px;
    letter-spacing: 7px;
    padding: 12px;
}

.section-title {
    font-family: 'Jua', sans-serif;
    color: #326342;
    font-size: 23px;
    margin-top: 15px;
    margin-bottom: 12px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.92);
    border: 2px solid #c7e6bd;
    border-radius: 20px;
    box-shadow: 0 5px 15px rgba(65,110,65,0.08);
}

.stButton > button {
    border-radius: 15px;
    border: none;
    background: linear-gradient(90deg,#398b58,#77b85d);
    color: white;
    font-size: 18px;
    font-weight: bold;
    padding: 12px 25px;
}

.stButton > button:hover {
    background: linear-gradient(90deg,#286a43,#5c9c49);
    color: white;
}

.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    border-radius: 12px;
    border: 1px solid #b7d9ae;
    background: #fffef8;
}

.footer {
    text-align: center;
    color: #648367;
    padding: 25px 0;
}
</style>

<div class="zoo-background">
    <span class="animal walk1">🦒 🦁 🐘</span>
    <span class="animal walk2">🐼 🐻 🐵</span>
    <span class="animal walk3">🦓 🦌 🐢</span>
    <span class="animal walk4">🐰 🦔 🦝</span>

    <span class="animal fly1">🦋 🐝 🐦</span>
    <span class="animal fly2">🦜 🦋 🐞</span>
    <span class="animal fly3">🐦 🐝 🦋</span>

    <span class="animal crawl1">🐛 🐌 🐜</span>
    <span class="animal crawl2">🐞 🐛 🐌</span>

    <span class="tree1">🌳</span>
    <span class="tree2">🌲</span>
    <span class="tree3">🌴</span>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 3. 제목
# ==========================================

st.markdown("""
<div class="animal-banner">
    🦁 🐘 🦒 🦋 🐼 🦜
</div>

<div class="main-title">
    🌳 숲속 동물원 소감문 작성소 🌳
</div>

<div class="sub-title">
    동물 친구들과 함께 나의 배움과 생각을 멋진 글로 만들어 보아요!
</div>
""", unsafe_allow_html=True)

# ==========================================
# 4. 소감문 단어 40개
# ==========================================

WORDS = {
    "감정과 느낌": {
        "뿌듯함": "마음속으로 흐뭇하고 보람을 느끼는 상태",
        "설렘": "마음이 가라앉지 않고 들떠서 두근거림",
        "벅차오름": "감격이나 기쁨 따위가 마음에 가득 참",
        "경이로움": "놀랍고 신비로운 느낌",
        "뭉클함": "어떤 감정이 갑자기 북받쳐 올라 가슴이 꽉 차는 느낌",
        "아쉬움": "부족하거나 미련이 남아 섭섭한 마음",
        "신선함": "산뜻하고 새로운 느낌",
        "친근감": "다정하고 가까운 느낌",
        "안도감": "마음이 놓여 편안한 느낌",
        "감명": "마음속에 깊이 새겨져 감동을 받음"
    },
    "배움과 성찰": {
        "깨달음": "생각하거나 경험하여 진리나 이치를 알게 됨",
        "성찰": "자기의 마음을 반성하고 살핌",
        "시야": "사물을 보거나 생각하는 범위",
        "통찰력": "예리한 관찰력으로 사물을 꿰뚫어 보는 능력",
        "재발견": "이미 알려져 있거나 지나쳤던 가치를 다시 찾아냄",
        "돌이켜보다": "지나간 일을 다시 생각하여 살피다",
        "되새기다": "어떤 말이나 일의 뜻을 깊이 생각하다",
        "반성": "자신의 언행에 대하여 잘못이나 부족함이 없는지 돌이켜 봄",
        "관점": "사물이나 현상을 관찰할 때 보고 생각하는 태도나 방향",
        "지평": "사물의 전망이나 가능성 또는 활동 범위"
    },
    "변화와 다짐": {
        "성장": "사람이나 사물 따위가 자라서 점점 커짐",
        "도약": "더 높은 단계로 발전함",
        "원동력": "어떤 일을 해 나가는 데 바탕이 되는 힘",
        "발판": "어떤 일이나 발전을 이루는 데 기초가 되는 것",
        "마중물": "큰 성과를 위한 작은 시작",
        "밑거름": "어떤 일을 이루는 데 바탕이 되는 노력",
        "정진하다": "한 가지 일에 마음을 쏟아 힘써 나아가다",
        "실천": "생각한 바를 실제로 행함",
        "변화": "사물의 성질이나 상태가 바뀌어 달라짐",
        "다짐": "앞으로 어떻게 하겠다고 굳게 마음을 정함"
    },
    "가치와 의미": {
        "보람": "어떤 일을 한 뒤에 얻어지는 좋은 결과나 만족감",
        "소중함": "매우 귀중하고 값진 느낌",
        "유대감": "서로 밀접하게 연결되어 있는 공통된 느낌",
        "시너지": "서로 협력하여 개별 효과의 합보다 더 큰 효과를 내는 일",
        "조화": "서로 잘 어울림",
        "배려": "도와주거나 보살펴 주려고 마음을 씀",
        "공감": "남의 감정이나 의견에 대하여 자기도 그렇다고 느낌",
        "책임감": "맡아서 해야 할 임무나 의무를 중히 여기는 마음",
        "뜻깊다": "의미나 가치가 매우 크다",
        "귀감": "본보기가 될 만한 모범"
    }
}

ALL_WORDS = [
    word
    for category in WORDS.values()
    for word in category
]

# ==========================================
# 5. 교육명 및 글자 수
# ==========================================

st.markdown(
    '<div class="section-title">📝 1. 어떤 교육을 받았나요?</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    education = st.text_input(
        "교육 또는 활동의 이름",
        placeholder="예: 인공지능 활용 교육, 환경 보호 교육, 진로 체험 교육"
    )

    target_length = st.number_input(
        "✏️ 원하는 소감문 글자 수 (공백 포함)",
        min_value=100,
        max_value=10000,
        value=700,
        step=100
    )

    st.caption("100자부터 10,000자까지 자유롭게 설정할 수 있어요.")

# ==========================================
# 6. 단어 선택
# ==========================================

st.markdown(
    '<div class="section-title">🌼 2. 소감문에 넣고 싶은 단어를 선택해 주세요!</div>',
    unsafe_allow_html=True
)

st.info("🐝 총 40개 단어 중 최소 5개부터 최대 15개까지 선택할 수 있어요!")

with st.container(border=True):

    selected_words = st.multiselect(
        "마음에 드는 단어를 골라 주세요.",
        options=ALL_WORDS,
        format_func=lambda word: (
            word + " · " +
            next(
                meaning
                for group in WORDS.values()
                for w, meaning in group.items()
                if w == word
            )
        ),
        max_selections=15,
        placeholder="단어를 검색하거나 목록에서 선택하세요."
    )

    st.markdown("#### 🌳 단어 모아보기")

    for category, word_dict in WORDS.items():

        with st.expander(
            f"🍀 {category} ({len(word_dict)}개)"
        ):

            for word, meaning in word_dict.items():

                checked = "✅" if word in selected_words else "▫️"

                st.markdown(
                    f"{checked} **{word}** : {meaning}"
                )

    st.caption(
        f"현재 선택한 단어: {len(selected_words)}개 / 15개"
    )

# ==========================================
# 7. 선택 사항 소감
# ==========================================

st.markdown(
    '<div class="section-title">💭 3. 나의 간단한 소감 (선택 사항)</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    personal_thought = st.text_area(
        "교육을 받고 느낀 점이나 기억에 남는 내용을 자유롭게 적어 보세요.",
        placeholder="예: 평소에는 몰랐던 내용을 알게 되어 신기했다. 직접 참여할 수 있어서 좋았다.",
        height=130
    )

    st.caption("작성하지 않아도 소감문을 만들 수 있어요!")

# ==========================================
# 8. Gemini API 연결 및 소감문 생성
# ==========================================

def create_reflection(
    education_name,
    char_count,
    selected,
    thought
):

    # import를 생성 함수 안에서 수행하여
    # 패키지 문제를 명확하게 확인할 수 있도록 구성
    from google import genai

    api_key = st.secrets.get("gemini_api", "")

    if not api_key:
        raise ValueError(
            "Streamlit Secrets에 gemini_api가 설정되어 있지 않습니다."
        )

    prompt = f"""
당신은 한국어 소감문 작성 전문가입니다.

아래 정보를 바탕으로 자연스럽고 진솔한 소감문을 작성하세요.

[교육명]
{education_name}

[목표 글자 수]
공백 포함 약 {char_count}자

[반드시 활용할 단어]
{", ".join(selected)}

[사용자가 직접 작성한 소감]
{thought.strip() if thought.strip() else "별도 입력 없음"}

[작성 규칙]

1. 반드시 한국어로 작성하세요.
2. 선택된 핵심 단어를 모두 자연스럽게 활용하세요.
3. 단어를 억지로 나열하지 마세요.
4. 교육의 종류에 맞게 적절한 문체를 자동으로 선택하세요.
5. 체험 교육은 생생하고 자연스럽게 작성하세요.
6. 진로 교육은 배움과 성찰을 중심으로 작성하세요.
7. 안전 교육은 책임감과 실천 의지를 중심으로 작성하세요.
8. 환경 교육은 자연과 공동체의 가치를 중심으로 작성하세요.
9. 사용자의 개인 소감을 중요하게 반영하세요.
10. 입력되지 않은 구체적인 경험을 지어내지 마세요.
11. 도입, 교육 과정에서 느낀 점, 새롭게 배운 점,
    앞으로의 다짐이 자연스럽게 이어지도록 작성하세요.
12. 지나치게 어려운 표현을 피하세요.
13. 같은 표현을 반복하지 마세요.
14. 학교나 교육기관에 제출해도 자연스러운 글로 작성하세요.
15. 공백 포함 목표 글자 수에 최대한 가깝게 작성하세요.
16. 제목이나 작성 과정 설명은 출력하지 마세요.
17. 소감문 본문만 출력하세요.
"""

    client = None

    try:

        client = genai.Client(
            api_key=api_key
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        result = response.text

        if not result or not result.strip():
            raise ValueError(
                "Gemini에서 빈 응답을 반환했습니다."
            )

        return result.strip()

    finally:

        if client is not None:
            client.close()


# ==========================================
# 9. 소감문 생성 버튼
# ==========================================

st.markdown("---")

st.markdown(
    '<div class="animal-banner">🦁 🌳 🐘 🌸 🦋</div>',
    unsafe_allow_html=True
)

generate = st.button(
    "🌿 나만의 소감문 만들기!",
    use_container_width=True
)

if generate:

    if not education.strip():

        st.error("🐼 어떤 교육에 대한 소감문인지 입력해 주세요!")

    elif len(selected_words) < 5:

        st.error("🦋 핵심 단어를 최소 5개 선택해 주세요!")

    elif len(selected_words) > 15:

        st.error("🐝 핵심 단어는 최대 15개까지 선택할 수 있어요!")

    else:

        try:

            with st.spinner(
                "🦒 동물 친구들이 소감문을 작성하고 있어요..."
            ):

                result = create_reflection(
                    education_name=education,
                    char_count=int(target_length),
                    selected=selected_words,
                    thought=personal_thought
                )

            st.session_state["reflection_result"] = result
            st.session_state["reflection_education"] = education
            st.session_state["reflection_target"] = int(target_length)

            st.success("🎉 소감문이 완성되었어요!")

        except ImportError as e:

            st.error(
                "Gemini 라이브러리를 불러오지 못했습니다."
            )

            st.warning(
                "requirements.txt에 google-genai==2.12.0이 "
                "있는지 확인하고 앱을 재배포해 주세요."
            )

            st.code(str(e))

        except Exception as e:

            error_text = str(e)

            st.error(
                "소감문 생성 중 오류가 발생했습니다."
            )

            if "gemini_api" in error_text:
                st.warning(
                    "Streamlit Secrets의 gemini_api 설정을 확인해 주세요."
                )

            elif "API_KEY" in error_text.upper() or "API KEY" in error_text.upper():
                st.warning(
                    "Gemini API 키가 올바른지 확인해 주세요."
                )

            elif "404" in error_text:
                st.warning(
                    "모델 이름 또는 API에서 지원하는 모델인지 확인해 주세요."
                )

            elif "429" in error_text:
                st.warning(
                    "API 사용량 또는 요청 한도를 확인해 주세요."
                )

            else:
                st.caption("오류 상세 정보")
                st.code(error_text)


# ==========================================
# 10. 완성된 소감문 출력
# ==========================================

if "reflection_result" in st.session_state:

    st.markdown("---")

    st.markdown(
        """
        <div style="
            text-align:center;
            font-family:'Jua',sans-serif;
            color:#347348;
            font-size:28px;
        ">
            🎉 나만의 소감문이 완성되었어요!
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div style="text-align:center;color:#648367;padding:10px;">
            🌳 {html.escape(st.session_state["reflection_education"])} 🌳
        </div>
        """,
        unsafe_allow_html=True
    )

    result = st.session_state["reflection_result"]

    with st.container(border=True):

        st.markdown("### 📖 완성된 소감문")

        # 기본 복사 기능이 있는 코드 표시 영역
        st.code(
            result,
            language=None
        )

        actual_length = len(result)

        target = st.session_state["reflection_target"]

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "현재 글자 수 (공백 포함)",
                f"{actual_length:,}자"
            )

        with col2:
            st.metric(
                "목표 글자 수",
                f"{target:,}자"
            )

        difference = actual_length - target

        if abs(difference) <= target * 0.05:

            st.success(
                "🌷 목표 글자 수에 가까운 소감문이에요!"
            )

        elif difference > 0:

            st.warning(
                f"목표보다 {difference:,}자 많아요."
            )

        else:

            st.info(
                f"목표보다 {abs(difference):,}자 적아요."
            )

        st.caption(
            "📋 소감문 오른쪽 위의 복사 아이콘을 누르면 전체 글을 복사할 수 있어요."
        )

    st.markdown(
        """
        <div class="animal-banner">
            🐼 🦒 🦁 🦋 🐘
        </div>
        <div class="footer">
            🌿 숲속 동물원 소감문 작성소 🌿<br>
            오늘의 배움이 내일의 성장이 되기를!
        </div>
        """,
        unsafe_allow_html=True
    )

else:

    st.markdown(
        """
        <div class="footer">
            🌼 동물 친구들과 함께 멋진 소감문을 만들어 보세요! 🌼
        </div>
        """,
        unsafe_allow_html=True
    )
