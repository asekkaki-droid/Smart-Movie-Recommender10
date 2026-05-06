import streamlit as st
import sys
import os
import pandas as pd

# =====================================================
# PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Cinematic AI Recommender",
    page_icon="🍿",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': None
    }
)

# =====================================================
# CINEMATIC AI / NETFLIX STYLE CSS
# =====================================================
st.markdown("""
<style>

/* --- 1. Hide ONLY GitHub icon/links --- */
[data-testid="stToolbar"] a[href*="github.com"] {
    display: none !important;
}
.viewerBadge_container__1JCIV,
.viewerBadge_link__1S137,
.styles_viewerBadge__1yB5_ {
    display: none !important;
}

/* --- 2. Hide ONLY System and Light theme options --- */
button[aria-label="system theme"],
button[aria-label="System"],
button[aria-label="System theme"] {
    display: none !important;
}
button[aria-label="light theme"],
button[aria-label="Light"],
button[aria-label="Light theme"] {
    display: none !important;
}
div[data-testid="stThemeSelector"] button:nth-child(1),
div[data-testid="stThemeSelector"] button:nth-child(2) {
    display: none !important;
}
div[data-testid="stThemeSelector"] {
    display: flex !important;
    justify-content: center !important;
}
div[data-testid="stThemeSelector"] button:nth-child(3),
div[data-testid="stThemeSelector"] button[aria-label="dark theme"],
div[data-testid="stThemeSelector"] button[aria-label="Dark"] {
    width: 100% !important;
}

/* --- 3. Cinematic Netflix / AI Theme --- */

/* Deep Dark Background */
.stApp {
    background: radial-gradient(circle at 50% 0%, #1a0b14 0%, #000000 70%) !important;
    background-color: #000000 !important;
    color: #e5e5e5 !important;
    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif !important;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: rgba(0, 0, 0, 0.8) !important;
    border-right: 1px solid rgba(229, 9, 20, 0.2) !important;
}

/* Cinematic Header Section */
.cinematic-header {
    background: linear-gradient(180deg, rgba(229, 9, 20, 0.15) 0%, rgba(0, 0, 0, 0) 100%);
    padding: 60px 20px;
    border-radius: 12px;
    text-align: center;
    margin-bottom: 40px;
    border-top: 1px solid rgba(229, 9, 20, 0.3);
    position: relative;
    overflow: hidden;
}
.cinematic-header::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, #e50914, transparent);
    box-shadow: 0 0 15px #e50914;
}

/* Main Titles */
.main-title {
    font-size: 4.5rem !important;
    font-weight: 900 !important;
    color: #e50914 !important;
    text-shadow: 0 0 20px rgba(229, 9, 20, 0.4);
    margin-bottom: 10px !important;
    letter-spacing: -2px;
    text-transform: uppercase;
}
.sub-title {
    color: #a3a3a3 !important;
    font-size: 1.4rem !important;
    font-weight: 300 !important;
    letter-spacing: 1px;
}

/* Glassmorphism Movie Cards */
.movie-card {
    background: rgba(20, 20, 20, 0.7);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    padding: 25px;
    margin-bottom: 20px;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    position: relative;
    overflow: hidden;
}
.movie-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 4px;
    background: #e50914;
    transition: width 0.3s ease;
}
.movie-card:hover {
    transform: translateY(-8px) scale(1.02);
    box-shadow: 0 15px 30px rgba(0, 0, 0, 0.5), 0 0 20px rgba(229, 9, 20, 0.2);
    border: 1px solid rgba(229, 9, 20, 0.3);
    background: rgba(30, 30, 30, 0.9);
}
.movie-card:hover::before {
    width: 6px;
    box-shadow: 0 0 10px #e50914;
}

/* Typography inside cards */
.movie-title {
    margin: 0 0 10px 10px !important;
    font-size: 1.8rem !important;
    font-weight: 700 !important;
    color: #ffffff !important;
    letter-spacing: -0.5px;
}
.match-badge {
    background: rgba(229, 9, 20, 0.1);
    border: 1px solid #e50914;
    color: #e50914;
    padding: 6px 14px;
    border-radius: 4px;
    font-weight: 800;
    font-size: 0.9em;
    box-shadow: 0 0 10px rgba(229, 9, 20, 0.2);
    text-transform: uppercase;
    letter-spacing: 1px;
}
.movie-meta {
    margin-top: 15px;
    margin-left: 10px;
    color: #b3b3b3;
    font-size: 1rem;
    line-height: 1.6;
}
.meta-label {
    color: #ffffff;
    font-weight: 600;
}

/* Force headings to white */
h1, h2, h3, h4, h5, h6 {
    color: #ffffff !important;
}

/* Override Streamlit Primary Button for Cinematic Theme */
button[kind="primary"] {
    background-color: #e50914 !important;
    color: white !important;
    border: none !important;
    font-weight: bold !important;
    transition: all 0.3s ease !important;
}
button[kind="primary"]:hover {
    background-color: #f40612 !important;
    box-shadow: 0 0 15px rgba(229, 9, 20, 0.5) !important;
    transform: scale(1.05) !important;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# ADD SRC PATH
# =====================================================
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(os.path.dirname(current_dir), 'src')

if src_path not in sys.path:
    sys.path.append(src_path)

# =====================================================
# IMPORT RECOMMENDER LOGIC
# =====================================================
try:
    from recommend import get_recommendations, load_assets
except ImportError as e:
    st.error(f"❌ Dependency Error: {e}")
    st.stop()
except Exception as e:
    st.error(f"❌ Error loading components: {e}")
    st.stop()

# =====================================================
# CINEMATIC HEADER
# =====================================================
st.markdown("""
<div class="cinematic-header">
    <h1 class="main-title">🎬 AI Movie Engine</h1>
    <p class="sub-title">
        Cinematic Recommendations Powered by Scikit-Learn
    </p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# SIDEBAR
# =====================================================
st.sidebar.title("🛠️ System Control")
st.sidebar.markdown("---")
st.sidebar.success("✅ Machine Learning Active")
st.sidebar.success("✅ Cinematic UI Rendered")
st.sidebar.success("✅ Optimized for Render Cloud")

# =====================================================
# LOAD DATA
# =====================================================
assets = load_assets()

if assets is None:
    st.error("⚠️ Data Files Not Found!")
    st.warning("Please upload movies.csv and ratings.csv into the data folder.")
    st.code("""
movie_recommender/
├── data/
│   ├── movies.csv
│   └── ratings.csv
└── app/
    └── app.py
""")
    st.stop()

# =====================================================
# MAIN DASHBOARD
# =====================================================
col1, col2 = st.columns([1, 2.5])

# =====================================================
# LEFT PANEL
# =====================================================
with col1:
    st.markdown("### ⚙️ Search Protocol")

    user_id = st.number_input(
        "👤 User Target ID",
        min_value=1,
        value=1,
        step=1,
        help="Select a User ID"
    )

    top_n = st.slider(
        "📊 Recommendation Volume",
        5,
        20,
        10
    )

    if st.button("🚀 INITIATE PREDICTIONS", use_container_width=True, type="primary"):
        with st.spinner("Generating recommendations..."):
            results = get_recommendations(
                user_id,
                top_n,
                _assets=assets
            )
            if isinstance(results, str):
                st.warning(results)
            else:
                st.session_state["recommendations"] = results
                st.session_state["last_user"] = user_id

# =====================================================
# RIGHT PANEL
# =====================================================
with col2:
    if "recommendations" in st.session_state:
        recs = st.session_state["recommendations"]
        target_user = st.session_state.get("last_user", user_id)

        st.markdown(f"### 🎯 Neural Match for User {target_user}")

        for idx, row in recs.iterrows():
            st.markdown(f"""
            <div class="movie-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <h3 class="movie-title">{row['title']}</h3>
                    <span class="match-badge">
                        Match {row['predicted_rating']:.1f}
                    </span>
                </div>
                <div class="movie-meta">
                    <p style="margin: 0 0 5px 0;">
                        <span class="meta-label">📅 Release Year:</span> {row['year']}
                    </p>
                    <p style="margin: 0;">
                        <span class="meta-label">🎭 Genres:</span> {row['genres']}
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("👈 System Standby. Enter User Target ID and initiate predictions.")
        st.markdown("---")
        st.markdown("#### 📊 Database Telemetry")
        
        s1, s2, s3 = st.columns(3)
        s1.metric("Movies", len(assets["movies"]))
        s2.metric("Ratings", len(assets["ratings"]))
        s3.metric("Users", assets["ratings"][assets["user_col"]].nunique())

# =====================================================
# FOOTER
# =====================================================
st.markdown("---")
st.markdown("""
<p style='text-align:center; color:#404040; font-size:0.9em; font-family: monospace;'>
SYSTEM ONLINE | NETFLIX AI STYLE ARCHITECTURE | RENDER READY
</p>
""", unsafe_allow_html=True)