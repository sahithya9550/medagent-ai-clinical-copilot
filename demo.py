import streamlit as st

RECORDS = {
    "Intake note": "Morgan Lee reported a two-week history of fatigue at a fictional training visit.",
    "Visit summary": "The fictional record lists a follow-up discussion about sleep habits. No diagnosis is recorded.",
    "Lab record": "A synthetic hemoglobin result was included for demonstration. Reference ranges were omitted.",
}

st.set_page_config(page_title="MedAgent", layout="wide")
st.title("MedAgent")
st.write("Explore how a clinical-document assistant can surface evidence and organize notes.")
st.caption("This interactive walkthrough uses fictional records and runs without an external model.")
task = st.radio("Choose a workflow", ["Search sample records", "Review note outline"], horizontal=True)

if task == "Search sample records":
    query = st.text_input("Search the fictional chart", "fatigue").casefold().strip()
    matches = [(label, record) for label, record in RECORDS.items() if query and query in record.casefold()]
    for label, record in matches:
        with st.expander(label, expanded=True):
            st.write(record)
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
