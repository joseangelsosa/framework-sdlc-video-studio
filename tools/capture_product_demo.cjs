// Captura el editor real con los proyectos de examples/product.
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');
const base = process.env.VIDEO_STUDIO_URL || 'http://127.0.0.1:18765';
const headers = {'X-Video-Studio':'1'};
async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_EXECUTABLE || undefined,
    headless: true, args:['--no-proxy-server']
  });
  try {
    const page = await browser.newPage({viewport:{width:1600,height:1000}, deviceScaleFactor:1});
    for (const [file, title] of [['atlas-mareas','Atlas de mareas'],['energia-solar','Energía solar en casa']]) {
      const current = await (await page.request.get(base+'/api/state')).json();
      const upload = await page.request.post(base+'/api/upload?kind=open&filename=demo.zip&discard=true&replaceToken='+encodeURIComponent(current.token||''), {
        headers:{...headers,'Content-Type':'application/zip'},
        data:fs.readFileSync(path.join(root,'site/examples',file+'.zip'))
      });
      if (!upload.ok()) throw Error(await upload.text());
      const state = await upload.json();
      const image = state.clips.find(c=>c.type==='image' && c.start>0) || state.clips[0];
      const seek = await page.request.post(base+'/api/action', {
        headers, data:{name:'select',data:{ids:[image.id],frame:image.start+15}}
      });
      if (!seek.ok()) throw Error(await seek.text());
      await page.goto(base, {waitUntil:'networkidle'});
      await page.waitForFunction(t=>document.body.innerText.includes(t),title);
      await page.waitForTimeout(1000);
      await page.screenshot({path:path.join(root,'site/assets',file+'.png')});
      if (file==='atlas-mareas') {
        await page.locator('[data-panel="settings"]').click();
        await page.locator('#panelDialog[open]').waitFor();
        await page.screenshot({path:path.join(root,'site/assets','preferencias.png')});
        await page.locator('#closePanel').click();
        await page.locator('summary').filter({hasText:'Nuevo'}).click();
        await page.locator('[data-panel="images"]').first().click();
        await page.locator('#panelDialog[open]').waitFor();
        await page.screenshot({path:path.join(root,'site/assets','creacion-guiada.png')});
        await page.locator('#closePanel').click();
      }
    }
  } finally { await browser.close(); }
}
main().catch(e=>{console.error(e);process.exitCode=1;});
