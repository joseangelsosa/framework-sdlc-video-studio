// Verificación opcional con Playwright disponible en el entorno.
const assert = require('node:assert/strict');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_EXECUTABLE || undefined,
    args: ['--no-proxy-server'], headless: true,
  });
  try {
    const page = await browser.newPage({viewport: {width: 1440, height: 900}});
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(process.env.PROTOTYPE_URL || 'http://127.0.0.1:8765');
    if(process.env.EVIDENCE_DIR) {
      await page.screenshot({path:process.env.EVIDENCE_DIR+'/prototype-desktop.png'});
      await page.getByRole('button',{name:'Configuración de aplicación'}).click();
      await page.locator('[data-nav=projects]').click();await page.locator('[data-sub=audio]').click();
      await page.screenshot({path:process.env.EVIDENCE_DIR+'/prototype-settings.png'});
      await page.locator('#cancelPanel').click();
      await page.setViewportSize({width:390,height:844});
      await page.screenshot({path:process.env.EVIDENCE_DIR+'/prototype-mobile.png',fullPage:true});
      await page.setViewportSize({width:1440,height:900});
    }
    const box = selector => page.locator(selector).boundingBox();
    const value = selector => page.locator(selector).inputValue();
    const drag = async (x, y, dx, dy) => {
      await page.mouse.move(x, y); await page.mouse.down();
      await page.mouse.move(x + dx, y + dy, {steps: 5}); await page.mouse.up();
    };
    await page.locator('#theme').click();
    assert.equal(await page.locator('html').getAttribute('data-theme'), 'light');
    await page.locator('#theme').click();
    await page.locator('#zoomIn').click(); assert.equal(await value('#zoom'), '66');
    await page.locator('#zoomOut').click();
    const library = await box('#library'), gutter = await box('#leftGutter');
    await drag(gutter.x + 4, gutter.y + gutter.height / 2, 30, 0);
    assert.ok((await box('#library')).width > library.width + 20);
    const original = await value('#propStart');
    let b = await box('[data-id=i1]');
    await drag(b.x + b.width / 2, b.y + b.height / 2, 12, 0);
    assert.notEqual(await value('#propStart'), original);
    assert.ok(Math.abs((await box('[data-id=i1]')).x - (await box('[data-id=v1]')).x) < 1);
    await page.locator('#undo').click(); assert.equal(await value('#propStart'), original);
    b = await box('[data-id=i1] .trim.end');
    await drag(b.x + 3, b.y + b.height / 2, -21, 0);
    assert.ok(Number(await value('#propLength')) < 5.8);
    await page.locator('#undo').click(); assert.equal(Number(await value('#propLength')), 5.8);
    await page.locator('[data-id=v2]').focus(); await page.keyboard.press('Enter');
    assert.match(await page.locator('#inspectorBody').innerText(), /Narración 02/);
    b = await box('.ruler'); await page.mouse.click(b.x + 4 * 54, b.y + 12);
    assert.equal(await page.locator('#current').innerText(), '00:04:00');
    await page.locator('#play').click(); await page.waitForTimeout(600); await page.locator('#play').click();
    const clock = await page.locator('#current').innerText(); assert.notEqual(clock, '00:04:00');
    const [minutes, seconds, frames] = clock.split(':').map(Number);
    const position = await page.locator('#playhead').evaluate(el => parseFloat(el.style.left));
    assert.ok(Math.abs(position - (210 + (minutes * 60 + seconds + frames / 30) * 54)) < 1);
    await page.locator('#markIn').click(); await page.locator('#undo').click();
    await page.locator('#export').click();
    assert.ok(await page.locator('#panelDialog').evaluate(el => el.open));
    await page.locator('[data-form-action=validate]').click();
    assert.match(await page.locator('#panelMessage').innerText(), /válidas/);
    await page.locator('#savePanel').click();
    assert.ok(await page.locator('#exportDialog').evaluate(el => el.open));
    await page.locator('#cancelExport').click();
    const open = async name => {
      await page.evaluate(n => window.StudioPanels.open(n,true), name);
      assert.ok(await page.locator('#panelDialog').evaluate(el => el.open), name);
    };
    const cancel = async () => page.locator('#cancelPanel').click();
    const field = name => page.locator('[data-field='+name+']');
    assert.equal(await page.locator('.track-row').count(), 5);
    for (const [lane, controls] of [
      ['Visual', ['Añadir imagen','Añadir vídeo']],
      ['Audio vídeo', ['Activar o desactivar audio de vídeo','Volumen de audio de vídeo']],
      ['Voz', ['Volumen de voz']],
      ['Subtítulos', ['Activar o desactivar subtítulos','Editar subtítulos y estilo']],
      ['Música', ['Activar o desactivar música','Volumen de música','Añadir música']]
    ]) {
      const row = page.locator('.track-row').filter({has:page.locator('.track-title', {hasText:lane})});
      for (const title of controls) assert.equal(await row.getByRole('button',{name:title,exact:true}).count(),1,title);
    }
    await page.getByRole('button',{name:'Activar o desactivar música',exact:true}).click();
    assert.ok(await page.locator('[data-id=m1]').evaluate(el=>el.classList.contains('off')));
    await page.getByRole('button',{name:'Activar o desactivar música',exact:true}).click();
    const pair=page.locator('.pair-btn').first();
    await pair.click();assert.equal(await pair.getAttribute('aria-pressed'),'false');
    await pair.click();assert.equal(await pair.getAttribute('aria-pressed'),'true');
    await page.locator('[data-id=va3]').dblclick();
    assert.equal(await page.locator('#panelTitle').innerText(),'Audio del clip de vídeo');
    await cancel();
    await page.locator('[data-inspect=history]').click();
    assert.ok(await page.locator('[data-history="0"]').isVisible());
    await page.locator('[data-inspect=properties]').click();
    await page.getByRole('button',{name:'Volumen de voz',exact:true}).click();
    await field('voiceVolume').fill('37'); await page.locator('#savePanel').click();
    await open('voiceVolume'); assert.equal(await field('voiceVolume').inputValue(),'37'); await cancel();
    await page.locator('[data-command=dissolve].dissolve-btn').first().click();
    assert.equal(await page.locator('.dissolve-btn').first().getAttribute('aria-pressed'),'false');
    await page.locator('#undo').click();
    assert.equal(await page.locator('.dissolve-btn').first().getAttribute('aria-pressed'),'true');
    await page.getByRole('button',{name:'Configuración de aplicación'}).click();
    for (const [section, fields] of [
      ['general',['theme','uiLanguage']], ['tools',['ffmpeg','ffprobe','python','projectsPath','exportsPath']],
      ['preparation',['imageProfile','sessionProfile','policy']]
    ]) {
      await page.locator('[data-nav='+section+']').click();
      for (const key of fields) assert.ok(await field(key).isVisible(), section+' '+key);
    }
    for (const [section, fields] of [
      ['video',['resolution','scale','startColor','endColor']],
      ['audio',['voiceVolume','musicVolume','videoVolume','musicEnabled','videoEnabled']],
      ['subtitles',['subEnabled','subSize','subColor','subOpacity']],
      ['voice',['language','english','esVoice','esSpeed','usVoice','usSpeed','gbVoice','gbSpeed']]
    ]) {
      await page.locator('[data-nav=projects]').click();
      await page.locator('[data-sub='+section+']').click();
      for (const key of fields) assert.ok(await field(key).isVisible(), section+' '+key);
    }
    await page.locator('[data-sub=video]').click();
    await page.locator('[data-resolution="480p"]').click();
    assert.equal(await field('resolution').inputValue(),'480p');
    await field('resolution').selectOption('1024');
    assert.equal(await page.locator('[data-resolution="1024"]').getAttribute('aria-pressed'),'true');
    await field('resolution').selectOption('480p');
    await page.getByRole('button',{name:'Color #50dec3',exact:true}).first().click();
    assert.equal(await field('startColor').inputValue(),'#50dec3');
    const scale=page.getByRole('slider',{name:'Escala de la línea temporal · deslizador'});
    await scale.focus();await page.keyboard.press('Home');await page.keyboard.press('ArrowRight');
    assert.equal(await field('scale').inputValue(),'2');
    await field('scale').fill('90');assert.equal(await scale.inputValue(),'90');
    await page.locator('[data-settings-action=preview]').click();
    assert.match(await page.locator('#settingsPreviewText').innerText(),/480p.*90/);
    await page.locator('[data-sub=subtitles]').click();assert.ok(await page.locator('#settingsCaption').isVisible());
    await cancel();
    await page.locator('[data-settings-action=reset]').click();
    assert.equal(await field('scale').inputValue(),'70');assert.equal(await field('resolution').inputValue(),'720p');
    await page.locator('[data-sub=subtitles]').click();
    await field('subSize').fill('9');assert.equal(await field('subSize').evaluate(el=>el.checkValidity()),false);
    await page.locator('[data-sub=audio]').click();await page.locator('#savePanel').click();
    assert.ok(await field('subSize').isVisible());assert.match(await page.locator('#panelMessage').innerText(),/válido/);
    await field('subSize').fill('');await page.locator('[data-sub=audio]').click();
    await page.locator('#savePanel').click();assert.ok(await field('subSize').isVisible());
    await field('subSize').fill('6');await field('subOpacity').fill('35');
    assert.match(await page.locator('#settingsPreviewText').innerText(),/6 %.*35 %/);
    if(process.env.EVIDENCE_DIR) await page.screenshot({path:process.env.EVIDENCE_DIR+'/prototype-settings-visual.png'});
    await page.locator('[data-settings-action=reset]').click();
    await page.locator('[data-sub=voice]').click();
    await field('language').selectOption('en-US');
    assert.ok(await field('voice').isVisible()); assert.equal(await field('voice').inputValue(),'af_heart');
    await field('language').selectOption('auto');
    await page.locator('[data-nav=prompts]').click();
    await page.locator('[data-form-action=prompts]').click();
    await field('promptText').fill('Texto de prueba');
    await field('promptKey').selectOption('images'); await field('promptKey').selectOption('general');
    assert.equal(await field('promptText').inputValue(),'Texto de prueba');
    await page.locator('#savePanel').click();
    await page.locator('[data-form-action=profiles]').click();
    await page.locator('[data-sub=images]').click();
    await page.locator('[data-form-action=profileNew]').click();
    assert.equal(await field('profileMode').inputValue(),'images');
    await field('profileTitle').fill('Perfil de prueba'); await page.locator('#savePanel').click();
    assert.equal(await page.locator('#panelTitle').innerText(),'Perfiles de prompts');
    await cancel(); await cancel();
    for (const name of ['title','save','open','voice','pronunciation','fades','subtitles','music','volumes',
      'imageImport','videoImport','videoClip','clip','language','about','help','coverage','images','session','capture','newProject']) {
      await open(name); await cancel();
    }
    await open('volumes'); assert.equal(await field('voiceVolume').inputValue(),'37'); await cancel();
    await open('subtitles');
    await page.locator('[data-cue=text]').first().fill('Frase editada');
    await field('subTitle').selectOption('Montañas al amanecer');
    await field('subTitle').selectOption('Texto de apertura');
    assert.equal(await page.locator('[data-cue=text]').first().inputValue(),'Frase editada');
    await page.locator('[data-form-action=cueShow]').first().click();
    assert.equal(await page.locator('#subtitleSampleText').innerText(),'Frase editada');
    const count = await page.locator('[data-cue=text]').count();
    await page.locator('[data-form-action=cueAdd]').click();
    assert.equal(await page.locator('[data-cue=text]').count(),count+1);
    await page.locator('[data-remove-cue]').last().click(); await cancel();
    await open('capture'); await field('captureArea').selectOption('Región parcial');
    assert.ok(await page.locator('#captureRect').isVisible());
    await page.locator('[data-region=regionX]').fill('30');
    await page.locator('[data-form-action=capturePreview]').click();
    assert.ok(await page.locator('#captureRect').isVisible()); await cancel();
    await open('help'); assert.ok(await field('topic').locator('option').count() >= 25);
    await field('topic').selectOption('links'); assert.match(await page.locator('.help-body').innerText(), /./); await cancel();
    await open('session');
    for (const step of ['2','3','4','1']) await page.locator('[data-nav="'+step+'"]').click();
    await cancel();
    await open('images'); await page.locator('[data-form-action=profileEdit]').click();
    await cancel(); assert.equal(await page.locator('#panelTitle').innerText(),'Crear desde imágenes y guion'); await cancel();
    await page.locator('#search').fill('Lago'); assert.equal(await page.locator('.asset').count(), 1);
    await page.locator('#toggleLibrary').click();
    assert.ok(await page.locator('#workspace').evaluate(el => el.classList.contains('collapsed')));
    await page.setViewportSize({width: 1100, height: 480});
    assert.ok(await page.evaluate(() => document.documentElement.scrollHeight > innerHeight));
    await page.setViewportSize({width:390,height:844});
    await page.locator('summary').filter({hasText:'Proyecto'}).click();
    await page.getByRole('button',{name:'Voz del proyecto',exact:true}).click();
    assert.equal(await page.locator('#panelTitle').innerText(),'Voz del proyecto'); await cancel();
    await page.getByRole('button',{name:'Configuración de aplicación'}).click();
    await page.locator('[data-nav=projects]').click(); await page.locator('[data-sub=audio]').click();
    await field('voiceVolume').fill('12'); await cancel();
    await page.getByRole('button',{name:'Configuración de aplicación'}).click();
    await page.locator('[data-nav=projects]').click(); await page.locator('[data-sub=audio]').click();
    assert.equal(await field('voiceVolume').inputValue(),'100'); await cancel();
    await page.getByRole('button',{name:'Configuración de aplicación'}).click();
    await page.locator('[data-nav=projects]').click();await page.locator('[data-sub=video]').click();
    await field('scale').fill('85');await page.locator('#savePanel').click();
    await page.getByRole('button',{name:'Configuración de aplicación'}).click();
    await page.locator('[data-nav=projects]').click();await page.locator('[data-sub=video]').click();
    assert.equal(await field('scale').inputValue(),'85');await cancel();
    await page.getByRole('button',{name:'Configuración de aplicación'}).click();
    await page.locator('[data-nav=projects]').click();await page.locator('[data-sub=audio]').click();
    await page.evaluate(()=>{HTMLMediaElement.prototype.play=function(){window.__sample=this;return Promise.resolve();};});
    await page.locator('[data-sample=music]').click();
    await field('musicVolume').fill('45');
    assert.equal(await page.evaluate(()=>window.__sample.volume),.45);
    await page.locator('[data-sub=voice]').click();await field('esSpeed').fill('');
    await field('language').selectOption('en-US');await page.locator('#savePanel').click();
    await page.getByRole('button',{name:'Configuración de aplicación'}).click();
    await page.locator('[data-nav=projects]').click();await page.locator('[data-sub=voice]').click();
    assert.equal(await field('language').inputValue(),'en-US');await cancel();
    await page.getByRole('button',{name:'Editar subtítulos y estilo',exact:true}).click(); await cancel();
    await page.getByRole('button',{name:'Volumen de música',exact:true}).click(); await cancel();
    await page.locator('summary').filter({hasText:'Nuevo'}).click();
    await page.getByRole('button',{name:'Edición manual',exact:true}).click();
    assert.ok(await page.locator('#confirmDialog').evaluate(el=>el.open));
    await page.locator('#confirmCancel').click();
    await page.locator('[data-id=i1]').focus();
    await page.keyboard.press('Delete'); assert.ok(await page.locator('#confirmDialog').evaluate(el=>el.open));
    await page.locator('#confirmCancel').click();
    assert.deepEqual(errors, []);
    console.log('Prototipo verificado en Chrome.');
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
