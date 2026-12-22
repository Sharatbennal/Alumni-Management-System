INSERT INTO Department (name) VALUES
 ('Computer Science'), ('Electronics'), ('Mechanical'), ('Civil');

INSERT INTO Alumni (name, email, phone, graduation_year, department_id) VALUES
 ('Ananya Rao',   'ananya@example.com', '9000000001', 2019, 1),
 ('Rohit Kumar',  'rohit@example.com',  '9000000002', 2020, 2),
 ('Priya Patil',  'priya@example.com',  '9000000003', 2018, 1),
 ('Karthik Naik', 'karthik@example.com','9000000004', 2021, 3),
 ('Sneha Joshi',  'sneha@example.com',  '9000000005', 2019, 4);

INSERT INTO Employment (alumni_id, company, designation, start_date) VALUES
 (1, 'Infosys',  'Software Engineer', '2019-07-01'),
 (2, 'Bosch',    'Embedded Engineer', '2020-08-15'),
 (3, 'Google',   'Data Analyst',      '2018-09-01'),
 (4, 'Tata Motors', 'Design Engineer','2021-06-10');

INSERT INTO Event (title, date, venue) VALUES
 ('Annual Alumni Meet 2026', '2026-12-20', 'Main Auditorium'),
 ('Career Talk Series',      '2026-11-05', 'Seminar Hall');

INSERT INTO Event_Attendance VALUES (1,1),(1,2),(1,3),(2,1),(2,4);

INSERT INTO Donation (alumni_id, amount, date) VALUES
 (1, 5000, '2025-01-10'), (3, 12000, '2025-03-22'), (1, 2500, '2026-02-14');
