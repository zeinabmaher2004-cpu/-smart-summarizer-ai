
import streamlit as st
import requests
import re

# Page settings
st.set_page_config(
    page_title="Smart Summarizer AI",
    page_icon="🧠",
    layout="centered"
)

# Custom design
st.markdown("""
<style>
.stApp {
    background: #F4F7FC;
}
.main .block-container {
    max-width: 900px;
    padding-top: 2rem;
}
.hero {
    background: linear-gradient(135deg, #101D36, #245DB5);
    padding: 35px 25px;
    border-radius: 18px;
    color: white;
    text-align: center;
    margin-bottom: 25px;
}
.hero h1 {
    font-size: 34px;
    color: white;
    margin-bottom: 8px;
}
.hero p {
    color: #DCE8F8;
    font-size: 16px;
}
.stButton button {
    background: #245DB5;
    color: white;
    border-radius: 10px;
    border: none;
    min-height: 45px;
    font-weight: bold;
    width: 100%;
}
.stButton button:hover {
    background: #173F80;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="hero">
    <h1>🧠 SMART SUMMARIZER AI</h1>
    <h2>Understand More. Read Less.</h2>
    <p>
    حوّل النصوص الطويلة إلى ملخصات واضحة
    ومركزة باستخدام الذكاء الاصطناعي.
    </p>
    <p>Arabic & English Supported</p>
</div>
""", unsafe_allow_html=True)

# Main interface
st.subheader("📝 Text Summarizer")
st.write("أدخل النص الذي تريد تلخيصه:")

original_text = st.text_area(
    "Original Text",
    placeholder="Paste your Arabic or English text here...",
    height=220,
    max_chars=30000,
    label_visibility="collapsed"
)

word_count = len(re.findall(r'\S+', original_text))
st.caption(f"عدد الكلمات: {word_count}")

st.divider()

# Language selection
st.subheader("🌐 Summary Language")

language = st.radio(
    "Choose the summary language:",
    ["العربية", "English"],
    horizontal=True
)

# Summary length
length = st.selectbox(
    "Summary Length | طول الملخص",
    ["Short | قصير", "Medium | متوسط", "Detailed | مفصل"]
)

# AI summarization function
def generate_summary(text, language, length):
    api_key = st.secrets.get("GEMINI_API_KEY", "")

    if not api_key:
        raise ValueError(
            "API key is not configured. Please add GEMINI_API_KEY."
        )

    selected_language = (
        "Arabic" if language == "العربية" else "English"
    )

    selected_length = {
        "Short | قصير": "about 3-5 sentences",
        "Medium | متوسط": "about 1-2 paragraphs",
        "Detailed | مفصل": "a detailed summary with main points"
    }[length]

    prompt = f"""
    You are a professional bilingual text summarization assistant.

    Summarize the following text accurately.

    Required summary language: {selected_language}
    Summary length: {selected_length}

    Instructions:
    - Preserve the original meaning.
    - Include the most important information.
    - Do not invent facts or information.
    - Avoid repeating ideas.
    - Use clear and organized language.
    - If the text is unclear, do not guess missing information.
    - Keep names, dates and numbers accurate.

    TEXT:
    {text}
    """

    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-3.5-flash-lite:generateContent"
    )

    response = requests.post(
        url,
        params={"key": api_key},
        json={
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.2
            }
        },
        timeout=90
    )

    if response.status_code != 200:
        try:
            details = response.json().get(
                "error", {}
            ).get("message", response.text)
        except ValueError:
            details = response.text

        raise RuntimeError(
            f"Gemini API error ({response.status_code}): {details}"
        )

    data = response.json()

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError):
        raise RuntimeError(
            "The AI service returned an unexpected response."
        )


# Generate button
if st.button("✨ Generate Summary", use_container_width=True):

    if not original_text.strip():
        st.warning("Please enter some text first.")

    elif len(original_text.strip()) < 30:
        st.warning("Please enter a longer text to summarize.")

    else:
        try:
            with st.spinner("AI is analyzing your text..."):
                summary = generate_summary(
                    original_text,
                    language,
                    length
                )

            st.session_state["summary"] = summary

        except Exception as error:
            st.error(f"Could not generate summary: {error}")

# Results
if "summary" in st.session_state:
    st.divider()
    st.subheader("✨ Your Summary")

    st.text_area(
        "Generated Summary",
        value=st.session_state["summary"],
        height=220
    )

    st.download_button(
        "⬇️ Download Summary",
        data=st.session_state["summary"],
        file_name="smart_summary.txt",
        mime="text/plain",
        use_container_width=True
    )

    st.success("Summary generated successfully!")

# Footer
st.divider()
st.caption(
    "SMART SUMMARIZER AI | Powered by Artificial Intelligence"
)
