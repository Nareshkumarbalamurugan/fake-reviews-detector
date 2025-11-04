import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score, f1_score
import joblib
import numpy as np
from scipy.sparse import hstack
from tqdm import tqdm
import time

# Paths
INPUT_CSV = 'D:/fake-reviews-detector/data/fashion_reviews_preprocessed.csv'
MODEL_PATH = 'D:/fake-reviews-detector/models/fake_review_lr.pkl'
VECTORIZER_PATH = 'D:/fake-reviews-detector/models/tfidf_vectorizer_lr.pkl'

print("="*60)
print("LOGISTIC REGRESSION TRAINING")
print("="*60)

# 1. Load preprocessed data
print("\n[1/8] Loading preprocessed data...")
start_time = time.time()
df = pd.read_csv(INPUT_CSV)
print(f"✓ Loaded {len(df):,} samples in {time.time()-start_time:.2f}s")
print(f"Label distribution:\n{df['label'].value_counts()}")

# 2. Remove rows with missing or empty cleaned_text
print("\n[2/8] Cleaning data...")
df = df[df['cleaned_text'].notnull() & (df['cleaned_text'].str.strip() != '')]
print(f"✓ {len(df):,} samples after cleaning")

# 3. Prepare features and labels
print("\n[3/8] Preparing features and labels...")
X_text = df['cleaned_text']
y = df['label'].map({'Fake': 0, 'Genuine': 1})
print(f"✓ Feature matrix prepared")

# 4. TF-IDF Vectorization
print("\n[4/8] Fitting TF-IDF vectorizer...")
start_time = time.time()
tfidf = TfidfVectorizer(max_features=5000)
X_tfidf = tfidf.fit_transform(tqdm(X_text, desc="TF-IDF Vectorizing"))
print(f"✓ TF-IDF completed in {time.time()-start_time:.2f}s")
print(f"  TF-IDF shape: {X_tfidf.shape}")

# 5. Add additional features
print("\n[5/8] Adding additional features...")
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
print(f"✓ Combined feature matrix shape: {X.shape}")

# 6. Train/test split
print("\n[6/8] Splitting train/test sets...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)
print(f"✓ Train set size: {X_train.shape[0]:,}")
print(f"✓ Test set size: {X_test.shape[0]:,}")
print(f"Train label distribution:\n{pd.Series(y_train).value_counts()}")
print(f"Test label distribution:\n{pd.Series(y_test).value_counts()}")

# 7. Model training
print("\n[7/8] Training Logistic Regression...")
print("  Parameters: C=1.0, max_iter=1000, solver='saga' (memory-efficient)")
start_time = time.time()
model = LogisticRegression(
    C=1.0,
    max_iter=1000,
    solver='saga',  # Memory-efficient solver for large datasets
    random_state=42,
    verbose=1,
    n_jobs=-1  # Use all CPU cores
)
model.fit(X_train, y_train)
training_time = time.time() - start_time
print(f"✓ Training completed in {training_time:.2f}s ({training_time/60:.2f} minutes)")

# 8. Evaluation
print("\n[8/8] Evaluating model...")
start_time = time.time()
y_pred = model.predict(X_test)
inference_time = time.time() - start_time

print("\n" + "="*60)
print("CLASSIFICATION REPORT")
print("="*60)
print(classification_report(y_test, y_pred, target_names=['Fake', 'Genuine']))

accuracy = accuracy_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred, average='weighted')

print("="*60)
print("SUMMARY METRICS")
print("="*60)
print(f"Accuracy: {accuracy:.4f}")
print(f"F1 Score (weighted): {f1:.4f}")
print(f"Training time: {training_time:.2f}s ({training_time/60:.2f} minutes)")
print(f"Inference time: {inference_time:.2f}s")
print(f"Inference speed: {len(y_test)/inference_time:.0f} samples/second")

# 9. Save model and vectorizer
print("\n[9/9] Saving model and vectorizer...")
joblib.dump(model, MODEL_PATH)
joblib.dump(tfidf, VECTORIZER_PATH)
print(f"✓ Model saved to {MODEL_PATH}")
print(f"✓ Vectorizer saved to {VECTORIZER_PATH}")

print("\n" + "="*60)
print("TRAINING COMPLETE!")
print("="*60)
