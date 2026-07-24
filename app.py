import sqlite3
import streamlit as st

# Page Configuration
st.set_page_config(
    page_title="K-12 & Publishing Sales Insider",
    page_icon="💼",
    layout="wide",
)

# Database Setup
DB_NAME = "sales_feedback.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            manager_name TEXT NOT NULL,
            interviewer_name TEXT,
            year TEXT NOT NULL,
            interview_feedback TEXT NOT NULL,
            working_culture_feedback TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


init_db()


def add_feedback(
    company, manager, interviewer, year, interview_fb, culture_fb
):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO feedback (company_name, manager_name, interviewer_name, year, interview_feedback, working_culture_feedback)
        VALUES (?, ?, ?, ?, ?, ?)
    """,
        (company, manager, interviewer, year, interview_fb, culture_fb),
    )
    conn.commit()
    conn.close()


def get_all_feedback():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedback ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


# UI Layout
st.title("💼 K-12 & Publishing Sales Insider")
st.caption(
    "Anonymous feedback on managers, interview processes, and work culture."
)
st.divider()

col1, col2 = st.columns([1, 1], gap="large")

# Left Column: Submission Form
with col1:
    st.subheader("Submit Anonymous Review")

    with st.form(key="review_form", clear_on_submit=True):
        company_name = st.text_input(
            "Company Name *", placeholder="e.g., Pearson, McGraw Hill"
        )
        manager_name = st.text_input(
            "Manager Name *", placeholder="e.g., John Doe (Sales Director)"
        )
        interviewer_name = st.text_input(
            "Interviewer Name (Optional)",
            placeholder="e.g., HR / Hiring Manager name",
        )

        years = [str(y) for y in range(2026, 2017, -1)]
        year = st.selectbox("Year Interviewed or Worked *", options=years)

        interview_feedback = st.text_area(
            "Interview Feedback *",
            placeholder="How was the process? Were expectations realistic?",
        )
        working_culture_feedback = st.text_area(
            "Working Culture Feedback *",
            placeholder="Quota fairness, management style, turnover, hire-to-fire culture?",
        )

        submitted = st.form_submit_button(
            "Submit Feedback", use_container_width=True
        )

        if submitted:
            if (
                not company_name
                or not manager_name
                or not interview_feedback
                or not working_culture_feedback
            ):
                st.error("Please fill in all required fields marked with *.")
            else:
                add_feedback(
                    company_name,
                    manager_name,
                    interviewer_name,
                    year,
                    interview_feedback,
                    working_culture_feedback,
                )
                st.success("Feedback submitted successfully!")
                st.rerun()

# Right Column: Display Reviews
with col2:
    st.subheader("Recent Anonymous Feedback")

    reviews = get_all_feedback()

    if reviews:
        for r in reviews:
            with st.container(border=True):
                st.markdown(f"### **{r[1]}**")

                interviewer_info = (
                    f" | **Interviewer:** {r[3]}" if r[3] else ""
                )
                st.markdown(
                    f"**Manager:** {r[2]}{interviewer_info} | **Year:** {r[4]}"
                )
                st.caption(f"Submitted on: {r[7][:10]}")

                st.divider()

                st.markdown("**Interview Experience:**")
                st.write(r[5])

                st.markdown("**Work Culture & Management:**")
                st.write(r[6])
    else:
        st.info("No feedback submitted yet. Be the first to add one!")
