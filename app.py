

import streamlit as st
import io
import zipfile
import re
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

st.set_page_config(
    page_title="Kanchan Bulk PDF Generator",
    page_icon="📄"
)

st.title("📄 Kanchan Bulk PDF Generator")
st.write("Generate up to 500 PDFs with unique keywords.")

title = st.text_input("Common PDF Title")
content = st.text_area("Common PDF Content", height=220)

keywords = st.text_area(
    "Enter different keywords (one keyword per line)",
    height=220,
    placeholder="Expedia teléfono\nExpedia atención\nExpedia reservas"
)

if st.button("Generate PDFs", type="primary"):
    keyword_list = [
        k.strip() for k in keywords.splitlines() if k.strip()
    ]

    if not title.strip():
        st.error("Please enter a PDF title.")
    elif not content.strip():
        st.error("Please enter PDF content.")
    elif not keyword_list:
        st.error("Please enter at least one keyword.")
    elif len(keyword_list) > 500:
        st.error("Maximum 500 keywords are allowed.")
    else:
        zip_buffer = io.BytesIO()
        styles = getSampleStyleSheet()

        title_style = styles["Title"]
        body_style = styles["Normal"]
        keyword_style = ParagraphStyle(
            "Keyword",
            parent=styles["Heading2"]
        )

        with zipfile.ZipFile(
            zip_buffer, "w", zipfile.ZIP_DEFLATED
        ) as zip_file:

            progress = st.progress(0)

            for i, keyword in enumerate(keyword_list, 1):
                pdf_buffer = io.BytesIO()

                doc = SimpleDocTemplate(
                    pdf_buffer,
                    pagesize=A4
                )

                story = [
                    Paragraph(escape(title), title_style),
                    Spacer(1, 20),
                    Paragraph(
                        escape(content).replace("\n", "<br/>"),
                        body_style
                    ),
                    Spacer(1, 20),
                    Paragraph("Keyword: " + escape(keyword),
                              keyword_style)
                ]

                doc.build(story)

                safe_keyword = re.sub(
                    r"[^a-zA-Z0-9_-]+", "_", keyword
                ).strip("_")[:50]

                filename = f"PDF_{i:03d}_{safe_keyword or 'keyword'}.pdf"

                zip_file.writestr(
                    filename,
                    pdf_buffer.getvalue()
                )

                progress.progress(i / len(keyword_list))

        zip_buffer.seek(0)

        st.success(
            f"Successfully generated {len(keyword_list)} PDFs!"
        )

        st.download_button(
            "📥 Download All PDFs (ZIP)",
            data=zip_buffer.getvalue(),
            file_name="Kanchan_Bulk_PDFs.zip",
            mime="application/zip"
        )
