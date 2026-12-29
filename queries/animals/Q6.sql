SELECT DISTINCT I.`City` AS city
FROM image_data I
WHERE AI.IF(PROMPT('Does this image contain a monkey? {0}', I.image))
  AND NOT EXISTS (
    SELECT 1 FROM audio_data A
    WHERE A.`City` = I.`City`
      AND AI.IF(PROMPT('Does this audio contain a monkey sound? {0}', A.audio))
  );
