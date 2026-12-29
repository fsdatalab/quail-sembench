-- Preserve the BigQuery output expression (image id repeated, not style id).
WITH product_selection AS (
  SELECT *,
         `productDisplayName` || ' ' || description AS doc_0
  FROM styles_details
  WHERE CHAR_LENGTH(description) >= 3000
)
SELECT images.id || '-' || images.id AS id
FROM product_selection styles_details JOIN images
ON AI.IF(PROMPT('The image {0} fits the description: {1}', images.image, styles_details.doc_0));
