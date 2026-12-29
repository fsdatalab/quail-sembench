SELECT image_id AS id, AI.MAP(image, 'Extract the primary color of the product in the image. Only return the base color, nothing else: ', 16) AS category
FROM product_images
WHERE `baseColour` IN ('Black', 'Blue', 'Red', 'White', 'Orange', 'Green');
