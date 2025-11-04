# Fake Reviews Detector 🔍

**AI-Powered Fake Review Detection System with Multi-Model Architecture**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3.2-green.svg)](https://flask.palletsprojects.com/)
[![Accuracy](https://img.shields.io/badge/Accuracy-97.21%25-brightgreen.svg)](docs/MODEL_COMPARISON_CHARTS.md)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **TL;DR:** A machine learning system that detects fake reviews with 97.21% accuracy using **Logistic Regression** (recommended), DistilBERT, and Random Forest models. Includes REST API, web dashboard, and Chrome extension.

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the API (loads all 3 models)
python app/model_api.py

# 3. Test prediction
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"review":"Great product!", "model":"logistic_regression"}'

# 4. Launch web dashboard (optional)
streamlit run app/streamlit_app.py
```

**Access:**
- API: http://localhost:5000
- Dashboard: http://localhost:8501

---

## ✨ Features

### 🤖 Three ML Models Available
- **Logistic Regression** ⭐ (Recommended) - 97.21% accuracy, fastest inference
- **DistilBERT** - Transformer-based deep learning, 95% accuracy
- **Random Forest** - Baseline ensemble model, 89% accuracy

### 🎯 Multiple User Interfaces
- **REST API** (Flask) - Programmatic access for integrations
- **Web Dashboard** (Streamlit) - Interactive testing with model comparison
- **Chrome Extension** - Real-time review checking on Amazon pages

### ⚡ High Performance
- **3,194 samples/sec** inference speed (Logistic Regression)
- **<100ms latency** for API responses
- **Sub-second** real-time predictions

### 💰 Cost-Effective
- **$0.85 per million predictions** (79x cheaper than DistilBERT)
- No GPU required for production deployment
- Runs on any device (cloud, edge, mobile)

---

## 📊 Model Performance Comparison

| Model | Accuracy | F1 Score | Speed (samples/sec) | Size | Cost/Million |
|-------|----------|----------|---------------------|------|--------------|
| **Logistic Regression** ⭐ | **97.21%** | **97.17%** | **3,194** | 20 MB | **$0.85** |
| DistilBERT | 95.0% | 94.0% | 150 | 268 MB | $67.68 |
| Random Forest | 89.0% | 88.0% | 500 | 516 MB | $10.67 |

📈 **[View Detailed Comparison Charts](docs/MODEL_COMPARISON_CHARTS.md)**

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────┐
│         User Interfaces (Choose Your Preference)    │
├───────────────┬─────────────────┬───────────────────┤
│ Chrome Ext    │ Streamlit UI    │  Direct API      │
│ (popup.js)    │ (web dashboard) │  (REST calls)    │
└───────┬───────┴────────┬────────┴───────┬──────────┘
        └────────────────┼────────────────┘
                         │
                  ┌──────▼──────┐
                  │  Flask API  │
                  │ (model_api) │
                  └──────┬──────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
    ┌────▼───┐     ┌────▼────┐    ┌────▼────┐
    │ Random │     │Logistic │    │DistilBERT│
    │ Forest │     │   Reg   │    │  (BERT) │
    └────────┘     └─────────┘    └─────────┘
```

---

## 📖 Overview

### What This Project Does
Detects fake reviews on e-commerce platforms (primarily Amazon) using machine learning models that analyze review text and metadata (verified purchase, helpful votes, star rating, etc.)

### Key Components
- **Models:** Three trained ML models (Logistic Regression recommended for production)
- **API:** Flask REST API (`app/model_api.py`) with `/predict` and `/models` endpoints
- **Frontends:**
  - **Streamlit UI:** `app/streamlit_app.py` - Interactive dashboard with model comparison
  - **Chrome Extension:** `chrome_ext/` - Auto-scans Amazon reviews, adds badges
  
### Training Details
- **Dataset:** 500,000 Amazon fashion reviews (sampled from 5.5M)
- **Training Platform:** Google Colab Free (with T4 GPU for DistilBERT)
- **Test Accuracy:** 97.21% on 125,000 held-out samples
- **Features:** TF-IDF text vectors + metadata (review_length, has_image, verified, helpful, overall)

## Files / Artifacts
- Models and vectorizer (joblib dumps):
  - `models/fake_review_rf.pkl`
  - `models/tfidf_vectorizer.pkl`
- API and apps:
  - `app/model_api.py` — Flask prediction API (loads artifacts, preprocesses text, stacks features)
  - `app/streamlit_app.py` — Streamlit interface which calls the API
  - `chrome_ext/` — Chrome extension that scrapes review elements and calls the API
- Training and preprocessing scripts:
  - `scripts/train_model.py` — TF-IDF + RandomForest training pipeline
  - `scripts/preprocess_text.py` — applies text cleaning and produces `cleaned_text`
  - `scripts/clean_and_label_data.py` — rules to label reviews as `Fake`/`Genuine`/`Uncertain`
- Data:
  - `data/fashion_reviews.csv` (raw)
  - `data/fashion_reviews_cleaned.csv` (cleaned + labeled)
  - `data/fashion_reviews_preprocessed.csv` (cleaned_text + features)

## Preprocessing (text)
The same preprocessing is used in training and in the API:
1. Lowercase
2. Remove URLs and non-alphabetic characters (`re.sub(r"http\\S+|[^a-zA-Z\\s]", "", text)`).
3. Tokenize with simple `split()`
4. Remove NLTK English stopwords
5. Lemmatize with `WordNetLemmatizer`
6. Re-join tokens into the cleaned string

Note: NLTK resources (`stopwords`, `wordnet`) are downloaded at runtime in the scripts. Consider pre-downloading or bundling for offline runs.

## Feature vector construction
- `vector = tfidf.transform([cleaned_text])`  — sparse matrix (1 x n_tfidf_features)
- `additional = np.array([[review_length, has_image, verified, helpful, overall]])` — dense 1x5
- Final `X = hstack([vector, additional])` and fed to the RandomForest model.

Feature order (must match training):
1. TF-IDF features
2. `review_length`
3. `has_image` (0/1)
4. `verified` (0/1)
5. `helpful` (float)
6. `overall` (float)

## API contract
- Endpoint: `POST /predict` (default host: `0.0.0.0:5000` in `app/model_api.py`)
- Request JSON body (example):
```json
{
  "review": "The product is great...",
  "review_length": 12,
  "has_image": 0,
  "verified": 1,
  "helpful": 2,
  "overall": 5.0
}
```
- Response JSON:
```json
{ "prediction": "Genuine" }
```
- Defaults (if absent): `review_length` defaults to token count, `has_image`/`verified` coerced to int, `helpful`/`overall` default to `0.0`.

## How to run locally (PowerShell)
Start the Flask API:
```powershell
python .\app\model_api.py
```
Start the Streamlit app:
```powershell
streamlit run .\app\streamlit_app.py
```
Test the API with PowerShell `Invoke-RestMethod`:
```powershell
$payload = @{
  review = "Great product, arrived on time, works well"
  review_length = 7
  has_image = 0
  verified = 1
  helpful = 2
  overall = 5.0
} | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:5000/predict -Method POST -Body $payload -ContentType 'application/json'
```

## Training notes
- Training script: `scripts/train_model.py`
- Vectorizer: `TfidfVectorizer(max_features=5000)`
- Model: `RandomForestClassifier(n_estimators=150, random_state=42)`
- Training uses `scipy.sparse.hstack` to combine TF-IDF and additional features.
- Labels for training come from `scripts/clean_and_label_data.py` heuristics (see below).

## Labeling heuristics used in `clean_and_label_data.py`
- If (not verified) AND (helpful == 0) AND (review_length < 30) => `Fake`
- If (verified) AND (helpful > 0) AND (review_length > 50) => `Genuine`
- Else => `Uncertain` (these are excluded from training)

These are simple heuristics and introduce label noise; consider replacing with manually labeled data for better models.

## Known gotchas
- If the extension or popup sends only review text, predictions will be unreliable — all 5 additional features are expected by the model.
- DOM selectors in `chrome_ext/content.js` use `data-hook` attributes; page structure changes can break extraction.
- NLTK downloads on first run can fail in restricted environments.
- If you re-train, always re-save and deploy the corresponding vectorizer and model artifacts.

## Suggested next steps
- Add input validation to `app/model_api.py` (return 400 on bad payloads).
- Add tests: a small end-to-end test that calls `/predict` with a known input and asserts valid response.
- Add model metadata/versioning when saving artifacts.
- Replace heuristic labeling with a small human-labeled validation set.
- Optionally bundle NLTK data or switch to a tokenizer that doesn't require downloads.

---
If you want, I can also add a small `tests/test_api.py` unit test and update `README.md` with CI run instructions. Which would you like next?
