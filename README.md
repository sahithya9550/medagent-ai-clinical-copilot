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

## Appointment scheduling

1. Enter a date, availability window, and time zone for the doctor and patient. Add a busy period if either person has a conflict.
2. Pick an overlapping slot and enter both attendee addresses.
3. Download the calendar invite, or send it from a private deployment with mail configured.

```mermaid
flowchart TD
    A["Doctor and patient availability"] --> B["Normalize time zones and exclude busy periods"]
    B --> C["Choose a shared slot"]
    C --> D["Create an RSVP-enabled invitation"]
    D --> E["Download calendar file"]
    D --> F["Send via authenticated SMTP"]
```

The hosted demo uses entered availability rather than direct calendar-account access. No mail credentials are configured in the public demo. A private deployment can enable delivery with `MEDAGENT_SCHEDULER_TOKEN`, `MEDAGENT_SMTP_HOST`, `MEDAGENT_SMTP_PORT`, `MEDAGENT_SMTP_SENDER`, and `MEDAGENT_SMTP_PASSWORD`. Use a trusted private SMTP provider and a deployment restricted to the scheduling team. The attendee calendar handles accept/decline responses. The app does not read RSVP status or attach clinical records.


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
