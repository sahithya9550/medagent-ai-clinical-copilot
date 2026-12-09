import os
import tempfile
import streamlit as st

from orchestrator import build_medagent
from tools.ehr_tool import build_ehr_vectorstore

st.set_page_config(page_title="MedAgent", page_icon="🩺", layout="wide")
st.title("🩺 MedAgent — AI Clinical Copilot")

if "agent" not in st.session_state:
    try:
        st.session_state.agent = build_medagent()
    except ValueError:
        st.info("Set OPENAI_API_KEY in your local environment to run the model-backed app.")
        st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Upload Synthetic Records")
    uploaded = st.file_uploader(
        "Upload synthetic EHR PDFs",
        type="pdf",
        accept_multiple_files=True,
    )

    if uploaded and st.button("Process EHRs"):
        paths = []

        try:
            for f in uploaded:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(f.read())
                    paths.append(tmp.name)

            vectorstore = build_ehr_vectorstore(paths)
            st.session_state.agent = build_medagent(vectorstore)
            st.session_state.messages = []
            st.success(f"Loaded {len(paths)} EHR document(s)")

        except Exception as e:
            st.error(f"Failed to process EHRs: {str(e)}")

        finally:
            for path in paths:
                if os.path.exists(path):
                    os.remove(path)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

prompt = st.chat_input("Ask about your patient...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            try:
                result = st.session_state.agent.invoke(
                    {"messages": [{"role": "user", "content": prompt}]}
                )
                output = result["messages"][-1].content
            except Exception as e:
                output = f"Error: {str(e)}"

            st.write(output)

    st.session_state.messages.append({"role": "assistant", "content": output})