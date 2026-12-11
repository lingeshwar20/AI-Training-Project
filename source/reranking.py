from sentence_transformers import CrossEncoder
from langchain_core.documents import Document

from hybrid_search import hybrid_search

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank_documents(query: str, documents: list[Document], top_n: int = 3) -> list[Document]:
    pairs = [[query, doc.page_content] for doc in documents]
    scores = reranker.predict(pairs)

    doc_score_pairs = list(zip(documents, scores))
    doc_score_pairs.sort(key=lambda pair: pair[1], reverse=True)

    top_docs = []
    for doc, score in doc_score_pairs[:top_n]:
        doc.metadata["rerank_score"] = float(score)
        top_docs.append(doc)

    return top_docs


def search_and_rerank(query: str, k: int = 5, top_n: int = 3) -> list[Document]:
    candidates = hybrid_search(query, k=k)
    return rerank_documents(query, candidates, top_n=top_n)


if __name__ == "__main__":
    query = "What does the crop-condition trend show over six weeks?"

    final_docs = search_and_rerank(query)

    print(f"\nQuery: {query}")
    for i, doc in enumerate(final_docs, 1):
        print(
            f"\n--- Rank {i} | {doc.metadata.get('type')} | "
            f"page {doc.metadata.get('pages')} | "
            f"score {doc.metadata['rerank_score']:.3f} ---"
        )
        print(doc.page_content[:300])
        if doc.metadata.get("image_path"):
            print("Image:", doc.metadata["image_path"])