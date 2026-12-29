import streamlit as st
import sqlite3
from PIL import Image
import random

# ---------------------------
# Page Configuration
# ---------------------------
st.set_page_config(
    page_title="Traffic Sign Recognition",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #2E86AB;
        text-align: center;
        padding: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #A23B72;
        padding: 0.5rem 0;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        border: none;
        font-weight: bold;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #3e8e41;
    }
    .success-box {
        background-color: #DFF2BF;
        color: #4F8A10;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .error-box {
        background-color: #FFBABA;
        color: #D8000C;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .info-box {
        background-color: #BDE5F8;
        color: #00529B;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .card {
        background-color: #f9f9f9;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------
# Database Setup
# ---------------------------
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

# ---------------------------
# Add New User
# ---------------------------
def add_user(username, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

# ---------------------------
# Verify User Login
# ---------------------------
def login_user(username, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = c.fetchone()
    conn.close()
    return user

# ---------------------------
# Dummy traffic sign labels
# ---------------------------
traffic_signs = {
    "Stop Sign": {"emoji": "🛑", "description": "Come to a complete stop"},
    "Yield Sign": {"emoji": "⚠️", "description": "Yield to oncoming traffic"},
    "Speed Limit": {"emoji": "📏", "description": "Indicates maximum speed allowed"},
    "No Entry": {"emoji": "🚫", "description": "Do not enter this area"},
    "Pedestrian Crossing": {"emoji": "🚶", "description": "Watch for pedestrians crossing"},
    "Roundabout": {"emoji": "🔄", "description": "Roundabout ahead"},
    "School Zone": {"emoji": "🏫", "description": "School area, reduce speed"},
    "No Parking": {"emoji": "🚗", "description": "Parking not allowed"},
    "Railroad Crossing": {"emoji": "🚂", "description": "Railroad crossing ahead"},
    "Two Way Traffic": {"emoji": "↔️", "description": "Two-way traffic ahead"}
}

# ---------------------------
# User Registration
# ---------------------------
def register():
    st.markdown('<p class="main-header">📝 Register New Account</p>', unsafe_allow_html=True)
    
    with st.container():
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            username = st.text_input("👤 Username")
            password = st.text_input("🔒 Password", type="password")
            confirm_password = st.text_input("🔒 Confirm Password", type="password")
            
            if st.button("Create Account"):
                if not username or not password:
                    st.markdown('<div class="error-box">❌ Please enter both username and password.</div>', unsafe_allow_html=True)
                elif password != confirm_password:
                    st.markdown('<div class="error-box">❌ Passwords do not match.</div>', unsafe_allow_html=True)
                else:
                    if add_user(username, password):
                        st.markdown('<div class="success-box">✅ Account created successfully! Please proceed to login.</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="error-box">⚠️ Username already exists. Please choose another.</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------
# User Login + Show Upload After Login
# ---------------------------
def user_login():
    st.markdown('<p class="main-header">🚦 Traffic Sign Recognition System</p>', unsafe_allow_html=True)
    
    with st.container():
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            username = st.text_input("👤 Username")
            password = st.text_input("🔒 Password", type="password")
            
            if st.button("Login to System"):
                user = login_user(username, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.markdown(f'<div class="success-box">✅ Welcome {username}!</div>', unsafe_allow_html=True)
                    st.rerun()
                else:
                    st.markdown('<div class="error-box">❌ Invalid username or password.</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------
# Upload & Display Image
# ---------------------------
def upload_and_predict():
    st.markdown(f'<p class="sub-header">👋 Welcome, {st.session_state.username}!</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<p class="sub-header">📤 Upload Traffic Sign Image</p>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("Choose an image file", type=["jpg", "jpeg", "png"])
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_column_width=True)
            
            # Generate random dummy prediction
            predicted_label = random.choice(list(traffic_signs.keys()))
            sign_info = traffic_signs[predicted_label]
            
            st.markdown(f"""
            <div style='background-color: #e6f7ff; padding: 15px; border-radius: 10px; margin: 15px 0;'>
                <h3>🏷️ Prediction: {predicted_label} {sign_info['emoji']}</h3>
                <p><strong>Description:</strong> {sign_info['description']}</p>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<p class="sub-header">ℹ️ About Traffic Signs</p>', unsafe_allow_html=True)
        
        for sign, info in traffic_signs.items():
            st.markdown(f"{info['emoji']} **{sign}**: {info['description']}")
            st.markdown("---")
        st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------
# Logout Function
# ---------------------------
def logout():
    st.session_state.logged_in = False
    st.session_state.username = None
    st.rerun()

# ---------------------------
# Main App Flow
# ---------------------------
def main():
    # Initialize Database
    init_db()
    
    # Sidebar
    with st.sidebar:
        st.title("🔑 Navigation")
        
        if "logged_in" in st.session_state and st.session_state.logged_in:
            st.write(f"Logged in as: **{st.session_state.username}**")
            if st.button("🚪 Logout"):
                logout()
        else:
            choice = st.radio("Select Option", ["Login", "Register"])
            st.markdown("---")
            st.markdown("### ℹ️ About")
            st.info("This is a Traffic Sign Recognition System. Register or login to try the image recognition feature.")
    
    # Main content based on login status
    if "logged_in" in st.session_state and st.session_state.logged_in:
        upload_and_predict()
    else:
        if "choice" not in st.session_state:
            st.session_state.choice = "Login"
        
        if st.session_state.choice == "Register":
            register()
        else:
            user_login()

if __name__ == "__main__":
    main()