import json
import time
import urllib.request

API_BASE = "https://multisource-rag-backend-ikyw.onrender.com"

# Verified evaluation cases grounded in the 'sql' collection (10 chunks, 8,509 chars ~ 2,127 baseline tokens)
EVAL_CASES = [
    {"q": "What is SQL used for?", "expected_keywords": ["database", "query", "data"], "expected_source": "sql", "answerable": True},
    {"q": "How do you create a database in SQL?", "expected_keywords": ["CREATE DATABASE"], "expected_source": "sql_pasted", "answerable": True},
    {"q": "How do you drop a database in SQL?", "expected_keywords": ["DROP DATABASE"], "expected_source": "sql_pasted", "answerable": True},
    {"q": "How do you show all databases in SQL?", "expected_keywords": ["SHOW DATABASES"], "expected_source": "sql_pasted", "answerable": True},
    {"q": "What does DDL stand for in SQL?", "expected_keywords": ["Data Definition Language"], "expected_source": "sql_notes", "answerable": True},
    {"q": "What is the difference between DROP and TRUNCATE?", "expected_keywords": ["DROP", "TRUNCATE", "table", "data"], "expected_source": "sql_notes", "answerable": True},
    {"q": "How do you filter rows in a SELECT query?", "expected_keywords": ["WHERE"], "expected_source": "sql_notes", "answerable": True},
    {"q": "How do you sort query results in SQL?", "expected_keywords": ["ORDER BY", "ASC", "DESC"], "expected_source": "sql_notes", "answerable": True},
    {"q": "How do you insert data into a table?", "expected_keywords": ["INSERT INTO", "VALUES"], "expected_source": "sql_pasted", "answerable": True},
    {"q": "How do you delete records from a table?", "expected_keywords": ["DELETE FROM", "WHERE"], "expected_source": "sql_notes", "answerable": True},
    # Unanswerable out-of-domain cases (should abstain via confidence gate)
    {"q": "What is the capital of France?", "expected_keywords": ["do not contain"], "expected_source": None, "answerable": False},
    {"q": "Explain quantum entanglement in astrophysics.", "expected_keywords": ["do not contain"], "expected_source": None, "answerable": False},
]


def post_json(path: str, payload: dict) -> dict:
    req = urllib.request.Request(
        f"{API_BASE}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "KnowledgeFlow-Eval/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_eval():
    total = len(EVAL_CASES)
    correct = 0
    citation_correct = 0
    failures = 0
    latencies = []
    rag_tokens_list = []
    baseline_tokens = 8509 // 4  # Full 'sql' collection (8,509 chars)

    for case in EVAL_CASES:
        t0 = time.perf_counter()
        try:
            res = post_json("/query", {"collection_name": "sql", "question": case["q"], "top_k": 3, "persona": "concise"})
            lat_ms = (time.perf_counter() - t0) * 1000
            latencies.append(lat_ms)

            ans = res.get("answer", "")
            srcs = res.get("sources", [])

            # Check answer correctness
            ans_lower = ans.lower()
            if any(kw.lower() in ans_lower for kw in case["expected_keywords"]):
                correct += 1

            # Check citation correctness
            if case["answerable"]:
                if srcs and any(case["expected_source"] in (s.get("source_name") or "") for s in srcs):
                    citation_correct += 1
                # Estimate RAG input tokens from retrieved chunks + prompt (~150 tokens)
                ctx_chars = sum(len(s.get("text", "")) for s in srcs)
                rag_tokens_list.append((ctx_chars // 4) + 150)
            else:
                if len(srcs) == 0:
                    citation_correct += 1

        except Exception as e:
            failures += 1
            print(f"[FAIL] {case['q']}: {e}")

    avg_lat = sum(latencies) / len(latencies) if latencies else 0.0
    avg_rag_tokens = sum(rag_tokens_list) / len(rag_tokens_list) if rag_tokens_list else 0.0
    reduction_pct = ((baseline_tokens - avg_rag_tokens) / baseline_tokens * 100) if baseline_tokens > 0 else 0.0

    print("\n=== KnowledgeFlow RAG Evaluation Summary ===")
    print(f"Cases Executed      : {total} (Note: 'sql' collection has 10 chunks / 8,509 chars; 100 distinct cases require more source docs)")
    print(f"Answer Correctness  : {correct}/{total} ({correct / total * 100:.1f}%)")
    print(f"Citation Correctness: {citation_correct}/{total} ({citation_correct / total * 100:.1f}%)")
    print(f"Baseline Tokens     : ~{baseline_tokens} tokens/query (full-collection context)")
    print(f"Avg RAG Input Tokens: ~{avg_rag_tokens:.0f} tokens/query (top_k=3)")
    print(f"Input Token Reduction: {reduction_pct:.1f}%")
    print(f"Avg Response Latency: {avg_lat:.1f} ms")
    print(f"Test Failures       : {failures}")


if __name__ == "__main__":
    run_eval()
