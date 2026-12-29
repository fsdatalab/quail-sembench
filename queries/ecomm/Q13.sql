WITH products AS (
  SELECT *,
         CASE WHEN image IS NULL OR `productDisplayName` IS NULL OR description IS NULL THEN NULL ELSE [image, arrow_cast(' and textual description ' || `productDisplayName` || ' ' || description, 'LargeBinary')] END AS doc_0
  FROM product_images
)
SELECT id FROM products
WHERE AI.IF(PROMPT('
    You will receive a description of what a customer is looking for together with an image and a textual description of the product.
    Determine if they both match.
    
    I am looking for a running shirt for men with a round neck and short sleeves,
    preferably in blue or black, but not bright colors like white.
    Also definitely not green.
    It should be suitable for outdoor running in warm weather.
    If the t-shirt is not green, it should at least feature a striped design.

    The product has the following image{0}', products.doc_0));
