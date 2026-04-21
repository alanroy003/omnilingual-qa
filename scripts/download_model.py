# scripts/download_model.py
from sentence_transformers import SentenceTransformer
import os

MODEL_NAME = "paraphrase-multilingual-mpnet-base-v2"

def download():
    print(f"Downloading embedding model: {MODEL_NAME}")
    print("This is ~1.1 GB. It only downloads once.")
    model = SentenceTransformer(MODEL_NAME)
    print(f"\n✅ Model cached at: {os.path.expanduser('~/.cache/huggingface')}")
    print("Test encode:", model.encode(["ഹലോ", "Hello", "नमस्ते"]).shape)

if __name__ == "__main__":
    download()