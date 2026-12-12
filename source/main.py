from rag_langfuse import ask


def show(result):
    print("\nAnswer:", result["answer"])

    if result["references"]:
        print("References:")
        for ref in result["references"]:
            print("  -", ref)

    if result["sources"]:
        print("Sources:")
        for s in result["sources"]:
            image = f" | image: {s['image']}" if s["image"] else ""
            print(f"  - page {s['page']} | {s['type']} | score {s['score']}{image}")

    if result["web_results"]:
        print("\nWeb results (not from the document):")
        for w in result["web_results"]:
            print(f"  - {w['title']}\n    {w['url']}\n    {w['snippet']}")


if __name__ == "__main__":
    print("Multimodal RAG over the PDF. Type 'exit' to quit.")

    while (question := input("\nAsk a question: ").strip()).lower() != "exit":
        if question:
            show(ask(question, use_web=True))