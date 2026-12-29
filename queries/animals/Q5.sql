SELECT DISTINCT city FROM (
    SELECT `City` AS city
    FROM image_data
    WHERE AI.IF(PROMPT('Does this image contain an elephant? {0}', image))
    UNION ALL
    SELECT `City` AS city
    FROM audio_data
    WHERE AI.IF(PROMPT('Does this audio contain an elephant sound? {0}', audio))
);
