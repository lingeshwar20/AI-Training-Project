from sentence_transformers import CrossEncoder

from hybrid_search import hybrid_search

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def search_and_rerank(query: str, k: int = 5, top_n: int = 3):
    """Hybrid search, then re-score each chunk against the question and keep the best."""
    candidates = hybrid_search(query, k=k)
    scores = reranker.predict([[query, doc.page_content] for doc in candidates])

    ranked = sorted(zip(candidates, scores), key=lambda pair: pair[1], reverse=True)[:top_n]

    for doc, score in ranked:
        doc.metadata["rerank_score"] = float(score)
    return [doc for doc, _ in ranked]
