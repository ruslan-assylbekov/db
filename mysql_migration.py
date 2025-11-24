#!/usr/bin/env python3
"""
MySQL Migration Script for PythonAnywhere Deployment
Converts PostgreSQL SQL to MySQL compatible SQL
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

def migrate_to_mysql():
    """Create MySQL database schema"""
    
    # Load environment variables
    load_dotenv()
    
    # MySQL connection
    mysql_engine = create_engine(
        f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}",
        echo=True
    )
    
    # Create tables
    with mysql_engine.connect() as conn:
        
        # Users table
        conn.execute(text("""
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
        """))
        
        # Caregivers table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS caregiver (
                caregiver_user_id INT PRIMARY KEY,
                caregiving_type VARCHAR(100),
                hourly_rate DECIMAL(10,2),
                FOREIGN KEY (caregiver_user_id) REFERENCES users(user_id)
            )
        """))
        
        # Members table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS member (
                member_user_id INT PRIMARY KEY,
                house_rules TEXT,
                FOREIGN KEY (member_user_id) REFERENCES users(user_id)
            )
        """))
        
        # Jobs table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS job (
                job_id INT AUTO_INCREMENT PRIMARY KEY,
                member_user_id INT NOT NULL,
                required_caregiving_type VARCHAR(100) NOT NULL,
                other_requirements TEXT,
                status VARCHAR(50) DEFAULT 'open',
                posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (member_user_id) REFERENCES member(member_user_id)
            )
        """))
        
        # Appointments table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS appointment (
                appointment_id INT AUTO_INCREMENT PRIMARY KEY,
                member_user_id INT NOT NULL,
                caregiver_user_id INT NOT NULL,
                appointment_date DATETIME NOT NULL,
                status VARCHAR(50) DEFAULT 'scheduled',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (member_user_id) REFERENCES member(member_user_id),
                FOREIGN KEY (caregiver_user_id) REFERENCES caregiver(caregiver_user_id)
            )
        """))
        
        # Job Applications table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS job_application (
                application_id INT AUTO_INCREMENT PRIMARY KEY,
                job_id INT NOT NULL,
                caregiver_user_id INT NOT NULL,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(50) DEFAULT 'pending',
                FOREIGN KEY (job_id) REFERENCES job(job_id),
                FOREIGN KEY (caregiver_user_id) REFERENCES caregiver(caregiver_user_id)
            )
        """))
        
        conn.commit()
        print("✅ MySQL database schema created successfully!")

def insert_sample_data():
    """Insert sample data using existing insert statements"""
    
    load_dotenv()
    mysql_engine = create_engine(
        f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )
    
    with mysql_engine.connect() as conn:
        
        # Insert users (converted from PostgreSQL to MySQL)
        users_insert = """
        INSERT INTO users (email, given_name, surname, city, phone_number, profile_description, password)
        VALUES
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
        """
        conn.execute(text(users_insert))
        
        # Insert caregivers (converted from PostgreSQL to MySQL)
        caregivers_insert = """
        INSERT INTO caregiver (caregiver_user_id, gender, caregiving_type, hourly_rate)
        VALUES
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
        """
        conn.execute(text(caregivers_insert))
        
        # Insert members (converted from PostgreSQL to MySQL)
        members_insert = """
        INSERT INTO member (member_user_id, house_rules, dependent_description)
        VALUES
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
        """
        conn.execute(text(members_insert))
        
        # Insert jobs (converted from PostgreSQL to MySQL)
        jobs_insert = """
        INSERT INTO job (member_user_id, required_caregiving_type, other_requirements, date_posted)
        VALUES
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
        """
        conn.execute(text(jobs_insert))
        
        # Insert job applications (converted from PostgreSQL to MySQL)
        job_applications_insert = """
        INSERT INTO job_application (caregiver_user_id, job_id, date_applied)
        VALUES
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
        """
        conn.execute(text(job_applications_insert))
        
        # Insert appointments (converted from PostgreSQL to MySQL)
        appointments_insert = """
        INSERT INTO appointment (caregiver_user_id, member_user_id, appointment_date, appointment_time, work_hours, status)
        VALUES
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
        """
        conn.execute(text(appointments_insert))
        
        conn.commit()
        print("✅ Sample data from insert_sql_statements.py inserted successfully!")

if __name__ == "__main__":
    print("🔄 MySQL Migration Started")
    migrate_to_mysql()
    insert_sample_data()
    print("🎉 Migration completed!")
