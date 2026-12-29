WITH product_selection AS (
  SELECT *,
         `productDisplayName` || ' - ' || description AS doc_0
  FROM styles_details
  WHERE price <= 500
)
SELECT CAST(p1.id AS STRING) || '-' || CAST(p2.id AS STRING) AS id
FROM product_selection p1 JOIN product_selection p2
ON AI.IF(PROMPT('
     You will be given two product descriptions. Do both product descriptions describe products of the same category from the same brand, e.g., both are t-shirts from Adidas?
     
     The first product description is:
     {0}
     The second product description is:
     {1}', p1.doc_0, p2.doc_0));
