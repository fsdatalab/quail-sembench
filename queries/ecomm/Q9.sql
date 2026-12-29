WITH product_selection AS (
  SELECT *
  FROM product_images
  WHERE `baseColour` IN ('Black', 'Blue', 'Red', 'White', 'Orange', 'Green') AND colour1 = '' AND colour2 = '' AND price < 800
)
SELECT p1.image_id || '-' || p2.image_id AS id
FROM product_selection p1 LEFT OUTER JOIN product_selection p2
ON p1.filename != p2.filename AND AI.IF(PROMPT('
     Determine whether both images display objects of the same category
     (e.g., both are shoes, both are bags, etc.) and whether these objects
     share the same dominant surface color. Disregard any logos, text, or
     printed graphics on the objects. There might be other objects in the
     images. Only focus on the main object. Base your comparison solely on
     object type and overall surface color.{0}{1}', p1.image, p2.image));
