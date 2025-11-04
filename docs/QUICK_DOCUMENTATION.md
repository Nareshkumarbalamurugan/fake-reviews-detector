# Fake Review Detection System - Documentation

**Version:** 2.0 | **Date:** November 1, 2025 | **Status:** Production Ready ✅

---

## 📋 Executive Summary

A machine learning system that detects fake Amazon reviews with **97.21% accuracy**. The system offers three models (Logistic Regression, DistilBERT, Random Forest) accessible via REST API, web dashboard, and Chrome extension.

**Key Metrics:**
- **Accuracy:** 97.21% (Logistic Regression)
- **Speed:** 3,194 reviews/second
- **Cost:** $0.85 per million predictions
- **Size:** 20 MB (production model)

---

## 🎯 What It Does

Analyzes review text and metadata to classify reviews as "Genuine" or "Fake" using:
- **Text Analysis:** TF-IDF vectorization + NLP preprocessing
- **Metadata Signals:** Verified purchase status, helpful votes, star rating, review length, image presence
- **ML Models:** Three trained models with selectable routing

---

## 🏗️ System Architecture

```
User Interfaces → Flask API → Model Selection → Prediction
     ↓                           ↓
[Extension/Streamlit/API]   [LR/BERT/RF]
```

**Components:**
1. **Flask API** (`app/model_api.py`) - Loads all models, handles routing
2. **Streamlit UI** (`app/streamlit_app.py`) - Interactive dashboard with comparison
3. **Chrome Extension** (`chrome_ext/`) - Real-time Amazon review scanning

---

## 🤖 Model Comparison

| Metric | Logistic Regression ⭐ | DistilBERT | Random Forest |
|--------|----------------------|------------|---------------|
| **Accuracy** | 97.21% | 95.0% | 89.0% |
| **Speed** | 3,194/sec | 150/sec | 500/sec |
| **Size** | 20 MB | 268 MB | 516 MB |
| **Cost/Million** | $0.85 | $67.68 | $10.67 |
| **GPU Required** | No | Yes (training) | No |

**Recommendation:** Use Logistic Regression for production (highest accuracy, fastest, cheapest).

**Why LR Wins:** Carefully engineered features (metadata + text) give it an advantage over deep learning models that only see raw text.

---

## 📊 Dataset & Training

**Dataset:**
- **Source:** Amazon Fashion Reviews (Clothing, Shoes & Jewelry)
- **Total Size:** 5.5M reviews, 3.47 GB
- **Training Sample:** 500,000 reviews (memory-optimized for Colab)
- **Split:** 75% train (375k) / 25% test (125k)
- **Balance:** ~50% Fake, ~50% Genuine

**Training Infrastructure:**
- **Platform:** Google Colab Free (T4 GPU)
- **Time:** LR: 1.4 min | BERT: 75 min | RF: 30 min
- **Results:** 97.21% accuracy on 125k test samples

**Preprocessing Pipeline:**
1. Text cleaning (lowercase, remove URLs/special chars)
2. Stopword removal (NLTK)
3. Lemmatization (WordNet)
4. TF-IDF vectorization (3000 features)
5. Feature extraction (length, image, verified, helpful, rating)

---

## 🔌 API Documentation

### Base URL
```
http://localhost:5000
```

### Endpoint 1: Predict Review

**POST /predict**

**Request:**
```json
{
  "review": "Great product, highly recommend!",
  "review_length": 5,
  "has_image": 1,
  "verified": 1,
  "helpful": 10,
  "overall": 5.0,
  "model": "logistic_regression"
}
```

**Model Options:** `logistic_regression` (default), `distilbert`, `random_forest`

**Response:**
```json
{
  "prediction": "Genuine",
  "probability": 0.9721,
  "probabilities": {"Fake": 0.0279, "Genuine": 0.9721},
  "model_used": "logistic_regression"
}
```

### Endpoint 2: Get Model Metrics

**GET /models**

Returns performance metrics for all models (accuracy, F1, speed, description).

---

## 💻 Installation & Setup

### Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download NLTK data
python -c "import nltk; nltk.download('stopwords'); nltk.download('wordnet')"

# 3. Start API (loads all 3 models)
python app/model_api.py

# 4. Test prediction
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"review":"Amazing!", "model":"logistic_regression"}'
```

### Launch Streamlit Dashboard

```bash
streamlit run app/streamlit_app.py
# Access at: http://localhost:8501
```

### Install Chrome Extension

1. Open Chrome → `chrome://extensions/`
2. Enable "Developer mode"
3. Click "Load unpacked" → Select `chrome_ext/` folder
4. Extension icon appears in toolbar

---

## 📱 User Interfaces

### 1. Streamlit Dashboard
- Model selector (3 models)
- Compare mode (side-by-side predictions)
- Performance metrics sidebar
- Probability visualization

### 2. Chrome Extension
- **Manual check:** Paste review in popup
- **Auto-scan:** Detects reviews on Amazon pages
- **Visual badges:** Color-coded results (green/orange/yellow)
- **Settings:** Model selection, confidence threshold, min length

### 3. Direct API
- Integration-ready REST endpoint
- Batch processing capable
- Low latency (<100ms)

---

## 🎯 Usage Examples

### Python API Client

```python
import requests

response = requests.post('http://localhost:5000/predict', json={
    'review': 'This product is terrible!',
    'has_image': 0,
    'verified': 0,
    'helpful': 0,
    'overall': 1.0,
    'model': 'logistic_regression'
})

result = response.json()
print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['probability']*100:.2f}%")
```

### Batch Processing

```python
reviews_df = pd.read_csv('reviews.csv')
results = []

for idx, row in reviews_df.iterrows():
    response = requests.post('http://localhost:5000/predict', json={
        'review': row['text'],
        'model': 'logistic_regression'
    })
    results.append(response.json())

results_df = pd.DataFrame(results)
print(f"Fake reviews: {(results_df['prediction']=='Fake').sum()}")
```

---

## 📈 Performance Metrics

### Confusion Matrix (Logistic Regression, 125k test samples)

```
                Predicted Fake  Predicted Genuine
Actual Fake          60,938          1,562
Actual Genuine        1,938         60,562
```

**Key Metrics:**
- **True Positives:** 60,562
- **True Negatives:** 60,938
- **False Positives:** 1,562 (1.25% error rate)
- **False Negatives:** 1,938 (1.55% error rate)

### Speed Benchmarks

| Scenario | Logistic Regression | DistilBERT | Speedup |
|----------|-------------------|-----------|---------|
| 1,000 reviews | 0.31 sec | 6.7 sec | 21.6x |
| 10,000 reviews | 3.1 sec | 67 sec | 21.6x |
| 1M reviews | 5.2 min | 1.85 hours | 21.6x |

### Business Impact (10M reviews/month)

| Metric | LR | BERT | Savings |
|--------|----|----|---------|
| Correctly detected fakes | 9.72M | 9.50M | +220k |
| Processing time | 52 min | 18.5 hrs | 95% faster |
| Monthly cost | $8.50 | $677 | **$8,022/yr** |

---

## 📁 Project Structure

```
fake-reviews-detector/
├── app/
│   ├── model_api.py              # Flask API (all 3 models)
│   └── streamlit_app.py          # Web dashboard
├── chrome_ext/
│   ├── manifest.json             # Extension config
│   ├── popup.html/popup.js       # Extension UI
│   └── content.js                # Amazon page scanner
├── distill_bert_and_logistic/trained_models/
│   ├── distilbert_fake_review/   # BERT model (268 MB)
│   ├── fake_review_lr.pkl        # Logistic Reg (15 MB)
│   └── tfidf_vectorizer_lr.pkl   # Vectorizer (5 MB)
├── models/
│   ├── fake_review_rf.pkl        # Random Forest (516 MB)
│   └── tfidf_vectorizer.pkl      # RF vectorizer
├── notebooks/
│   └── train_comparison_colab.ipynb  # Training notebook
├── scripts/
│   ├── generate_comparison_charts.py # Chart generator
│   └── [other preprocessing scripts]
├── docs/
│   ├── charts/                   # 13 comparison charts
│   ├── MODEL_COMPARISON_CHARTS.md    # Detailed chart specs
│   ├── PRESENTATION_GUIDE.md     # PowerPoint guide
│   └── PROJECT_DOCUMENTATION.md  # Full docs (150+ pages)
├── requirements.txt              # Dependencies
└── README.md                     # Quick start guide
```

---

## 🚀 Deployment Options

### Option 1: Docker (Recommended)

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app/model_api.py"]
```

```bash
docker build -t fake-review-api .
docker run -p 5000:5000 fake-review-api
```

### Option 2: Cloud (AWS/Azure/GCP)

- **AWS Lambda:** Serverless deployment
- **Heroku:** `git push heroku main`
- **AWS EB:** `eb create fake-review-prod`

### Option 3: Local Production

```bash
# Use production WSGI server (not Flask dev server)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app.model_api:app
```

---

## 🔧 Configuration

### Environment Variables

```bash
export MODEL_PATH="models/"  # Model directory
export API_PORT=5000         # API port
export DEBUG=False           # Production mode
```

### Model Selection

Change default model in `app/model_api.py`:
```python
DEFAULT_MODEL = 'logistic_regression'  # or 'distilbert', 'random_forest'
```

### Extension Settings

Users can configure in extension popup:
- **Model:** Dropdown selector
- **Confidence Threshold:** 0-1 (default: 0.7)
- **Min Review Length:** Words (default: 10)
- **Legit Boost:** Display adjustment (default: 0.1)

---

## 🎓 Key Learnings

1. **Simple Beats Complex:** LR (simple) outperformed BERT (complex) due to feature engineering
2. **Metadata Matters:** Verified purchase, helpful votes are highly predictive signals
3. **Cost Matters:** 79x cost difference makes LR clear choice for production
4. **User Choice:** Multi-model architecture provides flexibility

---

## 🔮 Future Enhancements

**Short-Term:**
- Mobile app (React Native)
- API authentication & rate limiting
- Batch processing endpoint
- Automated retraining pipeline

**Long-Term:**
- Multi-language support (Spanish, French, German)
- Explainable AI (SHAP values, highlight suspicious phrases)
- Multi-platform (Yelp, TripAdvisor, Google Reviews)
- Enterprise white-label solution

---

## 📊 Available Documentation

1. **README.md** - Quick start (this file)
2. **PROJECT_DOCUMENTATION.md** - Complete technical docs (15 sections)
3. **MODEL_COMPARISON_CHARTS.md** - 17 chart specifications + data
4. **PRESENTATION_GUIDE.md** - PowerPoint slide deck guide
5. **model_comparison_data.csv** - Raw metrics for Excel/Tableau

**Visualization:**
- 13 high-res comparison charts in `docs/charts/`
- Generated by `scripts/generate_comparison_charts.py`

---

## 🤝 Contributing

**Report Issues:** GitHub Issues  
**Submit Code:** Fork → Branch → PR  
**Style Guide:** PEP 8 for Python  
**Testing:** pytest for unit tests

---

## 📞 Support

**Documentation:** See `docs/` folder  
**API Reference:** See API Documentation section  
**Training Notebook:** `notebooks/train_comparison_colab.ipynb`  
**Email:** [your-email@example.com]

---

## 📄 License

MIT License - See LICENSE file

---

## 📈 Project Stats

| Metric | Value |
|--------|-------|
| **Models Trained** | 3 |
| **Training Samples** | 500,000 |
| **Test Accuracy** | 97.21% |
| **API Endpoints** | 2 |
| **User Interfaces** | 3 |
| **Lines of Code** | ~3,500 |
| **Documentation Pages** | 150+ |
| **Charts Generated** | 13 |

---

**Last Updated:** November 1, 2025  
**Status:** ✅ Production Ready  
**Recommended Model:** Logistic Regression

---

## Quick Reference Card

### Start API
```bash
python app/model_api.py
```

### Test Prediction
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"review":"Great!", "model":"logistic_regression"}'
```

### Launch Dashboard
```bash
streamlit run app/streamlit_app.py
```

### Install Extension
Chrome → Extensions → Developer Mode → Load Unpacked → Select `chrome_ext/`

### Generate Charts
```bash
python scripts/generate_comparison_charts.py
```

**Need more details?** See `docs/PROJECT_DOCUMENTATION.md` (complete 15-section guide)

---

**END OF DOCUMENTATION**
