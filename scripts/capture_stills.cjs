// Run after a lesson build. Use the same reduced-motion frame as the player,
// without the HTML link overlay, which remains interactive in the fallback.
const {chromium} = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const root = path.resolve(__dirname, '..');
const languages = process.argv.slice(2);
if (!languages.length) languages.push('fr','it','pt-br','ja','zh','hi','de');

(async () => {
  const browser = await chromium.launch({channel:'chrome', headless:true,
    args:['--disable-background-networking','--enable-unsafe-swiftshader']});
  try {
    const page = await browser.newPage({viewport:{width:1440,height:940},reducedMotion:'reduce'});
    const errors = [];
    page.on('pageerror', e => errors.push(e));
    for (const lang of languages) {
      for (const paper of ['batch','review','noise']) {
        await page.goto(pathToFileURL(path.join(root,lang,'publications',paper+'.html')).href+'#summary');
        await page.locator('.film-visual canvas').waitFor({state:'visible', timeout:8000});
        for (let i=0;i<12;i++) {
          const image = await page.evaluate(n => {
            document.querySelector('[data-jump="'+n*10+'"]').click();
            const canvas = document.querySelector('.film-visual canvas');
            return canvas.toDataURL('image/webp',.88).split(',')[1];
          }, i);
          if (errors.length) throw errors[0];
          const bytes = Buffer.from(image,'base64');
          if (bytes.length<2000 || bytes.toString('ascii',8,12)!=='WEBP') throw Error('Empty frame '+paper+' '+i);
          fs.writeFileSync(path.join(root,'assets/film-stills',lang+'-'+paper+'-'+(i+1)+'.webp'),bytes);
        }
        console.log(lang,paper);
      }
    }
  } finally { await browser.close(); }
})();
