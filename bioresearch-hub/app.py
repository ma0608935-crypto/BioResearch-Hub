
import time
from pathlib import Path
import streamlit as st
from core import auth

# Base directory: the folder containing app.py
BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="BioResearch Hub",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load CSS safely
css_path = BASE_DIR / "assets" / "style.css"

if css_path.exists():
    st.markdown(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True
    )
else:
    st.warning(f"CSS file not found: {css_path}")

# Opening screen
SPLASH_SECONDS = 4

if not st.session_state.get("splashed"):
    st.markdown(
        f'<div class="splash" style="--d:{SPLASH_SECONDS}s">'
        '<div class="splash-card">'
        '<div class="sp-ornament">❖</div>'
        '<div class="sp-l1">صدقة جارية عن روح والدي</div>'
        '<div class="sp-l2">أرجو الدعاء له بالرحمة والمغفرة</div>'
        '<div class="sp-bar"><i></i></div>'
        '<div class="sp-name">BioResearch Hub</div>'
        '</div></div>',
        unsafe_allow_html=True
    )

    time.sleep(SPLASH_SECONDS)
    st.session_state["splashed"] = True
    st.rerun()

# Authentication
if not auth.current():
    auth.login_page()
    st.stop()

# Pages
pages = [
    st.Page("views/dashboard.py", title="Dashboard", url_path="dashboard", default=True),
    st.Page("views/bioinformatics.py", title="Bioinformatics", url_path="bioinformatics"),
    st.Page("views/research.py", title="Research", url_path="research"),
    st.Page("views/drug_discovery.py", title="Drug Discovery", url_path="drug-discovery"),
    st.Page("views/library.py", title="Library", url_path="library"),
    st.Page("views/protocols.py", title="Protocols", url_path="protocols"),
    st.Page("views/projects.py", title="Projects", url_path="projects"),
    st.Page("views/profile.py", title="Profile", url_path="profile"),
]

nav = st.navigation(pages, position="hidden")

with st.container(key="nav"):
    cols = st.columns([2] + [1.1] * len(pages))

    cols[0].markdown(
        '<div class="brand">Bio<em>Research</em> Hub</div>',
        unsafe_allow_html=True
    )

    for c, p in zip(cols[1:], pages):
        c.page_link(p)

nav.run()
