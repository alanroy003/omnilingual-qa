# 🌉 Omnilingual QA

> *"Ask in any language. Get answers from any document."*

An advanced, production-grade cross-lingual Q&A framework built to navigate complex Indian government welfare scheme documents. By leveraging multilingual semantic sentence embeddings and a specialized Retrieval-Augmented Generation (RAG) pipeline, the platform eliminates the need for fragile machine-translation layers, matching user queries directly to policy data across divergent scripts.

![System Architecture](docs/img-1.png)

---

## 🚀 Core Capabilities

* **Translation-Free Retrieval:** Uses a shared multilingual vector space mapping semantic meanings across English, Hindi, Malayalam, Tamil, and German into unified coordinates.
* **Dual Inference Engines:** Hot-swappable backends supporting zero-cost local execution via **Ollama** or blazing fast cloud execution via **Groq**.
* **Enterprise Telemetry:** Native **MySQL** auditing tracking user query distribution, exact document chunk provenance, vector similarity scores, and execution latencies.
* **Automated Evaluation:** An integrated benchmarking suite validating cross-lingual accuracy scores and tracking regressions across languages.

---

## 🌐 Supported Language Matrix

| Language | ISO Code | Script | Family | Flag |
| :--- | :---: | :--- | :--- | :---: |
| **English** | `en` | Latin | Germanic | 🇬🇧 |
| **Malayalam** | `ml` | Malayalam | Dravidian | 🇮🇳 |
| **Tamil** | `ta` | Tamil | Dravidian | 🇮🇳 |
| **Hindi** | `hi` | Devanagari | Indo-Aryan | 🇮🇳 |
| **German** | `de` | Latin | Germanic | 🇩🇪 |

---

## 📂 Project Architecture

```text
omnilingual_qa/
├── .env                        # API keys, DB credentials (gitignored)
├── .gitignore
├── README.md
├── requirements.txt
├── config.json                 # Runtime config layout for languages and vector paths
├── app.py                      # Interactive Streamlit Web UI
│
├── data/                       # Source PDF repository
│   ├── en_pm_kisan.pdf
│   ├── en_mgnrega.pdf
│   ├── ml_karunya.pdf
│   ├── ta_tn_scheme.pdf
│   └── hi_ayushman.pdf
│
├── index/                      # Persisted FAISS index (auto-generated)
│   ├── bhasha.index
│   └── chunks_meta.json
│
├── src/
│   ├── __init__.py
│   ├── ingest.py               # Document processing, chunking, & vector compilation
│   ├── retriever.py            # FAISS metrics semantic search engine
│   ├── generator.py            # Context matrix assembly and LLM response generation
│   ├── db.py                   # MySQL query, telemetry, and chunk tracking layer
│   └── utils.py                # Shared utilities and language detection helper
│
├── eval/
│   ├── test_queries.json       # Automated baseline validation questions
│   └── run_eval.py            # Batch processing benchmarking suite
│
├── sql/
│   └── schema.sql              # Database relational table schemas
│
└── scripts/
    ├── setup_db.sh             # One-shot shell setup script for local MySQL instance
    └── download_model.py       # Local offline vector model cache loader
🛠️ The Technology Stack
Document Extraction: PyMuPDF (fitz) & LangChain Text Splitters

Vector Vectorizer: sentence-transformers/paraphrase-multilingual-mpnet-base-v2 (768-dim)

Vector Database: FAISS (Facebook AI Similarity Search)

Local Inference: Ollama (llama3.2:3b)

Cloud Inference: Groq API SDK

Frontend Web Application: Streamlit Framework

Telemetry Engine: MySQL Relational Database Layer

⚡ Quick Start Installation
1. Environment Setup
Clone the repository and set up a locked python virtual environment:

Bash
git clone [https://github.com/YOUR_USERNAME/omnilingual_qa.git](https://github.com/YOUR_USERNAME/omnilingual_qa.git)
cd omnilingual_qa

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
2. Environment Variables Configuration
Generate your local configuration file from the template:

Bash
cp .env.example .env
Open .env and fill in your local system paths and keys:

Code snippet
GROQ_API_KEY=gsk_your_secret_key_here
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=omnilingual_qa
3. Model Pre-caching
Pre-download the embedding layers into local execution space before launching pipelines:

Bash
python scripts/download_model.py
4. Knowledge Ingestion & Index Construction
Populate the data/ directory with target source files following the strict naming pattern {lang_code}_{document_name}.pdf. Then compile the text data into the local vector index:

Bash
python -m src.ingest
5. Telemetry Tracking Initialization (Optional)
Run the automated schema builder tool to bind tracking frameworks inside your local MySQL server engine instance:

Bash
chmod +x scripts/setup_db.sh
./scripts/setup_db.sh
6. Run the Application
Boot up your frontend UI workspace:

Bash
python -m streamlit run app.py
Open your default desktop browser directly to http://localhost:8501.

📊 Analytics, Metrics & Benchmarks
Evaluation Suite
Run the target validation pipeline tool to track accuracy profiles directly across multiple target language inputs:

Bash
python eval/run_eval.py
The resulting passes are calculated and written out directly to your project root under eval/results.json.