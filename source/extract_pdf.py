from pathlib import Path

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc import PictureItem, TableItem

PDF_PATH = Path("data/Multimodal sample.pdf")
OUTPUT_DIR = Path("data")
IMAGE_DIR = OUTPUT_DIR / "extracted_images"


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


def save_pictures_and_tables(doc):
    pictures = tables = 0

    for element, _ in doc.iterate_items():
        if isinstance(element, PictureItem):
            pictures += 1
            image = element.get_image(doc)
            if image is not None:
                image.save(IMAGE_DIR / f"picture_{pictures}.png")

        elif isinstance(element, TableItem):
            tables += 1
            element.export_to_dataframe(doc).to_csv(
                OUTPUT_DIR / f"table_{tables}.csv", index=False
            )

    return pictures, tables


if __name__ == "__main__":
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    doc = convert_pdf(PDF_PATH)

    markdown_file = OUTPUT_DIR / "extracted_content.md"
    markdown_file.write_text(doc.export_to_markdown(), encoding="utf-8")

    pictures, tables = save_pictures_and_tables(doc)

    print(f"Pages: {len(doc.pages)} | Pictures: {pictures} | Tables: {tables}")
    print(f"Markdown saved to {markdown_file}")