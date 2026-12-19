
import streamlit as st
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_LEFT
from reportlab.lib import colors
from xml.sax.saxutils import escape
from io import BytesIO
import zipfile
import csv
import re

st.set_page_config(
    page_title="Kanchan PDF Generator",
    layout="wide"
)

NAVY = "#102C54"

st.title("Kanchan PDF Generator")
st.caption("Spanish SEO Content Generator • Bulk Keywords • PDF Export")

if "generated" not in st.session_state:
    st.session_state.generated = []

if "keywords" not in st.session_state:
    st.session_state.keywords = ""


# ---------------- SEO QUESTIONS ----------------

QUESTIONS = [
    "¿Cómo puedo hablar con una persona en vivo en {brand}?",
    "¿Cómo puedo comunicarme con atención al cliente de {brand}?",
    "¿Cómo llamar a {brand} desde México?",
    "¿Cómo contactar con un agente en vivo de {brand}?",
    "¿Cómo puedo hablar con un representante humano de {brand}?",
    "¿Cuál es la mejor manera de contactar con {brand}?",
    "¿Cómo recibir asistencia personalizada de {brand}?",
    "¿Cómo puedo resolver un problema con mi reservación?",
    "¿Cómo solicitar ayuda con una reserva de {brand}?",
    "¿Cómo cambiar una reservación en {brand}?",
    "¿Cómo cancelar una reserva de {brand}?",
    "¿Cómo puedo solicitar un reembolso?",
    "¿Cómo consultar el estado de mi reservación?",
    "¿Cómo puedo modificar los datos de mi vuelo?",
    "¿Cómo obtener ayuda con el equipaje?",
    "¿Cómo resolver problemas durante el check-in?",
    "¿Cómo comunicarme con un asesor de servicio al cliente?",
    "¿Cómo hablar con un agente sobre un vuelo?",
    "¿Cómo recibir ayuda con un boleto de avión?",
    "¿Cómo verificar los detalles de una reservación?",
    "¿Cómo solicitar asistencia para un viaje?",
    "¿Cómo puedo recibir atención en español?",
    "¿Cómo contactar con un representante por teléfono?",
    "¿Cómo solucionar un error en mi reservación?",
    "¿Qué hacer si no puedo acceder a mi itinerario?",
    "¿Cómo pedir información sobre cambios de vuelo?",
    "¿Cómo consultar las políticas de equipaje?",
    "¿Cómo obtener ayuda con una cancelación?",
    "¿Cómo solicitar información sobre tarifas?",
    "¿Cómo puedo confirmar mi reservación?",
    "¿Cómo contactar con {brand} para una consulta urgente?",
    "¿Cómo recibir orientación antes de viajar?",
    "¿Cómo obtener ayuda con los datos del pasajero?",
    "¿Cómo solucionar un problema con mi boleto?",
    "¿Cómo comunicarme con un asesor de reservaciones?",
    "¿Cómo puedo consultar las opciones de atención al cliente?",
    "¿Cómo pedir ayuda con un vuelo retrasado?",
    "¿Cómo recibir asistencia si cambia mi itinerario?",
    "¿Cómo puedo hacer una consulta sobre mi viaje?",
    "¿Cómo obtener información sobre servicios adicionales?",
    "¿Cómo hablar con una persona real sobre mi reserva?",
    "¿Cómo puedo contactar con soporte al cliente?",
    "¿Cómo recibir ayuda para gestionar mi itinerario?",
    "¿Cómo solicitar información sobre el proceso de reembolso?",
    "¿Cómo resolver dudas sobre mi próximo viaje?",
    "¿Cómo puedo comunicarme desde otro país?",
    "¿Cómo recibir atención para modificar un boleto?",
    "¿Cómo consultar las opciones disponibles para mi reserva?",
    "¿Cómo obtener asistencia con una solicitud pendiente?",
    "¿Cómo encontrar ayuda para mi viaje con {brand}?"
]


# ---------------- ANSWER TEMPLATES ----------------

ANSWER_TEMPLATES = [
    "Si necesitas información sobre {keyword}, puedes comenzar revisando los datos de tu reservación y preparando el número de confirmación. Para recibir orientación, utiliza los canales oficiales de atención disponibles. Explica claramente tu situación y proporciona la información necesaria para identificar tu solicitud.",

    "Cuando tengas una consulta relacionada con {keyword}, explica claramente tu situación y proporciona los datos necesarios para identificar tu solicitud. Esto puede facilitar la orientación sobre los siguientes pasos y las opciones disponibles.",

    "Para gestionar una solicitud sobre {keyword}, conviene tener a mano el itinerario, el nombre del pasajero y cualquier comprobante relacionado. Describe el problema de forma concreta y consulta las opciones disponibles antes de realizar cualquier cambio.",

    "Si buscas ayuda con {keyword}, revisa primero la información de tu cuenta y los detalles del servicio contratado. Después, puedes consultar las alternativas de atención disponibles para conocer cómo continuar con tu solicitud.",

    "Una consulta sobre {keyword} puede requerir verificar las condiciones de la reserva, las fechas y los datos del pasajero. Mantener esta información organizada ayuda a explicar mejor tu caso y facilita la consulta.",

    "Para resolver dudas acerca de {keyword}, prepara una explicación breve de tu situación y conserva los documentos relacionados con tu viaje. Consulta las opciones de asistencia disponibles antes de realizar cualquier modificación.",

    "Si tu solicitud está relacionada con {keyword}, comprueba las condiciones aplicables y revisa si existe alguna actualización en tu itinerario. Identifica qué necesitas consultar y reúne la información correspondiente.",

    "Al solicitar información sobre {keyword}, es útil indicar qué necesitas cambiar, consultar o confirmar. Ten preparados los datos de la reserva para que la consulta sea más clara y organizada.",

    "Para obtener orientación sobre {keyword}, identifica primero el tipo de problema y reúne los documentos correspondientes. Una explicación detallada puede ayudar a comprender mejor tu situación y encontrar las opciones disponibles.",

    "Si necesitas gestionar {keyword}, revisa cuidadosamente las condiciones del servicio y guarda cualquier confirmación recibida. Comprueba la información disponible antes de continuar con tu solicitud."
]


# ---------------- GENERATE CONTENT ----------------

def generate_content(
    title,
    brand,
    topic,
    keyword,
    question_count,
    phone_number
):

    items = []

    for i in range(question_count):

        question = QUESTIONS[i].format(
            brand=brand
        )

        answer = ANSWER_TEMPLATES[
            i % len(ANSWER_TEMPLATES)
        ].format(
            keyword=f"{topic}: {keyword}"
        )

        items.append({
            "heading": question,
            "body": answer
        })

    return {
        "title": f"{title} - {topic} - {keyword}",
        "keyword": keyword,
        "phone_number": phone_number,
        "sections": items
    }


# ---------------- PDF CREATION ----------------

def make_pdf(document_items):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=48,
        leftMargin=48,
        topMargin=48,
        bottomMargin=48
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=23,
        textColor=colors.HexColor(NAVY),
        alignment=TA_LEFT,
        spaceAfter=20
    )

    question_style = ParagraphStyle(
        "QuestionH2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=19,
        textColor=colors.HexColor(NAVY),
        alignment=TA_LEFT,
        spaceBefore=14,
        spaceAfter=7
    )

    body_style = ParagraphStyle(
        "Answer",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        alignment=TA_LEFT,
        spaceAfter=10
    )

    phone_style = ParagraphStyle(
        "PhoneNumber",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=16,
        textColor=colors.HexColor(NAVY),
        alignment=TA_LEFT,
        spaceBefore=14,
        spaceAfter=10
    )

    story = []

    for doc_index, document in enumerate(document_items):

        story.append(
            Paragraph(
                escape(document["title"]),
                title_style
            )
        )

        for item in document["sections"]:

            story.append(
                Paragraph(
                    escape(item["heading"]),
                    question_style
                )
            )

            story.append(
                Paragraph(
                    escape(item["body"]),
                    body_style
                )
            )

            story.append(Spacer(1, 8))

        if document.get("phone_number"):
            story.append(
                Paragraph(
                    "<b>Teléfono:</b> " +
                    escape(document["phone_number"]),
                    phone_style
                )
            )

        if doc_index < len(document_items) - 1:
            story.append(PageBreak())

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ---------------- SAFE FILE NAME ----------------

def safe_name(name):

    name = re.sub(
        r'[\\/:*?"<>|]',
        "",
        name.strip()
    )

    name = re.sub(r"\s+", "_", name)

    return name or "content"


# ---------------- INPUT ----------------

st.header("INPUT")

title = st.text_input(
    "SEO Title",
    value="¿Cómo hablar con una persona en vivo?"
)

brand = st.text_input(
    "Brand / Company",
    value="Volaris"
)

topic = st.text_input(
    "Main Topic",
    value="Atención al cliente"
)

phone_number = st.text_input(
    "Phone Number",
    placeholder="Enter your phone number"
)


# ---------------- CONTENT SETTINGS ----------------

st.header("CONTENT SETTINGS")

question_count = st.number_input(
    "Number of SEO Questions",
    min_value=1,
    max_value=50,
    value=50,
    step=5
)

st.info(
    "PDF target: 10–12 pages. "
    "Actual page count depends on content length."
)


# ---------------- KEYWORDS ----------------

st.header("KEYWORDS (one per line)")

uploaded = st.file_uploader(
    "Import Keywords (TXT / CSV)",
    type=["txt", "csv"]
)

if uploaded:

    try:

        content = uploaded.getvalue().decode("utf-8-sig")

        if uploaded.name.endswith(".csv"):

            rows = list(csv.reader(content.splitlines()))

            imported = [
                row[0].strip()
                for row in rows
                if row and row[0].strip()
            ]

        else:

            imported = [
                x.strip()
                for x in content.splitlines()
                if x.strip()
            ]

        st.session_state.keywords = "\n".join(imported)

        st.success(
            f"{len(imported)} keywords imported!"
        )

    except Exception as e:

        st.error(f"Import error: {e}")


keywords_text = st.text_area(
    "Paste keywords here",
    key="keywords",
    height=180
)

keywords = [
    x.strip()
    for x in keywords_text.splitlines()
    if x.strip()
]

st.write(f"**{len(keywords)} keywords**")


col1, col2 = st.columns(2)

with col1:

    if st.button(
        "Clear Keywords",
        use_container_width=True
    ):

        st.session_state.keywords = ""
        st.rerun()

with col2:

    if st.button(
        "Reset",
        use_container_width=True
    ):

        st.session_state.generated = []
        st.session_state.keywords = ""
        st.rerun()


# ---------------- GENERATION ----------------

st.header("GENERATION")

if st.button(
    "Generate Content",
    type="primary",
    use_container_width=True
):

    if not title.strip():

        st.error("Please enter a title.")

    elif not brand.strip():

        st.error("Please enter a brand.")

    elif not topic.strip():

        st.error("Please enter a main topic.")

    elif not phone_number.strip():

        st.error("Please enter Phone Number.")

    elif not keywords:

        st.error("Please enter keywords.")

    else:

        st.session_state.generated = []

        progress = st.progress(0)

        for index, keyword in enumerate(keywords):

            document = generate_content(
                title=title.strip(),
                brand=brand.strip(),
                topic=topic.strip(),
                keyword=keyword,
                question_count=int(question_count),
                phone_number=phone_number.strip()
            )

            st.session_state.generated.append({
                "keyword": keyword,
                "document": document
            })

            progress.progress(
                (index + 1) / len(keywords)
            )

        st.success(
            f"{len(keywords)} documents generated successfully!"
        )


# ---------------- PREVIEW ----------------

generated = st.session_state.generated

col1, col2 = st.columns(2)

col1.metric("Generated PDFs", len(generated))
col2.metric("Keywords Processed", len(generated))

st.header("PREVIEW")

if generated:

    selected = st.selectbox(
        "Select keyword to preview",
        range(len(generated)),
        format_func=lambda x: generated[x]["keyword"]
    )

    document = generated[selected]["document"]

    st.markdown(
        f"<h2 style='color:{NAVY};text-align:left;'>"
        f"{escape(document['title'])}</h2>",
        unsafe_allow_html=True
    )

    for item in document["sections"]:

        st.markdown(
            f"<h2 style='color:{NAVY};text-align:left;'>"
            f"{escape(item['heading'])}</h2>",
            unsafe_allow_html=True
        )

        st.write(item["body"])

    st.markdown(
        f"**Phone Number:** {escape(document['phone_number'])}"
    )

    if st.button(
        "Clear All",
        use_container_width=True
    ):

        st.session_state.generated = []
        st.rerun()

else:

    st.info("Generated content will appear here.")


# ---------------- EXPORT ----------------

st.header("EXPORT TO PDF")

zip_name = st.text_input(
    "ZIP file name",
    value="content"
)

if generated:

    base = safe_name(zip_name)

    zip_buffer = BytesIO()

    with zipfile.ZipFile(
        zip_buffer,
        "w",
        zipfile.ZIP_DEFLATED
    ) as zf:

        for i, item in enumerate(generated, start=1):

            pdf_data = make_pdf([
                item["document"]
            ])

            filename = f"{base}_{i:03d}.pdf"

            zf.writestr(filename, pdf_data)

    st.download_button(
        "⬇ Download ZIP — One PDF Per Keyword",
        data=zip_buffer.getvalue(),
        file_name=f"{base}.zip",
        mime="application/zip",
        use_container_width=True
    )

    combined_pdf = make_pdf([
        item["document"]
        for item in generated
    ])

    st.download_button(
        "⬇ Single Combined PDF",
        data=combined_pdf,
        file_name=f"{base}_combined.pdf",
        mime="application/pdf",
        use_container_width=True
    )

    st.caption(
        "Each keyword gets a separate PDF containing SEO questions, answers and phone number."
    )
