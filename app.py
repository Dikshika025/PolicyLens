import streamlit as st
from google import genai
from pypdf import PdfReader

# Connect to Gemini
client = genai.Client()

# Page settings
st.set_page_config(
    page_title="PolicyLens",
    page_icon="📄",
    layout="centered"
)

# Project title
st.title("📄 PolicyLens")
st.subheader("AI-Powered HR Policy Conflict Detector")

st.write(
    "Upload two company HR policy documents "
    "to identify conflicting rules and differences."
)

st.divider()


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


# Organise policy statements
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


# Read uploaded text or PDF files
def read_policy_file(uploaded_file):

    if uploaded_file.name.lower().endswith(".pdf"):

        pdf_reader = PdfReader(uploaded_file)

        policy_text = ""

        for page in pdf_reader.pages:

            page_text = page.extract_text()

            if page_text:
                policy_text += page_text + "\n"

        return policy_text

    else:

        return uploaded_file.getvalue().decode("utf-8")


# Ask Gemini to compare two statements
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

    # Try the request up to two times
    for attempt in range(2):

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            return response.text

        except Exception as error:

            if "503" in str(error) and attempt == 0:
                continue

            raise error


# Upload Company A policy
st.write("### Company A Policy")

file_a = st.file_uploader(
    "Upload Company A policy",
    type=["txt", "pdf"],
    key="company_a"
)

# Upload Company B policy
st.write("### Company B Policy")

file_b = st.file_uploader(
    "Upload Company B policy",
    type=["txt", "pdf"],
    key="company_b"
)

st.divider()


# Compare button
if st.button("Compare Policies", type="primary"):

    if file_a is not None and file_b is not None:

        try:

            policy_a = read_policy_file(file_a)
            policy_b = read_policy_file(file_b)

            if not policy_a.strip() or not policy_b.strip():

                st.warning(
                    "Could not extract text from one or both files. "
                    "Please upload text-based PDFs or TXT files."
                )

            else:

                company_a = organise_policy(policy_a)
                company_b = organise_policy(policy_b)

                st.success(
                    "Both policy documents uploaded successfully!"
                )

                st.write("## AI Comparison Results")

                topics = [
                    "Paid Leaves",
                    "Work From Home",
                    "Salary Review"
                ]

                results_found = False

                for topic in topics:

                    groups_a = company_a.get(topic, {})
                    groups_b = company_b.get(topic, {})

                    all_groups = list(groups_a.keys())

                    for group in groups_b:

                        if group not in all_groups:
                            all_groups.append(group)

                    for group in all_groups:

                        # Compare matching employee groups
                        if group in groups_a and group in groups_b:

                            for sentence_a in groups_a[group]:

                                for sentence_b in groups_b[group]:

                                    results_found = True

                                    st.markdown(f"### {topic}")
                                    st.write("Employee group:", group)
                                    st.write("**Company A:**", sentence_a)
                                    st.write("**Company B:**", sentence_b)

                                    if sentence_a.strip() == sentence_b.strip():

                                        st.success("Same Rule")

                                        continue

                                    with st.spinner(
                                        "Gemini is analysing the policies..."
                                    ):

                                        try:

                                            ai_result = analyse_with_ai(
                                                sentence_a,
                                                sentence_b,
                                                group
                                            )

                                            st.markdown("**AI Analysis**")
                                            st.write(ai_result)

                                            # Verify original statements
                                            if (
                                                sentence_a.strip() in policy_a
                                                and sentence_b.strip() in policy_b
                                            ):

                                                st.success(
                                                    "Evidence Verification: Passed"
                                                )

                                            else:

                                                st.error(
                                                    "Evidence Verification: Failed"
                                                )

                                        except Exception as error:

                                            st.error(
                                                f"AI analysis failed: {error}"
                                            )

                        # Rules without a matching employee group
                        elif group in groups_a:

                            for sentence in groups_a[group]:

                                results_found = True

                                st.markdown(f"### {topic}")
                                st.write("Company A:", sentence)
                                st.write("Employee group:", group)

                                st.info(
                                    "Separate Policy Rule: "
                                    "No matching employee group found in Company B."
                                )

                        elif group in groups_b:

                            for sentence in groups_b[group]:

                                results_found = True

                                st.markdown(f"### {topic}")
                                st.write("Company B:", sentence)
                                st.write("Employee group:", group)

                                st.info(
                                    "Separate Policy Rule: "
                                    "No matching employee group found in Company A."
                                )

                if not results_found:

                    st.warning(
                        "No matching policy topics were found in the documents."
                    )

        except UnicodeDecodeError:

            st.error(
                "Could not read the text file. Please upload a UTF-8 encoded file."
            )

        except Exception as error:

            st.error(f"Could not process the uploaded files: {error}")

    else:

        st.warning("Please upload both policy documents.")