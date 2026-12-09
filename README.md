<div align="center">

# MedAgent

**Explore document retrieval and note organization using fictional clinical records.**

<img alt="Python" src="https://img.shields.io/badge/Python-1d4ed8">
<img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-0f766e">
<img alt="LangChain" src="https://img.shields.io/badge/LangChain-334155">
<img alt="FAISS" src="https://img.shields.io/badge/FAISS-5b21b6">

[Open live demo](https://sahithya-medagent.onrender.com/) · [Try the workflow](#try-the-workflow) · [Architecture](#architecture) · [Quick start](#quick-start)

</div>

![MedAgent searching fictional chart records for a term and showing the matching excerpt](docs/demo.webp)

## Try the workflow

Try a multi-term search such as **fatigue and sleep**. Each result shows which terms matched and which fictional record supplied the excerpt. Use **Save evidence notes** to download the matching excerpts.

1. Search the fictional chart for **fatigue**, **sleep**, or **hemoglobin**.
2. Expand the matched chart entry.
3. Open **Review note outline** to see how source notes can inform a structured draft.

The hosted walkthrough uses built-in fictional records. The local prototype adds PDF retrieval, OpenFDA label lookup, and model-backed note drafting.

## Architecture

```mermaid
flowchart TD
    A["Synthetic PDF in local app"] --> B["Split and embed document excerpts"]
    B --> C["Index excerpts for this session"]
    C --> D["Retrieve matching evidence"]
    D --> E["Review excerpts and model response"]
```

## Quick start

From a checkout of this repository, run:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Set `OPENAI_API_KEY` for the local model-backed app. Use synthetic documents and fictional conversations. Run `streamlit run demo.py` to try the no-key walkthrough locally.

## Project structure

| Path | Purpose |
| --- | --- |
| [app.py](app.py) | Local model-backed app and PDF upload |
| [orchestrator.py](orchestrator.py) | Model and tool selection |
| [tools/ehr_tool.py](tools/ehr_tool.py) | Per-session document search |
| [demo.py](demo.py) | Hosted synthetic-record walkthrough |
