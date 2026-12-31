import json
import time
import urllib.request

API_BASE = "https://multisource-rag-backend-ikyw.onrender.com"


def post_query(question: str, collection: str = "sql", mode: str = "concise") -> tuple[dict, float]:
    t0 = time.perf_counter()
    req = urllib.request.Request(
        f"{API_BASE}/query",
        data=json.dumps({"collection_name": collection, "question": question, "top_k": 3, "persona": mode}).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "KnowledgeFlow-CacheEval/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8")), (time.perf_counter() - t0) * 1000


def main():
    # Warm up backend
    urllib.request.urlopen(f"{API_BASE}/health", timeout=15).read()

    # 1. Cold miss (unique phrasing)
    q_cold = "How do you create a new database in SQL?"
    res_cold, lat_cold = post_query(q_cold)

    # 2. Identical repeat (should hit semantic cache)
    res_id, lat_id = post_query(q_cold)

    # 3. Paraphrased repeat (should hit semantic cache at >= 0.84)
    q_para = "how to create a new database in sql"
    res_para, lat_para = post_query(q_para)

    # 4. Different collection isolation check (should NOT return sql answer)
    res_iso, lat_iso = post_query(q_cold, collection="nonexistent-col")

    print("=== Controlled Semantic Cache Benchmark (Live Render) ===")
    print(f"Cold Miss Latency      : {lat_cold:.1f} ms")
    print(f"Identical Hit Latency  : {lat_id:.1f} ms (Match: {res_cold.get('answer') == res_id.get('answer')})")
    print(f"Paraphrase Hit Latency : {lat_para:.1f} ms (Match: {res_cold.get('answer') == res_para.get('answer')})")
    print(f"Collection Isolation   : {'PASS' if 'do not contain' in res_iso.get('answer', '').lower() else 'FAIL'} ({lat_iso:.1f} ms)")


if __name__ == "__main__":
    main()
