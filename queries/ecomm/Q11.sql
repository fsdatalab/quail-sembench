WITH products AS (
  SELECT *
  FROM product_images
)
SELECT images1.image_id || '-' || images2.image_id || '-' || images3.image_id || '-' || images4.image_id AS id
FROM products images1, products images2, products images3, products images4
WHERE images4.price <= 500
  AND AI.IF(PROMPT('{0}
Determine whether the product can be worn on the feet, like shoes, sandals, flip-flops, ...
The predominant color of the depicted product should be black.
If there are multiple products in the picture, always refer to the most promiment one.', images1.doc))
  AND AI.IF(PROMPT('{0}
Determine whether the product can be worn on the lower part of the body, like pants, shorts, skirts, ...
The predominant color of the depicted product should be black.
Do not consider swimwear.
If there are multiple products in the picture, always refer to the most promiment one.', images2.doc))
  AND AI.IF(PROMPT('{0}
Determine whether the product can be worn on the upper part of the body, like t-shirts, shirts, pullovers, hoodies, but still require some sort of clothing on the lower body, which means, e.g., not a dress.
The predominant color of the depicted product should be black.
Do not consider swimwear.
If there are multiple products in the picture, always refer to the most promiment one.', images3.doc))
  AND AI.IF(PROMPT('{0}
Determine whether the product is a watch or some jewellery or a bag.
A bag might be a handbag or a (gym) backpack or some other type of bag.
If there are multiple products in the picture, always refer to the most promiment one.', images4.doc))
  AND AI.IF(PROMPT('Determine whether these two products are from the same brand. First product: {0} Second product: {1}', images1.doc, images2.doc))
  AND AI.IF(PROMPT('Determine whether these two products are from the same brand. First product: {0} Second product: {1}', images2.doc, images3.doc))
  AND AI.IF(PROMPT('Determine whether these two products are from the same brand. First product: {0} Second product: {1}', images3.doc, images4.doc));
