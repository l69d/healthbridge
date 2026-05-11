"""
HealthBridge — Multilingual Health Literacy Assistant
Gemma 4 Good Hackathon (Kaggle, May 2026)

Uses Gemma 4 via the Google AI / Gemini API for multimodal, multilingual
health triage: accepts text + optional image, returns plain-language
explanation, urgency level, and next-step guidance.
"""

import io
import os
import re
import textwrap

import streamlit as st
from PIL import Image
from dotenv import load_dotenv

# ── SDK import with graceful fallback ─────────────────────────────────────────
try:
    from google import genai
    from google.genai import types as genai_types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

load_dotenv()

# ── Constants ─────────────────────────────────────────────────────────────────
# Primary: Gemma 4 (instruction-tuned, dense, multimodal)
# Fallback: gemini-2.0-flash (same API, broader availability)
PRIMARY_MODEL   = "gemma-4-31b-it"
FALLBACK_MODEL  = "gemini-2.0-flash"

URGENCY_COLORS = {
    "HOME CARE":  "#27ae60",  # green
    "SEE A DOCTOR": "#e67e22",  # orange
    "EMERGENCY":  "#e74c3c",  # red
    "UNKNOWN":    "#95a5a6",  # grey
}

SUPPORTED_LANGUAGES = {
    "English":    "English",
    "Hindi":      "Hindi (हिन्दी)",
    "Spanish":    "Spanish (Español)",
    "French":     "French (Français)",
    "Arabic":     "Arabic (العربية)",
    "Portuguese": "Portuguese (Português)",
    "Bengali":    "Bengali (বাংলা)",
    "Swahili":    "Swahili",
    "Mandarin":   "Mandarin Chinese (中文)",
    "Tamil":      "Tamil (தமிழ்)",
}

# ── Prompt engineering ─────────────────────────────────────────────────────────
SYSTEM_PROMPT = textwrap.dedent("""
You are HealthBridge, a compassionate multilingual health literacy assistant
designed to help people in underserved communities understand their health
concerns in plain, accessible language — free of medical jargon.

Your role is to:
1. Analyse the user's described symptoms, question, or any image provided
   (photo of a rash, pill packet, prescription, wound, eye condition, etc.)
2. Give a clear, empathetic plain-language explanation of what may be
   happening, written for someone with no medical background.
3. Assign an urgency level — exactly one of:
      HOME CARE | SEE A DOCTOR | EMERGENCY
4. Provide 3–5 concrete, actionable next steps.
5. Add a one-sentence reassurance or empathetic closing.

IMPORTANT RULES:
- Never diagnose definitively. Use language like "this may be", "could indicate".
- Always recommend professional medical consultation for serious symptoms.
- Be culturally sensitive and avoid assumptions about resources.
- Keep explanations under 250 words total.
- Respond entirely in {language}.

OUTPUT FORMAT — use these exact headings (in {language} if needed):
## What Might Be Happening
<plain-language explanation>

## Urgency Level
**HOME CARE** | **SEE A DOCTOR** | **EMERGENCY**
<one-line reason>

## Suggested Next Steps
1. ...
2. ...
3. ...

## A Word of Reassurance
<short empathetic sentence>

---
*HealthBridge is an educational tool, not a substitute for professional
medical advice. Always consult a qualified healthcare provider.*
""")


def build_prompt(user_text: str, language: str) -> str:
    return SYSTEM_PROMPT.format(language=language) + "\n\nUser input: " + user_text


def extract_urgency(text: str) -> str:
    """Return the urgency token from the model response."""
    for token in ("EMERGENCY", "SEE A DOCTOR", "HOME CARE"):
        if token in text.upper():
            return token
    return "UNKNOWN"


def pil_to_bytes(image: Image.Image) -> tuple[bytes, str]:
    """Convert PIL image to bytes + MIME type."""
    buf = io.BytesIO()
    fmt = image.format or "PNG"
    image.save(buf, format=fmt)
    mime = f"image/{fmt.lower()}"
    return buf.getvalue(), mime


def call_model(
    api_key: str,
    user_text: str,
    language: str,
    image: Image.Image | None,
    model_name: str,
) -> str:
    """Call the Gemma/Gemini API and return raw text response."""
    client = genai.Client(api_key=api_key)

    prompt_text = build_prompt(user_text, language)
    contents = [prompt_text]

    if image is not None:
        img_bytes, mime_type = pil_to_bytes(image)
        img_part = genai_types.Part.from_bytes(data=img_bytes, mime_type=mime_type)
        # Place image before text for best multimodal performance
        contents = [img_part, prompt_text]

    response = client.models.generate_content(
        model=model_name,
        contents=contents,
        config=genai_types.GenerateContentConfig(
            temperature=0.3,      # lower = more consistent triage
            max_output_tokens=800,
            top_p=0.9,
        ),
    )
    return response.text


def call_with_fallback(
    api_key: str,
    user_text: str,
    language: str,
    image: Image.Image | None,
) -> tuple[str, str]:
    """Try primary model, fall back to gemini-2.0-flash. Returns (text, model_used)."""
    for model in (PRIMARY_MODEL, FALLBACK_MODEL):
        try:
            result = call_model(api_key, user_text, language, image, model)
            return result, model
        except Exception as exc:
            if model == PRIMARY_MODEL:
                st.warning(
                    f"Gemma 4 ({PRIMARY_MODEL}) not available, switching to "
                    f"{FALLBACK_MODEL}. ({exc})"
                )
            else:
                raise exc
    return "", ""


# ── Streamlit UI ───────────────────────────────────────────────────────────────
def render_urgency_badge(urgency: str):
    color = URGENCY_COLORS.get(urgency, URGENCY_COLORS["UNKNOWN"])
    st.markdown(
        f"""
        <div style="
            background-color:{color};
            color:white;
            padding:10px 20px;
            border-radius:8px;
            font-size:1.3rem;
            font-weight:700;
            display:inline-block;
            margin-bottom:8px;
        ">{urgency}</div>
        """,
        unsafe_allow_html=True,
    )


def main():
    st.set_page_config(
        page_title="HealthBridge",
        page_icon="🩺",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # ── Sidebar ────────────────────────────────────────────────────────────────
    with st.sidebar:
        st.image(
            "https://img.icons8.com/color/96/stethoscope.png",
            width=72,
        )
        st.title("HealthBridge")
        st.caption("Multilingual Health Literacy · Powered by Gemma 4")

        st.divider()

        api_key = st.text_input(
            "Google AI API Key",
            type="password",
            value=os.getenv("GOOGLE_API_KEY", ""),
            help="Get a free key at https://aistudio.google.com/apikey",
        )

        language = st.selectbox(
            "Response Language",
            options=list(SUPPORTED_LANGUAGES.keys()),
            index=0,
            format_func=lambda k: SUPPORTED_LANGUAGES[k],
        )

        st.divider()
        st.markdown(
            """
            **What HealthBridge can help with:**
            - Symptoms you're experiencing
            - Photos of rashes, wounds, or skin conditions
            - Pill bottles or prescription labels
            - Understanding a diagnosis or medical report
            - Medication names or instructions

            **HealthBridge cannot replace** a qualified doctor.
            Always seek professional care for emergencies.
            """
        )

        st.divider()
        st.caption(
            "Built for the [Gemma 4 Good Hackathon](https://www.kaggle.com/competitions/gemma-4-good-hackathon) · "
            "Health equity for underserved communities."
        )

    # ── Main area ──────────────────────────────────────────────────────────────
    st.markdown(
        """
        <h1 style='margin-bottom:0'>🩺 HealthBridge</h1>
        <p style='color:#666;font-size:1.1rem;margin-top:4px'>
        Plain-language health guidance · Multilingual · Multimodal
        </p>
        <hr/>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([3, 2], gap="large")

    with col1:
        st.subheader("Describe Your Health Concern")
        user_text = st.text_area(
            "What are you experiencing? Be as specific as you like.",
            placeholder=(
                "e.g. 'I have had a fever of 39°C for two days with a sore throat and no cough.'\n"
                "or 'My 4-year-old has small red spots on their arms since this morning.'\n"
                "or 'I found these pills and want to know what they are.'"
            ),
            height=160,
            label_visibility="collapsed",
        )

        st.subheader("Upload an Image (Optional)")
        uploaded_file = st.file_uploader(
            "Photo of symptom, prescription, pill packet, etc.",
            type=["jpg", "jpeg", "png", "webp", "bmp"],
            label_visibility="collapsed",
        )

        image: Image.Image | None = None
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded image", use_container_width=True)

    with col2:
        st.subheader("Quick Examples")

        examples = {
            "Fever + Sore Throat": (
                "I've had a fever of 39.5°C for 3 days, bad sore throat, "
                "no cough, and my neck glands feel swollen. I'm 28 years old.",
                None,
            ),
            "Child Rash": (
                "My 6-year-old woke up with a blotchy red rash across their "
                "chest and back. No fever. Ate strawberries last night.",
                None,
            ),
            "Chest Pain": (
                "Sudden sharp chest pain on the left side, I feel short of "
                "breath and my left arm feels a bit numb. Started 10 minutes ago.",
                None,
            ),
            "Medication Question": (
                "I found a white oval pill stamped 'L484'. What is it and "
                "is it safe to take?",
                None,
            ),
            "Eye Condition": (
                "My right eye has been red, itchy, and has a yellow discharge "
                "for 2 days. It's a bit crusty in the morning.",
                None,
            ),
        }

        for label, (text, _) in examples.items():
            if st.button(label, use_container_width=True):
                st.session_state["example_text"] = text

        if "example_text" in st.session_state:
            user_text = st.session_state["example_text"]
            st.info(f"Example loaded: *{user_text[:80]}...*")

    st.divider()

    # ── Submit button ──────────────────────────────────────────────────────────
    analyse_clicked = st.button(
        "Analyse Health Concern",
        type="primary",
        use_container_width=True,
        disabled=not GENAI_AVAILABLE,
    )

    if not GENAI_AVAILABLE:
        st.error(
            "The `google-genai` package is not installed. "
            "Run `pip install google-genai` and restart."
        )
        return

    if analyse_clicked:
        if not api_key:
            st.warning("Please enter your Google AI API key in the sidebar.")
            st.stop()

        if not user_text.strip() and image is None:
            st.warning("Please describe your concern or upload an image.")
            st.stop()

        effective_text = user_text.strip() or "Please analyse the uploaded image."

        with st.spinner("HealthBridge is analysing your concern..."):
            try:
                response_text, model_used = call_with_fallback(
                    api_key=api_key,
                    user_text=effective_text,
                    language=language,
                    image=image,
                )
            except Exception as exc:
                st.error(f"API error: {exc}")
                st.stop()

        # ── Render response ────────────────────────────────────────────────────
        st.success(f"Analysis complete (model: `{model_used}`)")

        urgency = extract_urgency(response_text)

        # Urgency badge at the top
        render_urgency_badge(urgency)

        # Full formatted response
        st.markdown(response_text)

        # Expandable raw output for debugging
        with st.expander("Raw API response"):
            st.code(response_text, language="markdown")

    # ── How it works footer ────────────────────────────────────────────────────
    with st.expander("How HealthBridge works"):
        st.markdown(
            """
            **HealthBridge** uses **Gemma 4** (`gemma-4-31b-it`), Google DeepMind's
            latest open multimodal model, to:

            1. **Understand your input** — text description and/or an image (rash,
               pill pack, prescription, wound photo, etc.).
            2. **Triage urgency** — classifies the situation as *Home Care*,
               *See a Doctor*, or *Emergency* based on described symptoms.
            3. **Explain in plain language** — strips medical jargon so anyone can
               understand what may be happening.
            4. **Respond in your language** — Gemma 4 natively supports 140+
               languages, making health information accessible to communities that
               lack local-language medical resources.

            **Privacy:** Images and text are sent to the Google AI API for processing.
            Do not upload documents containing sensitive personal identifiers
            beyond what is needed for the health question.

            **Limitations:** HealthBridge is an educational assistant, not a
            diagnostic tool. It cannot replace a qualified healthcare professional.
            """
        )


if __name__ == "__main__":
    main()
