import streamlit as st
import os
import theme
import joblib  # <-- ajouté pour charger les modèles

st.set_page_config(
    page_title="AI Email Classifier",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# 📌 Chargement des modèles ML (partie manquante ajoutée)
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "../model")

try:
    tfidf = joblib.load(os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl"))
    best_model = joblib.load(os.path.join(MODEL_DIR, "best_model.pkl"))
except Exception as e:
    st.error("❌ Impossible de charger les modèles : " + str(e))
    st.stop()

# ==========================================

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = None

# Apply current theme and render global toggle
theme.apply_theme()
theme.render_theme_toggle()

# Custom CSS for modern design
st.markdown("""
<style>
    /* Theme variables are provided by `app/theme.py` */
    body { background: var(--bg); }
    *{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    .stApp > header { display:none; }
    .title-section{ text-align:center; padding:48px 16px; background:linear-gradient(135deg,var(--primary),var(--accent)); border-radius:12px; color:#fff; box-shadow:0 6px 18px rgba(102,108,234,0.12); margin-bottom:20px }
    .title-section h1{ font-size:2.6rem; margin:0; font-weight:800 }
    .description-box{ background:var(--card); padding:28px; border-radius:12px; box-shadow:0 6px 18px rgba(16,24,40,0.06); margin-bottom:20px }
    .description-box h2{ color:var(--primary); margin-top:0 }
    .feature-list{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin:18px 0 }
    .feature-item{ background:linear-gradient(180deg,#fff,#fbfcff); padding:18px; border-radius:10px; box-shadow:0 4px 10px rgba(16,24,40,0.04); border-left:6px solid var(--primary) }
    .feature-item h3{ margin:0; color:var(--primary); font-size:1.05rem }
    .feature-item p{ margin:6px 0 0 0; color:var(--muted); font-size:0.95rem }
    .button-container{ text-align:center; padding:22px 0 }
    .stButton>button{ background: linear-gradient(90deg,var(--primary),var(--accent)) !important; color:white !important; border: none !important; padding:12px 22px !important; border-radius:10px !important; box-shadow:0 6px 18px rgba(118,75,162,0.12) !important }
    .stButton>button:hover{ transform: translateY(-2px); }
    footer{ display:none }
    @media (max-width:900px){ .feature-list{ grid-template-columns:1fr } .title-section h1{ font-size:1.9rem } .description-box{ padding:18px } }
</style>
""", unsafe_allow_html=True)

# Main content
html_title = """
<div class="title-section">
    <h1>📧 AI Email Classifier</h1>
    <p style="font-size: 1.1rem; margin-top: 0.5rem; opacity: 0.9;">Détection Intelligente de Spams avec IA</p>
</div>
"""
st.markdown(html_title, unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown(
        """
### 🎯 À propos de cette application

Cette application utilise l'intelligence artificielle pour analyser et classifier vos emails automatiquement. Elle détecte les spams, identifie les messages légitimes et reconnaît les offres promotionnelles avec une précision élevée.

- 🚫 Spam — Détecte les emails non sollicités et indésirables
- ✅ Ham — Identifie les emails légitimes et importants
- 📢 Promotion — Reconnaît les offres commerciales et promotionnelles

🔐 **Comment commencer ?**

Pour utiliser l'application, vous devez d'abord vous connecter. Cliquez sur le bouton ci-dessous :
        """
    )

st.markdown("<div class='button-container'>", unsafe_allow_html=True)
btn_col1, btn_col2, btn_col3 = st.columns([1, 1, 1])
with btn_col2:
    if st.button("🔐 Se Connecter", use_container_width=True, key="home-login-btn"):
        st.switch_page("pages/01_Login.py")
st.markdown("</div>", unsafe_allow_html=True)

if st.session_state.get("logged_in"):
    st.markdown("<div class='button-container'>", unsafe_allow_html=True)
    dash_col1, dash_col2, dash_col3 = st.columns([1, 1, 1])
    with dash_col2:
        if st.button("📊 Voir le Dashboard", use_container_width=True):
            st.switch_page("pages/03_Dashboard.py")
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align: center; color: #999; font-size: 0.9rem; padding: 1rem 0;">
    <p>💡 Conseil : Utilisez les identifiants de test pour explorer l'application</p>
</div>
""", unsafe_allow_html=True)
