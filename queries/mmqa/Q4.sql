WITH movie_genres AS (
    SELECT t1.title,
           AI.MAP(t1.text, 'Extract all applicable genres for this movie based on its description. Answer with a comma-separated list of genres only.', 64) AS genres
    FROM lizzy_caplan_text_data AS t1
    WHERE t1.title IN ('Orange County', 'Mean Girls', 'Love Is the Drug', 'Crashing', 'Cloverfield', 'My Best Friend''s Girl', 'Crossing Over', 'Hot Tub Time Machine', 'The Last Rites of Ransom Pride', '127 Hours', 'High Road', 'Save the Date', 'Bachelorette', '3, 2, 1... Frankie Go Boom', 'Queens of Country', 'Item 47', 'The Interview', 'The Night Before', 'Now You See Me 2', 'Allied', 'The Disaster Artist', 'Extinction', 'The People We Hate at the Wedding', 'Cobweb')
),
unnested AS (
    SELECT title, TRIM(UNNEST(string_to_array(genres, ','))) AS genre
    FROM movie_genres
)
SELECT genre, STRING_AGG(title, ', ') AS movies_in_genre
FROM unnested
WHERE genre <> ''
GROUP BY genre
ORDER BY genre;
