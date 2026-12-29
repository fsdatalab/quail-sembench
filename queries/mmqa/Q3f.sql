SELECT title
FROM lizzy_caplan_text_data t
WHERE AI.IF(PROMPT('{0} is a romantic comedy given their description: {1}', t.title, t.text));
