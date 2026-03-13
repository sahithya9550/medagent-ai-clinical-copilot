from orchestrator import analyze_lab_values


def run_lab_analyzer_agent(lab_text: str) -> str:
    """Analyze lab values."""
    return analyze_lab_values.invoke(lab_text)