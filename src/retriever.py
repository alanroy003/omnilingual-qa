# src/retriever.py
import numpy as np
from sentence_transformers import SentenceTransformer
from src.embedder import get_model, load_index
from src.utils import load_config, detect_language

class OmnilingualRetriever:
    """
    Multilingual semantic retriever.
    Query in any language → embed → FAISS search → top-k chunks.
    No language routing. No translation. Pure embedding-space similarity.
    """

    def __init__(self):
        self.config = load_config()
        self.model: SentenceTransformer = get_model(self.config)
        self.index, self.chunks = load_index(
            self.config["index"]["faiss_path"],
            self.config["index"]["meta_path"],
        )
        self.top_k = self.config["retrieval"]["top_k"]
        print("✅ OmnilingualRetriever ready.")

    def retrieve(self, query: str, top_k: int = None) -> list[dict]:
        """
        Embed the query and retrieve the most similar chunks.

        Returns list of dicts with keys:
          text, source, language, page, chunk_index, similarity_score
        """
        k = top_k or self.top_k

        # Embed the query (same model, same space as document chunks)
        query_vec = self.model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
        ).astype(np.float32)

        # FAISS inner-product search (= cosine similarity on normalized vecs)
        scores, indices = self.index.search(query_vec, k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:   # FAISS returns -1 for unfound results
                continue
            chunk = dict(self.chunks[idx])   # copy so we don't mutate original
            chunk["similarity_score"] = float(score)
            results.append(chunk)

        return results
    
if __name__ == "__main__":
    retriever = OmnilingualRetriever()

    test_queries = [
        ("en", "What is the annual income benefit under PM-KISAN?"),
        ("ml", "PM-KISAN-ൽ കർഷകർക്ക് ലഭിക്കുന്ന തുക എത്രയാണ്?"),
        ("ta", "PM-KISAN திட்டத்தின் கீழ் விவசாயிகளுக்கு என்ன நன்மை கிடைக்கும்?"),
        ("hi", "PM-KISAN योजना के तहत किसानों को कितनी राशि मिलती है?"),
        ("de", "Wie viel erhalten Bauern unter PM-KISAN pro Jahr?"),
    ]

    print("\n=== Retrieval Test ===\n")
    for lang, query in test_queries:
        print(f"[{lang.upper()}] {query}")
        results = retriever.retrieve(query, top_k=2)
        for i, r in enumerate(results):
            print(f"  #{i+1} [{r['language'].upper()}] {r['source']} p.{r['page']}"
                  f" | score={r['similarity_score']:.4f}")
            print(f"       {r['text'][:120]}...")
        print()