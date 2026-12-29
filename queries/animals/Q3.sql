SELECT `City` AS city
FROM image_data
WHERE AI.IF(PROMPT('Does this image contain a zebra? {0}', image))
GROUP BY `City`
ORDER BY COUNT(*) DESC
LIMIT 1;
