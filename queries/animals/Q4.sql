SELECT `City` AS city
FROM audio_data
WHERE AI.IF(PROMPT('Does this audio contain an elephant sound? {0}', audio))
GROUP BY `City`
ORDER BY COUNT(*) DESC
LIMIT 1;
