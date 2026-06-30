import streamlit as st
import pandas as pd
from db_backend import student_ops

# ==========================================
# 1. SECURITY CHECK 
# ==========================================
if "user_id" not in st.session_state or st.session_state.get("role") != "student":
    st.warning("Please log in as a student to view this page.")
    st.stop()

student_id = st.session_state.user_id

# ==========================================
# 2. PAGE HEADER
# ==========================================
st.markdown("<h1 style='color: #1e3c72;'>🎓 Student Dashboard</h1>", unsafe_allow_html=True)
st.markdown("Welcome to your central academic hub. Use the tabs below to navigate your portal.")
st.write("") # Spacer

# ==========================================
# 3. TABS LAYOUT
# ==========================================
tab_profile, tab_courses, tab_grades = st.tabs([
    "👤 Profile Details", 
    "📚 My Courses & Enrollment", 
    "📝 Grades & Assignments"
])

# ------------------------------------------
# TAB 1: PROFILE DETAILS
# ------------------------------------------
with tab_profile:
    st.subheader("Your Academic Profile")
    profile = student_ops.fetch_student_profile(student_id)
    
    if profile:
        with st.container(border=True):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Name:** {profile['user_name']}")
                st.markdown(f"**Email:** {profile['email']}")
            with c2:
                st.markdown(f"**Major:** {profile['major']}")
                st.markdown(f"**Year:** {profile['student_year']}")
    else:
        st.info("Profile details not found. Please contact administration.")

# ------------------------------------------
# TAB 2: COURSES & ENROLLMENT (UPDATED WITH CARDS)
# ------------------------------------------
with tab_courses:
    col1, col2 = st.columns([1.5, 1], gap="large")
    
    # Left Column: Enrolled Courses (Now as Cards!)
    with col1:
        st.subheader("Currently Enrolled")
        enrolled = student_ops.get_enrolled_courses(student_id)
        
        if enrolled:
            for course in enrolled:
                # Creates a clean bordered box for each course
                with st.container(border=True):
                    card_col1, card_col2 = st.columns([3, 1])
                    
                    with card_col1:
                        st.markdown(f"#### 📘 {course['title']}")
                        st.markdown(f"**Code:** `{course['course_code']}` | **Credits:** {course['credits']}")
                    
                    with card_col2:
                        # Aligns the semester info nicely on the right side
                        st.markdown(f"<div style='text-align: right; color: #666;'>", unsafe_allow_html=True)
                        st.write(f"**{course['semester']}**")
                        st.write(f"*{course['enrollment_year']}*")
                        st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("You are not enrolled in any courses yet.")

    # Right Column: New Enrollment Form
    with col2:
        st.subheader("Enroll in a Course")
        with st.container(border=True):
            all_courses = student_ops.view_all_courses()
            if all_courses:
                course_options = [c['course_code'] for c in all_courses]
                
                with st.form("enrollment_form", clear_on_submit=True):
                    selected_course = st.selectbox("Select Course", course_options)
                    semester = st.selectbox("Semester", ["Fall", "Spring", "Summer", "Winter"])
                    year = st.number_input("Year", min_value=2024, max_value=2030, value=2024)
                    
                    if st.form_submit_button("Enroll Now", type="primary", use_container_width=True):
                        try:
                            student_ops.enroll_in_course(student_id, selected_course, semester, year)
                            st.success(f"Successfully enrolled in {selected_course}!")
                            st.rerun() # Refresh the page to show the new course in the cards list
                        except Exception as e:
                            st.error(f"Enrollment failed. You might already be enrolled.")
            else:
                st.warning("No courses available to enroll in.")

# ------------------------------------------
# TAB 3: GRADES & ASSIGNMENTS
# ------------------------------------------
with tab_grades:
    st.subheader("Academic Performance")
    
    # Use an expander for Final Course Grades to keep things neat
    with st.expander("🏆 View Final Course Grades", expanded=True):
        final_grades = student_ops.get_all_final_grades(student_id)
        if final_grades:
            df_final = pd.DataFrame(final_grades)
            df_final.rename(columns={'course_code': 'Course Code', 'grade': 'Final Grade'}, inplace=True)
            st.dataframe(df_final, use_container_width=True, hide_index=True)
        else:
            st.info("No final grades have been posted yet.")

    st.write("---")

    # Show specific assignment grades
    st.subheader("Individual Assignment Grades")
    all_grades = student_ops.get_all_grades(student_id)
    
    if all_grades:
        df_grades = pd.DataFrame(all_grades)
        df_grades.rename(columns={'course_code': 'Course Code', 'title': 'Assignment', 'marks_obtained': 'Score'}, inplace=True)
        st.dataframe(df_grades, use_container_width=True, hide_index=True)
    else:
        st.info("No individual assignment grades available yet.")
        
    # Show Pending Assignments
    st.write("---")
    st.subheader("Pending Assignments")
    enrolled_courses = student_ops.get_enrolled_courses(student_id)
    
    if enrolled_courses:
        for course in enrolled_courses:
            code = course['course_code']
            pending = student_ops.get_course_assignments(student_id, code)
            if pending:
                st.markdown(f"**{code} - {course['title']}**")
                df_pending = pd.DataFrame(pending)
                df_pending.rename(columns={'title': 'Assignment', 'due_date': 'Due Date', 'max_marks': 'Total Possible Points'}, inplace=True)
                st.dataframe(df_pending, use_container_width=True, hide_index=True)
    else:
        st.info("No pending assignments.")