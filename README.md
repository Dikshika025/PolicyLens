# PolicyLens – AI-Powered HR Policy Conflict Detector

PolicyLens is an LLM-powered application that compares two HR policy documents, identifies conflicting or matching rules, and explains differences using evidence from the original documents.

It uses Google's Gemini AI model to understand policy statements, compare their meaning, and classify the results.

## Project Overview

HR policies can differ between companies in areas such as leave, work arrangements, salary reviews, probation periods, and notice periods.

Manually comparing these documents can be time-consuming.

PolicyLens helps automate this process by analysing two policy documents and presenting relevant comparisons with supporting quotations.

## Key Features

- Upload HR policies in TXT and PDF formats.
- Compare complete policy documents using Gemini.
- Identify conflicts and matching rules.
- Detect partial conflicts caused by additional conditions or restrictions.
- Identify cases where there is not enough information.
- Display explanations for each comparison.
- Verify AI-generated quotations against the original documents.
- Show an evidence verification summary.

## How It Works

1. Users upload two HR policy documents.
2. The application extracts text from the documents.
3. The extracted content is sent to Gemini.
4. Gemini identifies related policy statements and compares them.
5. Each comparison receives a result and explanation.
6. The application checks whether the returned quotations exist in the original documents.
7. Results are displayed through a Streamlit interface.

## System Architecture

```mermaid
flowchart TD
    A[Company A Policy] --> C[Streamlit Application]
    B[Company B Policy] --> C
    C --> D[Text Extraction]
    D --> E[Policy Comparison Module]
    E --> F[Google Gemini API]
    F --> G[Comparison Results]
    G --> H[Evidence Verification]
    H --> I[Results Display]
```

## Comparison Categories

| Result | Meaning |
|---|---|
| Conflict | Two related rules contradict each other. |
| No Conflict | Rules have the same meaning or apply to different groups without contradiction. |
| Partial Conflict | A rule introduces an additional condition or restriction. |
| Not Enough Information | Available information is insufficient for a reliable comparison. |

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- Streamlit
- PyPDF
- ReportLab

## Project Structure

```text
PolicyLens/
│
├── app.py
├── main.py
├── policy_compare.py
├── evaluate.py
├── test_cases.txt
├── requirements.txt
├── policy_a.txt
├── policy_b.txt
├── policy_a.pdf
├── policy_b.pdf
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Dikshika025/PolicyLens.git
cd PolicyLens
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Gemini API key

Set your Gemini API key as an environment variable named `GEMINI_API_KEY`.

Do not hardcode or upload your API key to GitHub.

### 4. Run the application

```bash
python -m streamlit run app.py
```

### 5. Run the evaluation

```bash
py evaluate.py
```

## Evaluation

PolicyLens was tested using 20 manually designed test cases covering:

- Identical policy statements
- Different leave amounts
- Different employee groups
- Work-from-home restrictions
- Approval requirements
- Salary review differences
- Sick leave and maternity leave
- Probation periods
- Bonus conditions
- Notice periods
- Missing policy information

**Observed evaluation result:**

- Total test cases: 20
- Correct predictions: 20
- Incorrect predictions: 0
- Accuracy: 100%

This result applies only to the 20 manually designed test cases and does not represent guaranteed accuracy on real-world HR documents.

## Limitations

- Scanned PDFs and image-only documents are not supported because OCR is not implemented.
- AI-generated classifications and explanations may not always be correct.
- Evidence verification checks whether returned quotations appear in the original documents; it does not independently validate the AI's reasoning.
- Large documents may require additional processing and testing.

## Future Improvements

- Add OCR support for scanned PDF documents.
- Improve handling of large policy documents.
- Add downloadable comparison reports.
- Expand evaluation with more diverse real-world policy documents.
- Improve comparison accuracy through additional testing.

## Application Screenshots

![PolicyLens Screenshot 81](Screenshot%20%2881%29.png)

![PolicyLens Screenshot 82](Screenshot%20%2882%29.png)

![PolicyLens Screenshot 83](Screenshot%20%2883%29.png)

![PolicyLens Screenshot 84](Screenshot%20%2884%29.png)

![PolicyLens Screenshot 85](Screenshot%20%2885%29.png)

![PolicyLens Screenshot 86](Screenshot%20%2886%29.png)

![PolicyLens Screenshot 87](Screenshot%20%2887%29.png)

## Acknowledgement

AI tools, including ChatGPT and Google Gemini, were used to support learning, debugging, prompt development, and testing during this project. The implementation and results were reviewed and tested during development.

---

**Developed by Dikshika Vuppula**

Built as a learning project to explore practical applications of Large Language Models.
