SELECT transmission, COUNT(*) AS count
FROM (
  SELECT DISTINCT p.car_id, p.transmission
  FROM cars AS p
  JOIN audio_mm AS a ON p.car_id = a.car_id
  JOIN car_mm AS x ON p.car_id = x.car_id
  WHERE p.transmission = 'Automatic'
    AND AI.IF(PROMPT('You are given an audio recording of car diagnostics. Return true if the recording captures an audio of a damaged car. {0}', a.audio))
    AND AI.IF(PROMPT('You are given an image of a vehicle or its parts. Return true if car is damaged. {0}', x.image))
)
GROUP BY transmission;
