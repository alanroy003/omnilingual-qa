# 🌉 Omnilingual QA

> **Ask in any language. Get answers from any document.**

A production-grade **Cross-Lingual Retrieval-Augmented Generation (RAG)** system designed to answer questions across multilingual government welfare scheme documents without relying on machine translation.

The platform uses multilingual sentence embeddings to map semantic meaning from different languages into a shared vector space, enabling users to ask questions in one language and retrieve answers from documents written in another.

---
![Project Image](docs/img-1.png)## 🚀 Features

### 🌐 Translation-Free Cross-Lingual Search

Query in Malayalam, Hindi, Tamil, German, or English and retrieve semantically relevant information from documents in any supported language.

### 🧠 Retrieval-Augmented Generation (RAG)

Combines semantic document retrieval with LLM-powered answer generation for accurate and context-aware responses.

### ⚡ Dual LLM Backends

Choose between:

* **Ollama** for completely local inference
* **Groq** for ultra-fast cloud inference

### 📊 Enterprise Telemetry

Track:

* User queries
* Retrieved document chunks
* Similarity scores
* Response latency
* Language distribution

using a MySQL-powered analytics layer.

### 🧪 Automated Evaluation Framework

Built-in benchmarking suite for measuring retrieval quality and cross-lingual accuracy across multiple languages.

---

## 🌍 Supported Languages

| Language  | Code | Script     |
| --------- | ---- | ---------- |
| English   | `en` | Latin      |
| Malayalam | `ml` | Malayalam  |
| Tamil     | `ta` | Tamil      |
| Hindi     | `hi` | Devanagari |
| German    | `de` | Latin      |

---

## 🏗️ System Architecture

![System Architecture](docs/img-1.png)

### Retrieval Pipeline

```text
User Query
    │
    ▼
Language Detection
    │
    ▼
Multilingual Embedding Model
    │
    ▼
FAISS Vector Search
    │
    ▼
Relevant Document Chunks
    │
    ▼
LLM (Ollama / Groq)
    │
    ▼
Generated Answer
```

---

## 🛠️ Technology Stack

| Layer              | Technology                            |
| ------------------ | ------------------------------------- |
| Frontend           | Streamlit                             |
| Embeddings         | paraphrase-multilingual-mpnet-base-v2 |
| Vector Database    | FAISS                                 |
| PDF Processing     | PyMuPDF                               |
| Chunking           | LangChain Text Splitters              |
| Local LLM          | Ollama (Llama 3.2)                    |
| Cloud LLM          | Groq API                              |
| Telemetry          | MySQL                                 |
| Language Detection | Custom Utility Layer                  |

---

## 📂 Project Structure

```text
omnilingual_qa/
│
├── app.py
├── config.json
├── requirements.txt
├── README.md
│
├── data/
│   ├── en_pm_kisan.pdf
│   ├── ml_karunya.pdf
│   ├── ta_tn_scheme.pdf
│   ├── hi_ayushman.pdf
│
├── index/
│   ├── bhasha.index
│   └── chunks_meta.json
│
├── src/
│   ├── ingest.py
│   ├── retriever.py
│   ├── generator.py
│   ├── db.py
│   └── utils.py
│
├── eval/
│   ├── test_queries.json
│   └── run_eval.py
│
├── sql/
│   └── schema.sql
│
└── scripts/
    ├── setup_db.sh
    └── download_model.py
```

---

## ⚙️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/alanroy003/omnilingual-qa.git
cd omnilingual-qa
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Configuration

Create a `.env` file:

```env
GROQ_API_KEY=your_api_key

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=password
DB_NAME=omnilingual_qa
```

---

## 📥 Download Embedding Model

```bash
python scripts/download_model.py
```

---

## 📚 Build Knowledge Base

Place PDFs inside the `data/` directory using the naming convention:

```text
{language_code}_{document_name}.pdf
```

Examples:

```text
en_pm_kisan.pdf
ml_karunya.pdf
hi_ayushman.pdf
```

Generate embeddings and FAISS index:

```bash
python -m src.ingest
```

---

## 🗄️ Setup Analytics Database (Optional)

```bash
chmod +x scripts/setup_db.sh
./scripts/setup_db.sh
```

---

## ▶️ Run Application

```bash
streamlit run app.py
```

Application URL:

```text
http://localhost:8501
```

---

## 📊 Evaluation & Benchmarking

Run the evaluation suite:

```bash
python eval/run_eval.py
```

Generated results:

```text
eval/results.json
```

Metrics include:

* Retrieval Accuracy
* Cross-Lingual Recall
* Response Latency
* Language-wise Performance

---

## 🔍 Example Queries

### Malayalam

```text
കരുണ്യ ആരോഗ്യ പദ്ധതിക്ക് അപേക്ഷിക്കാൻ എങ്ങനെ?
```

### Hindi

```text
आयुष्मान भारत योजना के लाभ क्या हैं?
```

### Tamil

```text
இந்த திட்டத்திற்கு யார் தகுதியானவர்?
```

### English

```text
Who is eligible for PM-KISAN benefits?
```

---

## 🎯 Use Cases

* Government Welfare Scheme Discovery
* Citizen Information Portals
* Public Policy Search Systems
* NGO Knowledge Bases
* Multilingual Enterprise Search
* Legal and Compliance Documentation

---


---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome.

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Open a Pull Request

---

## 📄 License

Licensed under the MIT License.

---

## 👨‍💻 Author

**Alan Roy**

GitHub: https://github.com/alanroy003

If you found this project useful, consider giving it a ⭐ on GitHub.
