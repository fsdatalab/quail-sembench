SELECT `Airlines`
FROM tampa_international_airport t
WHERE AI.IF(PROMPT('Given destinations ''{0}'' of {1}, the airline has flights to Frankfurt.', t.`Destinations`, t.`Airlines`));
