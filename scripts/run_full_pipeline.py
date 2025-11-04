import subprocess
import sys

scripts = [
    'scripts/convert_json_to_csv.py',
    'scripts/clean_and_label_data.py',
    'scripts/preprocess_text.py',
    'scripts/train_model.py'
]

for script in scripts:
    print(f"\n=== Running {script} ===")
    result = subprocess.run([sys.executable, script])
    if result.returncode != 0:
        print(f"Error running {script}. Exiting.")
        sys.exit(result.returncode)
print("\nPipeline completed successfully!") 