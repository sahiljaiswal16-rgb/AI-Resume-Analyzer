
import os
import re
from io import BytesIO

import fitz

from flask import (
    Flask,
    render_template,
    request,
    send_file,
    session,
    redirect,
    url_for
)

from werkzeug.utils import secure_filename

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

from database.db import (
    save_analysis,
    get_analysis_history,
    get_dashboard_stats,
    get_score_distribution,
    delete_analysis
)


# ==========================================
# 1. FLASK CONFIGURATION
# ==========================================

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY") or os.urandom(32)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# ==========================================
# 2. SKILL WEIGHTS
# ==========================================

SKILL_WEIGHTS = {
    "Python": 30,
    "SQL": 25,
    "MySQL": 10,
    "Flask": 20,
    "Django": 20,
    "Java": 20,
    "JavaScript": 15,
    "HTML": 10,
    "CSS": 10,
    "React": 15,
    "Power BI": 15,
    "Excel": 10,
    "Pandas": 15,
    "NumPy": 10,
    "Machine Learning": 20,
    "Data Analysis": 20,
    "Data Visualization": 15,
    "Git": 10,
    "GitHub": 5,
    "REST API": 15
}

SKILLS = list(SKILL_WEIGHTS.keys())


# ==========================================
# 3. SKILL RECOMMENDATIONS
# ==========================================

SKILL_RECOMMENDATIONS = {
    "Python": "Learn Python fundamentals, functions and OOP.",
    "SQL": "Practice SQL queries, joins and subqueries.",
    "MySQL": "Learn database design and MySQL queries.",
    "Flask": "Build web applications using Flask.",
    "Django": "Learn Django framework and its architecture.",
    "Java": "Practice Java programming and OOP concepts.",
    "JavaScript": "Learn JavaScript fundamentals and DOM.",
    "HTML": "Learn HTML structure and semantic elements.",
    "CSS": "Practice CSS layouts, Flexbox and Grid.",
    "React": "Learn React components, hooks and state.",
    "Power BI": "Create dashboards and reports using Power BI.",
    "Excel": "Practice Excel formulas, charts and pivot tables.",
    "Pandas": "Learn data cleaning and manipulation with Pandas.",
    "NumPy": "Practice numerical computing using NumPy.",
    "Machine Learning": "Learn ML algorithms and model evaluation.",
    "Data Analysis": "Practice analyzing datasets and finding insights.",
    "Data Visualization": "Learn charts and effective data visualization.",
    "Git": "Learn version control using Git.",
    "GitHub": "Practice managing and sharing projects on GitHub.",
    "REST API": "Learn REST API development and integration."
}


# ==========================================
# 4. FIND SKILLS FUNCTION
# ==========================================

def find_skills(text):

    found_skills = []

    for skill in SKILLS:

        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)

    return found_skills


# ==========================================
# 5. HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# 6. ANALYSIS HISTORY
# ==========================================

@app.route("/history")
def analysis_history():

    history = get_analysis_history()

    return render_template(
        "history.html",
        history=history
    )


# ==========================================
# 7. DELETE ANALYSIS
# ==========================================

@app.route("/delete-analysis/<int:analysis_id>", methods=["POST"])
def delete_analysis_route(analysis_id):

    deleted = delete_analysis(analysis_id)

    if deleted:
        return redirect(url_for("analysis_history"))

    return "Analysis not found", 404


# ==========================================
# 8. DASHBOARD
# ==========================================

@app.route("/dashboard")
def dashboard():

    stats = get_dashboard_stats()

    history = get_analysis_history()[:5]

    distribution = get_score_distribution()

    average_score = stats.get("average_score") or 0

    if average_score >= 80:
        performance = "Excellent"

    elif average_score >= 60:
        performance = "Good"

    elif average_score >= 40:
        performance = "Needs Improvement"

    else:
        performance = "Poor"

    return render_template(
        "dashboard.html",
        stats=stats,
        history=history,
        distribution=distribution,
        performance=performance
    )


# ==========================================
# 9. RESUME ANALYSIS
# ==========================================

@app.route("/extract", methods=["POST"])
def extract_resume():

    try:

        # ----------------------------------
        # File validation
        # ----------------------------------

        if "resume" not in request.files:

            return render_template(
                "index.html",
                error_message="Please upload a resume."
            )

        file = request.files["resume"]

        job_description = request.form.get(
            "job_description", ""
        ).strip()

        if not file or file.filename == "":

            return render_template(
                "index.html",
                error_message="Please select a PDF file."
            )

        if not file.filename.lower().endswith(".pdf"):

            return render_template(
                "index.html",
                error_message="Only PDF files are allowed."
            )

        if not job_description:

            return render_template(
                "index.html",
                error_message="Please enter a job description."
            )

        filename = secure_filename(file.filename)

        if not filename:

            return render_template(
                "index.html",
                error_message="Invalid filename."
            )

        # ----------------------------------
        # Read PDF
        # ----------------------------------

        pdf_data = file.read()

        if not pdf_data:

            return render_template(
                "index.html",
                error_message="The uploaded PDF is empty."
            )

        if len(pdf_data) > 5 * 1024 * 1024:

            return render_template(
                "index.html",
                error_message="PDF size must not exceed 5 MB."
            )

        # ----------------------------------
        # Extract PDF text
        # ----------------------------------

        resume_text = ""

        with fitz.open(
            stream=pdf_data,
            filetype="pdf"
        ) as pdf:

            if pdf.needs_pass:

                return render_template(
                    "index.html",
                    error_message=(
                        "Password-protected PDFs are not supported."
                    )
                )

            for page in pdf:

                resume_text += page.get_text() + "\n"

        if not resume_text.strip():

            return render_template(
                "index.html",
                error_message=(
                    "No readable text found. "
                    "Please upload a text-based PDF."
                )
            )

        # ----------------------------------
        # Find skills
        # ----------------------------------

        resume_skills = find_skills(resume_text)

        required_skills = find_skills(job_description)

        # ----------------------------------
        # Matched and missing skills
        # ----------------------------------

        matched_skills = [
            skill
            for skill in required_skills
            if skill in resume_skills
        ]

        missing_skills = [
            skill
            for skill in required_skills
            if skill not in resume_skills
        ]

        # ----------------------------------
        # Weighted score
        # ----------------------------------

        total_weight = sum(
            SKILL_WEIGHTS[skill]
            for skill in required_skills
        )

        matched_weight = sum(
            SKILL_WEIGHTS[skill]
            for skill in matched_skills
        )

        score = (
            round((matched_weight / total_weight) * 100)
            if total_weight > 0
            else 0
        )

        # ----------------------------------
        # Strengths
        # ----------------------------------

        strengths = [
                   f"Your resume contains the keyword '{skill}'."for skill in matched_skills
                    ]

        # ----------------------------------
        # Recommendations
        # ----------------------------------

        recommendations = [
            SKILL_RECOMMENDATIONS[skill]
            for skill in missing_skills
        ]

        # ----------------------------------
        # Statistics
        # ----------------------------------

        total_required = len(required_skills)

        total_matched = len(matched_skills)

        total_missing = len(missing_skills)

        skill_coverage = score

        # ----------------------------------
        # Analysis message
        # ----------------------------------

        if score >= 80:

            analysis_message = (
                "Excellent! Your resume has a strong "
                "match with the job description."
            )

        elif score >= 50:

            analysis_message = (
                "Good match, but there are some skills "
                "you should improve."
            )

        else:

            analysis_message = (
                "Your resume needs improvement to match "
                "the job requirements."
            )

        # ----------------------------------
        # Store latest analysis in session
        # ----------------------------------

        session["analysis_result"] = {
            "filename": filename,
            "score": score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "strengths": strengths,
            "recommendations": recommendations
        }

        # ----------------------------------
        # Save analysis in TiDB
        # ----------------------------------

        save_analysis(
            filename,
            job_description,
            score,
            matched_skills,
            missing_skills
        )

        # ----------------------------------
        # Display results
        # ----------------------------------

        return render_template(
            "result.html",
            filename=filename,
            score=score,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            required_skills=required_skills,
            strengths=strengths,
            recommendations=recommendations,
            total_required=total_required,
            total_matched=total_matched,
            total_missing=total_missing,
            skill_coverage=skill_coverage,
            analysis_message=analysis_message
        )

    except Exception:

        app.logger.exception("Resume analysis failed")

        return render_template(
            "index.html",
            error_message=(
                "An error occurred while analyzing your resume. "
                "Please check the PDF and database connection, "
                "then try again."
            )
        ), 500


# ==========================================
# 10. DOWNLOAD PDF REPORT
# ==========================================

@app.route("/download-report")
def download_report():

    analysis = session.get("analysis_result")

    if not analysis:

        return (
            "No analysis found. Please analyze a resume first.",
            400
        )

    buffer = BytesIO()

    pdf = canvas.Canvas(
        buffer,
        pagesize=A4
    )

    width, height = A4

    y = height - 60

    # ----------------------------------
    # Helper: start new page
    # ----------------------------------

    def new_page():

        nonlocal y

        pdf.showPage()

        y = height - 60

    # ----------------------------------
    # Helper: draw wrapped text
    # ----------------------------------

    def draw_wrapped_text(text, x, max_width, font, size):

        nonlocal y

        # ReportLab Helvetica supports Latin-1.
        # Replace unsupported characters safely.
        text = str(text).encode(
            "latin-1",
            errors="replace"
        ).decode("latin-1")

        words = text.split()

        lines = []
        current_line = ""

        for word in words:

            test_line = (
                current_line + " " + word
            ).strip()

            if stringWidth(test_line, font, size) <= max_width:

                current_line = test_line

            else:

                if current_line:
                    lines.append(current_line)

                current_line = word

        if current_line:
            lines.append(current_line)

        pdf.setFont(font, size)

        for line in lines:

            if y < 60:
                new_page()
                pdf.setFont(font, size)

            pdf.drawString(x, y, line)

            y -= size + 5

    # ----------------------------------
    # PDF heading
    # ----------------------------------

    pdf.setFont("Helvetica-Bold", 20)

    pdf.drawString(
        50,
        y,
        "AI Resume Analyzer Report"
    )

    y -= 45

    # ----------------------------------
    # Resume filename
    # ----------------------------------

    pdf.setFont("Helvetica-Bold", 12)

    pdf.drawString(
        50,
        y,
        "Resume Filename:"
    )

    y -= 20

    draw_wrapped_text(
        analysis["filename"],
        50,
        width - 100,
        "Helvetica",
        11
    )

    y -= 20

    # ----------------------------------
    # Match score
    # ----------------------------------

    pdf.setFont("Helvetica-Bold", 16)

    pdf.drawString(
        50,
        y,
        f"Match Score: {analysis['score']}%"
    )

    y -= 45

    # ----------------------------------
    # Helper: PDF sections
    # ----------------------------------

    def add_section(title, items):

        nonlocal y

        if y < 90:
            new_page()

        pdf.setFont("Helvetica-Bold", 13)

        pdf.drawString(
            50,
            y,
            title
        )

        y -= 25

        if not items:
            items = ["None"]

        for item in items:

            draw_wrapped_text(
                "- " + str(item),
                60,
                width - 120,
                "Helvetica",
                10
            )

        y -= 15

    # ----------------------------------
    # Report sections
    # ----------------------------------

    add_section(
        "Matched Skills",
        analysis["matched_skills"]
    )

    add_section(
        "Missing Skills",
        analysis["missing_skills"]
    )

    add_section(
        "Strengths",
        analysis["strengths"]
    )

    add_section(
        "Recommendations",
        analysis["recommendations"]
    )

    # ----------------------------------
    # Footer
    # ----------------------------------

    pdf.setFont("Helvetica-Oblique", 9)

    pdf.drawString(
        50,
        30,
        "Generated by AI Resume Analyzer"
    )

    pdf.save()

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="resume_analysis_report.pdf",
        mimetype="application/pdf"
    )


# ==========================================
# 11. FILE SIZE ERROR HANDLER
# ==========================================

@app.errorhandler(413)
def file_too_large(error):

    return render_template(
        "error.html",
        error_message="File size must not exceed 5 MB."
    ), 413


# ==========================================
# 12. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    print("\n========== REGISTERED ROUTES ==========")

    for route in app.url_map.iter_rules():
        print(route)

    print("=======================================\n")

    app.run(debug=True)
