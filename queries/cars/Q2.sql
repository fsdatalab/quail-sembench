SELECT DISTINCT c.car_id AS car_id
FROM cars AS c
JOIN audio_mm AS a ON c.car_id = a.car_id
WHERE c.fuel_type = 'Electric'
  AND AI.IF(PROMPT('You are given an audio recording of car diagnostics. Return true if the car from the recording has a dead battery, false otherwise. {0}', a.audio));
