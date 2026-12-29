-- Keep BigQuery ASC scoring (not DESC), including its unspecified tie order.
WITH pairs AS (
  SELECT styles_details.id AS product_id, styles_details.`productDisplayName`,
         styles_details.description, images.id,
         CASE WHEN images.image IS NULL OR styles_details.`productDisplayName` IS NULL OR styles_details.description IS NULL THEN NULL ELSE [images.image, arrow_cast(' fits the description: ' || styles_details.`productDisplayName` || ' ' || styles_details.description, 'Binary')] END AS match_document
  FROM styles_details CROSS JOIN images
  WHERE styles_details.price < 130 AND AI.IF(PROMPT('The image {0} depicts white socks', images.image))
), ranked AS (
  SELECT id,
         ROW_NUMBER() OVER (
           PARTITION BY product_id, `productDisplayName`, description
           ORDER BY AI.SCORE(PROMPT('The image {0}', match_document)) ASC
         ) AS rn
  FROM pairs
  WHERE AI.IF(PROMPT('The image {0}', match_document))
)
SELECT id FROM ranked WHERE rn = 1;
