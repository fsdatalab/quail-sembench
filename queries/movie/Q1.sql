SELECT `reviewId`
FROM reviews AS r
WHERE AI.IF(PROMPT('Determine if the following movie review is clearly positive, review: {0}', r.`reviewText`))
LIMIT 5;
