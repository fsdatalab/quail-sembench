SELECT p.vin AS vin
FROM cars AS p
JOIN car_mm AS x
ON p.car_id = x.car_id
WHERE p.transmission = 'Manual' AND AI.IF(PROMPT('You are given an image of a vehicle or its parts. Return true if car is not damaged. {0}', x.image))
LIMIT 10;
