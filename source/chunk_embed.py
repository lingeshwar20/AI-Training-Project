import os

from docling.document_converter import (
    DocumentConverter,
    PdfFormatOption
)

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.chunking import HybridChunker
from docling_core.types.doc import PictureItem

from sentence_transformers import SentenceTransformer

import chromadb


PDF_PATH = "data/Multimodal sample.pdf"
IMAGE_DIR = "data/extracted_images"
CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "team3_chunks"

SOURCE_NAME = os.path.basename(PDF_PATH)


if not os.path.exists(PDF_PATH):
    raise FileNotFoundError(f"PDF not found: {PDF_PATH}")

pipeline_options = PdfPipelineOptions(
    do_ocr=True,
    do_table_structure=True,
    generate_picture_images=True,
    generate_page_images=True,
    images_scale=1.0,
    do_picture_classification=True,
    do_picture_description=True
)

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_options=pipeline_options
        )
    }
)

print("\n========== PDF CONVERSION ==========")
result = converter.convert(PDF_PATH)
doc = result.document
print("PDF conversion completed!")


print("\n========== DOCUMENT CHUNKING ==========")

chunker = HybridChunker(
    max_tokens=512,
    merge_peers=True,
    repeat_table_header=True
)

chunks = list(chunker.chunk(doc))
print("Text/table chunks:", len(chunks))

texts = []
ids = []
metadatas = []

for index, chunk in enumerate(chunks):

    chunk_text = chunker.contextualize(chunk)
    headings = chunk.meta.headings or []

    pages = set()
    labels = set()

    for item in chunk.meta.doc_items:
        labels.add(str(getattr(item.label, "value", item.label)))
        for prov in item.prov:
            pages.add(prov.page_no)

    chunk_type = "table" if "table" in labels else "text"

    texts.append(chunk_text)
    ids.append(f"chunk_{index}")
    metadatas.append({
        "chunk_index": index,
        "type": chunk_type,
        "headings": " > ".join(headings),
        "pages": ",".join(str(p) for p in sorted(pages)),
        "labels": ",".join(sorted(labels)),
        "image_path": "",
        "source": SOURCE_NAME
    })


print("\n========== PICTURE CHUNKS ==========")

picture_count = 0

for element, level in doc.iterate_items():

    if isinstance(element, PictureItem):

        picture_count += 1

        description = ""
        meta = getattr(element, "meta", None)
        if meta is not None and getattr(meta, "description", None) is not None:
            desc = meta.description
            description = getattr(desc, "text", None) or str(desc)

        if not description.strip():
            print(f"Picture {picture_count}: no description, skipped")
            continue

        page_no = element.prov[0].page_no if element.prov else ""
        image_path = f"{IMAGE_DIR}/picture_{picture_count}.png"

        texts.append(f"Image description (page {page_no}): {description}")
        ids.append(f"picture_{picture_count}")
        metadatas.append({
            "chunk_index": len(texts) - 1,
            "type": "picture",
            "headings": "",
            "pages": str(page_no),
            "labels": "picture",
            "image_path": image_path,
            "source": SOURCE_NAME
        })

        print(f"Picture {picture_count} (page {page_no}): {description[:100]}")

print("Picture chunks added:", sum(1 for m in metadatas if m["type"] == "picture"))


print("\n========== EMBEDDING GENERATION ==========")

embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

embeddings = embedding_model.encode(
    texts,
    normalize_embeddings=True
)

print("Total items:", len(texts))
print("Embedding shape:", embeddings.shape)


print("\n========== CHROMADB STORAGE ==========")

client = chromadb.PersistentClient(path=CHROMA_PATH)

try:
    client.delete_collection(COLLECTION_NAME)
    print("Previous collection deleted.")
except Exception:
    print("No previous collection found. Creating a new one.")

collection = client.create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

if len(texts) > 0:
    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )
    print("Chunks and embeddings stored successfully!")
else:
    print("Nothing to store.")


print("\n========== METADATA VERIFICATION ==========")

stored_data = collection.get(include=["documents", "metadatas"])

for index, metadata in enumerate(stored_data["metadatas"]):
    print(f"\nStored item {index + 1}: {metadata['type']} | pages {metadata['pages']}")
    print("Metadata:", metadata)


print("\n========== CHROMADB SUMMARY ==========")
print("Collection:", collection.name)
print("Source:", SOURCE_NAME)
print("Stored items:", collection.count())
print("Chunking and embedding completed!")