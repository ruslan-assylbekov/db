from flask import Flask, render_template, jsonify, request
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', '123')

# Production settings
if os.getenv('FLASK_ENV') == 'production':
    app.config['DEBUG'] = False
else:
    app.config['DEBUG'] = True

# Database configuration - support both MySQL and PostgreSQL
if os.getenv('DB_TYPE') == 'mysql':
    engine = create_engine(
        f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}",
        echo=False,
        future=True
    )
else:
    # Default to PostgreSQL
    engine = create_engine(
        f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}",
        echo=False,
        future=True
    )

def run_query(query, fetch=False, params=None):
    try:
        with engine.connect() as conn:
            if params:
                result = conn.execute(text(query), params)
            else:
                result = conn.execute(text(query))
            if fetch:
                columns = result.keys()
                rows = result.fetchall()
                return [dict(zip(columns, row)) for row in rows]
            else:
                conn.commit()
                return {"status": "success", "message": "Query executed successfully"}
    except Exception as e:
        print(f"Database error: {str(e)}")
        print(f"Query: {query}")
        print(f"Params: {params}")
        return {"status": "error", "message": str(e)}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/crud')
def crud_interface():
    return render_template('crud.html')

# API Routes
@app.route('/api/update_phone', methods=['POST'])
def update_phone():
    query = """
    UPDATE users
    SET phone_number = '+77773414141'
    WHERE given_name = 'Arman' AND surname = 'Armanov';
    """
    result = run_query(query)
    return jsonify(result)

@app.route('/api/update_commission', methods=['POST'])
def update_commission():
    query = """
    UPDATE caregiver
    SET hourly_rate =
        CASE
            WHEN hourly_rate < 10 THEN hourly_rate + 0.3
            ELSE hourly_rate * 1.10
        END;
    """
    result = run_query(query)
    return jsonify(result)

@app.route('/api/delete_jobs', methods=['POST'])
def delete_jobs():
    query = """
    DELETE FROM job
    WHERE member_user_id IN (
        SELECT member_user_id FROM users WHERE given_name='Amina' AND surname='Aminova'
    );
    """
    result = run_query(query)
    return jsonify(result)

@app.route('/api/delete_members', methods=['POST'])
def delete_members():
    query = """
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
    result = run_query(query)
    return jsonify(result)

@app.route('/api/query/accepted_appointments', methods=['GET'])
def get_accepted_appointments():
    query = """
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
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/query/soft_spoken_jobs', methods=['GET'])
def get_soft_spoken_jobs():
    query = """
    SELECT 
        job_id,
        required_caregiving_type,
        other_requirements
    FROM job
    WHERE LOWER(other_requirements) LIKE '%soft-spoken%';
    """
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/query/babysitter_hours', methods=['GET'])
def get_babysitter_hours():
    query = """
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
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})



@app.route('/api/query/elderly_care_no_pets', methods=['GET'])
def get_elderly_care_no_pets():
    query = """
    SELECT DISTINCT
        m.member_user_id,
        u.given_name || ' ' || u.surname AS member_name
    FROM member m
    JOIN users u ON m.member_user_id = u.user_id
    JOIN job j ON m.member_user_id = j.member_user_id
    WHERE j.required_caregiving_type = 'elderly'
      AND LOWER(u.city) LIKE '%astana%'
      AND LOWER(m.house_rules) LIKE '%no pets.%'
    """
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/query/applicants_per_job', methods=['GET'])
def get_applicants_per_job():
    query = """
    SELECT 
        j.job_id,
        j.required_caregiving_type,
        COUNT(ja.caregiver_user_id) AS total_applicants
    FROM job j
    LEFT JOIN job_application ja ON j.job_id = ja.job_id
    GROUP BY j.job_id, j.required_caregiving_type
    ORDER BY total_applicants DESC;
    """
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/query/caregiver_hours_summary', methods=['GET'])
def get_caregiver_hours_summary():
    query = """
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
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/query/caregiver_avg_pay', methods=['GET'])
def get_caregiver_avg_pay():
    query = """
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
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/query/above_avg_earners', methods=['GET'])
def get_above_avg_earners():
    query = """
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
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/query/member_spending', methods=['GET'])
def get_member_spending():
    query = """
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
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/query/job_applications_view', methods=['GET'])
def get_job_applications_view():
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
    
    query = "SELECT * FROM job_applications_view;"
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})


# CRUD Operations for Users
@app.route('/api/users', methods=['GET'])
def get_users():
    print("DEBUG: get_users called")
    query = "SELECT * FROM users"
    result = run_query(query, fetch=True)
    print(f"DEBUG: Query result: {result}")
    print(f"DEBUG: Number of users returned: {len(result) if result else 0}")
    return jsonify({"status": "success", "data": result})

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    query = "SELECT * FROM users WHERE user_id = :user_id"
    result = run_query(query, fetch=True, params={"user_id": user_id})
    if not result:
        return jsonify({"status": "error", "message": "User not found"}), 404
    return jsonify({"status": "success", "data": result[0]})

@app.route('/api/users', methods=['POST'])
def create_user():
    try:
        print("DEBUG: create_user called")
        if not request.is_json:
            return jsonify({"status": "error", "message": "Request must be JSON"}), 400
        
        data = request.get_json()
        print(f"DEBUG: User data received: {data}")
        if not data:
            return jsonify({"status": "error", "message": "No data provided"}), 400
            
        query = """
        INSERT INTO users (email, given_name, surname, city, phone_number, profile_description, password)
        VALUES (:email, :given_name, :surname, :city, :phone_number, :profile_description, :password)
        RETURNING user_id
        """
        result = run_query(query, fetch=True, params=data)
        print(f"DEBUG: Insert result: {result}")
        if result and isinstance(result, list) and len(result) > 0:
            print("DEBUG: User created successfully")
            return jsonify({"status": "success", "data": result[0]}), 201
        else:
            print("DEBUG: Failed to create user")
            return jsonify({"status": "error", "message": "Failed to create user"}), 500
    except Exception as e:
        print(f"Error in create_user: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    try:
        if not request.is_json:
            return jsonify({"status": "error", "message": "Request must be JSON"}), 400
        
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "No data provided"}), 400
            
        data['user_id'] = user_id
        query = """
        UPDATE users 
        SET email = :email, 
            given_name = :given_name, 
            surname = :surname, 
            city = :city, 
            phone_number = :phone_number, 
            profile_description = :profile_description
        WHERE user_id = :user_id
        RETURNING *
        """
        result = run_query(query, fetch=True, params=data)
        if result and isinstance(result, list) and len(result) > 0:
            return jsonify({"status": "success", "data": result[0]})
        else:
            return jsonify({"status": "error", "message": "User not found"}), 404
    except Exception as e:
        print(f"Error in update_user: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        query = "DELETE FROM users WHERE user_id = :user_id RETURNING user_id"
        result = run_query(query, fetch=True, params={"user_id": user_id})
        if result and isinstance(result, list) and len(result) > 0:
            return jsonify({"status": "success", "message": "User deleted successfully"})
        else:
            return jsonify({"status": "error", "message": "User not found"}), 404
    except Exception as e:
        print(f"Error in delete_user: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 400


# CRUD Operations for Caregiver
@app.route('/api/caregivers', methods=['GET'])
def get_caregivers():
    query = """
    SELECT c.*, u.given_name, u.surname, u.email, u.phone_number
    FROM caregiver c
    JOIN users u ON c.caregiver_user_id = u.user_id
    """
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/caregivers/<int:caregiver_id>', methods=['GET'])
def get_caregiver(caregiver_id):
    query = """
    SELECT c.*, u.given_name, u.surname, u.email, u.phone_number
    FROM caregiver c
    JOIN users u ON c.caregiver_user_id = u.user_id
    WHERE c.caregiver_user_id = :caregiver_id
    """
    result = run_query(query, fetch=True, params={"caregiver_id": caregiver_id})
    if not result:
        return jsonify({"status": "error", "message": "Caregiver not found"}), 404
    return jsonify({"status": "success", "data": result[0]})

@app.route('/api/caregivers', methods=['POST'])
def create_caregiver():
    data = request.json
    query = """
    INSERT INTO caregiver (caregiver_user_id, photo, gender, caregiving_type, hourly_rate)
    VALUES (:caregiver_user_id, :photo, :gender, :caregiving_type, :hourly_rate)
    RETURNING caregiver_user_id
    """
    try:
        result = run_query(query, fetch=True, params=data)
        return jsonify({"status": "success", "data": result[0]}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/caregivers/<int:caregiver_id>', methods=['PUT'])
def update_caregiver(caregiver_id):
    data = request.json
    data['caregiver_id'] = caregiver_id
    query = """
    UPDATE caregiver 
    SET photo = :photo,
        gender = :gender,
        caregiving_type = :caregiving_type,
        hourly_rate = :hourly_rate
    WHERE caregiver_user_id = :caregiver_id
    RETURNING *
    """
    try:
        result = run_query(query, fetch=True, params=data)
        if not result:
            return jsonify({"status": "error", "message": "Caregiver not found"}), 404
        return jsonify({"status": "success", "data": result[0]})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/caregivers/<int:caregiver_id>', methods=['DELETE'])
def delete_caregiver(caregiver_id):
    query = "DELETE FROM caregiver WHERE caregiver_user_id = :caregiver_id RETURNING caregiver_user_id"
    result = run_query(query, fetch=True, params={"caregiver_id": caregiver_id})
    if not result:
        return jsonify({"status": "error", "message": "Caregiver not found"}), 404
    return jsonify({"status": "success", "message": "Caregiver deleted successfully"})

# CRUD Operations for Member
@app.route('/api/members', methods=['GET'])
def get_members():
    query = """
    SELECT m.*, u.given_name, u.surname, u.email, u.phone_number
    FROM member m
    JOIN users u ON m.member_user_id = u.user_id
    """
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/members/<int:member_id>', methods=['GET'])
def get_member(member_id):
    query = """
    SELECT m.*, u.given_name, u.surname, u.email, u.phone_number
    FROM member m
    JOIN users u ON m.member_user_id = u.user_id
    WHERE m.member_user_id = :member_id
    """
    result = run_query(query, fetch=True, params={"member_id": member_id})
    if not result:
        return jsonify({"status": "error", "message": "Member not found"}), 404
    return jsonify({"status": "success", "data": result[0]})

@app.route('/api/members', methods=['POST'])
def create_member():
    data = request.json
    query = """
    INSERT INTO member (member_user_id, house_rules)
    VALUES (:member_user_id, :house_rules)
    RETURNING member_user_id
    """
    try:
        result = run_query(query, fetch=True, params=data)
        return jsonify({"status": "success", "data": result[0]}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

# CRUD Operations for Job
@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    query = """
    SELECT j.*, u.given_name, u.surname, u.phone_number
    FROM job j
    JOIN member m ON j.member_user_id = m.member_user_id
    JOIN users u ON m.member_user_id = u.user_id
    """
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

@app.route('/api/jobs/<int:job_id>', methods=['GET'])
def get_job(job_id):
    query = """
    SELECT j.*, u.given_name, u.surname, u.phone_number
    FROM job j
    JOIN member m ON j.member_user_id = m.member_user_id
    JOIN users u ON m.member_user_id = u.user_id
    WHERE j.job_id = :job_id
    """
    result = run_query(query, fetch=True, params={"job_id": job_id})
    if not result:
        return jsonify({"status": "error", "message": "Job not found"}), 404
    return jsonify({"status": "success", "data": result[0]})

# CRUD Operations for Appointment
@app.route('/api/appointments', methods=['GET'])
def get_appointments():
    query = """
    SELECT a.*, 
           m.given_name as member_name, 
           c.given_name as caregiver_name
    FROM appointment a
    JOIN users m ON a.member_user_id = m.user_id
    JOIN users c ON a.caregiver_user_id = c.user_id
    """
    result = run_query(query, fetch=True)
    return jsonify({"status": "success", "data": result})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
