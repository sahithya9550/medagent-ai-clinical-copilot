from tools.ehr_tool import search_patient_history


def run_patient_context_agent(query: str) -> str:
    """Retrieve relevant patient history."""
    return search_patient_history.invoke(query)