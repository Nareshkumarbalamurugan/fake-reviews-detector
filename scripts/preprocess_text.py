import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from tqdm import tqdm

# Download NLTK resources if not already present
nltk.download('stopwords')
nltk.download('wordnet')

INPUT_CSV = 'D:/fake-reviews-detector/data/fashion_reviews_cleaned.csv'
OUTPUT_CSV = 'D:/fake-reviews-detector/data/fashion_reviews_preprocessed.csv'

# 1. Load cleaned data
df = pd.read_csv(INPUT_CSV)
print(f"Loaded {len(df)} records from {INPUT_CSV}")

# 2. Text preprocessing
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|[^a-zA-Z\s]", "", text)
    words = text.split()
    stop_words = set(stopwords.words("english"))
    lemmatizer = WordNetLemmatizer()
    words = [lemmatizer.lemmatize(w) for w in words if w not in stop_words]
    return " ".join(words)

tqdm.pandas(desc="Preprocessing text")
df['cleaned_text'] = df['reviewText'].progress_apply(clean_text)
print(f"Processed {len(df)} records for text cleaning.")

# 3. Save preprocessed data, keeping new features
to_keep = ['reviewText', 'overall', 'verified', 'helpful', 'reviewTime', 'review_length', 'has_image', 'label', 'cleaned_text']
df[to_keep].to_csv(OUTPUT_CSV, index=False)
print(f"Preprocessed data saved to {OUTPUT_CSV}")

