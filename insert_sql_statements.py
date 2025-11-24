from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

engine = create_engine("postgresql://postgres:123@localhost:5432/caregivers")


def run(query):
    try:
        with engine.begin() as conn:
            conn.execute(text(query))
            print("Query executed and committed successfully")
    except SQLAlchemyError as e:
        print("An error occurred:")
        print(str(e))



run("""
TRUNCATE TABLE job_application, appointment, job, member, caregiver, address, users RESTART IDENTITY CASCADE;
""")


# 1. Create SQL Statements
create_tables_sql = """
CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    given_name TEXT,
    surname TEXT,
    city TEXT,
    phone_number TEXT,
    profile_description TEXT,
    password TEXT
);

CREATE TABLE IF NOT EXISTS caregiver (
    caregiver_user_id INTEGER PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    photo TEXT,
    gender TEXT,
    caregiving_type TEXT,
    hourly_rate DECIMAL(10,2)
);

CREATE TABLE IF NOT EXISTS member (
    member_user_id INTEGER PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    house_rules TEXT,
    dependent_description TEXT
);

CREATE TABLE IF NOT EXISTS address (
    member_user_id INTEGER PRIMARY KEY REFERENCES member(member_user_id) ON DELETE CASCADE,
    house_number TEXT,
    street TEXT,
    town TEXT
);

CREATE TABLE IF NOT EXISTS job (
    job_id SERIAL PRIMARY KEY,
    member_user_id INTEGER REFERENCES member(member_user_id) ON DELETE CASCADE,
    required_caregiving_type TEXT,
    other_requirements TEXT,
    date_posted DATE
);

CREATE TABLE IF NOT EXISTS job_application (
    caregiver_user_id INTEGER REFERENCES caregiver(caregiver_user_id) ON DELETE CASCADE,
    job_id INTEGER REFERENCES job(job_id) ON DELETE CASCADE,
    date_applied DATE,
    PRIMARY KEY (caregiver_user_id, job_id)
);

CREATE TABLE IF NOT EXISTS appointment (
    appointment_id SERIAL PRIMARY KEY,
    caregiver_user_id INTEGER REFERENCES caregiver(caregiver_user_id),
    member_user_id INTEGER REFERENCES member(member_user_id),
    appointment_date DATE,
    appointment_time TIME,
    work_hours INTEGER,
    status TEXT
);
"""

run(create_tables_sql)
print("Tables created")


# 2. Insert SQL Statements
insert_sql = """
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
('adinur@mail.com','Adinur','Abzalov','Astana','+77770000010','Active and friendly','pass');

INSERT INTO caregiver (caregiver_user_id, photo, gender, caregiving_type, hourly_rate)
VALUES
(1,'photo1.jpg','male','babysitter',8.5),
(2,'photo2.jpg','female','babysitter',9.5),
(3,'photo3.jpg','female','babysitter',9.0),
(4,'photo4.jpg','male','elderly',12.0),
(5,'photo5.jpg','female','playmate',7.5),
(6,'photo6.jpg','male','elderly',15.0),
(7,'photo7.jpg','female','babysitter',6.5),
(8,'photo8.jpg','female','playmate',7.0),
(9,'photo9.jpg','male','playmate',10.0),
(10,'photo10.jpg','male','elderly',11.0);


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
(10,'No pets.','4-year-old boy');

INSERT INTO address (member_user_id, house_number, street, town)
VALUES
(1,'12','Kabanbay Batyr','Yesil'),
(2,'5','Saryarka','Saryarka'),
(3,'44A','Auezov','Alatau'),
(4,'101','Turkistan','Yesil'),
(5,'22','Kabanbay Batyr','Yesil'),
(6,'17','Seifullin','Suleiman'),
(7,'32','Abai','Bostandyk'),
(8,'15','Turan','Yesil'),
(9,'88','Momushuly','Auezov'),
(10,'7','Kabanbay Batyr','Yesil');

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
(10,'babysitter','Creative and kind','2025-11-10');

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
(5,4,'2025-11-05');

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
(1,10,'2025-12-03','16:00',5,'accepted');
"""

run(insert_sql)
print("Data inserted")