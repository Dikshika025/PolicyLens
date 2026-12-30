# PolicyLens – AI-Powered HR Policy Conflict Detector

## Project Overview

PolicyLens is an AI-powered application that compares two company HR policy documents and identifies conflicting rules.

It uses a Large Language Model (LLM) to understand policy statements, detect differences, and explain the results with evidence from the original documents.

## Features

- Compare two HR policy documents.
- Identify conflicts, matching rules, and partial conflicts.
- Explain why two policy statements differ.
- Upload TXT and text-based PDF files.
- Extract text from PDF documents.
- Verify that the AI's cited policy statements exist in the original documents.
- Evaluate AI responses using manually designed test cases.

## Technologies Used

- Python
- Google Gemini API
- Streamlit
- PyPDF
- ReportLab

## How It Works

1. The user uploads two HR policy documents.
2. The application extracts text from the documents.
3. It identifies supported policy topics and employee groups.
4. Relevant policy statements are passed to Gemini.
5. Gemini compares the statements and returns a result.
6. The application displays the result and explanation.
7. Evidence verification checks whether the statements appear in the original documents.

## Conflict Categories

- Conflict – Two policies contain contradictory rules.
- No Conflict – Both policies express the same meaning or apply to different employee groups.
- Partial Conflict – One policy adds a condition or restriction.
- Not Enough Information – One policy does not provide enough information for comparison.

## Evaluation

The project includes 20 manually designed test cases covering different policy comparison scenarios.

Evaluation results:

| Metric | Result |
|---|---:|
| Total test cases | 20 |
| Completed tests | 20 |
| Correct predictions | 20 |
| Incorrect predictions | 0 |
| API failures | 0 |
| Evaluation accuracy | 100% |

Note: This result is based on a small, manually designed test set. It does not represent guaranteed accuracy on real-world HR documents.

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_LINK
```

### 2. Open the project folder

```bash
cd ContradictionDetective
```

### 3. Install dependencies

```bash
py -m pip install google-genai streamlit pypdf reportlab
```

### 4. Set the Gemini API key

Create a Gemini API key through Google AI Studio.

Set it as a Windows environment variable named:

```text
GEMINI_API_KEY
```

Do not upload your API key to GitHub.

### 5. Run the application

```bash
py -m streamlit run app.py
```

### 6. Run the evaluation

```bash
py evaluate.py
```

## Current Limitations

- The application currently recognizes three main policy topics: paid leaves, work from home, and salary review.
- Employee group identification uses simple keyword matching.
- Scanned PDFs and image-only documents are not supported because OCR is not implemented.
- Evaluation uses a small set of manually created test cases.
- AI-generated results should be reviewed before making actual HR decisions.

## Future Improvements

- Support more HR policy topics.
- Add OCR support for scanned documents.
- Improve policy matching and employee group identification.
- Expand the evaluation dataset.
- Improve handling of complex policy conditions and exceptions.

## Author

Dikshika Vuppula