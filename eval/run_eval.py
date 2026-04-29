# eval/run_eval.py
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.retriever import OmnilingualRetriever

def run_eval(queries_path: str = "eval/test_queries.json", top_k: int = 3):
    with open(queries_path, encoding="utf-8") as f:
        queries = json.load(f)

    retriever = OmnilingualRetriever()

    results = []
    for q in queries:
        chunks = retriever.retrieve(q["query"], top_k=top_k)
        top_source = chunks[0]["source"] if chunks else ""
        top_score = chunks[0]["similarity_score"] if chunks else 0.0

        # Check if expected source appears in any retrieved chunk
        source_hit = any(q["expected_source"] in c["source"] for c in chunks)

        # Check if expected keyword appears in any chunk text
        keyword = q.get("expected_keyword", "")
        keyword_hit = (
            any(keyword.lower() in c["text"].lower() for c in chunks)
            if keyword else True  # skip if no keyword defined
        )

        passed = source_hit  # primary metric: correct source retrieved

        results.append({
            "id": q["id"],
            "language": q["language"],
            "query": q["query"][:60] + "...",
            "expected": q["expected_source"],
            "got": top_source,
            "score": round(top_score, 4),
            "source_hit": source_hit,
            "keyword_hit": keyword_hit,
            "passed": passed,
        })

    # ── Print results table ───────────────────────────────────────────────────
    print(f"\n{'='*70}")
    print(f"{'Omnilingual QA— EVALUATION RESULTS':^70}")
    print(f"{'='*70}")
    print(f"{'ID':<4} {'LANG':<5} {'PASS':<6} {'SCORE':<8} {'QUERY'}")
    print("-" * 70)

    for r in results:
        status = "✅" if r["passed"] else "❌"
        print(f"{r['id']:<4} {r['language'].upper():<5} {status:<6} {r['score']:<8} {r['query']}")

    # ── Summary ───────────────────────────────────────────────────────────────
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    by_lang = {}
    for r in results:
        by_lang.setdefault(r["language"], []).append(r["passed"])

    print(f"\n{'='*70}")
    print(f"Overall: {passed}/{total} = {passed/total*100:.1f}%")
    print("\nBy language:")
    for lang, scores in sorted(by_lang.items()):
        pct = sum(scores) / len(scores) * 100
        print(f"  {lang.upper()}: {sum(scores)}/{len(scores)} = {pct:.0f}%")
    print("=" * 70)

    # ── Save JSON results ─────────────────────────────────────────────────────
    with open("eval/results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("Results saved → eval/results.json")

if __name__ == "__main__":
    run_eval()