# MedAgent

MedAgent is a Streamlit prototype for exploring questions about sample clinical documents. It uses LangChain to route requests to tools that search uploaded PDFs, look up OpenFDA label data, flag example lab ranges, or draft SOAP notes.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install streamlit python-dotenv langchain langchain-openai langchain-community langchain-text-splitters langchain-core openai requests pypdf faiss-cpu
streamlit run app.py
```

Set `OPENAI_API_KEY` in your shell or local `.env` before launching. Use synthetic documents and fictional conversations for the demo. The prototype uses an external model provider and is for development and evaluation.
