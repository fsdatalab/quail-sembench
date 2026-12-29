WITH styles_details AS (
  SELECT *,
         `productDisplayName` || ' ' || description AS doc_0
  FROM styles_details
)
SELECT id, AI.MAP(doc_0, 'Extract the brand name from the following product description. Only return the brand name, nothing else: ', 32) AS category
FROM styles_details;
