import re
import sqlite3
import streamlit as st

# ---------------------------------------------------------
# 1. Page Configuration & Setup
# ---------------------------------------------------------
st.set_page_config(
    page_title="K-12 & Publishing Sales Insider",
    page_icon="💼",
    layout="wide",
)

ADMIN_PASSWORD = "admin123"  # Change this to your preferred admin password
DB_NAME = "sales_feedback.db"

# Basic moderation word list to prevent explicit personal abuse
BLOCKED_WORDS = ["defamatory_word_example", "slur_example"]


# ---------------------------------------------------------
# 2. Database Functions
# ---------------------------------------------------------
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
            quota_rating INTEGER NOT NULL,
            culture_rating INTEGER NOT NULL,
            interview_rating INTEGER NOT NULL,
            interview_feedback TEXT NOT NULL,
            working_culture_feedback TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


init_db()


def add_feedback(
    company,
    manager,
    interviewer,
    year,
    quota,
    culture,
    interview_score,
    interview_fb,
    culture_fb,
):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO feedback (
            company_name, manager_name, interviewer_name, year,
            quota_rating, culture_rating, interview_rating,
            interview_feedback, working_culture_feedback
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            company.strip(),
            manager.strip(),
            interviewer.strip() if interviewer else None,
            year,
            quota,
            culture,
            interview_score,
            interview_fb.strip(),
            culture_fb.strip(),
        ),
    )
    conn.commit()
    conn.close()


def get_all_feedback(search_query=""):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    if search_query:
        query = f"%{search_query.lower()}%"
        cursor.execute(
            """
            SELECT * FROM feedback 
            WHERE LOWER(company_name) LIKE ? OR LOWER(manager_name) LIKE ? 
            ORDER BY id DESC
        """,
            (query, query),
        )
    else:
        cursor.execute("SELECT * FROM feedback ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def delete_feedback(feedback_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM feedback WHERE id = ?", (feedback_id,))
    conn.commit()
    conn.close()


def contains_profanity(text):
    for word in BLOCKED_WORDS:
        if re.search(r"\b" + re.escape(word) + r"\b", text, re.IGNORECASE):
            return True
    return False


# ---------------------------------------------------------
# 3. Sidebar (Admin Controls & Analytics)
# ---------------------------------------------------------
st.sidebar.title("🛡️ Admin Controls")
is_admin = False
admin_input = st.sidebar.text_input("Admin Password", type="password")

if admin_input == ADMIN_PASSWORD:
    is_admin = True
    st.sidebar.success("Admin Mode: Active")
elif admin_input:
    st.sidebar.error("Incorrect Password")

st.sidebar.divider()
total_reviews = len(get_all_feedback())
st.sidebar.metric(label="Total Submissions", value=total_reviews)
st.sidebar.caption("Database Engine: SQLite (Local/Persistent)")

# ---------------------------------------------------------
# 4. Main Interface Header
# ---------------------------------------------------------
st.title("💼 K-12 & Publishing Sales Insider")
st.markdown(
    "An anonymous platform for sales reps to share transparent feedback on **managers, company culture, sales quotas, and hiring practices** in K-12 and publishing."
)
st.divider()

col_form, col_display = st.columns([1, 1], gap="large")

# ---------------------------------------------------------
# 5. Form Column: Submission Engine
# ---------------------------------------------------------
with col_form:
    st.subheader("📝 Submit Anonymous Review")

    with st.form(key="review_form", clear_on_submit=True):
        company_name = st.text_input(
            "Company Name *",
            placeholder="e.g., Pearson, McGraw Hill, Savvas, Houghton Mifflin Harcourt",
        )

        manager_name = st.text_input(
            "Manager / Director Name *",
            placeholder="e.g., John Smith (Regional VP)",
        )

        interviewer_name = st.text_input(
            "Interviewer Name (Optional)",
            placeholder="e.g., Hiring Manager or HR Rep",
        )

        years = [str(y) for y in range(2026, 2017, -1)]
        year = st.selectbox("Year Worked or Interviewed *", options=years)

        st.markdown("---")
        st.markdown("##### 📊 Performance Metrics (1 = Poor, 5 = Excellent)")

        quota_rating = st.slider(
            "Quota Realism & Commission Attainment",
            1,
            5,
            3,
            help="Are targets realistic or moving goalposts?",
        )
        culture_rating = st.slider(
            "Culture & Retention (Hire-to-Fire Risk)",
            1,
            5,
            3,
            help="Do reps stay long-term or is turnover high?",
        )
        interview_rating = st.slider(
            "Interview Transparency",
            1,
            5,
            3,
            help="Did the actual job match what was promised in interviews?",
        )

        st.markdown("---")
        interview_feedback = st.text_area(
            "Interview Experience *",
            placeholder="Describe recruitment timeline, interview questions, red flags...",
            height=120,
        )

        working_culture_feedback = st.text_area(
            "Working Culture & Management *",
            placeholder="Detail management style, territory allocation fairness, team support...",
            height=120,
        )

        submitted = st.form_submit_button(
            "Submit Anonymous Feedback", use_container_width=True
        )

        if submitted:
            if (
                not company_name
                or not manager_name
                or not interview_feedback
                or not working_culture_feedback
            ):
                st.error("Please complete all required fields marked with *.")
            elif contains_profanity(interview_feedback) or contains_profanity(
                working_culture_feedback
            ):
                st.error(
                    "Your submission contains restricted terms. Please revise."
                )
            else:
                add_feedback(
                    company_name,
                    manager_name,
                    interviewer_name,
                    year,
                    quota_rating,
                    culture_rating,
                    interview_rating,
                    interview_feedback,
                    working_culture_feedback,
                )
                st.success("Feedback submitted anonymously!")
                st.rerun()

# ---------------------------------------------------------
# 6. Display Column: Search & Feed
# ---------------------------------------------------------
with col_display:
    st.subheader("🔍 Explore Recent Submissions")

    search_query = st.text_input(
        "Search Reviews",
        placeholder="Filter by company or manager name...",
        label_visibility="collapsed",
    )

    reviews = get_all_feedback(search_query)

    if reviews:
        for r in reviews:
            # Tuple mapping:
            # r[0]: id, r[1]: company, r[2]: manager, r[3]: interviewer, r[4]: year
            # r[5]: quota, r[6]: culture, r[7]: interview_rating
            # r[8]: interview_fb, r[9]: culture_fb, r[10]: timestamp

            overall_score = round((r[5] + r[6] + r[7]) / 3, 1)

            with st.container(border=True):
                header_col, score_col = st.columns([3, 1])

                with header_col:
                    st.markdown(f"#### **{r[1]}**")
                    interviewer_text = (
                        f" | **Interviewer:** {r[3]}" if r[3] else ""
                    )
                    st.markdown(
                        f"**Manager:** {r[2]}{interviewer_text}  \n**Year:** {r[4]}"
                    )

                with score_col:
                    st.metric(
                        label="Overall Score", value=f"{overall_score} / 5"
                    )

                # Rating Breakdown Badges
                m1, m2, m3 = st.columns(3)
                m1.caption(f"🎯 Quota: **{r[5]}/5**")
                m2.caption(f"🏢 Culture: **{r[6]}/5**")
                m3.caption(f"🤝 Interview: **{r[7]}/5**")

                st.divider()

                st.markdown("**Interview Experience:**")
                st.write(r[8])

                st.markdown("**Work Culture & Management:**")
                st.write(r[9])

                st.caption(f"Posted: {r[10][:10]}")

                # Admin-Only Delete Action
                if is_admin:
                    st.markdown("---")
                    if st.button(
                        f"🗑️ Delete Entry #{r[0]}",
                        key=f"del_{r[0]}",
                        type="secondary",
                    ):
                        delete_feedback(r[0])
                        st.warning(f"Removed Review #{r[0]}")
                        st.rerun()
    else:
        st.info("No matching feedback found.")
