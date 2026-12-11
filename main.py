import os
import sys
import subprocess

sys.path.append("source")

if not os.path.exists("chroma_db"):
    print("No index found. Building it first...")
    subprocess.run([sys.executable, "source/chunk_embed.py"], check=True)

from rag_langfuse import ask  # type: ignore

def show(result):
    print("\nAnswer:", result["answer"])
    if result.get("references"):
        print("References:")
        for r in result["references"]:
            print("  -", r)
    if result["sources"]:
        print("Sources:")
        for s in result["sources"]:
            line = f"  - page {s['page']} | {s['type']} | score {s['score']}"
            if s["image"]:
                line += f" | image: {s['image']}"
            print(line)
    if result.get("web_results"):
        print("\nWeb results (not from the document):")
        for w in result["web_results"]:
            print(f"  - {w['title']}\n    {w['url']}\n    {w['snippet']}")


if __name__ == "__main__":
    print("Multimodal RAG over the PDF. Type 'exit' to quit.")

    while True:
        question = input("\nAsk a question: ").strip()

        if question.lower() == "exit":
            break
        if not question:
            continue

        show(ask(question, use_web=True))