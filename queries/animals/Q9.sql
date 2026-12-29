SELECT DISTINCT `City` AS city
FROM image_data
WHERE AI.IF(PROMPT('Does this image contain a monkey? {0}', image))
INTERSECT
SELECT DISTINCT `City` AS city
FROM audio_data
WHERE AI.IF(PROMPT('Does this audio contain a monkey sound? {0}', audio));
