SELECT sentiment_label AS scoreSentiment, COUNT(*) AS count
FROM (
  SELECT CASE WHEN AI.IF(PROMPT('Determine if the following movie review is clearly positive, review: {0}', r.`reviewText`)) THEN 'POSITIVE' ELSE 'NEGATIVE' END AS sentiment_label
  FROM reviews AS r
  WHERE r.id = 'taken_3'
) AS sentiment_results
GROUP BY sentiment_label;
