SELECT id FROM images
WHERE AI.IF(PROMPT('The image shows a (pair of) sports shoe(s) that feature the colors yellow and silver.{0}', images.image));
