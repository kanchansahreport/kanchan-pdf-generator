



import streamlit as st
import io
import zipfile
import re
import hmac
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(
    page_title="Kanchan Bulk PDF Generator",
    page_icon="📄"
)

# PASSWORD LOGIN
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

def login():
    st.title("🔐 Kanchan PDF Generator")
    st.subheader("Login Required")

    password = st.text_input(
        "Enter Password",
        type="password"
    )

    if st.button("Login", type="primary"):
        if hmac.compare_digest(
            password,
            st.secrets["APP_PASSWORD"]
        ):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect password!")

if not st.session_state.authenticated:
    login()
    st.stop()

# MAIN PDF GENERATOR
st.title("📄 Kanchan Bulk PDF Generator")
st.write("Generate up to 500 PDFs with different questions.")

if st.button("Logout"):
    st.session_state.authenticated = False
    st.rerun()

title = st.text_input("Common PDF Title")

filename = st.text_input(
    "PDF File Name",
    placeholder="Expedia"
)

content = st.text_area(
    "Common PDF Content",
    height=250
)

questions = st.text_area(
    "Enter Questions (one question per line)",
    height=250
)

if st.button("Generate PDFs", type="primary"):

    question_list = [
        q.strip() for q in questions.splitlines()
        if q.strip()
    ]

    safe_prefix = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        filename.strip()
    ).strip("_")

    if not title.strip():
        st.error("Enter a PDF title.")
    elif not safe_prefix:
        st.error("Enter a PDF file name.")
    elif not content.strip():
        st.error("Enter common PDF content.")
    elif not question_list:
        st.error("Enter at least one question.")
    elif len(question_list) > 500:
        st.error("Maximum 500 questions allowed.")
    else:
        zip_buffer = io.BytesIO()
        styles = getSampleStyleSheet()

        with zipfile.ZipFile(
            zip_buffer,
            "w",
            zipfile.ZIP_DEFLATED
        ) as zip_file:

            progress = st.progress(0)

            for i, question in enumerate(
                question_list, 1
            ):
                pdf_buffer = io.BytesIO()

                doc = SimpleDocTemplate(
                    pdf_buffer,
                    pagesize=A4
                )

                story = [
                    Paragraph(
                        escape(title),
                        styles["Title"]
                    ),
                    Spacer(1, 20),
                    Paragraph(
                        escape(question),
                        styles["Heading2"]
                    ),
                    Spacer(1, 20),
                    Paragraph(
                        escape(content).replace(
                            "\n", "<br/>"
                        ),
                        styles["Normal"]
                    )
                ]

                doc.build(story)

                pdf_name = f"{safe_prefix}{i}.pdf"

                zip_file.writestr(
                    pdf_name,
                    pdf_buffer.getvalue()
                )

                progress.progress(
                    i / len(question_list)
                )

        zip_buffer.seek(0)

        st.success(
            f"{len(question_list)} PDFs generated successfully!"
        )

        st.download_button(
            "📥 Download All PDFs",
            data=zip_buffer.getvalue(),
            file_name=f"{safe_prefix}_PDFs.zip",
            mime="application/zip"
        )
