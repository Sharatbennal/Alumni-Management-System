-- 1. Alumni with department (JOIN)
SELECT a.name, d.name AS department, a.graduation_year
FROM Alumni a JOIN Department d ON a.department_id = d.department_id;

-- 2. Batch-wise alumni count (GROUP BY)
SELECT graduation_year, COUNT(*) AS total FROM Alumni GROUP BY graduation_year ORDER BY graduation_year;

-- 3. Department-wise count
SELECT d.name, COUNT(a.alumni_id) AS total
FROM Department d LEFT JOIN Alumni a ON a.department_id = d.department_id GROUP BY d.name;

-- 4. Top donors
SELECT a.name, SUM(dn.amount) AS total FROM Donation dn
JOIN Alumni a ON a.alumni_id = dn.alumni_id GROUP BY a.name ORDER BY total DESC;

-- 5. Alumni who attended every event (subquery)
SELECT name FROM Alumni WHERE alumni_id IN (
  SELECT alumni_id FROM Event_Attendance GROUP BY alumni_id
  HAVING COUNT(*) = (SELECT COUNT(*) FROM Event));

-- 6. Alumni with no employment record
SELECT name FROM Alumni WHERE alumni_id NOT IN (SELECT alumni_id FROM Employment);

-- 7. Attendance per event
SELECT e.title, COUNT(ea.alumni_id) AS attendees
FROM Event e LEFT JOIN Event_Attendance ea ON e.event_id = ea.event_id GROUP BY e.title;
