import streamlit as st


def _ensure_state():
    if "theme" not in st.session_state:
        # default to dark
        st.session_state.theme = "dark"


def apply_theme():
    """Inject CSS for light or dark theme based on `st.session_state.theme`."""
    _ensure_state()
    theme = st.session_state.theme

    if theme == "light":
        css = """
        <style>
        :root{--bg:#f4f6f9; --card:#ffffff; --text:#0b1220; --muted:#6b7280; --primary:#667eea; --accent:#764ba2}
        /* App background and global text */
        .stApp, body { background: var(--bg) !important; color: var(--text) !important }
        /* Force readable text color across Streamlit widgets */
        .stApp * { color: var(--text) !important }
        .stMarkdown, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown p, .stMarkdown span, .stText { color: var(--text) !important }
        a { color: var(--primary) !important }
        /* Buttons: include form submit buttons and download buttons to be safe */
        .stButton>button, .stDownloadButton button, .stDownloadButton>div>button, .stFormSubmitButton>button, .stFormSubmitButton button, input[type="submit"], button[type="submit"] {
            background: linear-gradient(90deg,var(--primary),var(--accent)) !important;
            color: white !important;
            border: none !important;
        }
        .stTextInput>div>div>input, textarea, .stTextArea>div>textarea { background: var(--card) !important; color: var(--text) !important; border:1px solid rgba(16,24,40,0.06) !important }
        /* placeholder color for inputs and textareas */
        input::placeholder, textarea::placeholder, .stTextInput input::placeholder { color: var(--muted) !important; }
        /* ensure form labels/buttons inside forms are visible */
        .stForm, .stForm * { color: var(--text) !important }
        .stDataFrame, .stDataFrame table, .stDataFrame th, .stDataFrame td { background: var(--card) !important; color: var(--text) !important }
        .login-card, .analyse-box, .metric-card, .description-box, .feature-item { background: var(--card) !important; color: var(--text) !important }
        /* Ensure expanders and download controls are readable in light mode */
        .stExpander, .streamlit-expander, .stExpanderHeader, .stExpanderContent, .stExpander>div, .streamlit-expander>div {
            background: var(--card) !important;
            color: var(--text) !important;
        }
        .stDownloadButton>button, .stDownloadButton button, .stDownloadButton>div>button, .stButton>button {
            background: linear-gradient(90deg,var(--primary),var(--accent)) !important;
            color: white !important;
            border: none !important;
        }
        /* Ensure any links inside expanders are visible */
        .stExpander a, .streamlit-expander a { color: var(--primary) !important }
        </style>
        """
    else:
        css = """
        <style>
        :root{--bg:#0f1113; --card:#17191b; --text:#e6e6e6; --muted:#9aa1a8; --primary:#667eea; --accent:#764ba2}
        .stApp, body { background: var(--bg) !important; color: var(--text) !important }
        .stButton>button{ background: linear-gradient(90deg,var(--primary),var(--accent)) !important; color: white !important }
        .stTextInput>div>div>input, textarea { background: #1f2226 !important; color: var(--text) !important; border:1px solid rgba(255,255,255,0.04) !important }
        .stDataFrame, .stDataFrame table { background: transparent !important; color: var(--text) !important }
        .login-card, .analyse-box, .metric-card, .description-box, .feature-item { background: transparent !important; }
        /* Ensure cards have subtle border in dark mode */
        .login-card, .metric-card, .feature-item, .description-box { border: 1px solid rgba(255,255,255,0.03) !important }
        </style>
        """

    st.markdown(css, unsafe_allow_html=True)


def render_theme_toggle(position="top-right"):
    """Render a small theme toggle (checkbox) and apply theme change immediately.

    position currently unused but kept for future positioning.
    """
    _ensure_state()

    # Using a checkbox for clarity; same key used across pages so state persists
    checked = True if st.session_state.theme == "light" else False
    # place toggle and logout button on the right
    cols = st.columns([8, 1, 1])
    with cols[1]:
        new = st.checkbox("🌞", value=checked, key="theme_light", help="Activer le mode clair")
        if new and st.session_state.theme != "light":
            st.session_state.theme = "light"
            st.rerun()
        if (not new) and st.session_state.theme != "dark":
            st.session_state.theme = "dark"
            st.rerun()

    # Logout button in the top-right; visible only when logged in
    with cols[2]:
        if st.session_state.get("logged_in"):
            # small link-style button
            if st.button("🔓 Se déconnecter", key="btn_logout", use_container_width=True):
                st.session_state.logged_in = False
                if "username" in st.session_state:
                    del st.session_state["username"]
                st.success("Vous êtes déconnecté.")
                st.rerun()
