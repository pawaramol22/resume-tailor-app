import sqlite3

db_path = "resume_tailor.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Add user_id column to resumes table if not exists
try:
    c.execute("ALTER TABLE resumes ADD COLUMN user_id TEXT")
except sqlite3.OperationalError:
    pass  # Column already exists

# Add user_id column to job_postings table if not exists
try:
    c.execute("ALTER TABLE job_postings ADD COLUMN user_id TEXT")
except sqlite3.OperationalError:
    pass  # Column already exists

conn.commit()
conn.close()
print("Columns user_id added to resumes and job_postings tables if not already present.")
