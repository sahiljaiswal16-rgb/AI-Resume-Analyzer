# AI Resume Analyzer

A Python and Flask-based web application that analyzes resumes against job descriptions, identifies matching and missing skills, calculates a resume match score, and provides recommendations to help users improve their job readiness.

## Project Overview

AI Resume Analyzer allows users to upload their resumes in PDF format and compare them with a specific job description.

The application extracts resume text, identifies relevant technical skills, calculates a weighted match score, and displays a detailed analysis.

Analysis history is stored in a TiDB database, allowing users to view previous analyses and delete individual records.

**Note:** The current application uses rule-based keyword matching and weighted scoring. It does not use a generative AI model.

## Features

- **PDF Resume Upload:** Upload text-based PDF resumes.
- **Resume Text Extraction:** Extract text using PyMuPDF.
- **Skill Detection:** Identify technical skills using Python and regular expressions.
- **Weighted Match Score:** Calculate a percentage based on detected matching skills.
- **Matched Skills:** Display skills found in both the resume and job description.
- **Missing Skills:** Identify skills detected in the job description but not in the resume.
- **Skill Recommendations:** Provide suggestions based on missing skills.
- **Analysis Summary:** Display required, matched, and missing skill counts.
- **PDF Report Generation:** Download the analysis results as a PDF report.
- **Analysis History:** Store and view previous resume analyses.
- **Individual History Deletion:** Delete specific analysis records.
- **Dashboard:** View statistics and resume score distribution.
- **Error Handling:** Handle invalid uploads and analysis errors.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML5 | Frontend structure |
| CSS3 | Frontend styling |
| PyMuPDF | PDF text extraction |
| SQLAlchemy | Database interaction |
| TiDB Cloud | Database storage |
| PyMySQL | MySQL database driver |
| ReportLab | PDF report generation |
| Chart.js | Dashboard visualizations |
| python-dotenv | Environment variable management |

## Project Structure

```text
AI_Resume_Analyzer/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── templates/
│   ├── index.html
│   ├── result.html
│   ├── error.html
│   ├── history.html
│   └── dashboard.html
│
├── static/
│   └── style.css
│
└── uploads/
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Resume-Analyzer.git
```

```bash
cd AI-Resume-Analyzer
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your TiDB database configuration:

```env
TIDB_HOST=your_tidb_host
TIDB_PORT=4000
TIDB_USER=your_tidb_username
TIDB_PASSWORD=your_tidb_password
TIDB_DB_NAME=test
CA_PATH=
```

Replace the placeholder values with your actual TiDB Cloud credentials.

Keep your `.env` file private. Never upload database credentials to GitHub.

### 5. Create the Database Table

Run:

```bash
python -m database.db
```

This tests the database connection and creates the required `resume_analysis` table.

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## How to Use

1. Open the AI Resume Analyzer application.
2. Upload your resume in PDF format.
3. Paste the relevant job description.
4. Click **Analyze Resume**.
5. View your resume match score and analysis summary.
6. Review matched and missing skills.
7. Check the skill recommendations.
8. Download your analysis report as a PDF.
9. Visit Analysis History to view or delete previous records.
10. Open the Dashboard to view analysis statistics.

## Database

The application uses TiDB Cloud to store resume analysis records.

The `resume_analysis` table stores:

- Analysis ID
- Resume filename
- Job description
- Match score
- Matched skills
- Missing skills
- Analysis date

Users can view previous records and delete individual analysis entries.

## Limitations

- The application currently supports text-based PDF resumes.
- Scanned PDFs requiring OCR are not supported.
- Skill detection is based on predefined keywords.
- Match scores are based on predefined skill weights and are not an industry-standard measure of hiring suitability.
- The application does not currently use a generative AI model to understand context or evaluate actual skill proficiency.

## Future Improvements

- Integrate a genuine AI or NLP-based resume analysis model.
- Add OCR support for scanned resumes.
- Support additional resume file formats.
- Improve skill extraction and contextual matching.
- Add user authentication and individual analysis accounts.
- Provide more detailed career and learning recommendations.

## Author

**Sahil Jaiswal**

Second-Year Information Technology Engineering Student

GitHub: https://github.com/sahiljaiswal16-rgb

LinkedIn: https://linkedin.com/in/sahiljaiswal25

---

*Developed as a practical project to explore Python, Flask, database integration, PDF processing, and data visualization.*