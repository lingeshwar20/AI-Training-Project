
import os

from docling.document_converter import (
    DocumentConverter,
    PdfFormatOption
)

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions

from docling_core.types.doc import PictureItem, TableItem

pdf_path = "data/Multimodal sample.pdf"

output_dir = "data"
image_dir = "data/extracted_images"

os.makedirs(output_dir, exist_ok=True)
os.makedirs(image_dir, exist_ok=True)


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

print("Starting PDF conversion...")

result = converter.convert(pdf_path)

doc = result.document

print("PDF converted successfully!")
markdown_content = doc.export_to_markdown()

output_file = os.path.join(
    output_dir,
    "extracted_content.md"
)

with open(output_file, "w", encoding="utf-8") as file:
    file.write(markdown_content)

print("Markdown file saved!")

picture_count = 0
table_count = 0


for element, level in doc.iterate_items():

   
    if isinstance(element, PictureItem):

        picture_count += 1

        image = element.get_image(doc)

        if image is not None:

            image_path = os.path.join(
                image_dir,
                f"picture_{picture_count}.png"
            )

            image.save(image_path)

            print("Picture saved:", image_path)


    
    elif isinstance(element, TableItem):

        table_count += 1

        df = element.export_to_dataframe(doc)

        table_path = os.path.join(
            output_dir,
            f"table_{table_count}.csv"
        )

        df.to_csv(table_path, index=False)

        print("Table saved:", table_path)

print("\n========== EXTRACTION SUMMARY ==========")

print("Total pages:", len(doc.pages))
print("Total pictures:", picture_count)
print("Total tables:", table_count)

print("Markdown file:", output_file)

print("========================================")

print("PDF extraction completed!")
