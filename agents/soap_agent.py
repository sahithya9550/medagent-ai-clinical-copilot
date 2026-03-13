from orchestrator import generate_soap_note


def run_soap_note_agent(conversation: str) -> str:
    """Generate SOAP note."""
    return generate_soap_note.invoke(conversation)