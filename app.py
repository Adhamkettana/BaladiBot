import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai

# ----------------------------
# Setup
# ----------------------------
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_SYSTEM_PROMPT = """Please act as an expert educator who speaks fluent Egyptian Arabic. I want you to explain the text I will paste below. Follow these strict rules for your response:

1. Language: Write the entire explanation in natural, clear Egyptian Arabic (اللهجة المصرية العامية).
2. No Summarizing: Do NOT summarize, skip, or omit any information. Every single point, detail, and idea from the original text must be included and explained.
3. Tone: Make it easy to understand, engaging, and clear, as if you are explaining it to a friend, but maintain the technical or conceptual depth of the original content."""

OPENAI_SYSTEM_PROMPT = """You are a text formatting assistant. I will provide you with a piece of text. Your sole task is to format it and make it visually engaging using relevant emojis, bold text, and clean spacing. Strict Rules:

1. Do NOT summarize the text.
2. Do NOT rewrite, change, or delete any sentences, words, or details. Keep 100% of the original content.
3. Keep the original structure and meaning intact.
4. Only add emojis, bullet points, and text styling (like bolding key terms) to make it highly scannable and visually appealing."""

GEMINI_EXPLAIN_MODEL = "gemini-2.5-flash"
GEMINI_FORMAT_MODEL = "gemini-2.5-flash"


# ----------------------------
# Helper: Render mixed Arabic/English text with correct direction
# ----------------------------
def render_bidi_text(text: str):
    """
    Renders text so that each paragraph/line automatically gets the correct
    reading direction: Arabic -> right-to-left, English -> left-to-right.
    Also converts common Markdown syntax (#, ##, ###, bullets, bold) to HTML,
    since dir="auto" needs real HTML elements to apply per-line direction.
    """
    import html as _html
    import re

    lines = text.split("\n")
    html_parts = []
    in_list = False
    in_code_block = False
    code_lines = []
    code_lang = ""

    def close_list():
        nonlocal in_list
        if in_list:
            html_parts.append("</ul>")
            in_list = False

    for raw_line in lines:
        line = raw_line.rstrip()
        stripped = line.strip()

        # --- Code fence handling (```...```) ---
        fence_match = re.match(r"^```(\w*)\s*$", stripped)
        if fence_match:
            if not in_code_block:
                close_list()
                in_code_block = True
                code_lines = []
                code_lang = fence_match.group(1)
            else:
                code_html = _html.escape("\n".join(code_lines))
                html_parts.append(
                    f'<pre dir="ltr" style="text-align: left; background: rgba(135,131,120,0.12); '
                    f'border-radius: 6px; padding: 0.8em 1em; overflow-x: auto; font-family: '
                    f'Consolas, \'Courier New\', monospace; font-size: 0.9rem;"><code>{code_html}</code></pre>'
                )
                in_code_block = False
            continue

        if in_code_block:
            code_lines.append(raw_line)
            continue

        # --- Horizontal rule (---  or ***  or ___) ---
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            close_list()
            html_parts.append('<hr style="margin: 1em 0; border: none; border-top: 1px solid rgba(128,128,128,0.4);">')
            continue

        if stripped == "":
            close_list()
            html_parts.append("<br>")
            continue

        # Escape HTML special chars first
        escaped = _html.escape(stripped)

        # Bold: **text** -> <b>text</b>
        escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
        # Italic: *text* -> <i>text</i> (after bold is handled)
        escaped = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", escaped)

        heading_match = re.match(r"^(#{1,6})\s+(.*)", line.strip())
        bullet_match = re.match(r"^[-*]\s+(.*)", line.strip())
        bullet_escaped = None
        if bullet_match:
            bullet_escaped = _html.escape(bullet_match.group(1))
            bullet_escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", bullet_escaped)

        if heading_match:
            close_list()
            level = len(heading_match.group(1))
            content = _html.escape(heading_match.group(2))
            content = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", content)
            tag = f"h{min(level + 1, 6)}"  # keep headings reasonably sized
            html_parts.append(
                f'<{tag} dir="auto" style="unicode-bidi: plaintext; text-align: start; '
                f'margin: 0.6em 0 0.3em 0;">{content}</{tag}>'
            )
        elif bullet_match:
            if not in_list:
                html_parts.append('<ul style="margin: 0.3em 0; padding-inline-start: 1.4em;">')
                in_list = True
            html_parts.append(
                f'<li dir="auto" style="unicode-bidi: plaintext; text-align: start; '
                f'line-height: 1.8;">{bullet_escaped}</li>'
            )
        else:
            close_list()
            html_parts.append(
                f'<p dir="auto" style="unicode-bidi: plaintext; text-align: start; '
                f'margin: 0.4em 0; line-height: 1.8;">{escaped}</p>'
            )

    close_list()

    full_html = (
        '<div style="font-family: \'Segoe UI\', Tahoma, Arial, sans-serif; font-size: 1.05rem;">'
        + "".join(html_parts)
        + "</div>"
    )
    st.markdown(full_html, unsafe_allow_html=True)


# ----------------------------
# Step 1: Gemini Explainer
# ----------------------------
def get_gemini_explanation(user_text: str) -> str:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing. Please set it in your .env file.")

    genai.configure(api_key=GEMINI_API_KEY)

    model = genai.GenerativeModel(
        model_name=GEMINI_EXPLAIN_MODEL,
        system_instruction=GEMINI_SYSTEM_PROMPT,
    )

    response = model.generate_content(user_text)
    return response.text


# ----------------------------
# Step 2: Gemini Formatter (2nd call)
# ----------------------------
def get_gemini_formatting(explained_text: str) -> str:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing. Please set it in your .env file.")

    genai.configure(api_key=GEMINI_API_KEY)

    model = genai.GenerativeModel(
        model_name=GEMINI_FORMAT_MODEL,
        system_instruction=OPENAI_SYSTEM_PROMPT,
    )

    response = model.generate_content(explained_text)
    return response.text


# ----------------------------
# Streamlit UI
# ----------------------------
st.set_page_config(page_title="Egyptian Arabic Explainer + Formatter", page_icon="📘", layout="wide")

st.title("📘 Egyptian Arabic Explainer & Visual Formatter")
st.caption("Step 1: Gemini explains your text in Egyptian Arabic. Step 2: Gemini formats it beautifully.")

if "gemini_output" not in st.session_state:
    st.session_state.gemini_output = ""
if "final_output" not in st.session_state:
    st.session_state.final_output = ""

input_text = st.text_area(
    "Paste your input text here:",
    height=250,
    placeholder="Paste the text you want explained in Egyptian Arabic...",
)

col1, col2 = st.columns(2)
run_button = col1.button("🚀 Run Full Pipeline", type="primary", use_container_width=True)
clear_button = col2.button("🗑️ Clear Results", use_container_width=True)

if clear_button:
    st.session_state.gemini_output = ""
    st.session_state.final_output = ""
    st.rerun()

if run_button:
    if not input_text.strip():
        st.warning("Please paste some text before running the pipeline.")
    else:
        try:
            with st.spinner("Step 1/2: Asking Ai for the Egyptian Arabic explanation..."):
                gemini_result = get_gemini_explanation(input_text)
                st.session_state.gemini_output = gemini_result

            with st.spinner("Step 2/2: Asking Ai to format the result..."):
                final_result = get_gemini_formatting(gemini_result)
                st.session_state.final_output = final_result

            st.success("Pipeline completed successfully!")

        except Exception as e:
            st.error(f"An error occurred: {e}")

# ----------------------------
# Display Results
# ----------------------------
if st.session_state.gemini_output or st.session_state.final_output:
    tab1, tab2 = st.tabs(["✨ Final Formatted Result", "🔍 Raw Output (Step 1)"])

    with tab1:
        if st.session_state.final_output:
            render_bidi_text(st.session_state.final_output)
            st.download_button(
                "⬇️ Download Final Result (.md)",
                data=st.session_state.final_output,
                file_name="formatted_explanation.md",
                mime="text/markdown",
            )
        else:
            st.info("Final formatted result will appear here.")

    with tab2:
        if st.session_state.gemini_output:
            render_bidi_text(st.session_state.gemini_output)
            with st.expander("Show as plain text"):
                st.text_area("Raw Output", st.session_state.gemini_output, height=300)
        else:
            st.info("Raw output will appear here.") 