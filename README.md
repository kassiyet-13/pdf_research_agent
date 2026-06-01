# PDF Research Agent

A Streamlit web application that lets you upload a PDF and ask questions about its content using GPT-4o's vision capabilities.

## How It Works

Each page of the uploaded PDF is converted to an image and sent directly to GPT-4o, which reads and analyzes the visual content — including text, tables, scanned pages, charts, and diagrams.

```
PDF → pages as images (PNG) → GPT-4o Vision → answer
```

No vector database or RAG pipeline required — the model reads the document the same way a human would.

## Features

- Works with any PDF: digital text, scanned documents, tables, images, charts
- Interactive chat interface — ask multiple questions in a conversation
- Page range selector — control which pages are sent to the model
- Image detail control — balance between token cost and accuracy
- Token usage estimate shown before each request

## Project Structure

```
app.py              # Streamlit web interface
pdf_processor.py    # PDF → base64 PNG images conversion
llm_client.py       # OpenAI GPT-4o API client
requirements.txt    # Python dependencies
.env.example        # API key template
```

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your OpenAI API key

Copy `.env.example` to `.env` and add your key:

```bash
cp .env.example .env
```

```
OPENAI_API_KEY=sk-...your-key-here...
```

Or enter the key directly in the app sidebar.

### 3. Run the app

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

## Usage

1. Enter your OpenAI API key in the sidebar
2. Upload a PDF file
3. Select the page range to analyze (default: pages 1–10)
4. Type your question in the chat box
5. The agent responds with answers referencing specific page numbers

## Settings

| Setting | Description |
|---|---|
| Model | `gpt-4o` (accurate) or `gpt-4o-mini` (faster, cheaper) |
| DPI | Page render quality — higher means larger images |
| Image detail | `low` (~85 tokens/page) or `high` (~1000+ tokens/page) |

## Dependencies

| Library | Purpose |
|---|---|
| `streamlit` | Web interface |
| `openai` | OpenAI API client |
| `pymupdf` | PDF parsing and page rendering |
| `pillow` | Image processing |
| `python-dotenv` | Loading API key from `.env` file |
