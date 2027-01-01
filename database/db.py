
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

host = os.getenv("TIDB_HOST")
port = int(os.getenv("TIDB_PORT", "4000"))
user = os.getenv("TIDB_USER")
password = os.getenv("TIDB_PASSWORD")
database = os.getenv("TIDB_DB_NAME", "test")
ca_path = os.getenv("CA_PATH", "").strip()


if not all([host, user, password]):
    raise ValueError(
        "Missing TiDB connection settings. "
        "Check your .env file."
    )


# ==========================================
# 2. TLS CONFIGURATION
# ==========================================

connect_args = {
    "ssl_verify_cert": True,
    "ssl_verify_identity": True
}

if ca_path:

    cert_path = Path(ca_path)

    if not cert_path.is_absolute():
        cert_path = BASE_DIR / cert_path

    if not cert_path.is_file():
        raise FileNotFoundError(
            f"CA certificate not found: {cert_path}"
        )

    connect_args["ssl_ca"] = str(cert_path)


# ==========================================
# 3. CREATE DATABASE ENGINE
# ==========================================

engine = create_engine(

    URL.create(
        drivername="mysql+pymysql",
        username=user,
        password=password,
        host=host,
        port=port,
        database=database
    ),

    connect_args=connect_args,
    pool_recycle=300,
    pool_pre_ping=True
)


# ==========================================
# 4. TEST DATABASE CONNECTION
# ==========================================

def test_connection():

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT VERSION()")
        )

        print("Connected to TiDB successfully!")
        print("Database version:", result.scalar())


# ==========================================
# 5. CREATE RESUME ANALYSIS TABLE
# ==========================================

def create_table():

    query = text("""
        CREATE TABLE IF NOT EXISTS resume_analysis (

            id INT AUTO_INCREMENT PRIMARY KEY,

            filename VARCHAR(255) NOT NULL,

            job_description TEXT,

            match_score INT,

            matched_skills TEXT,

            missing_skills TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)

    with engine.begin() as connection:

        connection.execute(query)

    print("Resume analysis table created successfully!")


# ==========================================
# 6. SAVE RESUME ANALYSIS
# ==========================================

def save_analysis(
    filename,
    job_description,
    match_score,
    matched_skills,
    missing_skills
):

    query = text("""
        INSERT INTO resume_analysis
        (
            filename,
            job_description,
            match_score,
            matched_skills,
            missing_skills
        )
        VALUES
        (
            :filename,
            :job_description,
            :match_score,
            :matched_skills,
            :missing_skills
        )
    """)

    with engine.begin() as connection:

        connection.execute(
            query,
            {
                "filename": filename,
                "job_description": job_description,
                "match_score": match_score,
                "matched_skills": ", ".join(matched_skills),
                "missing_skills": ", ".join(missing_skills)
            }
        )

    print("Analysis saved successfully!")


# ==========================================
# 7. GET ANALYSIS HISTORY
# ==========================================

def get_analysis_history():

    try:

        with engine.connect() as connection:

            query = text("""
                SELECT
                    id,
                    filename,
                    match_score,
                    created_at

                FROM resume_analysis

                ORDER BY created_at DESC, id DESC
            """)

            result = connection.execute(query)

            return result.mappings().all()

    except Exception:

        print("Error fetching analysis history.")

        raise


# ==========================================
# 8. GET DASHBOARD STATISTICS
# ==========================================

def get_dashboard_stats():

    try:

        with engine.connect() as connection:

            query = text("""
                SELECT

                    COUNT(*) AS total_resumes,

                    COALESCE(
                        ROUND(AVG(match_score)), 0
                    ) AS average_score,

                    COALESCE(
                        MAX(match_score), 0
                    ) AS highest_score

                FROM resume_analysis
            """)

            result = connection.execute(
                query
            ).mappings().first()

            return dict(result)

    except Exception:

        print("Error fetching dashboard statistics.")

        raise


# ==========================================
# 9. GET SCORE DISTRIBUTION
# ==========================================

def get_score_distribution():

    try:

        with engine.connect() as connection:

            query = text("""
                SELECT

                    COALESCE(
                        SUM(
                            CASE
                                WHEN match_score <= 40
                                THEN 1 ELSE 0
                            END
                        ), 0
                    ) AS low,

                    COALESCE(
                        SUM(
                            CASE
                                WHEN match_score > 40
                                AND match_score <= 70
                                THEN 1 ELSE 0
                            END
                        ), 0
                    ) AS moderate,

                    COALESCE(
                        SUM(
                            CASE
                                WHEN match_score > 70
                                THEN 1 ELSE 0
                            END
                        ), 0
                    ) AS high

                FROM resume_analysis
            """)

            result = connection.execute(
                query
            ).mappings().first()

            return dict(result)

    except Exception:

        print("Error fetching score distribution.")

        raise


# ==========================================
# 10. DELETE ANALYSIS
# ==========================================

def delete_analysis(analysis_id):

    query = text("""
        DELETE FROM resume_analysis
        WHERE id = :analysis_id
    """)

    with engine.begin() as connection:

        result = connection.execute(
            query,
            {"analysis_id": analysis_id}
        )

        return result.rowcount > 0


# ==========================================
# 11. RUN DATABASE TEST
# ==========================================

if __name__ == "__main__":

    test_connection()
    create_table()
