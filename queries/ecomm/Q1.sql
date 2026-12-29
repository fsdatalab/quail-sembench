WITH styles_details AS (
  SELECT *,
         `productDisplayName` || ' ' || description AS doc_0
  FROM styles_details
)
SELECT id FROM styles_details
WHERE AI.IF(PROMPT('The product is a backpack from Reebok: {0}', styles_details.doc_0));
