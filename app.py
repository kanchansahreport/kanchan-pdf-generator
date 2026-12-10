
import streamlit as st
import io
import zipfile
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape

st.set_page_config(
    page_title="Kanchan PDF Generator",
    page_icon="📄",
    layout="centered"
)

st.title("📄 Kanchan Bulk PDF Generator")
st.write("Generate up to 500 PDF files in one click.")

text = st.text_area(
    "Enter your PDF content",
    height=200,
    placeholder="Type your text here..."
)

quantity = st.number_input(
    "Number of PDFs",
    min_value=1,
    max_value=500,
    value=10,
    step=1
)

prefix = st.text_input("PDF file name", "Kanchan")

if st.button("Generate PDFs", type="primary"):
    if not text.strip():
        st.error("Please enter some text first.")
    else:
        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(
            zip_buffer, "w",
            zipfile.ZIP_DEFLATED
        ) as zip_file:

            for i in range(1, int(quantity) + 1):
                pdf_buffer = io.BytesIO()

                doc = SimpleDocTemplate(
                    pdf_buffer,
                    pagesize=A4
                )

                styles = getSampleStyleSheet()
                story = [
                    Paragraph(
                        escape(text).replace("\n", "<br/>"),
                        styles["Normal"]
                    ),
                    Spacer(1, 12)
                ]

                doc.build(story)

                zip_file.writestr(
                    f"{prefix}{i}.pdf",
                    pdf_buffer.getvalue()
                )

        zip_buffer.seek(0)

        st.success(f"{quantity} PDFs generated successfully!")

        st.download_button(
            "📥 Download All PDFs (ZIP)",
            data=zip_buffer,
            file_name="Kanchan_PDFs.zip",
            mime="application/zip"
        )
