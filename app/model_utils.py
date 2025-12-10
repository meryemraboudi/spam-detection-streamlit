import os
import joblib
import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (confusion_matrix, roc_curve, auc, classification_report)
from datetime import datetime


MODEL_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "model"))


def _ensure_model_dir():
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR, exist_ok=True)


def load_or_train_model(force_retrain: bool = False):
    """Load model and tfidf from disk if available, else train a simple pipeline on local dataset if present.
    Returns (pipeline, vectorizer) where pipeline accepts raw text.
    """
    _ensure_model_dir()
    tfidf_path = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")
    model_path = os.path.join(MODEL_DIR, "best_model.pkl")

    if not force_retrain and os.path.exists(tfidf_path) and os.path.exists(model_path):
        try:
            tfidf = joblib.load(tfidf_path)
            model = joblib.load(model_path)
            return model, tfidf
        except Exception:
            pass

    # Try to train if dataset available
    ds_path = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "dataset", "email_dataset_final_6000.csv"))
    if os.path.exists(ds_path):
        try:
            df = pd.read_csv(ds_path)
            # find text and label columns
            text_col = None
            label_col = None
            for c in df.columns:
                if c.lower() in ["text", "email", "content", "message", "body"]:
                    text_col = c
                if c.lower() in ["label", "target", "class"]:
                    label_col = c
            if text_col is None or label_col is None:
                # fallback heuristics
                text_col = df.columns[0]
                label_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]

            X = df[text_col].astype(str).fillna("")
            y = df[label_col].astype(str).fillna("")

            tfidf = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
            X_vec = tfidf.fit_transform(X)
            model = LogisticRegression(max_iter=1000)
            model.fit(X_vec, y)

            joblib.dump(tfidf, tfidf_path)
            joblib.dump(model, model_path)
            return model, tfidf
        except Exception:
            pass

    # Last resort: create a minimal pipeline with no training
    tfidf = TfidfVectorizer(max_features=5000)
    model = LogisticRegression(max_iter=1000)
    # Fit on tiny fake data so predict_proba exists
    X_fake = ["hello world", "buy now offer", "meeting schedule"]
    y_fake = ["ham", "promotion", "ham"]
    X_vec = tfidf.fit_transform(X_fake)
    model.fit(X_vec, y_fake)
    joblib.dump(tfidf, tfidf_path)
    joblib.dump(model, model_path)
    return model, tfidf


def predict_text(text: str):
    model, tfidf = load_or_train_model()
    vec = tfidf.transform([text])
    label = model.predict(vec)[0]
    proba = None
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(vec)[0]
        confidence = float(np.max(proba)) * 100.0
    else:
        confidence = None

    # sentiment: try to use VADER if available, otherwise fallback to simple keyword heuristic
    sentiment = "neutral"
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        analyzer = SentimentIntensityAnalyzer()
        s = analyzer.polarity_scores(text)
        if s["compound"] >= 0.05:
            sentiment = "positive"
        elif s["compound"] <= -0.05:
            sentiment = "negative"
        else:
            sentiment = "neutral"
    except Exception:
        # fallback simple heuristic
        positive_words = ["good", "great", "excellent", "happy", "pleasure", "love", "enjoy", "satisfied", "thanks"]
        negative_words = ["bad", "angry", "sad", "terrible", "hate", "problem", "issue", "unsatisfied", "sorry"]
        t = text.lower()
        pos = sum(1 for w in positive_words if w in t)
        neg = sum(1 for w in negative_words if w in t)
        if pos > neg:
            sentiment = "positive"
        elif neg > pos:
            sentiment = "negative"
        else:
            sentiment = "neutral"

    return {"label": str(label), "confidence": round(confidence, 2) if confidence is not None else None, "sentiment": sentiment}
