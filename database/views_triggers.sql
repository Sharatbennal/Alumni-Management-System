CREATE VIEW IF NOT EXISTS v_alumni_details AS
SELECT a.alumni_id, a.name, a.email, a.graduation_year,
       d.name AS department,
       e.company, e.designation
FROM Alumni a
JOIN Department d ON d.department_id = a.department_id
LEFT JOIN Employment e ON e.alumni_id = a.alumni_id;

CREATE VIEW IF NOT EXISTS v_donation_summary AS
SELECT a.alumni_id, a.name, COUNT(dn.donation_id) AS donations, SUM(dn.amount) AS total
FROM Alumni a
JOIN Donation dn ON dn.alumni_id = a.alumni_id
GROUP BY a.alumni_id, a.name;

CREATE TRIGGER IF NOT EXISTS trg_donation_log
AFTER INSERT ON Donation
BEGIN
    INSERT INTO Donation_Log (donation_id, alumni_id, amount)
    VALUES (NEW.donation_id, NEW.alumni_id, NEW.amount);
END;
