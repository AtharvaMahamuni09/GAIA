"""
GAIA Frontend Application - Enhanced with Backend Integration
Team: Akshra Reddy, Gagan Chowdary, Rakesh
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime

# =============================================================================
# BACKEND API CONFIGURATION
# =============================================================================
BACKEND_URL = "http://localhost:8000"
API_BASE = f"{BACKEND_URL}/api"

# =============================================================================
# PAGE CONFIGURATION - FULL SCREEN
# =============================================================================
st.set_page_config(
    page_title="GAIA - AI Assessment Platform",
    page_icon="🎓",
    layout="wide",  # Changed to wide for better screen usage
    initial_sidebar_state="collapsed"
)

# =============================================================================
# ENHANCED CSS STYLING - RESPONSIVE DESIGN
# =============================================================================
st.markdown("""
<style>
    /* Full screen responsive design */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
        padding: 2rem;
        margin: 0;
        width: 100%;
    }
    
    /* Responsive login container */
    .login-container {
        background: white;
        padding: 3rem;
        border-radius: 20px;
        box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        margin: 2rem auto;
        max-width: 600px;
        width: 90%;
        border: 1px solid #e0e0e0;
    }
    
    /* Header styling */
    .header {
        text-align: center;
        margin-bottom: 2rem;
    }
    
    /* Team information */
    .team-info {
        text-align: center;
        color: #666;
        font-size: 0.9rem;
        margin-top: 1rem;
        padding: 0.5rem;
        background: #f8f9fa;
        border-radius: 10px;
    }
    
    /* Role badges */
    .role-badge {
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
        margin: 0.5rem 0;
    }
    .professor-badge {
        background: #e3f2fd;
        color: #1976d2;
    }
    .student-badge {
        background: #f3e5f5;
        color: #7b1fa2;
    }
    
    /* Enhanced button styling */
    .stButton button {
        width: 100%;
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.3s ease;
        margin: 0.5rem 0;
    }
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    
    /* Dashboard cards */
    .dashboard-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        margin: 1rem 0;
        border: 1px solid #e0e0e0;
    }
    
    /* AI feedback styling */
    .ai-feedback {
        background: #f0f9ff;
        border-left: 4px solid #1976d2;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* Form styling */
    .stTextInput>div>div>input, .stTextArea>div>textarea {
        border-radius: 10px;
        border: 2px solid #e0e0e0;
        padding: 0.5rem 1rem;
    }
    
    /* Make sure content uses full width */
    .block-container {
        padding-top: 2rem;
        max-width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# BACKEND API FUNCTIONS - CORRECTED VERSION
# =============================================================================
def register_user(user_data):
    """Register user with backend"""
    try:
        # FIX: Use API_BASE instead of BACKEND_URL
        response = requests.post(f"{API_BASE}/auth/register", json=user_data, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            error_detail = response.json().get('detail', 'Unknown error')
            st.error(f"Registration failed: {error_detail}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend server. Make sure it's running on port 8000.")
        return None
    except Exception as e:
        st.error(f"❌ Registration error: {e}")
        # Fallback for demo
        return {"id": "demo", "email": user_data["email"], "role": user_data["role"]}

def login_user(credentials):
    """Login user with backend"""
    try:
        # FIX: Use API_BASE instead of BACKEND_URL
        response = requests.post(f"{API_BASE}/auth/login", json=credentials, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            error_detail = response.json().get('detail', 'Login failed')
            st.error(f"Login failed: {error_detail}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend server. Make sure it's running on port 8000.")
        return None
    except Exception as e:
        st.error(f"❌ Login error: {e}")
        # Fallback for demo
        return {"user": {"email": credentials["email"], "role": "professor" if "prof" in credentials["email"] else "student"}}

# =============================================================================
# LOGIN/REGISTRATION UI
# =============================================================================
def login_ui():
    """Enhanced login UI with proper form handling"""
    st.markdown('<div class="main">', unsafe_allow_html=True)
    
    # Center the login container
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        
        # Header Section
        st.markdown("""
        <div class="header">
            <h1 style='color: #1976d2; margin-bottom: 0; font-size: 3rem;'>🎓</h1>
            <h2 style='color: #333; margin-top: 0; margin-bottom: 0.5rem;'>GAIA</h2>
            <p style='color: #666; font-size: 1.1rem; margin-bottom: 2rem;'>
                Generative AI for Automated Assessment in Education
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Team Info
        st.markdown("""
        <div class="team-info">
            <strong>Development Team:</strong> Akshra Reddy, Gagan Chowdary, Rakesh
        </div>
        """, unsafe_allow_html=True)
        
        # Login/Register Tabs
        tab1, tab2 = st.tabs(["🔐 **Sign In**", "📝 **Create Account**"])
        
        # SIGN IN TAB
        with tab1:
            st.subheader("Welcome Back to GAIA")
            
            with st.form("login_form"):
                email = st.text_input(
                    "📧 Educational Email", 
                    placeholder="your.email@university.edu",
                    help="Use your official educational email address"
                )
                password = st.text_input(
                    "🔒 Password", 
                    type="password", 
                    placeholder="Enter your password"
                )
                
                login_btn = st.form_submit_button(
                    "🚀 Sign In to GAIA", 
                    use_container_width=True, 
                    type="primary"
                )
                
                if login_btn:
                    if email and password:
                        # Validate educational email
                        if not any(domain in email.lower() for domain in ['.edu', '.ac.', '.university']):
                            st.error("❌ Please use an official educational email address (.edu, .ac.*)")
                        else:
                            credentials = {"email": email, "password": password}
                            result = login_user(credentials)
                            
                            if result:
                                st.session_state.logged_in = True
                                st.session_state.user_email = email
                                st.session_state.user_role = result["user"]["role"]
                                st.session_state.full_name = result["user"].get("full_name", "User")
                                st.success(f"✅ Welcome back, {email}!")
                                time.sleep(1)
                                st.rerun()
                            else:
                                st.error("❌ Invalid credentials or user not found")
                    else:
                        st.error("❌ Please fill in all fields")
        
        # REGISTRATION TAB
        with tab2:
            st.subheader("Join GAIA Platform")
            
            with st.form("register_form"):
                # Personal Information
                st.write("**Personal Information**")
                full_name = st.text_input(
                    "👤 Full Name", 
                    placeholder="Enter your full name",
                    help="Your official name as per institution records"
                )
                
                # Educational Information
                st.write("**Educational Information**")
                email = st.text_input(
                    "📧 Official Educational Email", 
                    placeholder="name@university.edu",
                    help="Must be a valid .edu or academic email address"
                )
                
                # Auto-detect institution
                institution = ""
                if email and '@' in email:
                    domain = email.split('@')[1]
                    institution = domain.split('.')[0].title() + " University"
                
                institution_input = st.text_input(
                    "🏫 Institution", 
                    value=institution,
                    placeholder="Your educational institution",
                    help="Will auto-detect from your email domain"
                )
                
                # Account Type
                role = st.selectbox(
                    "🎯 Your Role", 
                    ["Student", "Professor", "Researcher", "Teaching Assistant"],
                    help="Select your primary role in the institution"
                )
                
                # Security
                st.write("**Account Security**")
                col1, col2 = st.columns(2)
                with col1:
                    password = st.text_input(
                        "🔒 Create Password", 
                        type="password", 
                        placeholder="Minimum 8 characters"
                    )
                with col2:
                    confirm_password = st.text_input(
                        "🔒 Confirm Password", 
                        type="password", 
                        placeholder="Re-enter password"
                    )
                
                # Role badge display
                if role == "Professor":
                    st.markdown(f'<div class="role-badge professor-badge">👨‍🏫 {role} Account</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="role-badge student-badge">👨‍🎓 {role} Account</div>', unsafe_allow_html=True)
                
                # Terms agreement
                agree_terms = st.checkbox(
                    "I agree to the GAIA Terms of Service and Privacy Policy",
                    help="You must agree to terms to create an account"
                )
                
                # Registration button
                register_btn = st.form_submit_button(
                    "🎓 Create GAIA Account", 
                    use_container_width=True, 
                    type="primary"
                )
                
                if register_btn:
                    # Validation checks
                    if not all([full_name, email, password, institution_input]):
                        st.error("❌ Please fill in all required fields")
                    elif len(password) < 8:
                        st.error("❌ Password must be at least 8 characters long")
                    elif password != confirm_password:
                        st.error("❌ Passwords do not match")
                    elif not agree_terms:
                        st.error("❌ Please agree to the terms and conditions")
                    elif not any(domain in email.lower() for domain in ['.edu', '.ac.', '.university']):
                        st.error("❌ Please use an official educational email address")
                    else:
                        # Prepare user data for backend
                        user_data = {
                            "full_name": full_name,
                            "email": email,
                            "password": password,
                            "role": role.lower(),
                            "institution": institution_input
                        }
                        
                        # Register with backend
                        result = register_user(user_data)
                        if result:
                            st.success(f"✅ Account created successfully! Welcome to GAIA, {full_name}!")
                            st.session_state.logged_in = True
                            st.session_state.user_email = email
                            st.session_state.user_role = role.lower()
                            st.session_state.user_institution = institution_input
                            st.session_state.full_name = full_name
                            time.sleep(2)
                            st.rerun()
        
        # DEMO ACCESS SECTION
        st.markdown("---")
        with st.expander("🛠️ Quick Demo Access (For Testing)"):
            st.info("Use these demo accounts for testing and presentation:")
            
            col1, col2 = st.columns(2)
            with col1:
                st.write("**👨‍🏫 Professor Demo Account**")
                st.code("professor.smith@harvard.edu\nPassword: demo123")
                if st.button("Quick Login as Professor", key="prof_demo", use_container_width=True):
                    st.session_state.logged_in = True
                    st.session_state.user_email = "professor.smith@harvard.edu"
                    st.session_state.user_role = "professor"
                    st.session_state.user_institution = "Harvard University"
                    st.session_state.full_name = "Professor John Smith"
                    st.rerun()
            
            with col2:
                st.write("**👨‍🎓 Student Demo Account**")
                st.code("student.johnson@stanford.edu\nPassword: demo123")
                if st.button("Quick Login as Student", key="student_demo", use_container_width=True):
                    st.session_state.logged_in = True
                    st.session_state.user_email = "student.johnson@stanford.edu"
                    st.session_state.user_role = "student"
                    st.session_state.user_institution = "Stanford University"
                    st.session_state.full_name = "Emily Johnson"
                    st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# DASHBOARD FUNCTIONS (Keep your existing dashboard functions)
# =============================================================================
def professor_dashboard():
    """Professor dashboard - use your existing function"""
    st.markdown(f'<div class="dashboard-card">', unsafe_allow_html=True)
    st.title("👨‍🏫 Professor Dashboard")
    st.write(f"Welcome, **Professor {st.session_state.get('full_name', '')}**")
    st.write(f"**Institution:** {st.session_state.get('user_institution', '')}")
    
    # Your existing professor dashboard content here
    st.info("Professor features will be implemented here")
    st.markdown('</div>', unsafe_allow_html=True)

def student_dashboard():
    """Student dashboard - use your existing function"""
    st.markdown(f'<div class="dashboard-card">', unsafe_allow_html=True)
    st.title("👨‍🎓 Student Dashboard")
    st.write(f"Welcome, **{st.session_state.get('full_name', 'Student')}**")
    st.write(f"**Institution:** {st.session_state.get('user_institution', '')}")
    
    # Your existing student dashboard content here
    st.info("Student features will be implemented here")
    st.markdown('</div>', unsafe_allow_html=True)

def main_dashboard():
    """Main dashboard with sidebar"""
    with st.sidebar:
        st.title("🎓 GAIA Platform")
        st.write(f"**User:** {st.session_state.get('full_name', '')}")
        st.write(f"**Role:** {st.session_state.user_role.title()}")
        st.write(f"**Institution:** {st.session_state.get('user_institution', '')}")
        
        st.markdown("---")
        st.markdown("### 🚀 AI Features")
        st.write("• 🤖 AI-Powered Grading")
        st.write("• 📊 Learning Analytics")
        st.write("• 🧠 Smart Feedback")
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    
    if st.session_state.user_role == "professor":
        professor_dashboard()
    else:
        student_dashboard()

# =============================================================================
# MAIN APPLICATION
# =============================================================================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    login_ui()
else:
    main_dashboard()