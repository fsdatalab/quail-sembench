SELECT t.`ID`, i.uri
FROM ap_warrior t, images i
WHERE AI.IF(PROMPT('You will be provided with a horse racetrack name and an image. Determine if the image shows the logo of the racetrack. Racetrack: {0}, Image: {1}', t.`Track`, i.image));
