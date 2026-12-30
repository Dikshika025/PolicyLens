import time
from google import genai

from policy_compare import compare_policy_documents


client = genai.Client()


test_cases = [

    {
        "name": "Identical Rules",
        "company_a": "Full-time employees receive 12 paid leaves per year.",
        "company_b": "Full-time employees receive 12 paid leaves per year.",
        "expected": "No Conflict"
    },
    {
        "name": "Different Leave Amounts",
        "company_a": "Full-time employees receive 12 paid leaves per year.",
        "company_b": "Full-time employees receive 18 paid leaves per year.",
        "expected": "Conflict"
    },
    {
        "name": "Same Meaning, Different Wording",
        "company_a": "Employees can work from home on Fridays.",
        "company_b": "Remote work is allowed every Friday.",
        "expected": "No Conflict"
    },
    {
        "name": "Opposite Work Rules",
        "company_a": "Employees can work from home on Fridays.",
        "company_b": "Employees cannot work from home on Fridays.",
        "expected": "Conflict"
    },
    {
        "name": "Approval Exception",
        "company_a": "Employees can work from home on Fridays.",
        "company_b": "Employees can work from home on Fridays only with manager approval.",
        "expected": "Partial Conflict"
    },
    {
        "name": "Different Review Months",
        "company_a": "Annual salary review takes place in January.",
        "company_b": "Annual salary review takes place in March.",
        "expected": "Conflict"
    },
    {
        "name": "Different Employee Groups",
        "company_a": "Full-time employees receive 12 paid leaves per year.",
        "company_b": "Interns receive 5 paid leaves per year.",
        "expected": "No Conflict"
    },
    {
        "name": "Same Leave Policy, Different Wording",
        "company_a": "Interns receive 5 paid leaves annually.",
        "company_b": "Interns are entitled to five paid leave days each year.",
        "expected": "No Conflict"
    },
    {
        "name": "Different Approval Requirements",
        "company_a": "Employees must submit leave requests to their manager.",
        "company_b": "Employees can submit leave requests directly to HR.",
        "expected": "Conflict"
    },
    {
        "name": "Missing Policy",
        "company_a": "Employees can work from home on Fridays.",
        "company_b": "No work-from-home rule is mentioned.",
        "expected": "Not Enough Information"
    },
    {
        "name": "Different Sick Leave Amounts",
        "company_a": "Employees receive 10 sick leaves annually.",
        "company_b": "Employees receive 15 sick leaves annually.",
        "expected": "Conflict"
    },
    {
        "name": "Same Work Location Rule",
        "company_a": "Employees must work from the office on Mondays.",
        "company_b": "Monday is a mandatory office working day.",
        "expected": "No Conflict"
    },
    {
        "name": "Different Probation Periods",
        "company_a": "New employees have a 3-month probation period.",
        "company_b": "New employees have a 6-month probation period.",
        "expected": "Conflict"
    },
    {
        "name": "Different Bonus Rules",
        "company_a": "Employees receive an annual performance bonus.",
        "company_b": "Employees do not receive an annual performance bonus.",
        "expected": "Conflict"
    },
    {
        "name": "Conditional Bonus",
        "company_a": "Employees receive an annual performance bonus.",
        "company_b": "Employees receive an annual performance bonus only if company targets are met.",
        "expected": "Partial Conflict"
    },
    {
        "name": "Different Maternity Leave",
        "company_a": "Employees receive 20 weeks of maternity leave.",
        "company_b": "Employees receive 26 weeks of maternity leave.",
        "expected": "Conflict"
    },
    {
        "name": "Same Salary Payment Date",
        "company_a": "Salaries are paid on the last working day of each month.",
        "company_b": "Monthly salaries are transferred on the final working day.",
        "expected": "No Conflict"
    },
    {
        "name": "Different Notice Periods",
        "company_a": "Employees must serve a 30-day notice period.",
        "company_b": "Employees must serve a 60-day notice period.",
        "expected": "Conflict"
    },
    {
        "name": "Different Training Rules",
        "company_a": "All new employees must complete onboarding training.",
        "company_b": "Only managers must complete onboarding training.",
        "expected": "Conflict"
    },
    {
        "name": "Missing Salary Information",
        "company_a": "Employees receive a salary review every January.",
        "company_b": "No salary review information is provided.",
        "expected": "Not Enough Information"
    }
]


correct = 0
incorrect = 0
api_failed = 0
completed = 0


print("\n========== POLICYLENS EVALUATION ==========")

for test in test_cases:

    print("\n--------------------------------")
    print("TEST:", test["name"])

    try:

        result_data = compare_policy_documents(
            client,
            test["company_a"],
            test["company_b"]
        )

        comparisons = result_data["comparisons"]

        if not comparisons:
            print("No comparison returned.")
            incorrect += 1
            completed += 1
            continue

        # Find the result for this test case.
        # These test cases contain one policy pair.
        prediction = comparisons[0]["result"]

        evidence_verified = comparisons[0]["evidence_verified"]

        print("Expected:", test["expected"])
        print("Predicted:", prediction)
        print("Reason:", comparisons[0]["reason"])
        print("Evidence verified:", evidence_verified)

        completed += 1

        if prediction.lower() == test["expected"].lower():

            print("Evaluation: Correct")
            correct += 1

        else:

            print("Evaluation: Incorrect")
            incorrect += 1

    except Exception as error:

        print("Evaluation failed:", error)
        api_failed += 1

    # Pause between API requests to reduce rate-limit errors.
    time.sleep(5)


print("\n========== EVALUATION SUMMARY ==========")

total = len(test_cases)

print("Total test cases:", total)
print("Completed tests:", completed)
print("Correct predictions:", correct)
print("Incorrect predictions:", incorrect)
print("API failures:", api_failed)

if completed > 0:

    accuracy = (correct / completed) * 100

    print("Evaluation Accuracy:", round(accuracy, 2), "%")

else:

    print("Evaluation Accuracy: Cannot be calculated")

print(
    "\nNote: Results are based on manually designed test cases. "
    "API failures are not counted as incorrect predictions."
)
