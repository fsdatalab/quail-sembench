WITH movie_with_director AS (
    SELECT t.title,
           AI.MAP(t.text, 'Extract the director name from the following movie description. Answer with the name only.', 32) AS director
    FROM ben_piazza_text_data t
)
SELECT t2.director
FROM ben_piazza t1
JOIN movie_with_director t2
ON t1.`Title` = t2.title
WHERE t1.`Role` = 'Bob Whitewood';
