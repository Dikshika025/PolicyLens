from google import genai

client = genai.Client()

# Read the policy files
with open("policy_a.txt", "r", encoding="utf-8") as file:
    policy_a = file.read()

with open("policy_b.txt", "r", encoding="utf-8") as file:
    policy_b = file.read()


# Identify the topic of a policy statement
def find_topic(sentence):

    sentence = sentence.lower()

    if "paid leaves" in sentence:
        return "Paid Leaves"

    elif ("work from home" in sentence
          or "remote work" in sentence
          or "work remotely" in sentence):
        return "Work From Home"

    elif "salary review" in sentence:
        return "Salary Review"

    else:
        return None


# Identify the employee group
def find_employee_group(sentence):

    sentence = sentence.lower()

    if "interns" in sentence:
        return "Interns"

    elif "full-time" in sentence:
        return "Full-time Employees"

    elif "part-time" in sentence:
        return "Part-time Employees"

    elif "employees" in sentence:
        return "Employees"

    else:
        return "Not specified"


# Organise policy statements by topic and employee group
def organise_policy(policy):

    organised = {}

    for sentence in policy.split("\n"):

        topic = find_topic(sentence)

        if topic is None:
            continue

        group = find_employee_group(sentence)

        if topic not in organised:
            organised[topic] = {}

        if group not in organised[topic]:
            organised[topic][group] = []

        organised[topic][group].append(sentence)

    return organised


# Send matching policies to Gemini
def analyse_with_ai(sentence_a, sentence_b, group):

    prompt = f"""
You are an HR policy comparison assistant.

Compare these two policy statements.

Company A: {sentence_a}
Company B: {sentence_b}

Employee group: {group}

Follow these rules:

1. Different numbers or dates for the same group may indicate a conflict.
2. Opposite instructions may indicate a conflict.
3. Pay attention to exceptions and approval requirements.
4. Do not assume information that is not provided.
5. If both policies can be followed together, do not call them a conflict.

Return your answer in this format:

Result: Conflict, No Conflict or Partial Conflict
Reason: Explain why in simple words.
Difference: Explain the exact difference.
Exception: Mention any special condition or approval requirement.
"""

    # Try the Gemini request up to two times
    for attempt in range(2):

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            print("\nAI ANALYSIS")
            print(response.text)

            # Verify that both statements exist in the original files
            if (sentence_a.strip() in policy_a
                    and sentence_b.strip() in policy_b):

                print("\nEvidence Verification: Passed")
                print("Both statements exist in the original files.")

            else:
                print("\nEvidence Verification: Failed")

            return

        except Exception as error:

            print("\nAI request failed.")
            print("Reason:", error)

            if "503" in str(error) and attempt == 0:
                print("Temporary server issue. Trying once more...")
            else:
                print("Could not complete AI analysis.")
                return


# Organise both companies' policies
company_a = organise_policy(policy_a)
company_b = organise_policy(policy_b)

print("COMPANY A POLICY")
print(policy_a)

print("\nCOMPANY B POLICY")
print(policy_b)


# Compare policies topic by topic
topics = ["Paid Leaves", "Work From Home", "Salary Review"]

for topic in topics:

    if topic not in company_a or topic not in company_b:
        continue

    groups_a = company_a[topic]
    groups_b = company_b[topic]

    all_groups = list(groups_a.keys())

    for group in groups_b:

        if group not in all_groups:
            all_groups.append(group)

    for group in all_groups:

        # If the group exists in both companies
        if group in groups_a and group in groups_b:

            for sentence_a in groups_a[group]:
                for sentence_b in groups_b[group]:

                    print("\nMatching topic:", topic)
                    print("Employee group:", group)
                    print("Company A:", sentence_a)
                    print("Company B:", sentence_b)

                    if sentence_a.strip() == sentence_b.strip():

                        print("Result: Same rule")

                    else:

                        print("Result: Needs AI review")

                        analyse_with_ai(
                            sentence_a,
                            sentence_b,
                            group
                        )

        # If the group exists only in Company A
        elif group in groups_a:

            for sentence in groups_a[group]:

                print("\nTopic:", topic)
                print("Company A:", sentence)
                print("Employee group:", group)
                print("Result: Separate policy rule")
                print("No matching employee group found in Company B.")

        # If the group exists only in Company B
        elif group in groups_b:

            for sentence in groups_b[group]:

                print("\nTopic:", topic)
                print("Company B:", sentence)
                print("Employee group:", group)
                print("Result: Separate policy rule")
                print("No matching employee group found in Company A.")