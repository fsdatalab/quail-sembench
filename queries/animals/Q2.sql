SELECT COUNT(*) AS count
FROM audio_data
WHERE AI.IF(PROMPT('Does this audio contain an elephant sound? {0}', audio));
