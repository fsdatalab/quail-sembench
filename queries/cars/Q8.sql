SELECT p.car_id
FROM car_mm AS x
JOIN cars AS p
ON p.car_id = x.car_id
WHERE AI.IF(PROMPT('You are given an image of a vehicle or its parts. Return true if car has both, puncture and paint scratches. {0}', x.image))
LIMIT 100;
