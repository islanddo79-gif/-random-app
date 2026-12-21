import streamlit as st
from datetime import date, timedelta

# ---------------------------------------------------------
# 1. 데이터 리스트 정의 (리스트 사용)
# ---------------------------------------------------------
subjects_list = ["국어", "수학", "영어", "사회", "과학", "한국사", "정보"]
# 에빙하우스 망각곡선 기반 복습 주기 (일 단위)
review_intervals = [1, 3, 7, 14, 30]


# ---------------------------------------------------------
# 2. 복습 스케줄 및 상태 판별 함수 (def, datetime, if-elif-else, for 사용)
# ---------------------------------------------------------
def create_review_schedule(study_date, subject, topic):
    """공부한 날짜를 기준으로 복습 날짜, D-day, 상태 메시지를 계산해 리스트로 반환합니다."""
    today = date.today()
    schedule = []

    # 반복문(for)으로 복습 주기 리스트를 순회하며 각 회차의 날짜 계산
    for step, days in enumerate(review_intervals, start=1):
        target_date = study_date + timedelta(days=days)
        d_day = (target_date - today).days

        # 조건문(if-elif-else)으로 오늘 날짜 기준 복습 상태 판별
        if d_day < 0:
            status = f"⚠️ 지남 ({abs(d_day)}일 지연)"
            tip = "지금 바로 기억 심폐소생술(CPR) 복습이 필요해요!"
        elif d_day == 0:
            status = "🔥 오늘 복습!"
            tip = "딱 오늘이 골든타임! 백지 복습 10분 투자하세요."
        elif d_day <= 2:
            status = f"⏳ 임박 (D-{d_day})"
            tip = "곧 복습할 차례예요. 가볍게 훑어볼 준비를 하세요."
        else:
            status = f"📅 예정 (D-{d_day})"
            tip = "아직 여유가 있어요. 차근차근 기다려 봅시다."

        schedule.append({
            "round": f"{step}차 복습 (+{days}일)",
            "subject": subject,
            "topic": topic,
            "date": target_date.strftime("%Y-%m-%d"),
            "status": status,
            "tip": tip,
            "d_day": d_day
        })

    return schedule


def calculate_memory_hp(study_date):
    """오늘 기준으로 지난 일수에 따라 대략적인 기억 잔존율(HP)을 계산합니다."""
    days_passed = (date.today() - study_date).days

    if days_passed <= 0:
        return 100, "방금 공부해서 기억이 생생해요! ✨"
    elif days_passed == 1:
        return 60, "하루가 지나 기억이 빠르게 줄어들고 있어요! (1차 복습 타이밍)"
    elif days_passed <= 3:
        return 40, "반 이상 잊어버리기 직전입니다. 빠른 복습을 권장해요!"
    elif days_passed <= 7:
        return 25, "위험! 복습하지 않으면 처음부터 다시 외워야 할 수도 있어요."
    else:
        return 10, "기억 생명력이 거의 남지 않았어요. 긴급 복습이 필요합니다!"


# ---------------------------------------------------------
# 3. 화면 레이아웃 구성 (Streamlit UI)
# ---------------------------------------------------------
st.title("🧠 에빙하우스 망각곡선 자동 복습 알림장")
st.write("공부한 날짜와 내용을 입력하면 망각곡선에 맞춘 **1·3·7·14·30일 복습 일정**과 **기억 생존율(HP)**을 알려드립니다.")
st.divider()

# [입력 영역]
st.subheader("1️⃣ 공부 기록 입력하기")
selected_subject = st.selectbox("공부한 과목을 선택하세요:", subjects_list)
topic_input = st.text_input("공부한 단원이나 핵심 내용을 적어주세요:", placeholder="예: 파이썬 리스트와 반복문, 영단어 Day 3")
study_date = st.date_input("공부한 날짜를 선택하세요:", value=date.today())

st.divider()

# [결과 영역] 버튼 클릭 시 출력
if st.button("복습 스케줄 & 기억 HP 확인하기 🚀"):
    if not topic_input.strip():
        st.warning("공부한 단원이나 내용을 입력해 주세요!")
    else:
        # 함수 호출하여 결과 받아오기
        hp, hp_message = calculate_memory_hp(study_date)
        review_list = create_review_schedule(study_date, selected_subject, topic_input)

        # 1) 현재 기억 생명력(HP) 게이지 출력
        st.subheader(f"❤️ '{topic_input}' 현재 기억 생명력(HP): {hp}%")
        st.progress(hp)

        if hp <= 25:
            st.error(hp_message)
        elif hp <= 60:
            st.warning(hp_message)
        else:
            st.success(hp_message)

        st.divider()

        # 2) 복습 일정 표 출력 (for 반복문으로 마크다운 표 조립)
        st.subheader("2️⃣ 맞춤형 자동 복습 일정표")
        table_md = "| 복습 회차 | 예정 날짜 | 현재 상태 | 학습 팁 |\n| :---: | :---: | :---: | :--- |\n"
        for item in review_list:
            table_md += f"| **{item['round']}** | {item['date']} | {item['status']} | {item['tip']} |\n"
        st.markdown(table_md)

        # 3) 복습 완료 체크리스트 (직접 체크하며 관리)
        st.subheader("3️⃣ 복습 완료 체크")
        for item in review_list:
            st.checkbox(f"{item['round']} ({item['date']}) - {item['subject']}: {item['topic']}")

        # 4) 오늘 복습이 있는지 확인하여 알림 박스 출력
        today_reviews = [r for r in review_list if r["d_day"] == 0]
        if today_reviews:
            st.info(f"🔔 **오늘 알림:** '{topic_input}'의 **{today_reviews[0]['round']}** 날입니다! 지금 바로 5분만 복습해 보세요.")
