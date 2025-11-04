import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
import joblib
import numpy as np
from scipy.sparse import hstack
from tqdm import tqdm

# Paths
INPUT_CSV = 'D:/fake-reviews-detector/data/fashion_reviews_preprocessed.csv'
MODEL_PATH = 'D:/fake-reviews-detector/models/fake_review_rf.pkl'
VECTORIZER_PATH = 'D:/fake-reviews-detector/models/tfidf_vectorizer.pkl'

# 1. Load preprocessed data
df = pd.read_csv(INPUT_CSV)
print(f"Total samples for training: {len(df)}")
print(f"Label distribution:\n{df['label'].value_counts()}")

# 2. Remove rows with missing or empty cleaned_text
df = df[df['cleaned_text'].notnull() & (df['cleaned_text'].str.strip() != '')]

# 3. Prepare features and labels
X_text = df['cleaned_text']
y = df['label'].map({'Fake': 0, 'Genuine': 1})

# 4. TF-IDF Vectorization
tfidf = TfidfVectorizer(max_features=5000)
print("Fitting TF-IDF vectorizer...")
X_tfidf = tfidf.fit_transform(tqdm(X_text, desc="TF-IDF Vectorizing"))

# 5. Add additional features
# Fill missing values and convert types
X_additional = pd.DataFrame({
    'review_length': df['review_length'].fillna(0).astype(float),
    'has_image': df['has_image'].fillna(False).astype(int),
    'verified': df['verified'].fillna(False).astype(int),
    'helpful': df['helpful'].fillna(0).astype(float),
    'overall': df['overall'].fillna(0).astype(float)
})

# Combine TF-IDF and additional features
X = hstack([X_tfidf, X_additional.values])

# 6. Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, stratify=y, random_state=42)
print(f"Train set size: {X_train.shape[0]}")
print(f"Test set size: {X_test.shape[0]}")
print(f"Train label distribution:\n{pd.Series(y_train).value_counts()}")
print(f"Test label distribution:\n{pd.Series(y_test).value_counts()}")

# 7. Model training
print("Training Random Forest...")
model = RandomForestClassifier(n_estimators=150, random_state=42, verbose=1)
model.fit(X_train, y_train)

# 8. Evaluation
y_pred = model.predict(X_test)
print(classification_report(y_test, y_pred))

# 9. Save model and vectorizer
joblib.dump(model, MODEL_PATH)
joblib.dump(tfidf, VECTORIZER_PATH)
print(f"Model saved to {MODEL_PATH}")
print(f"Vectorizer saved to {VECTORIZER_PATH}")
