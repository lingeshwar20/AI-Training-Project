import os
from dotenv import load_dotenv
from safe_search import safe_web_search
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langfuse.langchain import CallbackHandler
from pydantic import BaseModel, Field

from reranking import search_and_rerank

load_dotenv()


class RagAnswer(BaseModel):
    answer: str = Field(description="Answer using only the context")
    references: list[str] = Field(description="Page numbers and section headings used, e.g. 'Page 4 - 4. Crop-condition trends'")


langfuse_handler = CallbackHandler()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0
)

prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are an assistant that answers only from the provided context. "
     "Use only numbers and facts that appear in the context. Do not infer or estimate values. "
     "If the answer is not in the context, say: 'Sorry, this is not available in the document.' "
     "In references, list the page number and section heading of every chunk you used.\n\nContext:\n{context}"),
    ("human", "{question}")
])

structured_llm = llm.with_structured_output(RagAnswer)
chain = prompt | structured_llm

SCORE_CUTOFF = 0.0

def ask(question: str, use_web: bool = False):
    web_results = safe_web_search(question) if use_web else []

    docs = search_and_rerank(question, k=5, top_n=3)
    docs = [d for d in docs if d.metadata["rerank_score"] > SCORE_CUTOFF]

    if not docs:
        return {
            "answer": "Sorry, this is not available in the document.",
            "references": [],
            "sources": [],
            "web_results": web_results
        }

    context = "\n\n".join(
        f"[page {d.metadata.get('pages')} | {d.metadata.get('type')} | {d.metadata.get('headings')}]\n{d.page_content}"
        for d in docs
    )

    conf = {
        "callbacks": [langfuse_handler],
        "metadata": {
            "langfuse_session_id": "team3_session_1",
            "langfuse_user_id": "team3"
        }
    }

    response = chain.invoke({"context": context, "question": question}, config=conf)

    sources = [
        {
            "page": d.metadata.get("pages"),
            "type": d.metadata.get("type"),
            "image": d.metadata.get("image_path"),
            "score": round(d.metadata["rerank_score"], 3),
        }
        for d in docs
    ]

    return {
        "answer": response.answer,
        "references": response.references,
        "sources": sources,
        "web_results": web_results
    }


if __name__ == "__main__":
    for q in [
        "What does a low positive NDVI value suggest?",
        "Who won the cricket world cup?",
    ]:
        result = ask(q)
        print(f"\nQ: {q}")
        print("A:", result["answer"])
        print("References:", result["references"])
        print("Sources:", result["sources"])