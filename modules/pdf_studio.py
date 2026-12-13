import streamlit as st
from pypdf import PdfReader, PdfWriter
from PIL import Image
from io import BytesIO
import zipfile

def render_pdf_studio():

    st.title("PDF Studio Pro")
    st.write("Merge PDFs, split pages and convert images to PDF.")

    operation = st.selectbox(
        "Select Operation",
        ["Merge PDFs", "Split PDF", "Image to PDF"]
    )

    if operation == "Merge PDFs":
        files = st.file_uploader(
            "Upload PDF files",
            type=["pdf"],
            accept_multiple_files=True
        )

        if st.button("Merge PDFs"):
            if not files or len(files) < 2:
                st.warning("Upload at least two PDF files.")
                return

            writer = PdfWriter()

            for file in files:
                writer.append(PdfReader(file))

            output = BytesIO()
            writer.write(output)

            st.download_button(
                "Download Merged PDF",
                output.getvalue(),
                "merged.pdf",
                "application/pdf"
            )

    elif operation == "Split PDF":
        file = st.file_uploader("Upload PDF", type=["pdf"])

        if file and st.button("Split PDF"):
            reader = PdfReader(file)
            archive = BytesIO()

            with zipfile.ZipFile(archive, "w") as z:
                for i, page in enumerate(reader.pages):
                    writer = PdfWriter()
                    writer.add_page(page)

                    output = BytesIO()
                    writer.write(output)
                    z.writestr(f"page_{i+1}.pdf", output.getvalue())

            st.download_button(
                "Download Split Pages",
                archive.getvalue(),
                "split_pages.zip",
                "application/zip"
            )

    else:
        file = st.file_uploader(
            "Upload Image",
            type=["png", "jpg", "jpeg"]
        )

        if file and st.button("Convert to PDF"):
            image = Image.open(file).convert("RGB")
            output = BytesIO()
            image.save(output, format="PDF")

            st.download_button(
                "Download PDF",
                output.getvalue(),
                "converted.pdf",
                "application/pdf"
            )
