# Spam Detection Streamlit App

This workspace contains a Streamlit multipage application for email spam detection.

Run the app (PowerShell):

```powershell
cd app
pip install -r ..\requirements.txt
streamlit run Accueil.py
```

Features:
- Simple login (no DB) — credentials: `admin` / `1234`
- Multipage: Accueil, Analyse d'Email, Statistiques, Dashboard, À propos
- History of predictions saved to `app/prediction_history.csv`
- Model auto-loads if saved in `model/` (files `tfidf_vectorizer.pkl` and `best_model.pkl`), otherwise it will try to train a simple model on `dataset/email_dataset_final_6000.csv`.

Notes:
- SHAP can be slow and memory-consuming; examples of SHAP text interpretation are included on the `Accueil` page. If SHAP is available in your environment you can still compute and visualize explanations via `model_utils.explain_text`.
- Theme toggle is a simple UI helper; Streamlit native theming works via `~/.streamlit/config.toml` as well.
