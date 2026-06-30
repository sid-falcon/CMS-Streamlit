import streamlit as st
import pandas as pd
from db_backend import admin_ops, student_ops

# ==========================================
# 1. SECURITY CHECK
# ==========================================
if "user_id" not in st.session_state or st.session_state.get("role") != "admin":
    st.warning("Secure Area. Please log in as an administrator.")
    st.stop()

# ==========================================
# 2. PAGE HEADER
# ==========================================
st.markdown("<h1 style='color: #1e3c72;'>⚙️ Administrator Portal</h1>", unsafe_allow_html=True)
st.markdown("Manage university courses, assign coursework, and publish student grades.")
st.write("") 

# Fetch all courses early so we can use them in dropdowns across multiple tabs
all_courses_raw = student_ops.view_all_courses()
course_options = [c['course_code'] for c in all_courses_raw] if all_courses_raw else []

# ==========================================
# 3. TABS LAYOUT
# ==========================================
tab_courses, tab_assignments, tab_grades = st.tabs([
    "📚 Course Management", 
    "📝 Assignments", 
    "🎓 Grading Hub"
])

# ------------------------------------------
# TAB 1: COURSE MANAGEMENT
# ------------------------------------------
with tab_courses:
    col1, col2 = st.columns([1, 1.5], gap="large")
    
    # Left Column: Create Course Form
    with col1:
        st.subheader("➕ Create New Course")
        with st.container(border=True):
            with st.form("create_course_form", clear_on_submit=True):
                c_code = st.text_input("Course Code (e.g., CS101)")
                c_title = st.text_input("Course Title")
                instructor = st.text_input("Instructor Name")
                credits = st.number_input("Credits", min_value=1, max_value=6, value=3)
                
                if st.form_submit_button("Create Course", type="primary", use_container_width=True):
                    if c_code and c_title:
                        try:
                            admin_ops.create_course(instructor, c_code, c_title, credits)
                            st.success(f"Course {c_code} created successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: Course code might already exist.")
                    else:
                        st.warning("Please fill out the required fields.")

    # Right Column: View Course Details & Roster
    with col2:
        st.subheader("📋 Course Rosters & Details")
        if course_options:
            selected_course = st.selectbox("Select a course to view details:", course_options, key="roster_select")
            
            # Fetch Course Stats
            try:
                details = admin_ops.get_course_details(selected_course)
                if details:
                    st.markdown(f"**Instructor:** {details['instructor_name']} | **Credits:** {details['credits']} | **Enrolled:** {details['enrollment_count']}")
            except Exception:
                pass # Fail silently if no details yet

            # Fetch Roster
            roster = admin_ops.view_course_roster(selected_course)
            if roster:
                df_roster = pd.DataFrame(roster)
                df_roster.rename(columns={'user_name': 'Student Name', 'student_id': 'ID', 'email': 'Email', 'student_year': 'Year', 'major': 'Major'}, inplace=True)
                st.dataframe(df_roster, use_container_width=True, hide_index=True)
            else:
                st.info("No students enrolled in this course yet.")
        else:
            st.info("No courses exist yet. Create one on the left.")

# ------------------------------------------
# TAB 2: ASSIGNMENTS
# ------------------------------------------
with tab_assignments:
    colA, colB = st.columns([1, 1.5], gap="large")
    
    with colA:
        st.subheader("➕ Create Assignment")
        if course_options:
            with st.container(border=True):
                with st.form("create_assignment_form", clear_on_submit=True):
                    a_course = st.selectbox("For Course:", course_options)
                    a_title = st.text_input("Assignment Title")
                    a_due = st.date_input("Due Date")
                    a_marks = st.number_input("Max Marks", min_value=1, value=100)
                    
                    if st.form_submit_button("Publish Assignment", type="primary", use_container_width=True):
                        try:
                            admin_ops.create_assignment(a_course, a_title, a_due.strftime("%Y-%m-%d"), a_marks)
                            st.success("Assignment published!")
                            st.rerun()
                        except Exception as e:
                            st.error("Error creating assignment.")
        else:
            st.warning("Create a course before adding assignments.")

    with colB:
        st.subheader("📑 Active Assignments")
        if course_options:
            view_a_course = st.selectbox("Filter by Course:", course_options, key="assign_view_select")
            assignments = admin_ops.view_course_assignments(view_a_course)
            
            if assignments:
                for assign in assignments:
                    with st.container(border=True):
                        st.markdown(f"#### {assign['title']}")
                        st.markdown(f"**Due:** {assign['due_date']} | **Max Marks:** {assign['max_marks']}")
            else:
                st.info("No assignments created for this course yet.")

# ------------------------------------------
# TAB 3: GRADING HUB
# ------------------------------------------
with tab_grades:
    st.subheader("Post Grades")
    
    if course_options:
        grade_course = st.selectbox("Select Course to Grade:", course_options, key="grade_course_select")
        
        # We need the roster and assignments for the selected course to grade them
        roster = admin_ops.view_course_roster(grade_course)
        assignments = admin_ops.view_course_assignments(grade_course)
        
        c1, c2 = st.columns(2, gap="large")
        
        # Grading an Individual Assignment
        with c1:
            with st.container(border=True):
                st.markdown("#### Grade an Assignment")
                if roster and assignments:
                    with st.form("grade_assignment_form", clear_on_submit=True):
                        # Format dropdowns nicely
                        student_dict = {f"{s['user_name']} (ID: {s['student_id']})": s['student_id'] for s in roster}
                        assign_dict = {a['title']: a['assignment_id'] for a in assignments}
                        
                        sel_student_name = st.selectbox("Select Student", list(student_dict.keys()))
                        sel_assign_name = st.selectbox("Select Assignment", list(assign_dict.keys()))
                        marks = st.number_input("Marks Obtained", min_value=0)
                        
                        if st.form_submit_button("Submit Grade", type="primary", use_container_width=True):
                            s_id = student_dict[sel_student_name]
                            a_id = assign_dict[sel_assign_name]
                            try:
                                admin_ops.upload_grade(s_id, a_id, marks)
                                st.success("Grade posted successfully!")
                            except Exception as e:
                                st.error(f"Failed to post grade. {e}")
                else:
                    st.info("Course needs both enrolled students and assignments to post grades.")

        # Posting Final Course Grade
        with c2:
            with st.container(border=True):
                st.markdown("#### Post Final Course Grade")
                if roster:
                    with st.form("final_grade_form", clear_on_submit=True):
                        student_dict_final = {f"{s['user_name']} (ID: {s['student_id']})": s['student_id'] for s in roster}
                        sel_student_final = st.selectbox("Select Student", list(student_dict_final.keys()), key="final_student")
                        final_grade = st.selectbox("Letter Grade", ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"])
                        
                        if st.form_submit_button("Publish Final Grade", type="primary", use_container_width=True):
                            s_id_final = student_dict_final[sel_student_final]
                            try:
                                admin_ops.assign_course_grade(s_id_final, grade_course, final_grade)
                                st.success("Final grade published!")
                            except Exception as e:
                                st.error("Failed to publish final grade.")
                else:
                    st.info("No students enrolled to grade.")
    else:
        st.warning("No courses available.")