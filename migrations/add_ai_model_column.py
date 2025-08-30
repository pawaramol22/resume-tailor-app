from sqlalchemy import text, inspect
from config.database import engine

def add_ai_model_column():
    """Add ai_model column to job_postings table"""
    print("Adding ai_model column to job_postings table...")

    # Check if column already exists
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns('job_postings')]

    if 'ai_model' in columns:
        print("ai_model column already exists!")
        return

    # Add the ai_model column
    with engine.connect() as conn:
        # Add column
        conn.execute(text("""
            ALTER TABLE job_postings
            ADD COLUMN ai_model VARCHAR(50) DEFAULT 'openai'
        """))

        # Update existing records that have NULL ai_model to 'openai'
        conn.execute(text("""
            UPDATE job_postings
            SET ai_model = 'openai'
            WHERE ai_model IS NULL
        """))

        conn.commit()

    print("ai_model column added successfully!")

if __name__ == "__main__":
    add_ai_model_column()
