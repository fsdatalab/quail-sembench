SELECT AI.MAP(movies, 'Who has played a role in all the movies listed above, given their descriptions? Simply give the name of the actor.', 32) AS _output
FROM (
    SELECT STRING_AGG(CONCAT('Title: ', title, '. Description: ', text), ' ') AS movies
    FROM lizzy_caplan_text_data
    WHERE title IN ('Love Is the Drug', 'Crashing', 'Cloverfield', 'My Best Friend''s Girl', 'Hot Tub Time Machine', 'The Last Rites of Ransom Pride', 'Save the Date', 'Bachelorette', '3, 2, 1... Frankie Go Boom', 'Queens of Country', 'Item 47', 'The Night Before', 'Now You See Me 2', 'Allied', 'Extinction', 'Cobweb')
) AS agg;
