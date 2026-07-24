import re
import sqlite3
import streamlit as st

# ---------------------------------------------------------
# 1. Page Configuration & Setup
# ---------------------------------------------------------
st.set_page_config(
    page_title="K-12 & Publishing Sales Hub",
    page_icon="💼",
    layout="wide",
)

ADMIN_PASSWORD = "admin123"  # Change to your secure password
DB_NAME = "sales_feedback.db"

BLOCKED_WORDS = ["defamatory_word_example", "slur_example"]


# ---------------------------------------------------------
# 2. Database Functions
# ---------------------------------------------------------
def get_db():
    return sqlite3.connect(DB_NAME)


def init_db():
    with get_db() as conn:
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
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name TEXT NOT NULL,
                job_title TEXT NOT NULL,
                territory TEXT NOT NULL,
                salary_range TEXT NOT NULL,
                job_description TEXT NOT NULL,
                apply_link_or_email TEXT NOT NULL,
                posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


init_db()


# --- Review DB Operations ---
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
    with get_db() as conn:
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


def get_all_feedback(search_query=""):
    with get_db() as conn:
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
        return cursor.fetchall()


def delete_feedback(feedback_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM feedback WHERE id = ?", (feedback_id,))
        conn.commit()


# --- Job DB Operations ---
def add_job(company, title, territory, salary, description, contact):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO jobs (company_name, job_title, territory, salary_range, job_description, apply_link_or_email)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                company.strip(),
                title.strip(),
                territory.strip(),
                salary.strip(),
                description.strip(),
                contact.strip(),
            ),
        )
        conn.commit()


def get_all_jobs(search_query=""):
    with get_db() as conn:
        cursor = conn.cursor()
        if search_query:
            query = f"%{search_query.lower()}%"
            cursor.execute(
                """
                SELECT * FROM jobs 
                WHERE LOWER(company_name) LIKE ? OR LOWER(job_title) LIKE ? OR LOWER(territory) LIKE ?
                ORDER BY id DESC
            """,
                (query, query, query),
            )
        else:
            cursor.execute("SELECT * FROM jobs ORDER BY id DESC")
        return cursor.fetchall()


def delete_job(job_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        conn.commit()


def contains_profanity(text):
    for word in BLOCKED_WORDS:
        if re.search(r"\b" + re.escape(word) + r"\b", text, re.IGNORECASE):
            return True
    return False


# ---------------------------------------------------------
# 3. Sidebar (Admin Controls & Stats)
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
st.sidebar.metric(label="Total Reviews", value=len(get_all_feedback()))
st.sidebar.metric(label="Active Job Listings", value=len(get_all_jobs()))

# ---------------------------------------------------------
# 4. Main Interface Header & Navigation
# ---------------------------------------------------------
st.title("💼 K-12 & Publishing Sales Hub")
st.markdown(
    "An insider community for sales reps to **rate managers/culture** and **explore niche sales job openings**."
)

tab1, tab2 = st.tabs(
    ["📢 Anonymous Manager & Culture Reviews", "🎯 Sales Job Board"]
)

# =========================================================
# TAB 1: REVIEWS ENGINE
# =========================================================
with tab1:
    col_form, col_display = st.columns([1, 1], gap="large")

    with col_form:
        st.subheader("📝 Submit Anonymous Review")

        with st.form(key="review_form", clear_on_submit=True):
            company_name = st.text_input(
                "Company Name *",
                placeholder="e.g., Pearson, McGraw Hill, Savvas",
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
            st.markdown(
                "##### 📊 Performance Metrics (1 = Poor, 5 = Excellent)"
            )
            quota_rating = st.slider(
                "Quota Realism & Commission Attainment", 1, 5, 3
            )
            culture_rating = st.slider(
                "Culture & Retention (Hire-to-Fire Risk)", 1, 5, 3
            )
            interview_rating = st.slider("Interview Transparency", 1, 5, 3)

            st.markdown("---")
            interview_feedback = st.text_area(
                "Interview Experience *",
                placeholder="Describe recruitment timeline, interview questions, red flags...",
                height=100,
            )
            working_culture_feedback = st.text_area(
                "Working Culture & Management *",
                placeholder="Detail management style, territory allocation fairness, team support...",
                height=100,
            )

            submitted = st.form_submit_button(
                "Submit Anonymous Review", use_container_width=True
            )

            if submitted:
                if (
                    not company_name
                    or not manager_name
                    or not interview_feedback
                    or not working_culture_feedback
                ):
                    st.error("Please complete all required fields marked with *.")
                elif contains_profanity(
                    interview_feedback
                ) or contains_profanity(working_culture_feedback):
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

    with col_display:
        st.subheader("🔍 Explore Reviews")
        search_query = st.text_input(
            "Filter Reviews",
            placeholder="Search by company or manager...",
            key="search_rev",
        )

        reviews = get_all_feedback(search_query)

        if reviews:
            for r in reviews:
                try:
                    quota_score = int(r[5])
                    culture_score = int(r[6])
                    interview_score = int(r[7])
                    overall_score = round(
                        (quota_score + culture_score + interview_score) / 3, 1
                    )
                    interview_text = str(r[8])
                    culture_text = str(r[9])
                    posted_date = str(r[10])[:10]
                except (ValueError, TypeError, IndexError):
                    quota_score, culture_score, interview_score = (
                        "N/A",
                        "N/A",
                        "N/A",
                    )
                    overall_score = "N/A"
                    interview_text = (
                        str(r[5]) if len(r) > 5 else "Legacy review record."
                    )
                    culture_text = str(r[6]) if len(r) > 6 else ""
                    posted_date = str(r[7])[:10] if len(r) > 7 else "Unknown"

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
                            label="Overall Score",
                            value=(
                                f"{overall_score} / 5"
                                if overall_score != "N/A"
                                else "N/A"
                            ),
                        )

                    m1, m2, m3 = st.columns(3)
                    m1.caption(f"🎯 Quota: **{quota_score}/5**")
                    m2.caption(f"🏢 Culture: **{culture_score}/5**")
                    m3.caption(f"🤝 Interview: **{interview_score}/5**")

                    st.divider()
                    st.markdown("**Interview Experience:**")
                    st.write(interview_text)
                    st.markdown("**Work Culture & Management:**")
                    st.write(culture_text)
                    st.caption(f"Posted: {posted_date}")

                    if is_admin:
                        st.markdown("---")
                        if st.button(
                            f"🗑️ Delete Review #{r[0]}", key=f"del_rev_{r[0]}"
                        ):
                            delete_feedback(r[0])
                            st.warning(f"Removed Review #{r[0]}")
                            st.rerun()
        else:
            st.info("No matching reviews found.")

# =========================================================
# TAB 2: JOB BOARD ENGINE
# =========================================================
with tab2:
    job_form_col, job_list_col = st.columns([1, 1], gap="large")

    with job_form_col:
        st.subheader("📌 Post a Sales Opportunity")

        with st.form(key="job_form", clear_on_submit=True):
            j_company = st.text_input(
                "Company Name *", placeholder="e.g., Houghton Mifflin Harcourt"
            )
            j_title = st.text_input(
                "Job Title *",
                placeholder="e.g., Regional Sales Account Executive - K-12 Math",
            )
            j_territory = st.text_input(
                "Territory / Location *",
                placeholder="e.g., Texas, Midwest Remote, Northeast",
            )
            j_salary = st.text_input(
                "Compensation Range *",
                placeholder="e.g., $90k Base / $180k OTE + Commission",
            )
            j_contact = st.text_input(
                "Application Link or Recruiter Email *",
                placeholder="e.g., https://... or recruiter@company.com",
            )
            j_desc = st.text_area(
                "Job Description & Quota Context *",
                placeholder="Key product lines, target school districts, team size, quota expectations...",
                height=120,
            )

            post_job_submitted = st.form_submit_button(
                "Post Job Opportunity", use_container_width=True
            )

            if post_job_submitted:
                if (
                    not j_company
                    or not j_title
                    or not j_territory
                    or not j_salary
                    or not j_contact
                    or not j_desc
                ):
                    st.error("Please fill in all job fields.")
                else:
                    add_job(
                        j_company,
                        j_title,
                        j_territory,
                        j_salary,
                        j_desc,
                        j_contact,
                    )
                    st.success("Job posting published successfully!")
                    st.rerun()

    with job_list_col:
        st.subheader("💼 Active Sales Openings")
        job_search = st.text_input(
            "Search Jobs",
            placeholder="Search by title, territory, or company...",
            key="search_job",
        )

        jobs = get_all_jobs(job_search)

        if jobs:
            for j in jobs:
                with st.container(border=True):
                    st.markdown(f"### **{j[2]}**")
                    st.markdown(f"**Company:** {j[1]} | **Territory:** {j[3]}")
                    st.markdown(f"💰 **Comp:** `{j[4]}`")

                    st.divider()
                    st.write(j[5])

                    # URL normalization
                    contact_val = j[6].strip()
                    if contact_val.startswith(
                        "http://"
                    ) or contact_val.startswith("https://"):
                        st.markdown(f"**Apply:** [{contact_val}]({contact_val})")
                    elif contact_val.startswith("www."):
                        st.markdown(
                            f"**Apply:** [{contact_val}](https://{contact_val})"
                        )
                    else:
                        st.markdown(f"**Apply Email / Contact:** `{contact_val}`")

                    st.caption(f"Posted on: {str(j[7])[:10]}")

                    if is_admin:
                        st.markdown("---")
                        if st.button(
                            f"🗑️ Delete Job #{j[0]}", key=f"del_job_{j[0]}"
                        ):
                            delete_job(j[0])
                            st.warning(f"Removed Job #{j[0]}")
                            st.rerun()
        else:
            st.info("No active job postings match your search.")
