from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

engine = create_engine(
    "postgresql://postgres:123@localhost:5432/caregivers",
    echo=False,
    future=True
)

def run_query(query, fetch=False):
    try:
        with engine.connect() as conn:
            result = conn.execute(text(query))
            if fetch:
                columns = result.keys()
                rows = result.fetchall()
                return [dict(zip(columns, row)) for row in rows]
            else:
                conn.commit()
                print("Query executed successfully")
    except SQLAlchemyError as e:
        print("An error occurred:")
        print(str(e))
        return None


def print_query_results(query, title):
    """Helper function to execute and print query results with a title"""
    print(f"\n=== {title} ===")
    results = run_query(query, fetch=True)
    if not results:
        print("No results found or an error occurred.")
        return
        
    # Print headers
    headers = results[0].keys()
    header_row = " | ".join(headers)
    print(header_row)
    print("-" * len(header_row))
    
    # Print data rows
    for row in results:
        row_str = " | ".join(str(row[col]) for col in headers)
        print(row_str)


# 3. Update SQL Statement

# 3.1 Update phone
update_phone = """
UPDATE users
SET phone_number = '+77773414141'
WHERE given_name = 'Arman' AND surname = 'Armanov';
"""

run_query(update_phone)
print("Arman Armanov's phone number updated")

# 3.2 Add commission fee
commission_fee = """
UPDATE caregiver
SET hourly_rate =
    CASE
        WHEN hourly_rate < 10 THEN hourly_rate + 0.3
        ELSE hourly_rate * 1.10
    END;
"""

run_query(commission_fee)
print("Commission fee updated")
print("Updates completed")


# 4. Delete SQL Statement

# 4.1 Delete the jobs
delete_jobs = """
DELETE FROM job
WHERE member_user_id IN (
    SELECT member_user_id FROM users WHERE given_name='Amina' AND surname='Aminova'
);
"""

run_query(delete_jobs)
print("Jobs posted by Amina Aminova deleted")

# 4.2  Delete members
delete_members = """
DELETE FROM appointment
WHERE member_user_id IN (
    SELECT member_user_id
    FROM address
    WHERE street = 'Kabanbay Batyr'
);

DELETE FROM member
WHERE member_user_id IN (
    SELECT member_user_id
    FROM address
    WHERE street = 'Kabanbay Batyr'
);
"""

run_query(delete_members)
print("All members who live on Kabanbay Batyr street deleted")
print("Deletes completed")


# 5. Simple Queries

# 5.1 Select caregiver and member names for the accepted appointments
query_5_1 = """
SELECT DISTINCT
    uc.given_name AS caregiver_first_name,
    uc.surname AS caregiver_last_name,
    um.given_name AS member_first_name,
    um.surname AS member_last_name
FROM appointment a
JOIN caregiver c ON a.caregiver_user_id = c.caregiver_user_id
JOIN member m ON a.member_user_id = m.member_user_id
JOIN users uc ON c.caregiver_user_id = uc.user_id
JOIN users um ON m.member_user_id = um.user_id
WHERE a.status = 'accepted';
"""
print_query_results(query_5_1, "5.1 Caregiver and Member Names for Accepted Appointments")

# 5.2 List job ids that contain 'soft-spoken' in their other requirements
query_5_2 = """
SELECT 
    job_id,
    required_caregiving_type,
    other_requirements
FROM job
WHERE LOWER(other_requirements) LIKE '%soft-spoken%';
"""
print_query_results(query_5_2, "5.2 Jobs with 'soft-spoken' in Requirements")

# 5.3 List the work hours of all babysitter positions
query_5_3 = """
SELECT 
    c.caregiver_user_id,
    u.given_name || ' ' || u.surname AS babysitter_name,
    a.work_hours,
    a.appointment_date
FROM appointment a
JOIN caregiver c ON a.caregiver_user_id = c.caregiver_user_id
JOIN users u ON c.caregiver_user_id = u.user_id
WHERE c.caregiving_type = 'babysitter';
"""
print_query_results(query_5_3, "5.3 Work Hours of All Babysitter Positions")

# 5.4 List the members who are looking for Elderly Care in Astana and have 'No pets.' rule
query_5_4 = """
SELECT DISTINCT
    m.member_user_id,
    u.given_name || ' ' || u.surname AS member_name,
    u.phone_number,
    j.other_requirements
FROM member m
JOIN users u ON m.member_user_id = u.user_id
JOIN job j ON m.member_user_id = j.member_user_id
WHERE j.required_caregiving_type = 'Elderly Care'
  AND LOWER(u.city) = 'astana'
  AND LOWER(m.house_rules) LIKE '%no pet%';
"""
print_query_results(query_5_4, "5.4 Members Looking for Elderly Care in Astana with 'No Pets' Rule")


# 6. Complex Queries

# 6.1 Count the number of applicants for each job
query_6_1 = """
SELECT 
    j.job_id,
    j.required_caregiving_type,
    COUNT(ja.caregiver_user_id) AS total_applicants
FROM job j
LEFT JOIN job_application ja ON j.job_id = ja.job_id
GROUP BY j.job_id, j.required_caregiving_type
ORDER BY total_applicants DESC;
"""
print_query_results(query_6_1, "6.1 Number of Applicants per Job")

# 6.2 Total hours spent by caregivers for all accepted appointments
query_6_2 = """
SELECT 
    cu.given_name,
    cu.surname,
    SUM(a.work_hours) AS total_hours
FROM appointment a
JOIN caregiver cg ON a.caregiver_user_id = cg.caregiver_user_id
JOIN users cu ON cg.caregiver_user_id = cu.user_id
WHERE a.status = 'accepted'
GROUP BY cu.given_name, cu.surname;
"""
print_query_results(query_6_2, "6.2 Caregiver Work Hours Summary")

# 6.3 Average pay of caregivers based on accepted appointments
query_6_3 = """
SELECT 
    cu.given_name,
    cu.surname,
    AVG(cg.hourly_rate * a.work_hours) AS avg_pay
FROM appointment a
JOIN caregiver cg ON a.caregiver_user_id = cg.caregiver_user_id
JOIN users cu ON cg.caregiver_user_id = cu.user_id
WHERE a.status = 'accepted'
GROUP BY cu.given_name, cu.surname;

"""
print_query_results(query_6_3, "6.3 Average pay of caregivers based on accepted appointments")

# 6.4  Caregivers who earn above average based on accepted appointments
query_6_4 = """
WITH caregiver_earnings AS (
    SELECT 
        cu.given_name,
        cu.surname,
        SUM(cg.hourly_rate * a.work_hours) AS total_earnings
    FROM appointment a
    JOIN caregiver cg ON a.caregiver_user_id = cg.caregiver_user_id
    JOIN users cu ON cg.caregiver_user_id = cu.user_id
    WHERE a.status = 'accepted'
    GROUP BY cu.given_name, cu.surname
)
SELECT 
    given_name,
    surname,
    ROUND(total_earnings::numeric, 4) AS total_earnings
FROM caregiver_earnings
WHERE total_earnings > (SELECT AVG(total_earnings) FROM caregiver_earnings)
ORDER BY total_earnings DESC;
"""
print_query_results(query_6_4, "6.4  Caregivers who earn above average based on accepted appointments")

# 7. Query with a Derived Attribute

# 7.1 Calculate the total cost and revenue for each member
query_7_1 = """
SELECT 
    u.given_name,
    u.surname,
    SUM(cg.hourly_rate * a.work_hours) AS total_cost
FROM appointment a
JOIN caregiver cg ON a.caregiver_user_id = cg.caregiver_user_id
JOIN users u ON cg.caregiver_user_id = u.user_id
WHERE a.status = 'accepted'
GROUP BY u.given_name, u.surname;
"""
print_query_results(query_7_1, "7.1 Member Spending Analysis")


# 8. View Operation

# View all job applications and the applicants
run_query("""
CREATE OR REPLACE VIEW job_applications_view AS
SELECT 
    job_application.job_id,
    job_application.caregiver_user_id,
    users.given_name,
    users.surname,
    job_application.date_applied
FROM job_application
JOIN users ON job_application.caregiver_user_id = users.user_id;
""")

view = """
SELECT * FROM job_applications_view;
"""
print_query_results(view, "8. View all job applications and the applicants")
