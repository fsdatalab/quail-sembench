SELECT t.`Airlines`, i.uri
FROM tampa_international_airport t, images i
WHERE AI.IF(PROMPT('You will be provided with an airline name and an image. Determine if the image shows the logo of the airline. Airline: {0}, Image: {1}', t.`Airlines`, i.image));
