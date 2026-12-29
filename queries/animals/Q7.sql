SELECT `City` AS city FROM (
    SELECT DISTINCT `City`
    FROM image_data
    WHERE AI.IF(PROMPT('Does this image contain a zebra? {0}', image))
) AS zebra
INTERSECT DISTINCT
SELECT `City` AS city FROM (
    SELECT DISTINCT `City`
    FROM image_data
    WHERE AI.IF(PROMPT('Does this image contain an impala? {0}', image))
) AS impala;
