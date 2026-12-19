"""Bounded, session-local, text/PDF evidence explorer. No network calls."""
import streamlit as st
from pypdf import PdfReader
from qa_demo_core import MAX_CHARS, MAX_CHUNKS, retrieve, split_passages

st.set_page_config(page_title="Kira | Document evidence", page_icon="📄")
st.title("Kira · Document evidence")
st.caption("Offline extractive demo. Retrieves relevant passages with citations; it does not generate answers or send documents to an AI service.")
st.info("Use sample or non-sensitive files only. Scanned PDFs without embedded text are not supported.")
sample = "The customer support team accepts requests Monday through Friday. Standard response time is two business days. Refund requests must be submitted within 30 days of purchase. The security team reviews access permissions every quarter."
uploads = st.file_uploader("Upload PDF or UTF-8 text (optional)", type=["pdf", "txt"], accept_multiple_files=True)
question = st.text_input("Question", value="When must refund requests be submitted?", max_chars=500)
if st.button("Find evidence", type="primary"):
    try:
        passages = []
        total = 0
        if len(uploads) > 5:
            raise ValueError("Upload at most five files.")
        for file in uploads:
            if file.size > 5 * 1024 * 1024:
                raise ValueError("Each file must be at most 5 MB.")
            if file.name.lower().endswith(".pdf"):
                reader = PdfReader(file)
                if reader.is_encrypted or len(reader.pages) > 40:
                    raise ValueError("PDFs must be unencrypted and at most 40 pages.")
                pages = ((f"{file.name} · page {i}", page.extract_text() or "") for i, page in enumerate(reader.pages, 1))
            else:
                pages = [(file.name, file.getvalue().decode("utf-8"))]
            for source, body in pages:
                total += len(body)
                if total > MAX_CHARS:
                    raise ValueError("Combined text must be at most 100,000 characters.")
                passages.extend(split_passages(body, source))
                if len(passages) > MAX_CHUNKS:
                    raise ValueError("Document collection is too large.")
        if not uploads:
            passages = split_passages(sample, "Sample support policy")
        results = retrieve(question, passages)
        if not results:
            st.warning("No matching evidence. Try different wording or a text-based PDF.")
        for passage, score in results:
            st.subheader(passage.source)
            st.caption(f"Lexical similarity {score:.2f} — not confidence")
            st.text(passage.text)
    except (ValueError, UnicodeError) as exc:
        st.error(str(exc))
    except Exception:
        st.error("The document could not be parsed. Try a valid PDF or UTF-8 text file.")
