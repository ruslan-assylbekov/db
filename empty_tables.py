from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

engine = create_engine("postgresql://postgres:123@localhost:5432/caregivers")

truncate_sql = """
TRUNCATE TABLE
    appointment,
    job_application,
    job,
    address,
    member,
    caregiver,
    users
RESTART IDENTITY CASCADE;
"""

def main():
    try:
        with engine.begin() as conn:
            conn.execute(text(truncate_sql))
            print("All tables have been cleared")
    except SQLAlchemyError as e:
        print("Error while clearing tables:")
        print(str(e))

if __name__ == "__main__":
    main()
