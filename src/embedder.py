# src/embedder.py  — Part 1: Load model and embed
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from src.utils import load_config
from src.ingest import ingest_all
import os


MODEL_NAME = "paraphrase-multilingual-mpnet-base-v2"

def get_model(config: dict = None) -> SentenceTransformer:
    """Load the multilingual embedding model (cached after first download)."""
    if config is None:
        config = load_config()
    model_name = config.get("embedding", {}).get("model", MODEL_NAME)
    device = config.get("embedding", {}).get("device", "cpu")
    print(f"Loading embedding model: {model_name} on {device}")
    return SentenceTransformer(model_name, device=device)

def embed_chunks(chunks: list[dict], model: SentenceTransformer) -> np.ndarray:
    """
    Encode all chunk texts into float32 embedding vectors.
    Returns numpy array of shape (num_chunks, 768).
    """
    texts = [c["text"] for c in chunks]
    print(f"Embedding {len(texts)} chunks...")

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,   # normalize for cosine similarity via inner product
        convert_to_numpy=True,
    )
    return embeddings.astype(np.float32)

def build_index(embeddings: np.ndarray) -> faiss.Index:
    """
    Build a FAISS flat inner-product index.
    Because embeddings are L2-normalized, inner product == cosine similarity.
    """
    dim = embeddings.shape[1]   # 768 for mpnet
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)
    print(f"FAISS index built: {index.ntotal} vectors, dim={dim}")
    return index

def save_index(
    index: faiss.Index,
    chunks: list[dict],
    index_path: str = "index/omnilingual.index",
    meta_path: str = "index/chunks_meta.json",
):
    """Persist FAISS index and chunk metadata to disk."""
    os.makedirs("index", exist_ok=True)
    faiss.write_index(index, index_path)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    print(f"Index saved → {index_path}")
    print(f"Metadata saved → {meta_path} ({len(chunks)} chunks)")

def load_index(
    index_path: str = "index/omnilingual.index",
    meta_path: str = "index/chunks_meta.json",
) -> tuple[faiss.Index, list[dict]]:
    """Load persisted FAISS index and chunk metadata from disk."""
    if not os.path.exists(index_path):
        raise FileNotFoundError(
            f"FAISS index not found at {index_path}\n"
            f"Run: python -m src.embedder  to build it first."
        )
    index = faiss.read_index(index_path)
    with open(meta_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    print(f"Loaded index: {index.ntotal} vectors | {len(chunks)} chunks")
    return index, chunks

def build_full_index():
    """Full pipeline: ingest all PDFs → embed → save FAISS index."""
    config = load_config()

    print("=== Omnilingual QA — Index Builder ===\n")
    print("Step 1: Ingesting documents...")
    chunks = ingest_all()

    print("\nStep 2: Loading embedding model...")
    model = get_model(config)

    print("\nStep 3: Embedding all chunks...")
    embeddings = embed_chunks(chunks, model)

    print("\nStep 4: Building FAISS index...")
    index = build_index(embeddings)

    print("\nStep 5: Saving to disk...")
    save_index(
        index,
        chunks,
        config["index"]["faiss_path"],
        config["index"]["meta_path"],
    )
    print("\n Index build complete. Ready to query.")

if __name__ == "__main__":
    build_full_index()

