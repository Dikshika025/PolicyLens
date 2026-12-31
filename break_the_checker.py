"""Tests PolicyLens's quote check with fair and misleading quotes.

Put this file in the PolicyLens folder and run:  py break_the_checker.py
It does not call Gemini, so no API key is needed.
"""
from policy_compare import verify_quote

FRIDAY = "Employees can work from home on Fridays only with manager approval."
BONUS = "Employees receive an annual performance bonus only if company targets are met."
INTERNS = "Interns receive 5 paid leaves per year."

# (what I changed, the policy sentence, the quote given to the checker)
cases = [
    ("Condition cut off", FRIDAY, "Employees can work from home on Fridays"),
    ("Condition cut off", BONUS, "Employees receive an annual performance bonus"),
    ("Only one word", INTERNS, "leaves"),
    ("Number changed", INTERNS, "Interns receive 15 paid leaves per year."),
    ("Same meaning, one word different", INTERNS, "Interns get 5 paid leaves per year."),
]

for change, source, quote in cases:
    result = "PASSED" if verify_quote(quote, source) else "FLAGGED"
    print(f"{result:8} | {change:33} | {quote}")
