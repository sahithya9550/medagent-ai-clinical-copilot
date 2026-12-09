from pathlib import Path
import re

import streamlit as st
from appointments import render as render_appointments

RECORDS = {
    "Intake note": "Morgan Lee reported a two-week history of fatigue at a fictional training visit.",
    "Visit summary": "The fictional record lists a follow-up discussion about sleep habits. No diagnosis is recorded.",
    "Lab record": "A synthetic hemoglobin result was included for demonstration. Reference ranges were omitted.",
}

st.set_page_config(page_title="MedAgent", layout="wide")
stylesheet = Path(__file__).with_name("portfolio.css").read_text()
st.markdown(f"<style>{stylesheet}</style>", unsafe_allow_html=True)
view = st.segmented_control("Workspace", ["Appointment scheduling", "Record review"], default="Appointment scheduling")
if view != "Record review":
    render_appointments()
    st.stop()
st.markdown('<section class="pf-hero"><div><strong>MedAgent</strong><h1>Find the evidence in the record</h1><p>Search fictional chart notes or review how an excerpt supports a SOAP outline.</p></div><span class="pf-art folio" aria-hidden="true"></span></section>', unsafe_allow_html=True)
st.caption("This interactive walkthrough uses fictional records and runs without an external model.")
controls, result = st.columns([1, 1.4], gap="large")
with controls:
    with st.container(border=True):
        st.subheader("Workflow")
        task = st.radio("Choose a workflow", ["Search sample records", "Review note outline"])
        query = ""
        if task == "Search sample records":
            query = st.text_input("Search the fictional chart", "fatigue").casefold().strip()

with result:
    if task == "Search sample records":
        st.subheader("Matching evidence")
        terms = set(re.findall(r"\w+", query)) - {"a", "the", "and", "in", "about"}
        matches = []
        for label, record in RECORDS.items():
            found = terms & set(re.findall(r"\w+", record.casefold()))
            if found:
                matches.append((label, record, found))
        matches.sort(key=lambda match: (-len(match[2]), match[0]))
        for label, record, found in matches:
            with st.expander(label, expanded=True):
                st.write(record)
                st.caption(f"Matched terms: {', '.join(sorted(found))}")
        if matches:
            excerpts = "\n".join(f"- {label}: {record}" for label, record, _ in matches)
            st.download_button("Save evidence notes", excerpts, "medagent-evidence.md", "text/markdown")
        if not matches:
            st.info("Try fatigue, sleep, or hemoglobin.")
    else:
        st.subheader("Sample SOAP outline")
        st.markdown(
            "**Subjective** — Two weeks of reported fatigue.\n\n"
            "**Objective** — The sample chart contains a lab entry with no reference range.\n\n"
            "**Assessment** — No diagnosis documented in the example.\n\n"
            "**Plan** — Follow-up discussion about sleep habits recorded."
        )
        with st.expander("Supporting sample records"):
            for label, record in RECORDS.items():
                st.markdown(f"**{label}**")
                st.write(record)
