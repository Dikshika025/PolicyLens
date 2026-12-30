import json
import re
from google import genai


MODEL_NAME = "gemini-3.5-flash-lite"

VALID_RESULTS = [
    "Conflict",
    "No Conflict",
    "Partial Conflict",
    "Not Enough Information"
]


def normalize_text(text):
    """Normalize text for evidence matching."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def verify_quote(quote, original_text):
    """Check whether an AI-generated quote exists in the source."""

    if not quote or not quote.strip():
        return False

    return normalize_text(quote) in normalize_text(original_text)


def compare_policy_documents(client, company_a_text, company_b_text):
    """
    Compare two complete policy documents using Gemini.
    This function is shared by the application and evaluator.
    """

    prompt = f"""
You are an HR policy comparison assistant.

Compare the two complete policy documents below.

COMPANY A DOCUMENT:
{company_a_text}

COMPANY B DOCUMENT:
{company_b_text}

YOUR TASK:

1. Read all the policy statements in both documents.
2. Identify related policy statements, even when they use different wording.
3. Compare their meaning, employee groups, numbers, dates,
   conditions, exceptions and requirements.
4. Do not restrict your comparison to any predefined topics.
5. Different employee groups do not automatically create a conflict.
6. Do not invent missing policy information.
7. Include the exact original wording as evidence.

Choose exactly one result for each comparison:

- Conflict
- No Conflict
- Partial Conflict
- Not Enough Information

RESULT GUIDELINES:

Conflict:
The same policy requirement has contradictory values or instructions.

No Conflict:
The statements have the same meaning or apply to different groups
without contradicting each other.

Partial Conflict:
The policies are similar, but one adds a condition or restriction.

Not Enough Information:
There is insufficient information to establish a reliable comparison.

IMPORTANT:
- Quotes must be copied exactly from the original documents.
- Do not rewrite or summarize the quotes.
- If no corresponding rule exists in one document,
  use an empty string for that document's quote.
- Do not create comparisons between unrelated policies.
- Return every relevant comparison you can identify.

Return ONLY valid JSON in this exact structure:

{{
    "comparisons": [
        {{
            "company_a_quote": "Exact statement from Company A",
            "company_b_quote": "Exact statement from Company B",
            "result": "Conflict",
            "reason": "Short explanation of the difference"
        }}
    ]
}}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    ai_text = response.text.strip()

    # Remove JSON code fences if Gemini includes them.
    if ai_text.startswith("```"):
        ai_text = re.sub(r"^```(?:json)?\s*", "", ai_text)
        ai_text = re.sub(r"\s*```$", "", ai_text)

    try:
        result_data = json.loads(ai_text)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Gemini did not return valid JSON."
        ) from error

    if not isinstance(result_data, dict):
        raise ValueError("Invalid response structure.")

    comparisons = result_data.get("comparisons")

    if not isinstance(comparisons, list):
        raise ValueError("The response does not contain a valid comparisons list.")

    verified_comparisons = []

    for item in comparisons:

        if not isinstance(item, dict):
            continue

        quote_a = item.get("company_a_quote", "")
        quote_b = item.get("company_b_quote", "")
        result = item.get("result", "")
        reason = item.get("reason", "")

        if not all(isinstance(value, str) for value in
                   [quote_a, quote_b, result, reason]):
            continue

        if result not in VALID_RESULTS:
            continue

        # Verify Gemini's actual quotations against the source documents.
        quote_a_verified = (
            verify_quote(quote_a, company_a_text)
            if quote_a else False
        )

        quote_b_verified = (
            verify_quote(quote_b, company_b_text)
            if quote_b else False
        )

        # Both quotes must be verified for a complete comparison.
        evidence_verified = (
            quote_a_verified and quote_b_verified
        )

        verified_comparisons.append({
            "company_a_quote": quote_a,
            "company_b_quote": quote_b,
            "result": result,
            "reason": reason,
            "company_a_quote_verified": quote_a_verified,
            "company_b_quote_verified": quote_b_verified,
            "evidence_verified": evidence_verified
        })

    return {
        "comparisons": verified_comparisons
    }