import json
import csv
import random
import os
from tqdm import tqdm

# CONFIG
INPUT_PATH = 'D:/fake-reviews-detector/data/Clothing_Shoes_and_Jewelry.jsonl'
OUTPUT_PATH = 'D:/fake-reviews-detector/data/fashion_reviews.csv'
SAMPLE_FRAC = 1.0  # 100% sample
REQUIRED_FIELDS = ['text', 'rating', 'verified_purchase', 'helpful_vote', 'timestamp', 'images']

# Map input fields to output fields
FIELD_MAP = {
    'reviewText': 'text',
    'overall': 'rating',
    'verified': 'verified_purchase',
    'helpful': 'helpful_vote',
    'reviewTime': 'timestamp',
    'review_length': 'text',  # calculated
    'has_image': 'images',    # calculated
}

OUTPUT_FIELDS = [
    'reviewText', 'overall', 'verified', 'helpful', 'reviewTime', 'review_length', 'has_image'
]

def parse_and_sample_jsonl(input_path, output_path, sample_frac=1.0, required_fields=None):
    # Count total lines for progress bar
    with open(input_path, 'r', encoding='utf-8') as f:
        total_lines = sum(1 for _ in f)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(input_path, 'r', encoding='utf-8') as infile, \
         open(output_path, 'w', newline='', encoding='utf-8') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        debug_count = 0
        written = 0
        for i, line in enumerate(tqdm(infile, total=total_lines, desc="Converting JSON to CSV")):
            if sample_frac < 1.0 and random.random() > sample_frac:
                continue
            try:
                obj = json.loads(line)
            except Exception as e:
                print(f"Skipping line {i+1} due to JSON error: {e}")
                continue
            if debug_count < 3:
                print(f"Sample JSON object #{debug_count+1}:")
                print(obj)
                print(f"Keys: {list(obj.keys())}\n")
                debug_count += 1
            review_text = obj.get('text', None)
            images = obj.get('images', [])
            filtered = {
                'reviewText': review_text,
                'overall': obj.get('rating', None),
                'verified': obj.get('verified_purchase', None),
                'helpful': obj.get('helpful_vote', None),
                'reviewTime': obj.get('timestamp', None),
                'review_length': len(str(review_text).split()) if review_text else 0,
                'has_image': bool(images) if images is not None else False
            }
            writer.writerow(filtered)
            written += 1
        print(f"Saved {written} records to {output_path}")

if __name__ == "__main__":
    parse_and_sample_jsonl(INPUT_PATH, OUTPUT_PATH, SAMPLE_FRAC, REQUIRED_FIELDS)
 