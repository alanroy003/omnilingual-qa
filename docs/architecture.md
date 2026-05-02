# Omnilingual QA — System Architecture

## System Flow



```text
User Query (any of 5 languages)
│
▼
Language Detection
(langdetect → ISO code)
│
▼
Multilingual Embedding
(paraphrase-multilingual-mpnet-base-v2)
Query → 768-dim float32 vector
│
▼
FAISS Cosine Search
(inner product on normalized vectors)
→ top-k (4) most similar chunks
│
▼
Context Assembly
(chunks + source metadata → prompt)
│
▼
LLM Generation
Ollama (local) or Groq (cloud)
System prompt: "answer in query language"
│
▼
Answer + Source Citations
(displayed in Streamlit UI)
│
▼
MySQL Logging
(query, chunks, answer, response time)