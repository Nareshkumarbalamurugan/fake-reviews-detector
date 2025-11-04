from flask import Flask, request, jsonify
import joblib
import re
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import nltk
from flask_cors import CORS
import numpy as np
from scipy.sparse import hstack
import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification

nltk.download('stopwords')
nltk.download('wordnet')

app = Flask(__name__)
CORS(app)

# Model paths
RF_MODEL_PATH = 'D:/fake-reviews-detector/models/fake_review_rf.pkl'
RF_VECTORIZER_PATH = 'D:/fake-reviews-detector/models/tfidf_vectorizer.pkl'
LR_MODEL_PATH = 'D:/fake-reviews-detector/distill_bert_and_logistic/trained_models/fake_review_lr.pkl'
LR_VECTORIZER_PATH = 'D:/fake-reviews-detector/distill_bert_and_logistic/trained_models/tfidf_vectorizer_lr.pkl'
BERT_MODEL_PATH = 'D:/fake-reviews-detector/distill_bert_and_logistic/trained_models/distilbert_fake_review'

# Load all models
print("Loading Random Forest...")
rf_model = joblib.load(RF_MODEL_PATH)
rf_vectorizer = joblib.load(RF_VECTORIZER_PATH)

print("Loading Logistic Regression...")
lr_model = joblib.load(LR_MODEL_PATH)
lr_vectorizer = joblib.load(LR_VECTORIZER_PATH)

print("Loading DistilBERT...")
bert_tokenizer = DistilBertTokenizer.from_pretrained(BERT_MODEL_PATH)
bert_model = DistilBertForSequenceClassification.from_pretrained(BERT_MODEL_PATH)
bert_device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
bert_model.to(bert_device)
bert_model.eval()

print("All models loaded successfully!")

# Model metadata for UI
MODEL_METRICS = {
    'random_forest': {
        'name': 'Random Forest',
        'accuracy': 0.89,  # Update with actual metrics
        'f1_score': 0.88,
        'inference_speed': 'Fast',
        'description': 'Ensemble learning model, good balance of speed and accuracy'
    },
    'logistic_regression': {
        'name': 'Logistic Regression',
        'accuracy': 0.9721,
        'f1_score': 0.9717,
        'inference_speed': 'Very Fast',
        'description': 'Linear model, fastest inference, trained on 500k samples'
    },
    'distilbert': {
        'name': 'DistilBERT',
        'accuracy': 0.95,  # Update with actual metrics from training
        'f1_score': 0.94,
        'inference_speed': 'Moderate',
        'description': 'Transformer-based deep learning model, highest accuracy'
    }
}

# Text preprocessing (same as training)
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|[^a-zA-Z\s]", "", text)
    words = text.split()
    stop_words = set(stopwords.words("english"))
    lemmatizer = WordNetLemmatizer()
    words = [lemmatizer.lemmatize(w) for w in words if w not in stop_words]
    return " ".join(words)

def predict_rf(review, review_length, has_image, verified, helpful, overall):
    """Random Forest prediction"""
    text_clean = clean_text(review)
    vector = rf_vectorizer.transform([text_clean])
    additional = np.array([[review_length, has_image, verified, helpful, overall]])
    X = hstack([vector, additional])
    pred = rf_model.predict(X)[0]
    proba = rf_model.predict_proba(X)[0]
    return pred, proba

def predict_lr(review, review_length, has_image, verified, helpful, overall):
    """Logistic Regression prediction"""
    text_clean = clean_text(review)
    vector = lr_vectorizer.transform([text_clean])
    additional = np.array([[review_length, has_image, verified, helpful, overall]])
    X = hstack([vector, additional])
    pred = lr_model.predict(X)[0]
    proba = lr_model.predict_proba(X)[0]
    return pred, proba

def predict_bert(review):
    """DistilBERT prediction"""
    inputs = bert_tokenizer(review, return_tensors='pt', truncation=True, padding=True, max_length=128)
    inputs = {k: v.to(bert_device) for k, v in inputs.items()}
    with torch.no_grad():
        outputs = bert_model(**inputs)
        logits = outputs.logits
        probs = torch.nn.functional.softmax(logits, dim=-1)
        pred = torch.argmax(probs, dim=-1).item()
        proba = probs[0].cpu().numpy()
    return pred, proba

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    review = data.get('review', '')
    review_length = data.get('review_length', len(str(review).split()))
    has_image = int(data.get('has_image', False))
    verified = int(data.get('verified', False))
    helpful = float(data.get('helpful', 0))
    overall = float(data.get('overall', 0))
    model_type = data.get('model', 'logistic_regression')  # Default to best model
    
    # Select model based on request
    if model_type == 'random_forest':
        pred, proba = predict_rf(review, review_length, has_image, verified, helpful, overall)
    elif model_type == 'logistic_regression':
        pred, proba = predict_lr(review, review_length, has_image, verified, helpful, overall)
    elif model_type == 'distilbert':
        pred, proba = predict_bert(review)
    else:
        return jsonify({'error': f'Unknown model: {model_type}'}), 400
    
    # Format response
    result = "Genuine" if int(pred) == 1 else "Fake"
    prob_map = {"Fake": float(proba[0]), "Genuine": float(proba[1])}
    prob = float(proba[int(pred)])
    
    resp = {
        'prediction': result,
        'probability': prob,
        'probabilities': prob_map,
        'model_used': model_type
    }
    return jsonify(resp)

@app.route('/models', methods=['GET'])
def get_models():
    """Return available models and their metrics"""
    return jsonify(MODEL_METRICS)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
