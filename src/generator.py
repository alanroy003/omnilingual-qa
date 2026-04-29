# src/generator.py  — Part 1: System prompt

import ollama as ollama_client
from groq import Groq
from src.utils import get_env_optional
import time
from src.utils import load_config, get_env_optional

SYSTEM_PROMPT = """You are Omnilingual QA, a helpful assistant that answers questions about Indian government welfare schemes.

RULES — follow these strictly:
1. Answer ONLY using the context provided below. Do not use any outside knowledge.
2. Answer in the SAME LANGUAGE as the user's question. If the question is in Malayalam, answer in Malayalam. If in Tamil, answer in Tamil. If in German, answer in German. If in Hindi, answer in Hindi. If in English, answer in English.
3. If the answer is not in the provided context, say so clearly in the same language as the question. Do not guess.
4. Always mention which document your answer comes from.
5. Be concise but complete. Prefer bullet points for lists of eligibility criteria or benefits.
6. Never translate the question — just answer in the question's language.
"""

def build_prompt(query: str, chunks: list[dict]) -> str:
    """Format retrieved chunks as context for the LLM."""
    context_parts = []
    for i, chunk in enumerate(chunks):
        context_parts.append(
            f"[Source {i+1}: {chunk['source']}, Page {chunk['page']}, Language: {chunk['language'].upper()}]\n"
            f"{chunk['text']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    return f"""CONTEXT:
{context}

---

QUESTION: {query}

ANSWER (in the same language as the question):"""


def generate_with_ollama(prompt: str, model: str = "llama3.2:3b") -> str:
    """
    Call local Ollama LLM.
    Ollama must be running: `ollama serve`
    """
    response = ollama_client.chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": prompt},
        ],
        options={"temperature": 0.2, "num_predict": 1024},
    )
    return response["message"]["content"]


def generate_with_groq(prompt: str, model: str = "llama3-8b-8192") -> str:
    """
    Call Groq cloud LLM (free tier, no credit card).
    Requires GROQ_API_KEY in .env
    """
    api_key = get_env_optional("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY not set in .env\n"
            "Get a free key at: https://console.groq.com"
        )
    client = Groq(api_key=api_key)
    chat = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.2,
        max_tokens=1024,
    )
    return chat.choices[0].message.content

# Main generator

def generate_answer(query: str, chunks: list[dict]) -> dict:
    """
    Full answer generation pipeline.
    Returns dict with: answer, backend_used, response_time_ms
    """
    config = load_config()
    backend = get_env_optional("LLM_BACKEND", config["llm"]["backend"])
    prompt = build_prompt(query, chunks)

    start = time.time()

    if backend == "groq":
        model = config["llm"]["groq_model"]
        answer = generate_with_groq(prompt, model)
    else:
        model = config["llm"]["ollama_model"]
        answer = generate_with_ollama(prompt, model)

    elapsed_ms = int((time.time() - start) * 1000)

    return {
        "answer": answer,
        "backend": backend,
        "model": model,
        "response_time_ms": elapsed_ms,
    }


if __name__ == "__main__":
    # End-to-end test: retriever + generator
    from src.retriever import OmnilingualRetriever

    retriever = OmnilingualRetriever()

    test_cases = [
        "What is the annual benefit amount under PM-KISAN?",
        "PM-KISAN-ൽ കർഷകർക്ക് ലഭിക്കുന്ന വാർഷിക തുക എത്ര?",
    ]

    for query in test_cases:
        print(f"\nQuery: {query}")
        chunks = retriever.retrieve(query)
        result = generate_answer(query, chunks)
        print(f"Backend: {result['backend']} | Time: {result['response_time_ms']}ms")
        print(f"Answer:\n{result['answer']}")
        print("-" * 60)