import streamlit as st
from google import genai
from pypdf import PdfReader
from io import BytesIO

from policy_compare import compare_policy_documents


# Page settings
st.set_page_config(
    page_title="PolicyLens",
    page_icon="📄",
    layout="wide"
)


# Gemini connection
client = genai.Client()


# Application title
st.title("📄 PolicyLens")
st.subheader("AI-Powered HR Policy Conflict Detector")

st.write(
    "Upload two HR policy documents to identify conflicting rules, "
    "matching policies, and differences with supporting evidence."
)


# Read uploaded TXT or PDF files
def read_policy_file(uploaded_file):

    file_bytes = uploaded_file.getvalue()

    if uploaded_file.name.lower().endswith(".pdf"):

        reader = PdfReader(BytesIO(file_bytes))

        extracted_text = ""

        for page in reader.pages:
            extracted_text += (page.extract_text() or "") + "\n"

        if not extracted_text.strip():
            raise ValueError(
                "No readable text found in this PDF. "
                "Scanned PDFs are not supported yet."
            )

        return extracted_text

    return file_bytes.decode("utf-8-sig")


# Upload section
col1, col2 = st.columns(2)

with col1:

    st.markdown("### Company A")
    file_a = st.file_uploader(
        "Upload Company A policy",
        type=["txt", "pdf"],
        key="company_a"
    )

with col2:

    st.markdown("### Company B")
    file_b = st.file_uploader(
        "Upload Company B policy",
        type=["txt", "pdf"],
        key="company_b"
    )


# Compare button
if st.button("Compare Policies", type="primary"):

    if file_a is None or file_b is None:

        st.warning("Please upload both policy documents.")

    else:

        try:

            with st.spinner("Reading policy documents..."):

                company_a_text = read_policy_file(file_a)
                company_b_text = read_policy_file(file_b)

            if not company_a_text.strip() or not company_b_text.strip():

                st.warning("One of the uploaded documents is empty.")

            else:

                with st.spinner(
                    "Gemini is comparing all policy statements..."
                ):

                    results = compare_policy_documents(
                        client,
                        company_a_text,
                        company_b_text
                    )

                comparisons = results["comparisons"]

                st.markdown("---")
                st.header("Comparison Results")

                if not comparisons:

                    st.info(
                        "No related policy comparisons were returned. "
                        "This does not necessarily mean there are no conflicts."
                    )

                else:

                    verified_count = 0

                    for index, item in enumerate(comparisons, start=1):

                        st.markdown(f"### Comparison {index}")

                        st.write("**Result:**", item["result"])

                        st.write("**Reason:**", item["reason"])

                        st.markdown("**Company A evidence:**")

                        if item["company_a_quote"]:
                            st.write(f'> "{item["company_a_quote"]}"')
                        else:
                            st.write("No matching statement returned.")

                        st.markdown("**Company B evidence:**")

                        if item["company_b_quote"]:
                            st.write(f'> "{item["company_b_quote"]}"')
                        else:
                            st.write("No matching statement returned.")

                        if item["evidence_verified"]:

                            st.success(
                                "Evidence Verification: Both quotes "
                                "were found in the original documents."
                            )

                            verified_count += 1

                        else:

                            st.warning(
                                "Evidence Verification: One or both "
                                "quotes could not be verified. "
                                "Review this comparison manually."
                            )

                        st.markdown("---")

                    st.subheader("Evidence Summary")

                    st.write(
                        f"Verified comparisons: "
                        f"{verified_count} / {len(comparisons)}"
                    )

                    st.caption(
                        "Verification checks whether Gemini's returned "
                        "quotes appear in the original documents. "
                        "It does not independently prove that the AI's "
                        "classification or explanation is correct."
                    )

        except Exception as error:

            st.error(f"An error occurred: {error}")

            st.info(
                "Please check your uploaded files, Gemini API availability, "
                "and API quota before trying again."
            )


# Footer
st.markdown("---")

st.caption(
    "PolicyLens | AI-assisted HR policy comparison. "
    "Always review important policy decisions manually."
)