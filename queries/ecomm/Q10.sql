WITH products AS (
  SELECT *
  FROM product_images
  WHERE `baseColour` IN ('Black', 'Blue', 'Red', 'White') AND price <= 1000
)
SELECT images1.image_id || '-' || images2.image_id || '-' || images3.image_id AS id
FROM products images1, products images2, products images3
WHERE AI.IF(PROMPT('The image depicts a (pair of) shoe(s), sandal(s), flip-flop(s). If there are multiple products in the picture, always refer to the most promiment one.{0}', images1.image))
  AND AI.IF(PROMPT('The image depicts a piece of apparel that can be worn on the lower part of the body, like pants, shorts, skirts, ... If there are multiple products in the picture, always refer to the most promiment one.{0}', images2.image))
  AND AI.IF(PROMPT('The image depicts a piece of apparel that can be worn on the upper part of the body, like t-shirts, shirts, pullovers, hoodies, but still require some sort of clothing on the lower body, which means, e.g., not a dress. If there are multiple products in the picture, always refer to the most promiment one.{0}', images3.image))
  AND AI.IF(PROMPT('The images depict products with the same primary base color, e.g., both are black, both are white, and both products are from the same brand. The description of the first product is  {0} The description and image of the second product are {1}', images1.doc, images2.doc))
  AND AI.IF(PROMPT('The images depict products with the same primary base color, e.g., both are black, both are white, and both products are from the same brand. The description of the first product is  {0} The description and image of the second product are {1}', images2.doc, images3.doc));
