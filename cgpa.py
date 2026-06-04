import streamlit as st
import pandas as pd

st.set_page_config(page_title="CGPA Calculator", page_icon="🎓")

st.title("🎓 Nigerian University CGPA Calculator")
st.markdown("Calculate your CGPA using the 5.0 grading scale")

def grade_to_point(grade):
    points = {"A": 5, "B": 4, "C": 3, "D": 2, "E": 1, "F": 0}
    return points[grade]

# Semester selector — OUTSIDE the button
semester_label = st.selectbox("Which semester is this?", [
    "Year 1 Semester 1", "Year 1 Semester 2",
    "Year 2 Semester 1", "Year 2 Semester 2",
    "Year 3 Semester 1", "Year 3 Semester 2",
    "Year 4 Semester 1", "Year 4 Semester 2",
])

num_courses = st.number_input("How many courses this semester?",
                               min_value=1, max_value=12, value=5)

st.divider()
st.markdown("### 📥 Already have a previous CGPA?")

has_previous = st.radio("Do you have a previous CGPA to continue from?",
                         ["No — this is my first semester",
                          "Yes — I have a previous CGPA"])

if has_previous == "Yes — I have a previous CGPA":
    prev_cgpa = st.number_input("Enter your previous CGPA", 
                                 min_value=0.0, max_value=5.0, 
                                 step=0.01, value=3.50)
    prev_credits = st.number_input("Total credit units completed so far",
                                    min_value=1, max_value=300, value=60)
    prev_points = round(prev_cgpa * prev_credits, 2)
    st.info(f"Starting from CGPA: {prev_cgpa} over {prev_credits} credit units")
else:
    prev_points = 0
    prev_credits = 0

st.markdown("### Enter Your Courses")

courses = []
for i in range(num_courses):
    col1, col2, col3 = st.columns(3)
    with col1:
        name = st.text_input(f"Course {i+1} name", key=f"name_{i}",
                              placeholder="e.g. Soil Science")
    with col2:
        credit = st.number_input(f"Credit units", min_value=1,
                                  max_value=6, value=3, key=f"credit_{i}")
    with col3:
        grade = st.selectbox(f"Grade", ["A", "B", "C", "D", "E", "F"],
                              key=f"grade_{i}")
    courses.append({"course": name, "credit": credit, "grade": grade})

if st.button("Calculate CGPA"):
    total_points = 0
    total_credits = 0
    rows = []

    for c in courses:
        point = grade_to_point(c["grade"])
        weighted = c["credit"] * point
        total_points += weighted
        total_credits += c["credit"]
        rows.append({
            "Course": c["course"],
            "Credit Units": c["credit"],
            "Grade": c["grade"],
            "Grade Point": point,
            "Weighted Point": weighted
        })

    cumulative_total_points = total_points + prev_points
    cumulative_total_credits = total_credits + prev_credits
    cgpa = round(total_points / total_credits, 2)
    cumulative_cgpa_live = round(cumulative_total_points / cumulative_total_credits, 2)
    st.metric("📊 This Semester GPA", cgpa)
    st.metric("🎓 Your Updated Cumulative CGPA", cumulative_cgpa_live)
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True)

    st.divider()

    if cgpa >= 4.50:
        st.success(f"🎉 Your CGPA: {cgpa} — First Class!")
    elif cgpa >= 3.50:
        st.success(f"👏 Your CGPA: {cgpa} — Second Class Upper")
    elif cgpa >= 2.40:
        st.warning(f"📚 Your CGPA: {cgpa} — Second Class Lower")
    elif cgpa >= 1.50:
        st.warning(f"⚠️ Your CGPA: {cgpa} — Third Class")
    elif cgpa >= 1.00:
        st.error(f"😟 Your CGPA: {cgpa} — Pass")
    else:
        st.error(f"❌ Your CGPA: {cgpa} — Fail")

    st.divider()
    st.subheader("📊 Cumulative CGPA Tracker")

    if "semesters" not in st.session_state:
        st.session_state.semesters = []

    if st.button("Save This Semester"):
        st.session_state.semesters.append({
            "Semester": semester_label,
            "Total Credits": total_credits,
            "Total Points": total_points,
            "GPA": cgpa
        })
        st.success("Semester saved!")

    if st.session_state.semesters:
        sem_df = pd.DataFrame(st.session_state.semesters)
        st.dataframe(sem_df, use_container_width=True)

        cumulative_points = sum(s["Total Points"] for s in st.session_state.semesters)
        cumulative_credits = sum(s["Total Credits"] for s in st.session_state.semesters)
        cumulative_cgpa = round(cumulative_points / cumulative_credits, 2)

        st.metric("🎓 Cumulative CGPA", cumulative_cgpa)