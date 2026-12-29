SELECT 2026 - AVG(c.year) AS average_age
FROM cars AS c
JOIN complaints AS s
ON c.car_id = s.car_id
WHERE AI.IF(PROMPT('In the complaint, the car has some problems with engine / connected to engine. Complaint: {0}.', s.summary));
