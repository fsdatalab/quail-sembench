WITH sick_audio AS (
  SELECT DISTINCT p.car_id
  FROM cars AS p
  JOIN audio_mm AS a ON p.car_id = a.car_id
  WHERE AI.IF(PROMPT('You are given an audio recording of car diagnostics. Return true if the car from the recording has worn out brakes. {0}', a.audio))
),
sick_text AS (
  SELECT DISTINCT p.car_id
  FROM cars AS p
  JOIN complaints AS s ON p.car_id = s.car_id
  WHERE AI.IF(PROMPT('In the complaint, the car has some problems with electrical system / connected to electrical system. Complaint: {0}.', s.summary))
),
sick_image AS (
  SELECT DISTINCT p.car_id
  FROM car_mm AS x
  JOIN cars AS p ON p.car_id = x.car_id
  WHERE AI.IF(PROMPT('You are given an image of a vehicle or its parts. Return true if car is dented. {0}', x.image))
)
SELECT car_id FROM sick_audio
UNION
SELECT car_id FROM sick_text
UNION
SELECT car_id FROM sick_image;
