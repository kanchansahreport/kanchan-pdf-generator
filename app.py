
import streamlit as st
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.utils import simpleSplit
from xml.sax.saxutils import escape
from io import BytesIO
import zipfile
import re


st.set_page_config(
    page_title="Kanchan PDF Generator",
    page_icon="📄",
    layout="wide"
)

st.title("Kanchan PDF Generator")
st.write("Enter your topic and keywords to generate PDF content.")


QUESTION_PATTERNS = [
    "What is {keyword}?",
    "Why is {keyword} important?",
    "What are the main benefits of {keyword}?",
    "How does {keyword} work?",
    "What are the key features of {keyword}?",
    "Who can benefit from {keyword}?",
    "When should you consider {keyword}?",
    "How can you choose the right {keyword}?",
    "What should you know about {keyword}?",
    "What makes {keyword} useful?",
    "What are the common uses of {keyword}?",
    "How can {keyword} improve everyday life?",
    "What factors should you consider about {keyword}?",
    "What are the different types of {keyword}?",
    "How do you get started with {keyword}?",
    "What are the important points about {keyword}?",
    "How can you make the most of {keyword}?",
    "What are the common mistakes related to {keyword}?",
    "How can you maintain {keyword}?",
    "What should beginners know about {keyword}?",
    "What are the advantages of {keyword}?",
    "Are there any limitations of {keyword}?",
    "How can you compare different {keyword} options?",
    "What makes a good {keyword}?",
    "How can you use {keyword} effectively?",
    "What are the latest trends related to {keyword}?",
    "How can you find reliable information about {keyword}?",
    "What should you check before choosing {keyword}?",
    "How can {keyword} meet your needs?",
    "What is the future of {keyword}?",
    "How can you get better results with {keyword}?",
    "What are the essential elements of {keyword}?",
    "How does {keyword} fit into daily routines?",
    "What are the most useful tips about {keyword}?",
    "How can you understand {keyword} better?",
    "What should you avoid when considering {keyword}?",
    "How can you evaluate {keyword}?",
    "What are the practical applications of {keyword}?",
    "How can you make an informed decision about {keyword}?",
    "What are the key takeaways about {keyword}?",
    "Why do people choose {keyword}?",
    "How can you get the best value from {keyword}?",
    "What makes {keyword} different?",
    "How can you learn more about {keyword}?",
    "What are the important considerations for {keyword}?",
    "How can {keyword} support your goals?",
    "What should you look for in {keyword}?",
    "How can you use {keyword} responsibly?",
    "What is worth remembering about {keyword}?",
    "How can you make a smart choice about {keyword}?"
]


ANSWER_TEMPLATES = [
    "{keyword} is an important subject that can be useful in different situations. Understanding its basic purpose helps people make better-informed decisions. It is always helpful to consider your needs before choosing an option.",
    "The importance of {keyword} depends on how it is used and what someone wants to achieve. Learning about its features, uses, and limitations can help people understand its value.",
    "There are several benefits associated with {keyword}. The right approach depends on individual requirements, available options, and the purpose for which it is being considered.",
    "To understand {keyword}, start by learning its basic features and common uses. Compare relevant information and choose an approach that matches your requirements.",
    "A good understanding of {keyword} can make the decision-making process easier. Focus on quality, usefulness, reliability, and the specific features that matter to you.",
    "People may choose {keyword} for different reasons. Before making a decision, consider your expectations, compare available choices, and review reliable information.",
    "The best way to approach {keyword} is to understand your requirements first. Research the available options and pay attention to important details before proceeding.",
    "When learning about {keyword}, it is useful to focus on practical information. Consider its advantages, possible limitations, and how it fits your everyday needs.",
    "Choosing the right option related to {keyword} requires careful consideration. Look at the available features, compare alternatives, and make a decision based on your priorities.",
    "Overall, {keyword} can offer useful possibilities when approached thoughtfully. Learning the basics and understanding your own needs are important steps."
]


def clean_text(text):
    return escape(str(text).strip())


def make_questions(keyword):
    questions = []
    for pattern in QUESTION_PATTERNS:
        questions.append(pattern.format(keyword=keyword))
    return questions


def make_answer(keyword, question_number):
    template = ANSWER_TEMPLATES[
        (question_number - 1) % len(ANSWER_TEMPLATES)
    ]
    return template.format(keyword=keyword)


def generate_content(topic, keyword):
    content = []

    questions = make_questions(keyword)

    for number, question in enumerate(questions, start=1):
        answer = make_answer(keyword, number)

        content.append({
            "question": question,
            "answer": answer
        })

    return content


def create_pdf(topic, keyword, content):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch
    )

    navy = colors.HexColor("#102C54")

    styles = getSampleStyleSheet()

    topic_style = ParagraphStyle(
        "TopicStyle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=26,
        textColor=navy,
        alignment=TA_LEFT,
        spaceAfter=14
    )

    keyword_style = ParagraphStyle(
        "KeywordStyle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=20,
        textColor=navy,
        alignment=TA_LEFT,
        spaceBefore=8,
        spaceAfter=12
    )

    question_style = ParagraphStyle(
        "QuestionStyle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=18,
        textColor=navy,
        alignment=TA_LEFT,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    answer_style = ParagraphStyle(
        "AnswerStyle",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=16,
        textColor=colors.HexColor("#222222"),
        alignment=TA_LEFT,
        spaceAfter=10
    )

    story = []

    story.append(
        Paragraph(clean_text(topic), topic_style)
    )

    story.append(
        Paragraph("Keyword: " + clean_text(keyword), keyword_style)
    )

    story.append(Spacer(1, 8))

    for item in content:
        story.append(
            Paragraph(clean_text(item["question"]), question_style)
        )

        story.append(
            Paragraph(clean_text(item["answer"]), answer_style)
        )

    doc.build(story)
    buffer.seek(0)

    return buffer


st.subheader("Enter Details")

topic = st.text_input(
    "Topic",
    placeholder="Enter your topic"
)

keywords_text = st.text_area(
    "Enter Keywords",
    placeholder="Enter one keyword per line",
    height=180
)

output_type = st.radio(
    "Choose PDF Output",
    ["Combined PDF", "Separate PDFs in ZIP"],
    horizontal=True
)

if st.button("Generate PDF", type="primary"):

    keywords = [
        line.strip()
        for line in keywords_text.splitlines()
        if line.strip()
    ]

    if not topic.strip():
        st.error("Please enter a topic.")

    elif not keywords:
        st.error("Please enter at least one keyword.")

    else:
        with st.spinner("Generating your PDF..."):

            pdf_files = []

            for keyword in keywords:
                content = generate_content(topic, keyword)
                pdf_buffer = create_pdf(
                    topic,
                    keyword,
                    content
                )

                safe_name = re.sub(
                    r"[^a-zA-Z0-9_-]+",
                    "_",
                    keyword
                )

                pdf_files.append(
                    (safe_name + ".pdf", pdf_buffer.getvalue())
                )

            if output_type == "Combined PDF":

                combined_buffer = BytesIO()

                doc = SimpleDocTemplate(
                    combined_buffer,
                    pagesize=A4,
                    rightMargin=0.65 * inch,
                    leftMargin=0.65 * inch,
                    topMargin=0.65 * inch,
                    bottomMargin=0.65 * inch
                )

                navy = colors.HexColor("#102C54")
                styles = getSampleStyleSheet()

                topic_style = ParagraphStyle(
                    "CombinedTopic",
                    parent=styles["Title"],
                    fontName="Helvetica-Bold",
                    fontSize=20,
                    leading=26,
                    textColor=navy,
                    alignment=TA_LEFT,
                    spaceAfter=14
                )

                keyword_style = ParagraphStyle(
                    "CombinedKeyword",
                    parent=styles["Heading2"],
                    fontName="Helvetica-Bold",
                    fontSize=15,
                    leading=20,
                    textColor=navy,
                    alignment=TA_LEFT,
                    spaceAfter=12
                )

                question_style = ParagraphStyle(
                    "CombinedQuestion",
                    parent=styles["Heading2"],
                    fontName="Helvetica-Bold",
                    fontSize=13,
                    leading=18,
                    textColor=navy,
                    alignment=TA_LEFT,
                    spaceBefore=12,
                    spaceAfter=6,
                    keepWithNext=True
                )

                answer_style = ParagraphStyle(
                    "CombinedAnswer",
                    parent=styles["BodyText"],
                    fontName="Helvetica",
                    fontSize=10.5,
                    leading=16,
                    alignment=TA_LEFT,
                    spaceAfter=10
                )

                story = []

                for index, keyword in enumerate(keywords):

                    if index > 0:
                        story.append(PageBreak())

                    story.append(
                        Paragraph(clean_text(topic), topic_style)
                    )

                    story.append(
                        Paragraph(
                            "Keyword: " + clean_text(keyword),
                            keyword_style
                        )
                    )

                    content = generate_content(topic, keyword)

                    for item in content:
                        story.append(
                            Paragraph(
                                clean_text(item["question"]),
                                question_style
                            )
                        )

                        story.append(
                            Paragraph(
                                clean_text(item["answer"]),
                                answer_style
                            )
                        )

                doc.build(story)
                combined_buffer.seek(0)

                st.success("Your combined PDF is ready!")

                st.download_button(
                    "Download Combined PDF",
                    data=combined_buffer,
                    file_name="Kanchan_Combined_Content.pdf",
                    mime="application/pdf"
                )

            else:
                zip_buffer = BytesIO()

                with zipfile.ZipFile(
                    zip_buffer,
                    "w",
                    zipfile.ZIP_DEFLATED
                ) as zip_file:

                    for filename, pdf_data in pdf_files:
                        zip_file.writestr(filename, pdf_data)

                zip_buffer.seek(0)

                st.success("Your ZIP file is ready!")

                st.download_button(
                    "Download ZIP",
                    data=zip_buffer,
                    file_name="Kanchan_PDFs.zip",
                    mime="application/zip"
                )

