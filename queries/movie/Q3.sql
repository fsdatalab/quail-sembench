SELECT COUNT(*) AS positive_review_cnt
FROM reviews AS r
WHERE r.id = 'taken_3' AND AI.IF(PROMPT('Determine if the following movie review is clearly positive, review: {0}', r.`reviewText`));
