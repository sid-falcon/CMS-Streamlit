import streamlit as st
from db_backend.auth_ops import authenticate_user
from db_backend import student_ops  # <-- NEW: Imported this to grab student details!

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================
st.set_page_config(page_title="Course Portal", page_icon="🎓", layout="wide")

# ==========================================
# 2. LOGIN UI
# ==========================================
def login_screen():
    _, col, _ = st.columns([1, 1.2, 1])
    
    with col:
        st.markdown("<h1 style='text-align: center; color: #1e3c72;'>🎓 Course Portal</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #666;'>Please sign in to access your dashboard</p>", unsafe_allow_html=True)
        st.write("") 
        
        with st.container(border=True):
            email = st.text_input("Email", placeholder="you@university.edu")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            
            st.write("") 
            
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Login", type="primary", use_container_width=True):
                    if email and password:
                        result = authenticate_user(email, password)

                        if result:
                            st.session_state.user_id = result["user_id"]
                            st.session_state.role = result["role"]
                            st.session_state.user_name = result["user_name"]
                            st.session_state.email = result["email"]
                            
                            st.success("Login successful!")
                            st.rerun()
                        else:
                            st.error("Invalid credentials. Please try again.")
                    else:
                        st.warning("Please enter both email and password.")
            with c2:
                if st.button("Sign Up", use_container_width=True):
                    st.switch_page("pages/signup.py")

# ==========================================
# 3. DEFINE AVAILABLE PAGES
# ==========================================
login_page = st.Page(login_screen, title="Log In", icon="🔐")
signup_page = st.Page("pages/signup.py", title="Sign Up", icon="📝")

student_pages = [
    st.Page("pages/student_dashboard.py", title="Dashboard", icon="📊"),
]

admin_pages = [
    st.Page("pages/admin_dashboard.py", title="Admin Dashboard", icon="⚙️"),
]

# ==========================================
# 4. DYNAMIC ROUTING & SIDEBAR
# ==========================================
if "user_id" not in st.session_state:
    st.markdown(
        """
        <style>
            [data-testid="collapsedControl"] {display: none;}
            [data-testid="stSidebar"] {display: none;}
        </style>
        """,
        unsafe_allow_html=True,
    )
    nav = st.navigation([login_page, signup_page])
    nav.run()

else:
    # 🟢 LOGGED IN: Build the dynamic profile sidebar
    role = st.session_state.get("role")
    user_name = st.session_state.get("user_name", "User")
    email = st.session_state.get("email", "user@university.edu")
    user_id = st.session_state.get("user_id")
    
    initial = user_name[0].upper() if user_name else "U"
    
    # --- NEW: Fetch Extra Student Info ---
    extra_info_html = ""
    if role == "student":
        profile = student_ops.fetch_student_profile(user_id)
        if profile:
            major = profile.get("major", "Undeclared")
            year = profile.get("student_year", "N/A")
            
            # Fetch the semester from their enrollments
            enrolled = student_ops.get_enrolled_courses(user_id)
            current_term = "Not Enrolled"
            if enrolled and len(enrolled) > 0:
                # Grabs the semester/year of the first course they are enrolled in
                current_term = f"{enrolled[0]['semester']} {enrolled[0]['enrollment_year']}"

            # Inject this HTML block into the sidebar profile
            # --- NEW: Fetch Extra Student Info ---
    extra_info_html = ""
    if role == "student":
        profile = student_ops.fetch_student_profile(user_id)
        if profile:
            major = profile.get("major", "Undeclared")
            year = profile.get("student_year", "N/A")
            
            enrolled = student_ops.get_enrolled_courses(user_id)
            current_term = "Not Enrolled"
            if enrolled and len(enrolled) > 0:
                current_term = f"{enrolled[0]['semester']} - Year {enrolled[0]['enrollment_year']}"

            # Pushed to the left edge to stop Markdown from treating it as a code block!
            extra_info_html = f"""
<div style="margin-top: 15px; padding-top: 15px; border-top: 1px dashed #ccc; text-align: left; font-size: 0.85rem; color: #555;">
    <p style="margin: 3px 0;">🎓 <strong>Major:</strong> {major}</p>
    <p style="margin: 3px 0;">📅 <strong>Year:</strong> {year}</p>
    <p style="margin: 3px 0;">🏫 <strong>Term:</strong> {current_term}</p>
</div>
"""

    with st.sidebar:
        # Pushed to the left edge here too!
        profile_html = f"""
<div style="text-align: center; padding: 10px 0 20px 0; border-bottom: 1px solid #ddd; margin-bottom: 20px;">
    <div style="width: 80px; height: 80px; border-radius: 50%; background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: white; display: flex; align-items: center; justify-content: center; font-size: 32px; font-weight: bold; margin: 0 auto 15px auto; box-shadow: 0 4px 10px rgba(0,0,0,0.1);">
        {initial}
    </div>
    <h3 style="margin: 0; color: #1e3c72; font-size: 1.2rem;">{user_name}</h3>
    <p style="margin: 5px 0 0 0; color: #666; font-size: 0.9rem;">{email}</p>
    <div style="margin-top: 10px;">
        <span style="background-color: #e3f2fd; color: #1e3c72; padding: 4px 12px; border-radius: 15px; font-size: 0.8rem; font-weight: bold; text-transform: uppercase; letter-spacing: 0.5px;">
            {role}
        </span>
    </div>
    {extra_info_html}
</div>
"""
        st.markdown(profile_html, unsafe_allow_html=True)
        
        st.write("") 
        
        if st.button("🔴 Log Out", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    # Route the user
    if role == "student":
        nav = st.navigation(student_pages)
    else:
        nav = st.navigation(admin_pages)

    nav.run()