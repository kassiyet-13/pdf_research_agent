import os

import streamlit as st
from dotenv import load_dotenv

from llm_client import ask_about_pdf
from pdf_processor import get_pdf_info, pdf_to_base64_images

load_dotenv()

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PDF Research Agent",
    page_icon="📄",
    layout="wide",
)

st.title("📄 PDF Research Agent")
st.caption("Upload a PDF and ask any questions about its content.")

# ── Sidebar: settings ────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")

    api_key = st.text_input(
        "OpenAI API Key",
        value=os.getenv("OPENAI_API_KEY", ""),
        type="password",
        help="Your OpenAI API key. Stored only in this session.",
    )

    model = st.selectbox(
        "Model",
        ["gpt-4o", "gpt-4o-mini"],
        index=0,
        help="gpt-4o — more accurate; gpt-4o-mini — faster and cheaper.",
    )

    dpi = st.slider(
        "Page render quality (DPI)",
        min_value=72,
        max_value=300,
        value=100,
        step=50,
        help="Higher DPI = better quality but more tokens used.",
    )

    image_detail = st.radio(
        "Image detail level",
        options=["low", "high"],
        index=0,
        help=(
            "low — ~85 tokens/page, fast, good for text.\n"
            "high — ~1000+ tokens/page, better for small text and complex tables."
        ),
    )

    st.divider()
    st.markdown("**How it works**")
    st.markdown(
        "1. Upload your PDF\n"
        "2. Each page is converted to an image\n"
        "3. GPT-4o reads the images and answers your questions\n"
        "4. Works with text, tables, scans, and charts"
    )

# ── PDF upload ────────────────────────────────────────────────────────────────
selected_pages = []

uploaded_file = st.file_uploader(
    "Upload a PDF file",
    type=["pdf"],
    help="Supports text PDFs, scanned PDFs, tables, and images.",
)

# ── Session state ─────────────────────────────────────────────────────────────
if "pdf_pages" not in st.session_state:
    st.session_state.pdf_pages = None
if "pdf_name" not in st.session_state:
    st.session_state.pdf_name = None
if "pdf_page_count" not in st.session_state:
    st.session_state.pdf_page_count = 0
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ── Process uploaded PDF ──────────────────────────────────────────────────────
if uploaded_file is not None:
    new_file = uploaded_file.name != st.session_state.pdf_name

    if new_file:
        with st.spinner(f"Processing '{uploaded_file.name}'..."):
            pdf_bytes = uploaded_file.read()
            info = get_pdf_info(pdf_bytes)
            pages = pdf_to_base64_images(pdf_bytes, dpi=dpi)

        st.session_state.pdf_pages = pages
        st.session_state.pdf_name = uploaded_file.name
        st.session_state.pdf_page_count = info["page_count"]
        st.session_state.chat_history = []

        st.success(
            f"✅ Loaded **{uploaded_file.name}** — "
            f"{info['page_count']} page(s)"
        )

    # Page range selector
    if st.session_state.pdf_page_count > 0:
        total = st.session_state.pdf_page_count
        col1, col2 = st.columns(2)
        with col1:
            page_from = st.number_input("From page", min_value=1, max_value=total, value=1)
        with col2:
            page_to = st.number_input("To page", min_value=1, max_value=total, value=min(total, 10))

        selected_pages = [
            p for p in st.session_state.pdf_pages
            if page_from <= p["page"] <= page_to
        ]
        estimated_tokens = len(selected_pages) * (85 if image_detail == "low" else 1105)
        st.caption(
            f"Sending {len(selected_pages)} of {total} pages · "
            f"~{estimated_tokens:,} image tokens"
        )
    else:
        selected_pages = st.session_state.pdf_pages or []

# ── Chat interface ────────────────────────────────────────────────────────────
if st.session_state.pdf_pages is not None and selected_pages:
    st.divider()
    st.subheader(f"💬 Chat about: {st.session_state.pdf_name}")

    # Render existing messages
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Input box
    user_input = st.chat_input("Ask a question about the document...")

    if user_input:
        if not api_key:
            st.error("Please enter your OpenAI API key in the sidebar.")
            st.stop()

        # Show user message immediately
        with st.chat_message("user"):
            st.markdown(user_input)

        # Get assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    answer = ask_about_pdf(
                        api_key=api_key,
                        pages=selected_pages,
                        chat_history=st.session_state.chat_history,
                        user_question=user_input,
                        model=model,
                        image_detail=image_detail,
                    )
                    st.markdown(answer)
                except Exception as e:
                    answer = f"❌ Error: {e}"
                    st.error(answer)

        # Save to history
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        st.session_state.chat_history.append({"role": "assistant", "content": answer})

    # Clear chat button
    if st.session_state.chat_history:
        if st.button("🗑️ Clear chat history"):
            st.session_state.chat_history = []
            st.rerun()

else:
    st.info("👆 Upload a PDF file to get started.")
