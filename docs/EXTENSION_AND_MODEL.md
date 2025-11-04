EXTENSION AND MODEL DOCUMENTATION

Overview
--------
This document describes the machine learning model used for fake review detection, the API contract exposed by the local Flask service, and how the Chrome extension is configured to extract review features, call the API, and display results. It is intended for developers and technical maintainers.

Contents
--------
- Model summary
- Data preprocessing and feature engineering
- Model artifacts and storage
- API specification (endpoints & payloads)
- Chrome extension architecture and mapping to API
- Extension settings and behavior
- Running locally (setup & commands)
- Troubleshooting and testing

1. Model summary
----------------
Model type: Random Forest Classifier (scikit-learn)

Problem: Binary classification — label reviews as Genuine or Fake.

Training data: Preprocessed product reviews derived from the provided dataset files in the `data/` directory. Labeling uses heuristics implemented in the training pipeline.

Model inputs: The model expects the following features combined into a single input vector:
- `review` (string): the raw review text; transformed using a TF-IDF vectorizer.
- `review_length` (int): length of the review in words or characters (as produced by the preprocessing pipeline).
- `has_image` (0 or 1): indicator whether the review contains images.
- `verified` (0 or 1): indicator whether the purchase was verified.
- `helpful` (numeric): helpful votes or ratio, stored as a numeric value.
- `overall` (numeric): rating (e.g., 1.0-5.0) given by the reviewer.

The TF-IDF features are horizontally stacked with the five numeric features to form the final feature vector consumed by the Random Forest model.

Model artifacts
---------------
The project includes two model artifacts saved with joblib:
- `models/tfidf_vectorizer.pkl` — a fitted scikit-learn `TfidfVectorizer` instance used to transform raw review text into TF-IDF features.
- `models/fake_review_rf.pkl` — the trained `RandomForestClassifier` model that expects the combined feature vector described above.

These artifacts are loaded by the Flask API at runtime.

2. Data preprocessing and feature engineering
---------------------------------------------
Preprocessing functions are located in `scripts/preprocess_text.py` and are reused by the API and Streamlit UI. Key steps include:
- Lowercasing and basic normalization.
- Tokenization and stopword removal (NLTK stopwords).
- Lemmatization using NLTK WordNet lemmatizer.
- Calculation of numeric features: `review_length`, `has_image`, `verified`, `helpful`, and `overall`.

Note: NLTK resources (stopwords, WordNet corpus) are downloaded at runtime if not present.

3. API specification
--------------------
The local Flask API is defined in `app/model_api.py` and exposes at least the following endpoint:

POST /predict
- Description: Accepts a single review payload, transforms inputs using the TF-IDF vectorizer and numeric feature arrangement, and returns model prediction and probability information.
- Content-Type: application/json
- Request JSON (keys and expected types):
  - `review`: string
  - `review_length`: integer
  - `has_image`: 0 or 1
  - `verified`: 0 or 1
  - `helpful`: number
  - `overall`: number

- Response JSON (example):
  - `prediction`: string — model's class label, either `Genuine` or `Fake`.
  - `probability`: number — the probability associated with the returned prediction (if `predict_proba` is available).
  - `probabilities`: object — label-to-probability map, e.g. `{ "Genuine": 0.28, "Fake": 0.72 }` when available.

Implementation notes:
- The API loads model artifacts with joblib and uses the same preprocessing pipeline as used for training.
- When `predict_proba` is supported by the model, the API includes both `probability` and `probabilities` in the response; otherwise it returns the single `prediction` value.

4. Chrome extension architecture
-------------------------------
Files of interest:
- `chrome_ext/content.js` — content script run on product pages; extracts review DOM nodes, constructs the feature payload for each review, sends a request to the API, and inserts badges into the page.
- `chrome_ext/popup.html` and `chrome_ext/popup.js` — extension popup UI that allows manual review testing, settings, and local testing of payloads against the API.
- `chrome_ext/manifest.json` — extension manifest declaring permissions and content script match patterns.

Feature extraction
- The content script extracts the following from each review DOM node:
  - `review` — textual content of the review.
  - `review_length` — measured length (e.g., number of words) used to gate predictions for very short reviews.
  - `has_image` — flag computed from review DOM (e.g., presence of an image element within the review node).
  - `verified` — presence of a verified-purchase indicator, historically extracted from attributes like `data-hook="avp-badge"` or similar site-specific markers.
  - `helpful` — helpful vote count or ratio when available.
  - `overall` — numeric rating associated with the review.

API calls and badge insertion
- For reviews that pass a minimum-length gate, the content script posts extracted payloads to `http://localhost:5000/predict` (local API); the popup UI also uses the same endpoint for manual queries.
- On receiving a response, the content script renders a small inline badge inserted into the review DOM containing numeric probabilities for `Legit` and `Fake`. The badge is updated (not appended repeatedly) to avoid duplicates.

Settings and display-only boost
- The popup UI persists these settings to `chrome.storage.sync`:
  - `confidence_threshold` — used in the popup test UI and content script gating.
  - `min_length` — minimum review length to skip predictions for very short reviews.
  - `legit_boost` — a display-only float added to the displayed Legit probability (for UX purposes only). This does not modify the model or API predictions; it only alters the displayed percentages in the extension.

5. Running locally
------------------
Prerequisites
- Python 3.8+ with required packages listed in `requirements.txt`.
- Chrome/Chromium browser to load the unpacked extension for development.

Install Python dependencies

```powershell
python -m venv .venv; .venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

Start the API and Streamlit UI (recommended helper)

The project includes a helper PowerShell script `run_local.ps1` that will start the Flask API and the Streamlit app for review and testing. You can run it from the project root:

```powershell
.\
un_local.ps1
```

Manually start the API

```powershell
# From project root
python .\app\model_api.py
```

Load the extension (developer mode)

1. Open `chrome://extensions` in Chrome.
2. Enable Developer Mode.
3. Click "Load unpacked" and choose the `chrome_ext` directory from the project root.
4. Open a product page and use the popup or allow the content script to run.

6. Troubleshooting
------------------
- Model returns mostly 'Fake' in the extension but not in Streamlit: ensure the extension is sending the same feature set used by Streamlit (the full JSON payload must include the five numeric features in addition to the review text). Short reviews and unverified/no-helpful votes bias the model toward Fake.
- API unreachable: confirm the Flask API is running at `http://localhost:5000` and port 5000 is available on the machine.
- Permission errors: check `manifest.json` for the required host permissions and content script match patterns.
- Storage settings not applied: check DevTools `Application -> Storage -> Extensions` to inspect `chrome.storage.sync` keys like `confidence_threshold`, `min_length`, and `legit_boost`.

7. Testing and validation
-------------------------
- Use the popup UI to craft a payload with manual feature values and POST to `/predict` to inspect returned probabilities.
- The content script exposes a helper `window.__arc_extract()` that returns the extracted features for all reviews on the page — use this to validate extraction correctness.
- For automated smoke tests, send a POST request from PowerShell or curl with a JSON body matching the API contract; the API will return `probabilities` when available.

8. Next steps and recommendations
---------------------------------
- Re-train or calibrate the model if display-only boosts are insufficient; consider Platt scaling or isotonic regression to better calibrate probability outputs.
- Add site-specific extraction adapters to improve the accuracy of `verified`, `has_image`, and `helpful` features across different e-commerce sites.
- Add unit tests for content script extraction logic and end-to-end tests that mock the API for CI.

Document history
----------------
- 2025-09-21: Created documentation describing model, API, extension setup, and troubleshooting.

Contact
-------
For questions about model internals or to request retraining, contact the project maintainer listed in the repository metadata.
