import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langfuse.langchain import CallbackHandler
from pydantic import BaseModel, Field

from reranking import search_and_rerank
from safe_search import safe_web_search

load_dotenv()

SCORE_CUTOFF = 0.0
NOT_FOUND = "Sorry, this is not available in the document."


class RagAnswer(BaseModel):
    answer: str = Field(description="Answer using only the context")
    references: list[str] = Field(description="Page and section heading of each chunk used, e.g. 'Page 4 - 4. Crop-condition trends'")

prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Answer only from the context. Use only numbers and facts that appear in it; do not infer or estimate. "
     f"If the answer is not in the context, say: '{NOT_FOUND}' "
     "In references, list the page and section heading of every chunk you used.\n\nContext:\n{context}"),
    ("human", "{question}"),
])

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", api_key=os.getenv("GEMINI_API_KEY"))
chain = prompt | llm.with_structured_output(RagAnswer)

config = {
    "callbacks": [CallbackHandler()],
    "metadata": {"langfuse_session_id": "team3_session_1", "langfuse_user_id": "team3"},
}


def ask(question: str, use_web: bool = False):
    """Rerank PDF chunks, answer from them with page references; web results are shown separately."""
    web_results = safe_web_search(question) if use_web else []

    docs = [d for d in search_and_rerank(question) if d.metadata["rerank_score"] > SCORE_CUTOFF]
    if not docs:
        return {"answer": NOT_FOUND, "references": [], "sources": [], "web_results": web_results}

    context = "\n\n".join(
        f"[page {d.metadata['pages']} | {d.metadata['type']} | {d.metadata['headings']}]\n{d.page_content}"
        for d in docs
    )
    response = chain.invoke({"context": context, "question": question}, config=config)

    sources = [
        {
            "page": d.metadata["pages"],
            "type": d.metadata["type"],
            "image": d.metadata["image_path"],
            "score": round(d.metadata["rerank_score"], 3),
        }
        for d in docs
    ]
    return {
        "answer": response.answer,
        "references": response.references,
        "sources": sources,
        "web_results": web_results,
    }
