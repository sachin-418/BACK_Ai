"""
Kaggle Dataset Downloader Script
Run this after: pip install kaggle
And after placing kaggle.json in ~/.kaggle/ (Linux/Mac) or C:\Users\<You>\.kaggle\ (Windows)
"""
import os
import zipfile
from pathlib import Path

def download_and_extract(dataset_name, extract_to):
    """Download a Kaggle dataset and extract it."""
    print(f"\n📥 Downloading {dataset_name}...")
    os.system(f'kaggle datasets download -d {dataset_name}')

    zip_name = dataset_name.replace("/", "_") + ".zip"
    if os.path.exists(zip_name):
        print(f"   Extracting {zip_name}...")
        with zipfile.ZipFile(zip_name, 'r') as z:
            z.extractall(extract_to)
        os.remove(zip_name)
        print(f"   ✅ Done! Extracted to {extract_to}")
    else:
        print(f"   ❌ Download failed. Download manually from Kaggle website.")

if __name__ == "__main__":
    ROOT = Path(__file__).parent.parent
    RAW_DIR = ROOT / "data" / "raw"
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("AI Healthcare Assistant — Dataset Downloader")
    print("=" * 60)

    download_and_extract("kaushil268/disease-prediction-using-machine-learning", RAW_DIR)

    ham_dir = RAW_DIR / "ham10000"
    ham_dir.mkdir(exist_ok=True)
    download_and_extract("kmader/skin-cancer-mnist-ham10000", ham_dir)

    print("\n" + "=" * 60)
    print("Download complete!")
    print("=" * 60)
