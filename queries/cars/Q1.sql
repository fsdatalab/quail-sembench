SELECT DISTINCT c.car_id
FROM complaints AS c
WHERE AI.IF(PROMPT('You are be given a textual complaint entailing that the car was in a crash/accident/collision. Complaint: {0}.', c.summary));
