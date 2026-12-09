from tools.ehr_tool import search_patient_history_tool


def run_patient_context_agent(query: str, vectorstore=None) -> str:
    """Retrieve relevant excerpts from the supplied document index."""
    return search_patient_history_tool(vectorstore).invoke(query)
