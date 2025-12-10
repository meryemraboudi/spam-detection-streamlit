import streamlit as st
import os
import csv
from datetime import datetime
import theme

# try pandas for easier data handling
try:
    import pandas as pd
except Exception:
    pd = None

st.set_page_config(page_title="Dashboard - AI Email Classifier", page_icon="📊", layout="wide")

# Apply theme and render toggle
theme.apply_theme()
theme.render_theme_toggle()

# Protect page
if not st.session_state.get("logged_in"):
    st.warning("⚠️ Vous devez être connecté pour accéder au Dashboard.")
    if st.button("🔐 Aller à la connexion"):
        st.switch_page("pages/01_Login.py")
    st.stop()

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
HISTORY_CSV = os.path.join(ROOT_DIR, "prediction_history.csv")

st.markdown("""
<style>
.dashboard-header{ padding:18px; border-radius:10px; background:linear-gradient(90deg,#667eea,#764ba2); color:white; margin-bottom:12px }
.metric-card{ background: transparent; padding:14px; border-radius:8px; box-shadow:none; color:#e6e6e6; border:1px solid rgba(255,255,255,0.03) }
/* Make dataframes/cards blend with dark theme */
.stDataFrame, .stDataFrame div, .stDataFrame table { background: transparent !important; color: #e6e6e6 !important; }
.stDataFrame tbody tr td { background: transparent !important; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="dashboard-header"><h2>📊 Dashboard en temps réel</h2></div>', unsafe_allow_html=True)

# Control bar
ctrl_col1, ctrl_col2, ctrl_col3, ctrl_col4 = st.columns([1, 1, 1, 1])

with ctrl_col1:
    if st.button("🔄 Rafraîchir"):
        st.cache_data.clear()
        st.rerun()

with ctrl_col2:
    auto_refresh_sec = st.selectbox("Auto-refresh (sec)", options=[0, 5, 10, 30], key="auto_refresh")
    if auto_refresh_sec > 0:
        st.markdown(f"⏱️ Mise à jour toutes les {auto_refresh_sec}s", help="La page se met à jour automatiquement")

with ctrl_col3:
    if st.button("📧 Retour à Analyse"):
        st.switch_page("pages/02_Analyse_Email.py")

with ctrl_col4:
    if st.button("🏠 Accueil"):
        st.switch_page("pages/../Accueil.py")

# Auto-refresh mechanism
if auto_refresh_sec > 0:
    import time
    time.sleep(auto_refresh_sec)
    st.rerun()

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

# Read history
@st.cache_data(ttl=5)
def load_history():
    if not os.path.exists(HISTORY_CSV):
        return None
    try:
        if pd is not None:
            df = pd.read_csv(HISTORY_CSV)
            # Check if dataframe is empty
            if df.empty:
                return None
            # Try to parse date if Date column exists
            if "Date" in df.columns:
                try:
                    df['Date'] = pd.to_datetime(df['Date'])
                except Exception:
                    pass
            return df
        else:
            rows = []
            with open(HISTORY_CSV, encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for r in reader:
                    rows.append(r)
            return rows if rows else None
    except Exception as e:
        st.error(f"Erreur lecture historique: {e}")
        return None

history = load_history()

if history is None or (pd is not None and isinstance(history, pd.DataFrame) and history.empty) or (isinstance(history, list) and len(history) == 0):
    st.info("Aucune donnée d'analyse disponible pour le moment.")
    st.stop()

# Compute metrics
def parse_conf(val):
    try:
        if isinstance(val, str):
            v = val.strip().replace('%','')
            return float(v)
        return float(val)
    except Exception:
        return 0.0

sentiment_map = {"positive": 1, "neutral": 0, "negative": -1}

if pd is not None and isinstance(history, pd.DataFrame):
    df = history.copy()
    # If expected columns are missing, try to salvage by reloading without header
    if "Label" not in df.columns:
        try:
            tmp = pd.read_csv(HISTORY_CSV, header=None)
            if tmp.shape[1] >= 5:
                cols = ["Email", "Label", "Sentiment", "Confidence", "Date"]
                # add extra column names if file has more columns than expected
                if tmp.shape[1] > 5:
                    cols += [f"extra_{i}" for i in range(tmp.shape[1]-5)]
                tmp.columns = cols
                df = tmp
            else:
                st.error("Les colonnes attendues sont manquantes dans le fichier d'historique. Réanalyser un email pour régénérer l'historique.")
                st.stop()
        except Exception as e:
            st.error(f"Erreur lors de la tentative de correction de l'historique : {e}")
            st.stop()

    # ensure Date column is datetime (only if Date column exists)
    if "Date" in df.columns:
        if df['Date'].dtype == object:
            try:
                df['Date'] = pd.to_datetime(df['Date'])
            except Exception:
                pass
    total = len(df)
    counts = df['Label'].value_counts().to_dict()
    spam_count = counts.get('SPAM', counts.get('spam', counts.get('Spam',0)))
    ham_count = counts.get('HAM', counts.get('ham', counts.get('Ham',0)))
    promo_count = counts.get('PROMOTION', counts.get('promotion', counts.get('Promotion',0)))
    # percentages
    pct_spam = round(spam_count/total*100,2) if total else 0
    pct_ham = round(ham_count/total*100,2) if total else 0
    pct_promo = round(promo_count/total*100,2) if total else 0
    # sentiment avg
    df['sent_score'] = df['Sentiment'].map(lambda s: sentiment_map.get(str(s).lower(),0))
    avg_sent = round(df['sent_score'].mean(),3)
    # confidence avg
    df['conf_num'] = df['Confidence'].astype(str).str.replace('%','').astype(float).fillna(0)
    avg_conf = round(df['conf_num'].mean(),2)
    # time series: group by date (only if Date column exists)
    ts = None
    if "Date" in df.columns:
        try:
            ts = df.set_index('Date').resample('D').size()
        except Exception:
            try:
                df['Date_only'] = pd.to_datetime(df['Date']).dt.date
                ts = df.groupby('Date_only').size()
            except Exception:
                ts = None
else:
    rows = history
    total = len(rows)
    spam_count = ham_count = promo_count = 0
    sent_scores = []
    confs = []
    dates = {}
    for r in rows:
        lab = str(r.get('Label','')).lower()
        if lab == 'spam': spam_count += 1
        elif lab == 'ham': ham_count += 1
        elif 'promo' in lab or lab == 'promotion': promo_count += 1
        sent_scores.append(sentiment_map.get(str(r.get('Sentiment','')).lower(),0))
        confs.append(parse_conf(r.get('Confidence',0)))
        # dates
        dt = r.get('Date')
        try:
            d = datetime.fromisoformat(dt).date()
        except Exception:
            try:
                d = datetime.strptime(dt, "%Y-%m-%d %H:%M:%S").date()
            except Exception:
                d = None
        if d:
            dates[d] = dates.get(d,0)+1
    pct_spam = round(spam_count/total*100,2) if total else 0
    pct_ham = round(ham_count/total*100,2) if total else 0
    pct_promo = round(promo_count/total*100,2) if total else 0
    avg_sent = round(sum(sent_scores)/len(sent_scores),3) if sent_scores else 0
    avg_conf = round(sum(confs)/len(confs),2) if confs else 0
    ts = None
    if dates:
        # convert to sorted list for chart
        import pandas as _pd
        ts = _pd.Series(list(dates.values()), index=list(dates.keys())).sort_index()

# Display metrics
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    st.markdown("""
    <div class='metric-card'>
    <h3>Total d'emails analysés</h3>
    <h1>""" + str(total) + """</h1>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.metric(label="% Spam", value=f"{pct_spam}%", delta=f"{spam_count} emails")
    st.metric(label="% Ham", value=f"{pct_ham}%", delta=f"{ham_count} emails")

with col3:
    st.metric(label="% Promotion", value=f"{pct_promo}%", delta=f"{promo_count} emails")
    st.metric(label="Confiance moyenne", value=f"{avg_conf}%")

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

# Show sentiment average (map back to label)
st.markdown(f"**Moyenne du sentiment (score) :** {avg_sent}  —  (positive=1, neutral=0, negative=-1)")

# Charts
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Distribution des catégories")
    try:
        if pd is not None and isinstance(history, pd.DataFrame):
            # use processed df (which may have been repaired) for charts
            counts_series = df['Label'].value_counts()
            st.bar_chart(counts_series)
        else:
            import pandas as _pd
            counts = { 'spam': spam_count, 'ham': ham_count, 'promotion': promo_count }
            st.bar_chart(_pd.Series(counts))
    except Exception as e:
        st.write("Impossible d'afficher le graphique :", e)

with chart_col2:
    st.subheader("Évolution des prédictions")
    try:
        if ts is not None:
            st.line_chart(ts)
        else:
            st.info("Pas assez de données temporelles pour afficher une évolution.")
    except Exception as e:
        st.write("Impossible d'afficher l'évolution :", e)

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
st.write("Dernières entrées :")
try:
    if pd is not None and isinstance(history, pd.DataFrame):
        # show from the repaired/processed df when available
        try:
            st.dataframe(df.sort_values(by='Date', ascending=False).head(20))
        except Exception:
            st.dataframe(df.head(20))
    else:
        import pandas as _pd
        st.dataframe(_pd.DataFrame(history).head(20))
except Exception as e:
    st.write(history)
