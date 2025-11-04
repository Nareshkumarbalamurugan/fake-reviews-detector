import pandas as pd
import numpy as np
from tqdm import tqdm
import os

# Load CSV
INPUT_CSV = 'D:/fake-reviews-detector/data/fashion_reviews.csv'
OUTPUT_CSV = 'D:/fake-reviews-detector/data/fashion_reviews_cleaned.csv'
CHUNKSIZE = 100_000  # Adjust as needed for your memory

# 4. Keep relevant columns, including new features
cols = ['reviewText', 'overall', 'verified', 'helpful', 'reviewTime', 'review_length', 'has_image']

def label_review(row):
    text = row['reviewText']
    length = row['review_length'] if 'review_length' in row else len(str(text).split())
    helpful_votes = row['helpful'] if not pd.isnull(row['helpful']) else 0
    verified = row['verified'] if not pd.isnull(row['verified']) else False
    # For this dataset, helpful is a single int (not a list)
    if (not verified) and (helpful_votes == 0) and (length < 30):
        return 'Fake'
    elif verified and helpful_votes > 0 and length > 50:
        return 'Genuine'
    else:
        return 'Uncertain'

def process_chunks():
    total_written = 0
    label_counts = {'Fake': 0, 'Genuine': 0, 'Uncertain': 0}
    first_chunk = True
    with pd.read_csv(INPUT_CSV, chunksize=CHUNKSIZE) as reader:
        for chunk in tqdm(reader, desc="Processing chunks"):
            # Remove rows with missing or empty review text
            chunk = chunk[chunk['reviewText'].notnull() & (chunk['reviewText'].str.strip() != '')]
            # Remove duplicates within the chunk
            chunk = chunk.drop_duplicates(subset=['reviewText', 'overall', 'reviewTime'])
            # Keep relevant columns
            chunk = chunk[cols]
            # Label
            chunk['label'] = chunk.apply(label_review, axis=1)
            # Count labels
            for label in label_counts:
                label_counts[label] += (chunk['label'] == label).sum()
            # Drop 'Uncertain' for training
            chunk = chunk[chunk['label'] != 'Uncertain']
            # Write to CSV
            if first_chunk:
                chunk.to_csv(OUTPUT_CSV, index=False, mode='w')
                first_chunk = False
            else:
                chunk.to_csv(OUTPUT_CSV, index=False, mode='a', header=False)
            total_written += len(chunk)
    print(f"Label distribution before filtering:")
    print(label_counts)
    print(f"Total records written (excluding 'Uncertain'): {total_written}")
    print(f"Cleaned and labeled data saved to {OUTPUT_CSV}")

if __name__ == "__main__":
    process_chunks()
