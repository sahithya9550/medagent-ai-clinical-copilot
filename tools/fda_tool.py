import requests
from langchain.tools import tool


@tool
def check_drug_interactions(drugs: str) -> str:
    """Check drug interactions using OpenFDA API. Pass comma-separated drug names."""
    
    drug_list = [d.strip().lower() for d in drugs.split(",")]
    results = []

    for drug in drug_list:
        url = f"https://api.fda.gov/drug/label.json?search=openfda.generic_name:{drug}&limit=1"

        try:
            resp = requests.get(url, timeout=5)
            data = resp.json()

            if "results" in data and data["results"]:
                label = data["results"][0]

                interactions = label.get("drug_interactions", ["No interactions found"])
                warning = label.get("warnings", ["No warnings"])

                results.append(
                    f"--- {drug.upper()} ---\n"
                    f"Interactions: {str(interactions[0])[:300]}\n"
                    f"Warnings: {str(warning[0])[:200]}"
                )
            else:
                results.append(f"{drug.upper()}: Not found in FDA database")

        except Exception as e:
            results.append(f"{drug}: Error - {str(e)}")

    return "\n\n".join(results)