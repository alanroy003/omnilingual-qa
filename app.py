# app.py

import streamlit as st
import streamlit as st
from src.retriever import BhashaRetriever
from src.generator import generate_answer
from src.utils import detect_language, get_language_name, load_config

st.set_page_config(
    page_title="Bhasha Bridge",
    page_icon="🌉",
    layout="wide",
    initial_sidebar_state="expanded",
)

@st.cache_resource
def load_pipeline():
    """Load retriever once, cache across all user sessions."""
    from src.retriever import BhashaRetriever
    return BhashaRetriever()

retriever = load_pipeline()

st.title("🌉 Bhasha Bridge")
st.caption("Cross-Lingual Q&A on Indian Government Scheme Documents")
st.write("Pipeline loaded. UI coming next.")


st.set_page_config(
    page_title="Bhasha Bridge",
    page_icon="🌉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("docs/logo.png", use_column_width=True) if False else None  # optional logo
    st.title("⚙️ Settings")

    config = load_config()

    llm_backend = st.radio(
        "LLM Backend",
        options=["ollama", "groq"],
        index=0,
        help="Ollama = local, free, offline. Groq = cloud, free tier, faster.",
    )

    top_k = st.slider(
        "Chunks to retrieve (k)",
        min_value=1, max_value=8, value=4,
        help="More chunks = more context but slower answers.",
    )

    st.divider()
    st.markdown("**Languages supported:**")
    for lang in config["languages"]:
        st.markdown(f"{lang['flag']} {lang['name']}")

    st.divider()
    st.markdown("**Documents indexed:**")
    import os, json
    if os.path.exists(config["index"]["meta_path"]):
        with open(config["index"]["meta_path"]) as f:
            meta = json.load(f)
        sources = list({c["source"] for c in meta})
        for s in sorted(sources):
            st.markdown(f"📄 {s}")
    else:
        st.warning("No index found. Run: `python -m src.embedder`")
@st.cache_resource
def load_retriever():
    return BhashaRetriever()

retriever = load_retriever()

# ── Main area ─────────────────────────────────────────────────────────────────
st.title("🌉 Bhasha Bridge")
st.caption("Ask about Indian government welfare schemes in any language.")

# Language hint row
col1, col2, col3, col4, col5 = st.columns(5)
hints = [
    ("🇬🇧 English", "What is PM-KISAN?"),
    ("🇮🇳 Malayalam", "PM-KISAN എന്താണ്?"),
    ("🇮🇳 Tamil", "PM-KISAN என்றால் என்ன?"),
    ("🇮🇳 Hindi", "PM-KISAN क्या है?"),
    ("🇩🇪 German", "Was ist PM-KISAN?"),
]
for col, (label, example) in zip([col1, col2, col3, col4, col5], hints):
    with col:
        st.markdown(f"**{label}**")
        st.code(example, language=None)

st.divider()

# Query input
query = st.text_area(
    "Your question:",
    placeholder="Type your question in English, Malayalam, Tamil, Hindi, or German...",
    height=80,
    key="query_input",
)

ask_btn = st.button("🔍 Ask Bhasha Bridge", type="primary", use_container_width=True)

if ask_btn and query.strip():
    detected = detect_language(query)
    lang_name = get_language_name(detected)
    st.info(f"Detected language: **{lang_name}** (`{detected}`)")

    with st.spinner("Retrieving relevant passages..."):
        chunks = retriever.retrieve(query, top_k=top_k)

    with st.spinner(f"Generating answer using {llm_backend}..."):
        import os
        os.environ["LLM_BACKEND"] = llm_backend
        result = generate_answer(query, chunks)

    # ── Answer ────────────────────────────────────────────────────────────────
    st.success("**Answer:**")
    st.markdown(result["answer"])

    st.caption(
        f"⏱ Response time: {result['response_time_ms']}ms | "
        f"Backend: {result['backend']} ({result['model']}) | "
        f"Chunks used: {len(chunks)}"
    )

    # ── Retrieved chunks (expandable) ─────────────────────────────────────────
    with st.expander(f"📚 Retrieved chunks (showing top {len(chunks)})"):
        for i, chunk in enumerate(chunks):
            st.markdown(
                f"**#{i+1}** | Source: `{chunk['source']}` | "
                f"Page: {chunk['page']} | "
                f"Language: `{chunk['language'].upper()}` | "
                f"Similarity: `{chunk['similarity_score']:.4f}`"
            )
            st.markdown(chunk["text"])
            if i < len(chunks) - 1:
                st.divider()

elif ask_btn:
    st.warning("Please enter a question.")