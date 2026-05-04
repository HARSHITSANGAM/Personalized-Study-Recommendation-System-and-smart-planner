import streamlit as st

st.set_page_config(page_title="Smart Study Planner", layout="wide")

EXAM_CONFIG = {
    "Type 1": {"mid_max": 30, "end_max": 45},
    "Type 2": {"mid_max": 0, "end_max": 100},
}

def generate_recommendations(attendance, ca, mid, end, cfg):
    recs = []

    attendance_pct = (attendance / 5) * 100
    ca_pct = ca
    mid_pct = (mid / cfg["mid_max"]) * 100 if cfg["mid_max"] > 0 else None
    end_pct = (end / cfg["end_max"]) * 100

    if attendance_pct < 75:
        recs.append(("High", "Improve Attendance", "Attend all classes, aim ≥ 80%"))

    if ca_pct < 60:
        recs.append(("High", "Improve CA", "Complete assignments weekly"))

    if mid_pct is not None and mid_pct < 50:
        recs.append(("Medium", "Improve Mid", "Revise weak topics"))

    if end_pct < 50:
        recs.append(("High", "End-Term Focus", "Solve previous papers daily"))

    if not recs:
        recs.append(("Low", "Maintain", "Keep consistency"))

    return recs

def generate_plan(attendance, ca, mid, end, cfg, hours):
    tasks = []

    attendance_pct = (attendance / 5) * 100
    ca_pct = ca
    mid_pct = (mid / cfg["mid_max"]) * 100 if cfg["mid_max"] > 0 else 0
    end_pct = (end / cfg["end_max"]) * 100

    if attendance_pct < 75:
        tasks.append(("Revise class notes", 2))

    if ca_pct < 60:
        tasks.append(("Assignments practice", 3))

    if mid_pct < 50:
        tasks.append(("Mid revision", 2))

    if end_pct < 50:
        tasks.append(("Solve PYQs", 4))

    if not tasks:
        tasks.append(("General revision", 2))

    total = sum(w for _, w in tasks)

    plan = []
    for task, w in tasks:
        time = (w / total) * hours
        plan.append((task, round(time, 2)))

    return plan

st.title("🎓 Smart Study Planner")

page = st.sidebar.radio("Navigation", ["Input", "Result", "Recommendations", "Planner"])

exam_type = st.selectbox("Exam Type", list(EXAM_CONFIG.keys()))
cfg = EXAM_CONFIG[exam_type]

attendance = st.number_input("Attendance (out of 5)", 0, 5, 3)
ca = st.number_input("CA (out of 100)", 0, 100, 50)
mid = 0

if cfg["mid_max"] > 0:
    mid = st.number_input("Mid", 0, cfg["mid_max"], 10)

end = st.number_input("End", 0, cfg["end_max"], 20)

hours = st.slider("Study Hours per Day", 1, 10, 4)

if st.button("Analyze"):
    st.session_state["data"] = (attendance, ca, mid, end, cfg, hours)

if "data" in st.session_state:
    attendance, ca, mid, end, cfg, hours = st.session_state["data"]

    recs = generate_recommendations(attendance, ca, mid, end, cfg)
    plan = generate_plan(attendance, ca, mid, end, cfg, hours)

    if page == "Result":
        total = (attendance/5)*5 + (ca/100)*40 + (end/cfg["end_max"])*35
        if cfg["mid_max"] > 0:
            total += (mid/cfg["mid_max"])*20

        st.metric("Score", round(total,2))
        st.progress(total/100)

    elif page == "Recommendations":
        st.subheader("🎯 Personalized Recommendations")
        for p, t, d in recs:
            if p == "High":
                st.error(f"{t}: {d}")
            elif p == "Medium":
                st.warning(f"{t}: {d}")
            else:
                st.success(f"{t}: {d}")

    elif page == "Planner":
        st.subheader("📅 Daily Study Plan")
        for task, time in plan:
            st.write(f"{task} → {time} hrs")