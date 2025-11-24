#!/usr/bin/env python3
"""
Simple MySQL Migration Script for PythonAnywhere
Uses pure Python MySQL connection instead of SQLAlchemy
"""

import os
from dotenv import load_dotenv
import pymysql

def get_mysql_connection():
    """Get MySQL connection using pymysql"""
    load_dotenv()
    
    return pymysql.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME'),
        port=int(os.getenv('DB_PORT', 3306)),
        charset='utf8mb4'
    )

def create_tables():
    """Create MySQL database schema"""
    conn = get_mysql_connection()
    cursor = conn.cursor()
    
    try:
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                given_name VARCHAR(100) NOT NULL,
                surname VARCHAR(100) NOT NULL,
                city VARCHAR(100),
                phone_number VARCHAR(20),
                profile_description TEXT,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Caregivers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS caregiver (
                caregiver_user_id INT PRIMARY KEY,
                gender VARCHAR(10),
                caregiving_type VARCHAR(100),
                hourly_rate DECIMAL(10,2),
                FOREIGN KEY (caregiver_user_id) REFERENCES users(user_id)
            )
        """)
        
        # Members table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS member (
                member_user_id INT PRIMARY KEY,
                house_rules TEXT,
                dependent_description TEXT,
                FOREIGN KEY (member_user_id) REFERENCES users(user_id)
            )
        """)
        
        # Jobs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS job (
                job_id INT AUTO_INCREMENT PRIMARY KEY,
                member_user_id INT NOT NULL,
                required_caregiving_type VARCHAR(100) NOT NULL,
                other_requirements TEXT,
                date_posted DATE,
                status VARCHAR(50) DEFAULT 'open',
                posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (member_user_id) REFERENCES member(member_user_id)
            )
        """)
        
        # Job Applications table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS job_application (
                application_id INT AUTO_INCREMENT PRIMARY KEY,
                caregiver_user_id INT NOT NULL,
                job_id INT NOT NULL,
                date_applied DATE,
                status VARCHAR(50) DEFAULT 'pending',
                FOREIGN KEY (job_id) REFERENCES job(job_id),
                FOREIGN KEY (caregiver_user_id) REFERENCES caregiver(caregiver_user_id)
            )
        """)
        
        # Appointments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS appointment (
                appointment_id INT AUTO_INCREMENT PRIMARY KEY,
                caregiver_user_id INT NOT NULL,
                member_user_id INT NOT NULL,
                appointment_date DATE,
                appointment_time TIME,
                work_hours INT,
                status VARCHAR(50) DEFAULT 'scheduled',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (member_user_id) REFERENCES member(member_user_id),
                FOREIGN KEY (caregiver_user_id) REFERENCES caregiver(caregiver_user_id)
            )
        """)
        
        conn.commit()
        print("✅ MySQL database schema created successfully!")
        
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def insert_sample_data():
    """Insert sample data using existing insert statements"""
    conn = get_mysql_connection()
    cursor = conn.cursor()
    
    try:
        # Insert users
        users_data = [
            ('arman@mail.com','Arman','Armanov','Astana','+77770000001','Experienced with children','pass'),
            ('amira@mail.com','Amira','Aminova','Astana','+77770000002','Needs caregiver for son','pass'),
            ('aliya@mail.com','Aliya','Tulegenova','Almaty','+77770000003','Music student','pass'),
            ('dias@mail.com','Dias','Serikov','Astana','+77770000004','Sports lover','pass'),
            ('dana@mail.com','Dana','Nurpeis','Shymkent','+77770000005','Teacher','pass'),
            ('marat@mail.com','Marat','Bekov','Astana','+77770000006','Experienced elder caregiver','pass'),
            ('aigul@mail.com','Aigul','Kudaibergen','Almaty','+77770000007','Babysitter with 5 years exp','pass'),
            ('mira@mail.com','Mira','Nazarova','Astana','+77770000008','Looking for elderly caregiver','pass'),
            ('askar@mail.com','Askar','Turysbek','Astana','+77770000009','Student','pass'),
            ('adinur@mail.com','Adinur','Abzalov','Astana','+77770000010','Active and friendly','pass')
        ]
        
        cursor.executemany("""
            INSERT INTO users (email, given_name, surname, city, phone_number, profile_description, password)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, users_data)
        
        # Insert caregivers
        caregivers_data = [
            (1,'male','babysitter',8.5),
            (2,'female','babysitter',9.5),
            (3,'female','babysitter',9.0),
            (4,'male','elderly',12.0),
            (5,'female','playmate',7.5),
            (6,'male','elderly',15.0),
            (7,'female','babysitter',6.5),
            (8,'female','playmate',7.0),
            (9,'male','playmate',10.0),
            (10,'male','elderly',11.0)
        ]
        
        cursor.executemany("""
            INSERT INTO caregiver (caregiver_user_id, gender, caregiving_type, hourly_rate)
            VALUES (%s, %s, %s, %s)
        """, caregivers_data)
        
        # Insert members
        members_data = [
            (1,'No pets.','5-year-old son'),
            (2,'No pets.','Elderly mother'),
            (3,'No smoking.','Infant daughter'),
            (4,'Clean kitchen after cooking.','6-year-old son'),
            (5,'No pets.','Grandfather, 80'),
            (6,'No shoes in the house.','Teenager requiring assistance'),
            (7,'No guests allowed.','Elderly father'),
            (8,'No loud noises.','Baby boy'),
            (9,'Keep everything sanitized.','Autistic child'),
            (10,'No pets.','4-year-old boy')
        ]
        
        cursor.executemany("""
            INSERT INTO member (member_user_id, house_rules, dependent_description)
            VALUES (%s, %s, %s)
        """, members_data)
        
        # Insert jobs
        jobs_data = [
            (1,'babysitter','Soft-spoken, patient', '2025-11-01'),
            (2,'elderly','Gentle, experienced','2025-11-02'),
            (3,'babysitter','Soft-spoken, creative','2025-11-03'),
            (4,'playmate','Energetic','2025-11-04'),
            (5,'elderly','Calm, strong','2025-11-05'),
            (6,'elderly','Soft-spoken','2025-11-06'),
            (7,'playmate','Sports oriented','2025-11-07'),
            (8,'babysitter','Soft-spoken','2025-11-08'),
            (9,'elderly','Medical knowledge','2025-11-09'),
            (10,'babysitter','Creative and kind','2025-11-10')
        ]
        
        cursor.executemany("""
            INSERT INTO job (member_user_id, required_caregiving_type, other_requirements, date_posted)
            VALUES (%s, %s, %s, %s)
        """, jobs_data)
        
        # Insert job applications
        job_applications_data = [
            (1,1,'2025-11-05'),
            (3,1,'2025-11-05'),
            (7,3,'2025-11-06'),
            (4,2,'2025-11-06'),
            (6,2,'2025-11-06'),
            (10,5,'2025-11-07'),
            (1,8,'2025-11-08'),
            (3,8,'2025-11-08'),
            (9,7,'2025-11-09'),
            (5,4,'2025-11-05')
        ]
        
        cursor.executemany("""
            INSERT INTO job_application (caregiver_user_id, job_id, date_applied)
            VALUES (%s, %s, %s)
        """, job_applications_data)
        
        # Insert appointments
        appointments_data = [
            (1,1,'2025-12-01','09:00',3,'accepted'),
            (3,1,'2025-12-02','10:00',4,'pending'),
            (4,2,'2025-11-28','14:00',2,'accepted'),
            (6,5,'2025-11-25','12:00',5,'accepted'),
            (7,3,'2025-11-26','08:00',3,'rejected'),
            (9,4,'2025-11-27','15:00',2,'accepted'),
            (10,7,'2025-11-28','11:00',4,'pending'),
            (5,6,'2025-11-29','13:00',3,'accepted'),
            (3,8,'2025-11-30','09:00',2,'accepted'),
            (1,10,'2025-12-03','16:00',5,'accepted')
        ]
        
        cursor.executemany("""
            INSERT INTO appointment (caregiver_user_id, member_user_id, appointment_date, appointment_time, work_hours, status)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, appointments_data)
        
        conn.commit()
        print("✅ Sample data from insert_sql_statements.py inserted successfully!")
        print(f"✅ Inserted {cursor.rowcount} records in the last operation")
        
    except Exception as e:
        print(f"❌ Error inserting data: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def main():
    print("🔄 MySQL Migration Started")
    
    # Create tables
    create_tables()
    
    # Insert sample data
    insert_sample_data()
    
    print("🎉 Migration completed!")

if __name__ == "__main__":
    main()
