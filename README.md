# CodeGuard AI

## AI-Assisted Bug Detection and Explanation System

CSCI 4490 - Software Engineering Capstone  
University of Central Arkansas

### Team Members
- Cedric Fox
- Julie Muhimpundu

## Project Overview

CodeGuard AI is a Python application that helps users identify, understand, and correct programming errors. The system compares static analysis, AI-assisted analysis, and a hybrid approach.

## Features

- Static code analysis using Pylint
- AI-assisted analysis using the Groq API
- Hybrid analysis
- Bug explanations and suggested fixes
- Analysis history using SQLite
- Analytics dashboard
- JSON and PDF report exports
- Interactive Bug Hunter debugging game

## Technologies Used

- Python
- Streamlit
- Pylint
- Groq API
- SQLite
- Pandas
- Plotly
- Pytest
- ReportLab

## Installation

1. Clone the repository:

   git clone https://github.com/CedricF9/CodeGuard-AI.git

2. Open the project folder:

   cd CodeGuard-AI

3. Create a virtual environment:

   python -m venv .venv

4. Activate the virtual environment on Windows:

   .\.venv\Scripts\Activate.ps1

5. Install the required libraries:

   python -m pip install -r requirements.txt

6. Create a .env file in the project folder:

   GROQ_API_KEY=your_api_key_here

   A Groq API key is required for AI features.
   Static analysis can run without an API key.

## Running the Application

Run the following command:

    python -m streamlit run app.py

Open http://localhost:8501 in your browser.

## Testing

Run the automated tests using:

    python -m pytest -v

## Comparative Evaluation

The project includes ten sample Python programs used to compare static, AI, and hybrid analysis.

The evaluation results are included in CSV and JSON format.

To repeat the evaluation, run:

    python comparative_evaluation.py

## Security and Privacy

API credentials and local database files are excluded from version control using .gitignore.

Users should avoid submitting confidential source code to the external AI service.

## Limitations

The application currently supports Python only. AI-generated findings and explanations may not always be accurate and should be reviewed by the user.

## Future Improvements

- Support additional programming languages
- Improve duplicate finding detection
- Improve AI-generated answer validation
- Expand the evaluation dataset
- Improve privacy controls