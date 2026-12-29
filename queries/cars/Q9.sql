SELECT DISTINCT p.car_id
FROM car_mm AS x, cars AS p, audio_mm AS a
WHERE p.car_id = x.car_id
  AND p.car_id = a.car_id
  AND AI.IF(PROMPT('You are given an image of a vehicle and an audio recording of car diagnostics. Return true if car is torn according to image and has bad ignition according to audio. Image: {0} Audio: {1}', x.image, a.audio));
