# AI Resume Analyzer

A web-based Resume Analyzer built with Python and Flask that evaluates how well a resume matches a given Job Description (JD). It extracts text from PDF resumes, identifies relevant skills, calculates a weighted match score, and generates an analysis report.

## Features

- Upload resumes in PDF format.
- Extract resume text using PyMuPDF.
- Detect skills using predefined keyword matching.
- Calculate a weighted resume match score.
- Identify matched and missing skills.
- Provide skill-based recommendations.
- Display analysis history.
- Delete individual analysis records.
- Dashboard with statistics and score distribution.
- Download analysis reports as PDF.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| HTML, CSS | Frontend |
| PyMuPDF | PDF text extraction |
| SQLAlchemy | Database interaction |
| TiDB Cloud | Database |
| PyMySQL | MySQL connection |
| ReportLab | PDF report generation |
| Chart.js | Dashboard charts |

## Project Structure

```text
AI-Resume-Analyzer/
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── static/
│   └── style.css
│
├── templates/
│   ├── dashboard.html
│   ├── error.html
│   ├── history.html
│   ├── index.html
│   └── result.html
│
├── uploads/
│   └── .gitkeep
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sahiljaiswal16-rgb/AI-Resume-Analyzer.git
```

### 2. Open the project directory

```bash
cd AI-Resume-Analyzer
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root.

Add your own TiDB Cloud credentials:

```env
TIDB_HOST=your_host
TIDB_PORT=4000
TIDB_USER=your_username
TIDB_PASSWORD=your_password
TIDB_DB_NAME=test
CA_PATH=
```

Never upload your `.env` file or database credentials to GitHub.

### 7. Initialize the database

```bash
python -m database.db
```

This assumes your `database/db.py` supports initialization when run as a module.

### 8. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## How It Works

1. Upload a PDF resume.
2. Enter the target Job Description.
3. The application extracts text from the resume.
4. It identifies skills using predefined keywords.
5. A weighted match score is calculated.
6. Matched and missing skills are displayed.
7. The analysis can be saved and viewed in history.
8. Download the generated PDF report.

## Current Limitations

- Uses rule-based keyword matching, not a trained AI or LLM model.
- Match scores are heuristic estimates, not actual hiring predictions.
- Scanned PDFs are not supported because OCR is not implemented.
- Skill detection depends on predefined keywords.
- Chart.js requires an internet connection through its CDN.

## Future Improvements

- Integrate an LLM for contextual resume analysis.
- Add OCR support for scanned documents.
- Support DOCX resumes.
- Improve skill matching using NLP.
- Add user authentication.
- Improve recommendations and reporting.

## Author

**Sahil Jaiswal**

Second-Year Information Technology Engineering Student  
Konkan Gyanpeeth College of Engineering

- GitHub: https://github.com/sahiljaiswal16-rgb
- LinkedIn: https://linkedin.com/in/sahiljaiswal25
