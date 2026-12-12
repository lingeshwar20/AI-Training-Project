from langchain_chroma import Chroma
from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

vector_store = Chroma(
    collection_name="team3_chunks",
    persist_directory="chroma_db",
    embedding_function=HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        encode_kwargs={"normalize_embeddings": True},
    ),
)

stored = vector_store.get()
all_documents = [
    Document(page_content=text, metadata=meta)
    for text, meta in zip(stored["documents"], stored["metadatas"])
]


def hybrid_search(query: str, k: int = 5):
    """Keyword (BM25) + meaning (vector) search, merged 50/50."""
    ensemble = EnsembleRetriever(
        retrievers=[
            BM25Retriever.from_documents(all_documents, k=k),
            vector_store.as_retriever(search_kwargs={"k": k}),
        ],
        weights=[0.5, 0.5],
    )
    return ensemble.invoke(query)

