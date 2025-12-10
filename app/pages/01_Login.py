import streamlit as st
import theme

st.set_page_config(page_title="Login - AI Email Classifier", page_icon="🔐", layout="centered")

# Apply theme and show toggle
theme.apply_theme()
theme.render_theme_toggle()

# Custom CSS
st.markdown("""
<style>
    /* Theme variables are provided by `app/theme.py` */
    /* Position the login card at the very top of the page */
    .login-wrap{ display:flex; justify-content:center; align-items:flex-start; padding:8px 0 8px; min-height:0 }
    .login-card{ background: var(--card); padding:22px; border-radius:14px; box-shadow:none; width:420px; border: 1px solid rgba(16,24,40,0.06); margin-top:6px; color:var(--text) }
    .login-card h2{ margin:0 0 10px 0; color:var(--primary); text-align:center }
    .login-card p.sub{ margin-top:6px; margin-bottom:18px; text-align:center; color:var(--muted) }
    .login-header{ text-align:center; padding:18px 12px; border-radius:10px; margin-bottom:18px; background: linear-gradient(90deg,var(--primary),var(--accent)); color:white; box-shadow:0 6px 18px rgba(102,108,234,0.08) }
    .login-header h1{ margin:0; font-size:1.4rem }
    .login-header p{ margin:6px 0 0; opacity:0.95 }
    .login-card label { display:block; text-align:left; color:var(--muted); margin-bottom:6px; font-size:0.95rem }
    .stTextInput>div>div>input{ padding:12px 14px; border-radius:10px; text-align:left; font-size:1rem; border:1px solid rgba(16,24,40,0.06); background: var(--card); color: var(--text) }
    .stTextInput>label{ display:none }
    .stButton>button{ background: linear-gradient(90deg,var(--primary),var(--accent)) !important; color:white !important; border-radius:10px !important; padding:12px 18px !important; width:100% }
    @media (max-width:480px){ .login-card{ width:92% } }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

st.markdown('<div class="login-wrap">', unsafe_allow_html=True)
st.markdown('<div class="login-card">', unsafe_allow_html=True)
st.markdown('<div class="login-header"><h1>📧 AI Email Classifier</h1><p>Connexion sécurisée — Analysez vos emails</p></div>', unsafe_allow_html=True)
st.markdown('### 🔐 Se connecter')
st.markdown('<p class="sub">Entrez vos identifiants pour accéder au tableau de bord</p>', unsafe_allow_html=True)

with st.form("login_form"):
    # Place fields at the top of the card
    username = st.text_input("Nom d'utilisateur", placeholder="Entrez votre nom d'utilisateur")
    password = st.text_input("Mot de passe", type="password", placeholder="Entrez votre mot de passe")
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    submitted = st.form_submit_button("🔓 Se Connecter")

if submitted:
    if username == "admin" and password == "1234":
        st.session_state.logged_in = True
        st.session_state.username = username
        st.success("✅ Connexion réussie ! Redirection en cours...")
        st.balloons()
        st.switch_page("pages/02_Analyse_Email.py")
    else:
        st.error("❌ Identifiants incorrects. Utilisez admin / 1234")

st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("""
<div style="text-align: center; color: #999; font-size: 0.9rem; padding: 1rem 0;">
    <p>💡 Identifiants de test : <strong>admin</strong> / <strong>1234</strong></p>
    <p style="margin-top: 1rem;">
        <a href="/" style="color: #667eea; text-decoration: none;">← Retour à l'accueil</a>
    </p>
</div>
""", unsafe_allow_html=True)
