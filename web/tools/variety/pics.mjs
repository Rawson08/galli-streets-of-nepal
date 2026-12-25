// sheet_s.webp: the painted cells of the shared sheet at half size, for phones.   node tools/variety/pics.mjs
import sharp from 'sharp';import fs from 'fs';const out='public/data/car/';await sharp(out+'sheet.webp').resize(1024).webp({quality:88,alphaQuality:95}).toFile(out+'sheet_s.webp');console.log('sheet_s',fs.statSync(out+'sheet_s.webp').size>>10,'KB');
