
import streamlit as st
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib import colors
from reportlab.lib.units import inch
from xml.sax.saxutils import escape
from io import BytesIO
import zipfile
import csv
import re

st.set_page_config(page_title="Kanchan PDF Generator", layout="wide")

st.title("Kanchan PDF Generator")
st.caption("Spanish SEO Content Generator • Bulk Keywords • PDF Export")

if "generated" not in st.session_state:
    st.session_state.generated = []

if "keywords" not in st.session_state:
    st.session_state.keywords = ""

# ---------------- CONTENT TEMPLATES ----------------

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

ANSWER_TEMPLATES = [
    "Si necesitas información sobre {keyword}, puedes comenzar revisando los datos de tu reservación y preparando el número de confirmación. Para recibir orientación, utiliza los canales de contacto que tengas disponibles. Los teléfonos proporcionados para este contenido son: {phones}.",
    
    "Cuando tengas una consulta relacionada con {keyword}, explica claramente tu situación y proporciona los datos necesarios para identificar tu solicitud. Esto puede facilitar la orientación sobre los siguientes pasos. Números de contacto indicados: {phones}.",
    
    "Para gestionar una solicitud sobre {keyword}, conviene tener a mano el itinerario, el nombre del pasajero y cualquier comprobante relacionado. Describe el problema de forma concreta y consulta las opciones disponibles. Teléfonos proporcionados: {phones}.",
    
    "Si buscas ayuda con {keyword}, revisa primero la información de tu cuenta y los detalles del servicio contratado. Después, puedes consultar las alternativas de atención disponibles para conocer cómo continuar. Contactos incluidos: {phones}.",
    
    "Una consulta sobre {keyword} puede requerir verificar las condiciones de la reserva, las fechas y los datos del pasajero. Mantener esta información organizada ayuda a explicar mejor tu caso. Números indicados: {phones}.",
    
    "Para resolver dudas acerca de {keyword}, prepara una explicación breve de lo ocurrido y conserva los documentos relacionados con tu viaje. Consulta las opciones de asistencia disponibles antes de realizar cualquier cambio. Teléfonos: {phones}.",
    
    "Si tu solicitud está relacionada con {keyword}, comprueba las condiciones aplicables y revisa si existe alguna actualización en tu itinerario. También puedes utilizar los datos de contacto proporcionados para solicitar orientación. Números: {phones}.",
    
    "Al solicitar información sobre {keyword}, es útil indicar qué necesitas cambiar, consultar o confirmar. Ten preparados los datos de la reserva para que la consulta sea más clara. Contactos proporcionados: {phones}.",
    
    "Para obtener orientación sobre {keyword}, identifica primero el tipo de problema y reúne los documentos correspondientes. Una explicación detallada puede ayudar a comprender mejor tu situación. Teléfonos incluidos: {phones}.",
    
    "Si necesitas gestionar {keyword}, revisa cuidadosamente las condiciones del servicio y guarda cualquier confirmación recibida. Puedes consultar los canales disponibles y utilizar estos números proporcionados como referencia: {phones}."
]

LONG_PARAGRAPHS = [
    "Cuando una persona necesita información sobre {keyword}, es importante conocer los detalles de su reservación y revisar cuidadosamente las condiciones del servicio. Antes de realizar una solicitud, conviene comprobar las fechas, los nombres de los pasajeros y la información del itinerario. Si existe alguna duda, prepara los documentos necesarios y explica claramente qué tipo de asistencia necesitas. Para tus consultas también puedes tener presentes los siguientes números proporcionados: {phones}.",

    "La atención relacionada con {keyword} puede incluir diferentes consultas, como cambios, cancelaciones, información de vuelos, equipaje y confirmaciones. Cada solicitud puede depender de las condiciones específicas del servicio contratado. Por eso, es recomendable revisar primero los datos disponibles y conservar los comprobantes de cualquier operación realizada. Los teléfonos incluidos para este contenido son: {phones}.",

    "Si estás organizando un viaje y necesitas orientación sobre {keyword}, procura mantener toda la información importante en un mismo lugar. El número de reservación, los datos del pasajero y las fechas del viaje pueden ser útiles al momento de explicar una consulta. También es conveniente revisar las actualizaciones del itinerario y las condiciones aplicables. Números de contacto proporcionados: {phones}.",

    "Una consulta de servicio al cliente puede estar relacionada con distintos aspectos de {keyword}. Algunas personas necesitan confirmar información, otras desean modificar una reserva o conocer el procedimiento para presentar una solicitud. Para evitar confusiones, describe el motivo de tu consulta y conserva cualquier respuesta o comprobante recibido. Contactos indicados: {phones}.",

    "Antes de solicitar ayuda sobre {keyword}, comprueba que los datos de tu reservación sean correctos. Revisa el nombre del pasajero, la fecha de salida, el destino y cualquier servicio adicional que hayas seleccionado. Esta preparación permite explicar la situación con mayor claridad y consultar las alternativas disponibles. Teléfonos proporcionados: {phones}.",

    "La planificación del viaje también requiere prestar atención a las condiciones relacionadas con {keyword}. Es recomendable revisar la información de tu boleto, conocer las reglas aplicables y guardar las notificaciones importantes. Si necesitas aclarar algún detalle, prepara tu pregunta y consulta los medios de asistencia disponibles. Números incluidos: {phones}.",

    "Cuando surge una dificultad con {keyword}, mantener la calma y reunir la información necesaria puede facilitar el proceso de consulta. Explica qué ocurrió, cuándo sucedió y qué solución estás buscando. Si tienes capturas, correos o comprobantes relacionados, consérvalos para futuras referencias. Los teléfonos proporcionados son: {phones}.",

    "La información sobre {keyword} puede ser importante antes, durante y después del viaje. Por ello, conviene consultar los detalles del servicio, verificar las condiciones y mantener actualizado el itinerario. Una buena preparación ayuda a identificar qué información necesitas y qué preguntas debes realizar. Contactos incluidos en este contenido: {phones}.",

    "Para gestionar correctamente una solicitud sobre {keyword}, identifica el servicio que deseas consultar y reúne los datos relacionados con la operación. Comprueba si recibiste una confirmación y revisa las condiciones antes de solicitar modificaciones. De esta manera podrás explicar mejor tu situación y dar seguimiento a la consulta. Números proporcionados: {phones}.",

    "Los viajeros pueden tener preguntas diferentes sobre {keyword}, dependiendo de sus necesidades y de las características de cada reserva. Algunas consultas requieren revisar información del boleto, mientras que otras pueden estar relacionadas con servicios adicionales o cambios en el itinerario. Mantén tus documentos organizados y utiliza los canales de atención disponibles. Teléfonos indicados: {phones}."
]

# ---------------- GENERATE CONTENT ----------------

def generate_content(title, brand, keyword, phones, question_count,
                     paragraph_count, extra_context):

    items = []

    for i in range(question_count):
        question = QUESTIONS[i % len(QUESTIONS)].format(
            brand=brand
        )

        answer_template = ANSWER_TEMPLATES[i % len(ANSWER_TEMPLATES)]

        answer = answer_template.format(
            keyword=keyword,
            phones=phones
        )

        if extra_context.strip():
            answer += " " + extra_context.strip()

        items.append({
            "heading": question,
            "body": answer
        })

    for i in range(paragraph_count):
        paragraph = LONG_PARAGRAPHS[i % len(LONG_PARAGRAPHS)].format(
            keyword=keyword,
            phones=phones
        )

        if extra_context.strip():
            paragraph += " " + extra_context.strip()

        items.append({
            "heading": "",
            "body": paragraph
        })

    return {
        "title": title + " " + keyword,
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
        fontSize=16,
        leading=22,
        alignment=TA_CENTER,
        spaceAfter=22
    )

    question_style = ParagraphStyle(
        "Question",
        parent=styles["BodyText"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=16,
        spaceBefore=12,
        spaceAfter=5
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

    story = []

    for doc_index, document in enumerate(document_items):

        story.append(
            Paragraph(
                escape(document["title"]),
                title_style
            )
        )

        for item in document["sections"]:

            if item["heading"]:
                story.append(
                    Paragraph(
                        escape(item["heading"]),
                        question_style
                    )
                )

            body = escape(item["body"]).replace("\n", "<br/>")

            story.append(
                Paragraph(body, body_style)
            )

            story.append(Spacer(1, 5))

        if doc_index < len(document_items) - 1:
            story.append(PageBreak())

    doc.build(story)
    buffer.seek(0)

    return buffer.getvalue()


def safe_name(name):
    name = re.sub(r'[\\/:*?"<>|]', "", name.strip())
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

extra_context = st.text_area(
    "Additional Content / Instructions (Optional)",
    height=100,
    placeholder="Add extra information to include in the generated content..."
)

phones = st.text_area(
    "Phone Numbers (one per line)",
    value=(
        "+52-800-461-1396 (MX)\n"
        "+1-877-838-3450 (USA)\n"
        "+34-900-876-462 (España)\n"
        "+56-232-108-386 (Chile)\n"
        "+54-800-345-1288 (Argentina)"
    ),
    height=120
)

st.header("CONTENT SETTINGS")

col1, col2 = st.columns(2)

with col1:
    question_count = st.number_input(
        "Number of SEO Questions",
        min_value=50,
        max_value=100,
        value=50,
        step=5
    )

with col2:
    paragraph_count = st.number_input(
        "Additional Long Paragraphs",
        min_value=5,
        max_value=50,
        value=10,
        step=5
    )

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
        st.success(f"{len(imported)} keywords imported!")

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
    if st.button("Clear Keywords", use_container_width=True):
        st.session_state.keywords = ""
        st.rerun()

with col2:
    if st.button("Reset", use_container_width=True):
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

    elif not keywords:
        st.error("Please enter keywords.")

    elif not phones.strip():
        st.error("Please enter phone numbers.")

    else:
        phone_list = [
            p.strip()
            for p in phones.splitlines()
            if p.strip()
        ]

        phone_text = " | ".join(phone_list)

        st.session_state.generated = []

        progress = st.progress(0)

        for index, keyword in enumerate(keywords):

            document = generate_content(
                title=title.strip(),
                brand=brand.strip(),
                keyword=keyword,
                phones=phone_text,
                question_count=int(question_count),
                paragraph_count=int(paragraph_count),
                extra_context=extra_context
            )

            st.session_state.generated.append({
                "keyword": keyword,
                "document": document
            })

            progress.progress((index + 1) / len(keywords))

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

    st.subheader(document["title"])

    for item in document["sections"]:
        if item["heading"]:
            st.markdown("**" + item["heading"] + "**")

        st.write(item["body"])

    if st.button("Clear All", use_container_width=True):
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

            filename = (
                f"{base}_{i:03d}.pdf"
            )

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
        "Each keyword gets a separate PDF containing SEO questions, "
        "answers and additional paragraphs."
    )
