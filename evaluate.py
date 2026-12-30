from google import genai
import time

# Connect to Gemini
client = genai.Client()


# Evaluation test cases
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


# Store evaluation results
correct = 0
incorrect = 0
api_failed = 0
completed = 0
total = len(test_cases)


# Run each test case
for test in test_cases:

    print("\n--------------------------------")
    print("TEST:", test["name"])

    prompt = f"""
You are an HR policy comparison assistant.

Compare these two policy statements.

Company A: {test["company_a"]}
Company B: {test["company_b"]}

Choose exactly one result:

Conflict
No Conflict
Partial Conflict
Not Enough Information

Rules:
1. Different employee groups do not automatically conflict.
2. Different numbers or dates for the same group may conflict.
3. Opposite instructions may conflict.
4. Consider approval requirements and exceptions.
5. If one policy is missing, choose Not Enough Information.
6. If two statements have the same meaning, choose No Conflict.
7. If one policy adds a condition or restriction, consider Partial Conflict.

Return your answer in this exact format:

Result: [one result]
Reason: [short explanation]
"""

    success = False

    # Retry API errors up to three times
    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            ai_answer = response.text.strip()

            print("Expected:", test["expected"])
            print("AI Answer:", ai_answer)

            # Extract the predicted result
            predicted_result = ""

            for line in ai_answer.splitlines():

                if line.strip().lower().startswith("result:"):

                    predicted_result = line.split(":", 1)[1].strip()
                    break

            completed += 1
            success = True

            # Compare prediction with expected result
            if predicted_result.lower() == test["expected"].lower():

                print("Evaluation: Correct")
                correct += 1

            else:

                print("Evaluation: Incorrect")
                incorrect += 1

            break

        except Exception as error:

            error_message = str(error)

            if "429" in error_message:

                print("API rate limit reached. Waiting 22 seconds...")
                time.sleep(22)

            elif "503" in error_message:

                print("Gemini is busy. Waiting 5 seconds...")
                time.sleep(5)

            else:

                print("API error:", error)
                break

    if not success:

        print("This test could not be completed.")
        api_failed += 1

    # Wait between requests
    time.sleep(5)


# Calculate evaluation accuracy
print("\n================================")
print("EVALUATION SUMMARY")
print("================================")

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

print("\nNote: Accuracy is based only on completed manually designed test cases.")