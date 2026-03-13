from tools.fda_tool import check_drug_interactions


def run_drug_interaction_agent(drugs: str) -> str:
    """Check drug interactions."""
    return check_drug_interactions.invoke(drugs)