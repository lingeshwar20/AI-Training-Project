from pathlib import Path

import chromadb
from docling.chunking import HybridChunker
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc import PictureItem
from sentence_transformers import SentenceTransformer

PDF_PATH = Path("data/Multimodal sample.pdf")
IMAGE_DIR = Path("data/extracted_images")
CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "team3_chunks"


def convert_pdf(pdf_path):
    options = PdfPipelineOptions(
        generate_picture_images=True,
        do_picture_classification=True,
        do_picture_description=True,
    )
    converter = DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
    )
    return converter.convert(pdf_path).document


def text_and_table_chunks(doc):
    """HybridChunker output -> (id, text, metadata) records."""
    chunker = HybridChunker(max_tokens=512, merge_peers=True, repeat_table_header=True)
    records = []

    for i, chunk in enumerate(chunker.chunk(doc)):
        items = chunk.meta.doc_items
        pages = sorted({p.page_no for item in items for p in item.prov})
        is_table = any(str(item.label).endswith("table") for item in items)

        records.append((
            f"chunk_{i}",
            chunker.contextualize(chunk),
            {
                "type": "table" if is_table else "text",
                "headings": " > ".join(chunk.meta.headings or []),
                "pages": ",".join(map(str, pages)),
                "image_path": "",
                "source": PDF_PATH.name,
            },
        ))
    return records


def picture_chunks(doc):
    """Each picture's AI description becomes a searchable chunk with its image path."""
    records = []
    picture_no = 0

    for element, _ in doc.iterate_items():
        if not isinstance(element, PictureItem):
            continue
        picture_no += 1  # same numbering as extract_pdf.py

        description = getattr(getattr(element.meta, "description", None), "text", "")
        if not description:
            continue

        page = element.prov[0].page_no
        records.append((
            f"picture_{picture_no}",
            f"Image description (page {page}): {description}",
            {
                "type": "picture",
                "headings": "",
                "pages": str(page),
                "image_path": str(IMAGE_DIR / f"picture_{picture_no}.png"),
                "source": PDF_PATH.name,
            },
        ))
    return records


def store(records):
    ids, texts, metadatas = zip(*records)
    embeddings = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2").encode(
        list(texts), normalize_embeddings=True
    )

    client = chromadb.PersistentClient(path=CHROMA_PATH)
    if COLLECTION_NAME in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION_NAME)

    collection = client.create_collection(COLLECTION_NAME, metadata={"hnsw:space": "cosine"})
    collection.add(
        ids=list(ids),
        documents=list(texts),
        embeddings=embeddings.tolist(),
        metadatas=list(metadatas),
    )
    return collection.count()


if __name__ == "__main__":
    doc = convert_pdf(PDF_PATH)
    records = text_and_table_chunks(doc) + picture_chunks(doc)
    print(f"Stored {store(records)} items in '{COLLECTION_NAME}'")