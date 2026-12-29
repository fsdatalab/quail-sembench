WITH two_more_modalities AS (
  SELECT p.car_id, p.year, s.complaint_id, s.summary, x.image_id, a.audio_id
  FROM cars AS p
  LEFT JOIN car_mm AS x ON p.car_id = x.car_id
  LEFT JOIN audio_mm AS a ON p.car_id = a.car_id
  LEFT JOIN complaints AS s ON p.car_id = s.car_id
  WHERE (a.audio_id IS NOT NULL AND s.complaint_id IS NOT NULL)
     OR (x.image_id IS NOT NULL AND s.complaint_id IS NOT NULL)
     OR (x.image_id IS NOT NULL AND a.audio_id IS NOT NULL)
),
sick_audio AS (
  SELECT DISTINCT a.car_id
  FROM audio_mm AS a
  WHERE a.car_id IN (SELECT car_id FROM two_more_modalities WHERE audio_id IS NOT NULL)
    AND AI.IF(PROMPT('You are given an audio recording of car diagnostics. Return true if the recording captures an audio of a damaged car. {0}', a.audio))
),
sick_image AS (
  SELECT DISTINCT x.car_id
  FROM car_mm AS x
  WHERE x.car_id IN (SELECT car_id FROM two_more_modalities WHERE image_id IS NOT NULL)
    AND AI.IF(PROMPT('You are given an image of a vehicle or its parts. Return true if car is damaged. {0}', x.image))
),
sick_text AS (
  SELECT DISTINCT s.car_id
  FROM complaints AS s
  WHERE s.car_id IN (SELECT car_id FROM two_more_modalities WHERE complaint_id IS NOT NULL)
    AND AI.IF(PROMPT('You are given a textual complaint entailing that the car was on fire or burned. Complaint: {0}.', s.summary))
)
SELECT * FROM (
  SELECT t.car_id, t.year, t.complaint_id, t.image_id, t.audio_id,
         CASE WHEN a.car_id IS NOT NULL THEN 1 WHEN t.audio_id IS NOT NULL THEN 0 ELSE NULL END AS is_sick_audio,
         CASE WHEN s.car_id IS NOT NULL THEN 1 WHEN t.complaint_id IS NOT NULL THEN 0 ELSE NULL END AS is_sick_text,
         CASE WHEN x.car_id IS NOT NULL THEN 1 WHEN t.image_id IS NOT NULL THEN 0 ELSE NULL END AS is_sick_image
  FROM two_more_modalities t
  LEFT JOIN sick_audio a ON t.car_id = a.car_id
  LEFT JOIN sick_text s ON t.car_id = s.car_id
  LEFT JOIN sick_image x ON t.car_id = x.car_id
)
WHERE (is_sick_audio = 1 OR is_sick_text = 1 OR is_sick_image = 1)
  AND (is_sick_audio = 0 OR is_sick_text = 0 OR is_sick_image = 0);
