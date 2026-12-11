import chromadb

from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from langchain_core.retrievers import BaseRetriever
from sentence_transformers import SentenceTransformer

CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "team3_chunks"

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_collection(COLLECTION_NAME)

embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

stored = collection.get(include=["documents", "metadatas"])

all_documents = [
    Document(page_content=text, metadata=meta)
    for text, meta in zip(stored["documents"], stored["metadatas"])
]


class ChromaVectorRetriever(BaseRetriever):
    k: int = 5

    def _get_relevant_documents(self, query, *, run_manager=None):
        query_embedding = embedding_model.encode(
            [query], normalize_embeddings=True
        ).tolist()

        result = collection.query(
            query_embeddings=query_embedding,
            n_results=self.k,
            include=["documents", "metadatas"]
        )

        return [
            Document(page_content=text, metadata=meta)
            for text, meta in zip(result["documents"][0], result["metadatas"][0])
        ]


def hybrid_search(query: str, k: int = 5):
    bm25_retriever = BM25Retriever.from_documents(all_documents, k=k)
    vector_retriever = ChromaVectorRetriever(k=k)

    ensemble = EnsembleRetriever(
        retrievers=[bm25_retriever, vector_retriever],
        weights=[0.5, 0.5]
    )
    return ensemble.invoke(query)


if __name__ == "__main__":
    query = "What does the crop-condition trend show over six weeks?"
    results = hybrid_search(query)

    print(f"\nQuery: {query}")
    for i, doc in enumerate(results, 1):
        print(f"\n--- Result {i} | {doc.metadata.get('type')} | page {doc.metadata.get('pages')} ---")
        print(doc.page_content[:300])
        if doc.metadata.get("image_path"):
            print("Image:", doc.metadata["image_path"])