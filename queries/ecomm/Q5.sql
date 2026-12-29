WITH styles_details AS (
  SELECT *,
         `productDisplayName` || ' ' || description AS doc_0
  FROM styles_details
  WHERE master_category = 'Apparel' AND sub_category NOT IN ('Saree', 'Apparel Set', 'Loungewear and Nightwear')
)
SELECT id,
       AI.CLASSIFY(PROMPT('You are given a description of a product. Your task is to classify the product. The product description is as follows: {0}', styles_details.doc_0), [
  STRUCT('Dress' AS label, 'A dress is a one-piece outer garment worn on the torso, hanging over the legs, often with a bodice attached to a skirt.' AS description),
  STRUCT('Bottomwear' AS label, 'Bottomwear refers to clothing worn on the lower part of the body, such as trousers, jeans, skirts, shorts, and leggings.' AS description),
  STRUCT('Socks' AS label, 'Socks are a type of clothing worn on the feet, typically made of soft fabric, designed to provide comfort and warmth.' AS description),
  STRUCT('Topwear' AS label, 'Topwear refers to clothing worn on the upper part of the body, such as shirts, blouses, t-shirts, and jackets' AS description),
  STRUCT('Innerwear' AS label, 'Innerwear refers to clothing worn beneath outer garments, typically close to the skin, such as underwear, bras, and undershirts.' AS description)
]) AS category
FROM styles_details;
