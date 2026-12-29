SELECT city FROM (
    SELECT DISTINCT `City` AS city
    FROM image_data
    WHERE AI.IF(PROMPT('Does this image contain an elephant? {0}', image))
    UNION
    SELECT DISTINCT `City` AS city
    FROM audio_data
    WHERE AI.IF(PROMPT('Does this audio contain an elephant sound? {0}', audio))
)
INTERSECT
SELECT city FROM (
    SELECT DISTINCT `City` AS city
    FROM image_data
    WHERE AI.IF(PROMPT('Does this image contain a monkey? {0}', image))
    UNION
    SELECT DISTINCT `City` AS city
    FROM audio_data
    WHERE AI.IF(PROMPT('Does this audio contain a monkey sound? {0}', audio))
);
