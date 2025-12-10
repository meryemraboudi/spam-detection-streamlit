import streamlit as st
import sys
import os
import csv
from datetime import datetime
import theme

# optional pandas for nicer display
try:
    import pandas as pd
except Exception:
    pd = None

# Add parent directory to path to import model_utils
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import model_utils

st.set_page_config(
    page_title="Analyse Email - AI Email Classifier",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Apply theme and render toggle
theme.apply_theme()
theme.render_theme_toggle()

# Check if logged in
if not st.session_state.get("logged_in"):
    st.warning("⚠️ Vous devez être connecté pour accéder à cette page.")
    st.info("Veuillez vous connecter d'abord.")
    if st.button("🔐 Aller à la connexion"):
        st.switch_page("pages/01_Login.py")
    st.stop()

# Custom CSS
st.markdown("""
<style>
    .welcome-header {
        padding: 1.5rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .welcome-header h1 {
        margin: 0;
        font-size: 2rem;
    }
    .welcome-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    .analyse-box {
        background: transparent;
        padding: 0.5rem 0;
        border-radius: 10px;
        box-shadow: none;
    }
    .analyse-box textarea {
        background: #1f2226;
        color: #e6e6e6;
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 8px;
        padding: 0.75rem;
    }
    .analyse-box textarea::placeholder {
        color: rgba(230,230,230,0.5);
    }
    .analyse-box .stButton>button {
        border-radius: 8px;
    }
    .result-box {
        padding: 2rem;
        border-radius: 10px;
        margin-top: 2rem;
        border-left: 5px solid;
    }
    .result-spam {
        background: #ffcccc;
        border-left-color: #cc0000;
        color: #660000;
    }
    .result-ham {
        background: #ccffcc;
        border-left-color: #00aa00;
        color: #003300;
    }
    .result-promotion {
        background: #ffe6cc;
        border-left-color: #ff9900;
        color: #663300;
    }
    .result-title {
        font-size: 1.5rem;
        font-weight: bold;
        margin: 0 0 1rem 0;
    }
    .result-item {
        margin: 0.5rem 0;
        font-size: 1.1rem;
        font-weight: 500;
    }
    .processing {
        background: #e3f2fd;
        border-left: 4px solid #2196f3;
        color: #1976d2;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown(f"""
<div class="welcome-header">
    <h1>📨 Analyse d'Email</h1>
    <p>Bienvenue {st.session_state.username} ! Analysez votre email ci-dessous.</p>
</div>
""", unsafe_allow_html=True)


# Path for prediction history CSV (in `app/` folder)
ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
HISTORY_CSV = os.path.join(ROOT_DIR, "prediction_history.csv")


def append_history(email_text, label, sentiment, confidence):
    """Append a prediction row to the CSV history file."""
    fieldnames = ["Email", "Label", "Sentiment", "Confidence", "Date"]
    row = {
        "Email": email_text,
        "Label": label,
        "Sentiment": sentiment,
        "Confidence": confidence,
        "Date": datetime.now().isoformat(sep=" ", timespec="seconds"),
    }
    # Write header if file does not exist or exists but is empty
    write_header = not os.path.exists(HISTORY_CSV) or (os.path.exists(HISTORY_CSV) and os.path.getsize(HISTORY_CSV) == 0)
    try:
        with open(HISTORY_CSV, "a", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                writer.writeheader()
            writer.writerow(row)
    except Exception as e:
        st.error(f"Impossible d'enregistrer l'historique : {e}")


def read_history():
    """Read history CSV and return list of rows or DataFrame if pandas available."""
    if not os.path.exists(HISTORY_CSV):
        return []
    try:
        if pd is not None:
            return pd.read_csv(HISTORY_CSV)
        else:
            with open(HISTORY_CSV, encoding="utf-8") as f:
                reader = csv.DictReader(f)
                return list(reader)
    except Exception as e:
        st.error(f"Impossible de lire l'historique : {e}")
        return []


def display_history(expanded=False, key_suffix=""):
    """Render the history expander and clear controls."""
    history_data = read_history()
    with st.expander("📚 Historique des analyses", expanded=expanded):
        if history_data is None or (isinstance(history_data, list) and len(history_data) == 0) or (pd is not None and isinstance(history_data, pd.DataFrame) and history_data.empty):
            st.info("Aucune entrée d'historique pour le moment.")
        else:
            if pd is not None and isinstance(history_data, pd.DataFrame):
                if not history_data.empty and "Date" in history_data.columns:
                    st.dataframe(history_data.sort_values(by="Date", ascending=False).reset_index(drop=True))
                else:
                    st.dataframe(history_data)
            else:
                st.dataframe(history_data)

        # Download button for CSV
        if os.path.exists(HISTORY_CSV):
            try:
                with open(HISTORY_CSV, "rb") as fh:
                    csv_bytes = fh.read()
                st.download_button("⬇️ Télécharger CSV", data=csv_bytes, file_name="prediction_history.csv", mime="text/csv", key=f"download_history_csv_{key_suffix}")
            except Exception:
                pass

        if "confirm_clear_history" not in st.session_state:
            st.session_state.confirm_clear_history = False

        hist_col1, hist_col2 = st.columns([1, 1])
        
        with hist_col1:
            if st.button("🧹 Effacer l'historique", key=f"btn_clear_history_{key_suffix}", use_container_width=True):
                st.session_state.confirm_clear_history = True

        with hist_col2:
            if st.session_state.confirm_clear_history:
                if st.button("⚠️ Confirmer suppression", key=f"btn_confirm_clear_{key_suffix}", use_container_width=True):
                    try:
                        open(HISTORY_CSV, "w", encoding="utf-8").close()
                        st.success("Historique effacé.")
                        st.session_state.confirm_clear_history = False
                        # refresh display
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erreur lors de la suppression : {e}")

# Email input
st.markdown("<div class='analyse-box'>", unsafe_allow_html=True)
st.markdown("#### ✉️ Saisir ou coller votre email")
email_content = st.text_area(
    "Contenu de l'email",
    placeholder="Copiez et collez le contenu de votre email ici...",
    height=300,
    label_visibility="collapsed"
)

col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    analyze_btn = st.button("🔍 Analyser", use_container_width=True, type="primary", key="btn_analyze")

with col2:
    if st.button("📊 Dashboard", use_container_width=True, key="btn_dashboard"):
        st.switch_page("pages/03_Dashboard.py")

with col3:
    if st.button("🏠 Retour à l'accueil", use_container_width=True, key="btn_home"):
        st.switch_page("pages/../Accueil.py")

st.markdown("</div>", unsafe_allow_html=True)

# Show history expander (always available)
display_history(expanded=False, key_suffix="initial")

# Process analysis
if analyze_btn:
    if not email_content.strip():
        st.warning("⚠️ Veuillez entrer du contenu d'email pour l'analyser.")
    else:
        with st.spinner("⏳ Analyse en cours..."):
            try:
                # Get prediction from model
                result = model_utils.predict_text(email_content)
                
                label = str(result.get("label", "unknown")).lower()
                sentiment = result.get("sentiment", "neutral")
                confidence = result.get("confidence", 0)
                
                # Determine result box class
                if label == "spam":
                    result_class = "result-spam"
                    emoji = "🚫"
                elif label == "ham":
                    result_class = "result-ham"
                    emoji = "✅"
                elif label == "promotion":
                    result_class = "result-promotion"
                    emoji = "📢"
                else:
                    result_class = "result-ham"
                    emoji = "❓"
                
                # Sentiment emoji
                if sentiment == "positive":
                    sentiment_emoji = "😊"
                elif sentiment == "negative":
                    sentiment_emoji = "😞"
                else:
                    sentiment_emoji = "😐"
                
                # Display results
                st.markdown(f"""
                <div class="result-box {result_class}">
                    <p class="result-title">{emoji} Résultat de l'analyse</p>
                    <div class="result-item"><strong>📌 Classification :</strong> {label.upper()}</div>
                    <div class="result-item"><strong>🧠 Sentiment :</strong> {sentiment} {sentiment_emoji}</div>
                    <div class="result-item"><strong>🎯 Confiance :</strong> {confidence}%</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.success("✅ Analyse complétée avec succès !")
                # Save to history CSV
                try:
                    append_history(email_content, label.upper(), sentiment, f"{confidence}%")
                except Exception:
                    # handled inside append_history
                    pass

                # Refresh and show history (expanded)
                display_history(expanded=True, key_suffix="after_analysis")
                
            except Exception as e:
                st.error(f"❌ Erreur lors de l'analyse : {str(e)}")
                st.info("Assurez-vous que le modèle est correctement entraîné et les fichiers sont présents.")

