"""Bounded, session-local document evidence workspace."""
import streamlit as st
from pypdf import PdfReader
from qa_demo_core import MAX_CHARS, MAX_CHUNKS, retrieve, split_passages

st.set_page_config(page_title="Kira | Document evidence", page_icon="📄", layout="wide")
st.title("Kira | Document evidence")
st.write("Find relevant passages in documents and inspect the source behind each result.")
st.caption("Extractive retrieval · no generative answer or external AI service")

sample = ("The customer support team accepts requests Monday through Friday. Standard response time is two "
          "business days. Refund requests must be submitted within 30 days of purchase. The security team "
          "reviews access permissions every quarter.")
if "evidence" not in st.session_state:
    st.session_state.evidence = None
left, right = st.columns([1, 1.35], gap="large")
with left:
    with st.container(border=True):
        st.subheader("Document collection")
        uploads = st.file_uploader("Upload PDF or UTF-8 text", type=["pdf", "txt"], accept_multiple_files=True,
                                   help="Up to five files; 5 MB per file; at most 40 PDF pages.")
        if not uploads:
            st.caption("Using the included fictional support policy.")
            with st.expander("Preview sample"):
                st.write(sample)
        st.subheader("Search")
        question = st.text_input("Question", value="When must refund requests be submitted?", max_chars=500)
        search = st.button("Find evidence", type="primary", use_container_width=True)
        if st.button("Clear results", use_container_width=True):
            st.session_state.evidence = None
    st.caption("Use only sample or non-sensitive files. Scanned PDFs without embedded text are not supported.")

if search:
    st.session_state.evidence = None
    try:
        passages = []
        total = 0
        if not question.strip():
            raise ValueError("Enter a question.")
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
            total = len(sample)
        results = retrieve(question, passages)
        st.session_state.evidence = {"question": question, "results": results,
                                     "passages": len(passages), "documents": len(uploads) or 1, "chars": total}
    except (ValueError, UnicodeError) as exc:
        st.session_state.evidence = {"error": str(exc)}
    except Exception:
        st.session_state.evidence = {"error": "The document could not be parsed. Try a valid PDF or UTF-8 text file."}

with right:
    st.subheader("Evidence")
    evidence = st.session_state.evidence
    if not evidence:
        with st.container(border=True):
            st.write("Search the sample policy or upload a document to see ranked passages.")
    elif "error" in evidence:
        st.error(evidence["error"])
    else:
        a, b, c = st.columns(3)
        a.metric("Documents", evidence["documents"])
        b.metric("Passages", evidence["passages"])
        c.metric("Matches", len(evidence["results"]))
        st.caption("Question: " + evidence["question"])
        if not evidence["results"]:
            st.warning("No matching evidence. Try different wording or a text-based PDF.")
        for passage, score in evidence["results"]:
            with st.container(border=True):
                st.subheader(passage.source)
                st.caption(f"Lexical similarity {score:.2f} — not calibrated confidence")
                st.text(passage.text)
st.divider()
st.markdown("[Source repository](https://github.com/HasnainChavhan/Gemini-Powered-Document-Question-Answering-System) · [Engineering portfolio](https://hasnainchavhan.github.io/)")
