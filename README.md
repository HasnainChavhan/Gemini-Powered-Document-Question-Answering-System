# Kira Document Evidence — Document Retrieval Workspace

A document evidence workspace that accepts bounded PDF and text uploads, ranks relevant passages, and reports the source behind each match without requiring an external model.

**Current status:** Verified hosted extractive evidence demo; the original Gemini prototype is not the deployed service.

[Deployment and verification map](https://github.com/HasnainChavhan/HasnainChavhan.github.io/blob/main/docs/DEPLOYMENT_STATUS.md)

[Open the verified hosted workspace](https://kira-document-evidence.onrender.com/). Free hosting may have cold starts; use non-sensitive sample data only.

A Streamlit document question-answering project with a lightweight, reproducible **offline evidence retrieval demo** and the original Gemini/voice prototype.

**[Live Python application](https://kira-document-evidence.onrender.com/)** · free instance; allow for cold starts.

## Quick start (offline demo)

```bash
git clone https://github.com/HasnainChavhan/Gemini-Powered-Document-Question-Answering-System.git
cd Gemini-Powered-Document-Question-Answering-System
python -m venv .venv
# Activate the environment; on Windows: .venv\Scripts\activate
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run demo_app.py
```

Open http://localhost:8501. Use the included synthetic support policy, or upload up to five UTF-8 text/PDF files. Ask a question to retrieve source-labeled passages. No API key required.

## Architecture

```mermaid
flowchart LR
  A[Sample policy or text/PDF] --> B[Validate and extract]
  B --> C[Bounded overlapping passages]
  C --> D[TF-IDF cosine similarity]
  E[Question] --> D
  D --> F[Ranked evidence with source labels]
```

| File | Responsibility |
| --- | --- |
| `demo_app.py` | Streamlit evidence explorer |
| `qa_demo_core.py` | Tokenization, chunking and deterministic retrieval |
| `test_qa_demo_core.py` | Offline unit tests |
| `app.py`, `voice_functions.py`, `pages/` | Original Gemini and voice prototype (legacy, not the deployment entry point) |

## Testing

```bash
python -m unittest -v test_qa_demo_core.py
```

## Deployment

Use `demo_app.py` as the application file on a Streamlit-compatible hosting service. The provided Dockerfile runs that same entry point:

```bash
docker build -t kira-evidence .
docker run --rm -p 8501:8501 kira-evidence
```

The browser demo at the [portfolio](https://hasnainchavhan.github.io/) uses local text retrieval and is separate from the PDF-capable Python app. A hosted Python URL is not asserted until it is verified.

## Security, privacy and limitations

- The demo processes uploads in memory, does not send them to an external inference API, and does not intentionally persist them. Do not upload confidential material to an unauthenticated demo.
- Each upload is limited to 5 MB; PDF parsing is limited to 40 pages per file and 100,000 extracted characters total. Public deployments still need a request timeout, resource limits, authentication if accepting confidential files, and abuse controls.
- Lexical similarity is **not** calibrated confidence; the app retrieves evidence, does not synthesize authoritative answers, and does not perform neural embeddings or OCR.
- The historical database and upload directory require an owner review before public deployment. Do not include these in a container or deployment artifact.
- The original Gemini/voice code requires separate dependency, model compatibility, credential, microphone, and multi-user isolation review. Browser microphones are not server microphones. Never commit a real API key.

## Maintainer

[Hasnain Chavhan](https://github.com/HasnainChavhan). Report bugs through GitHub Issues, using synthetic examples only.

### Hosted interface

The verified Render deployment uses this Dockerfile and the themed workspace. The no-key sample retrieval was exercised in a live browser.
