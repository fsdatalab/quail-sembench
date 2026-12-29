WITH temp_joined_table AS (
    SELECT t.`ID`, i.uri, i.image
    FROM ap_warrior t, images i
    WHERE AI.IF(PROMPT('You will be provided with a horse racetrack name and an image. Determine if the image shows the logo of the racetrack. Racetrack: {0}, Image: {1}', t.`Track`, i.image))
)
SELECT t.`ID`, t.uri,
       AI.MAP(t.image, 'What''s the color of the logo in the image if available? Only respond with the color name.', 16) AS color
FROM temp_joined_table t;
