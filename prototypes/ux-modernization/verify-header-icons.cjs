const assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
async function main() {
  const browser=await chromium.launch({executablePath:process.env.CHROME_EXECUTABLE||undefined,args:['--no-proxy-server']});
  try {
    const page=await browser.newPage();
    await page.goto(process.env.PROTOTYPE_URL||'http://127.0.0.1:8765');
    for(const width of [1440,390,320]) {
      await page.setViewportSize({width,height:900});
      const buttons=page.locator('.top-actions .header-action');
      assert.equal(await buttons.count(),6);
      const sizes=await buttons.evaluateAll(es=>es.map(e=>{const r=e.getBoundingClientRect();return [r.width,r.height]}));
      assert.ok(sizes.every(([w,h])=>w===36&&h===36));
      for(const [panel,label] of [['settings','Configuración de aplicación'],['language','Idioma'],['help','Ayuda'],['about','Información'],['coverage','Guía de controles']]) {
        const button=page.getByRole('button',{name:label,exact:true});
        assert.equal(await button.getAttribute('data-tooltip'),label);
        await page.keyboard.press('Tab');
        await button.focus();
        assert.equal(await button.evaluate(e=>document.activeElement===e&&e.matches(':focus-visible')),true);
        assert.equal(await button.evaluate(e=>getComputedStyle(e,'::after').visibility),'visible');
        const tooltip=await button.evaluate(e=>{
          const r=e.getBoundingClientRect(),s=getComputedStyle(e,'::after');
          const w=parseFloat(s.width),left=s.left==='auto'?r.right-parseFloat(s.right)-w:r.left+parseFloat(s.left);
          return [left,left+w];
        });
        assert.ok(tooltip[0]>=0&&tooltip[1]<=width,'Ayuda contextual dentro de la ventana');
        await page.keyboard.press('Enter');
        assert.equal(await page.locator('#panelDialog').evaluate(e=>e.open),true);
        await page.locator('#cancelPanel').click();
      }
      const theme=page.locator('#theme');
      await theme.click();await theme.click();
    }
    console.log('Botones de cabecera verificados en tres tamaños.');
  } finally {await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
