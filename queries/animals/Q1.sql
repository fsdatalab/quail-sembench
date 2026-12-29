SELECT COUNT(*) AS count
FROM image_data
WHERE AI.IF(PROMPT('Does this image contain a zebra? {0}', image));
