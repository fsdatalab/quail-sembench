SELECT `City` AS city, `StationID` AS stationID
FROM image_data
WHERE AI.IF(PROMPT('Does this image contain a zebra? {0}', image))
GROUP BY `City`, `StationID`
ORDER BY COUNT(*) DESC
LIMIT 1;
