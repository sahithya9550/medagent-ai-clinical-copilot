import os
import re
from typing import Dict, Tuple

from dotenv import load_dotenv
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from tools.ehr_tool import search_patient_history_tool
from tools.fda_tool import check_drug_interactions



load_dotenv()


@tool
def analyze_lab_values(lab_text: str) -> str:
    """Analyze lab results and flag abnormal values."""
    normal_ranges = {
        "glucose": (70, 100, "mg/dL"),
        "hemoglobin": (12, 17.5, "g/dL"),
        "creatinine": (0.6, 1.2, "mg/dL"),
        "sodium": (136, 145, "mEq/L"),
        "potassium": (3.5, 5.0, "mEq/L"),
        "wbc": (4.5, 11.0, "K/uL"),
    }

    flags = []

    for test, (low, high, unit) in normal_ranges.items():
        if test in lab_text.lower():
            flags.append(f"{test.upper()}: Normal {low}-{high} {unit}")

    return "Reference ranges:\n" + "\n".join(flags) if flags else "Review manually."


@tool
def generate_soap_note(conversation: str) -> str:
    """Generate a clinical SOAP note from a doctor-patient conversation."""
    from openai import OpenAI

    client = OpenAI()

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a medical scribe. Generate a structured SOAP note "
                    "(Subjective, Objective, Assessment, Plan)."
                ),
            },
            {
                "role": "user",
                "content": f"Generate SOAP note:\n{conversation}",
            },
        ],
    )

    return response.choices[0].message.content


def build_medagent(vectorstore=None):
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY not found in environment. Add it to .env")

    tools = [
        search_patient_history_tool(vectorstore),
        check_drug_interactions,
        analyze_lab_values,
        generate_soap_note,
    ]

    agent = create_agent(
        model="gpt-4o",
        tools=tools,
        system_prompt=(
            "You are MedAgent, an expert AI clinical copilot. "
            "Be accurate, concise, and structured. "
            "Use tools when helpful. "
            "Flag urgent concerns clearly. "
            "Do not invent facts. "
            "If using patient history, say it came from uploaded records. "
            "If using drug data, say it came from OpenFDA label data."
        ),
    )

    return agent