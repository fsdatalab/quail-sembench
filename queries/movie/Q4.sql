SELECT CAST(SUM(CASE WHEN AI.IF(PROMPT('Determine if the following movie review is clearly positive, review: {0}', r.`reviewText`)) THEN 1 ELSE 0 END) AS DOUBLE) / COUNT(*) AS positivity_ratio
FROM reviews AS r
WHERE r.id = 'taken_3';
