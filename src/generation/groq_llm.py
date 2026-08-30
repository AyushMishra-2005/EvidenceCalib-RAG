import os
import json

from dotenv import load_dotenv
from groq import Groq


load_dotenv()


api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found in .env"
    )


client = Groq(
    api_key=api_key
)


MODEL = "openai/gpt-oss-20b"


def generate_answer(claim, evidence):

    """
    Generate an evidence-grounded answer
    using GPT-OSS 20B.
    """

    evidence_text = ""


    for i, item in enumerate(
        evidence,
        start=1
    ):

        metadata = item["metadata"]

        evidence_id = (
            f"scifact_doc_"
            f"{metadata['doc_id']}"
            f"_sentence_"
            f"{metadata['sentence_id']}"
        )

        text = metadata["text"]


        evidence_text += (
            f"\n"
            f"Evidence {i}\n"
            f"ID: {evidence_id}\n"
            f"Text: {text}\n"
        )


    prompt = f"""
You are a scientific evidence verification assistant.

Your job is to determine whether the CLAIM is supported
by the provided EVIDENCE.

IMPORTANT RULES:

1. Use ONLY the provided evidence.
2. Do NOT use outside knowledge.
3. Do NOT invent facts.
4. If the evidence clearly supports the claim, return SUPPORT.
5. If the evidence clearly contradicts the claim, return CONTRADICT.
6. If the evidence is insufficient, return INSUFFICIENT.
7. Cite the evidence IDs that support your decision.
8. Keep the explanation concise.

CLAIM:
{claim}

EVIDENCE:
{evidence_text}

Return ONLY valid JSON in this format:

{{
    "verdict": "SUPPORT",
    "answer": "Short explanation based only on the evidence.",
    "evidence_ids": [
        "scifact_doc_4983_sentence_2"
    ]
}}

The verdict MUST be exactly one of:

SUPPORT
CONTRADICT
INSUFFICIENT
"""


    response = client.chat.completions.create(

        model=MODEL,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict scientific "
                    "evidence-based assistant."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0,

        response_format={
            "type": "json_object"
        }
    )


    content = response.choices[0].message.content


    try:

        result = json.loads(content)

    except json.JSONDecodeError:

        raise ValueError(
            "GPT returned invalid JSON:\n"
            + content
        )


    return result