WITH products AS (
  SELECT *,
         CASE WHEN CAST(id AS STRING) IS NULL OR `productDisplayName` IS NULL OR description IS NULL OR image IS NULL THEN NULL ELSE [arrow_cast(CAST(id AS STRING) || ' ' || `productDisplayName` || ' ' || description || ' ', 'LargeBinary'), image] END AS doc_0,
         `productDisplayName` || ' ' || description AS doc_1
  FROM product_images
  WHERE master_category IN ('Accessories', 'Apparel', 'Footwear')
)
SELECT AI.MAP(doc_0, '
    You are given a product description and an image of the product as well as the product id.
    The product contains a fashion item (clothing, shoes, accessories, etc).
    There might be multiple fashion items in the image, especially when a model is presenting them.
    If this is the case, focus only on the primary fashion item and use the description to determine which item in the image is of interest.

    For each product, output a single raw JSON object with this exact shape:
    {"id":<integer product id>,"brand":"<lowercase brand name from description/image>","category":"<accessories|apparel|footwear>"}

    Output the raw JSON on a single line only.
    Do not wrap the output in markdown, code fences, or backticks.
    Keep the exact order of the keys: id, brand, category.
    Do not put any spaces anywhere in the JSON structure (no spaces after colons or commas).
    Use double quotes in the JSON; do not use single quotes.

    The id, description and the image are as follows:
    ', 128) AS id
FROM products
WHERE AI.IF(PROMPT('Does the following description describe a product from either Adidas or Puma?{0}', products.doc_1));
