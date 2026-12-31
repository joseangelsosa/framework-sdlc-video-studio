import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {mkdtempSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

const fixtures = new WeakMap();
const pause = page => page.waitForTimeout(1800);

function release(fixture) {
  if (!fixture || fixture.closed) return;
  fixture.closed = true;
  clearTimeout(fixture.expiry);
  process.removeListener('exit', fixture.onExit);
  if (fixture.child.exitCode === null) fixture.child.kill('SIGTERM');
  rmSync(fixture.directory, {recursive: true, force: true});
}

export async function prepare(page, {projectRoot}) {
  const directory = mkdtempSync(join(tmpdir(), 'video-studio-visor-'));
  const python = join(projectRoot, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python');
  const child = spawn(python, ['-B', join(projectRoot, 'tests/visor/serve_editor.py')], {
    cwd: projectRoot,
    env: {...process.env, VIDEO_STUDIO_CONFIG_DIR: directory, VIDEO_STUDIO_NO_BROWSER: '1'},
    stdio: ['ignore', 'pipe', 'pipe']
  });
  const fixture = {child, directory, closed: false};
  fixture.onExit = () => release(fixture);
  process.once('exit', fixture.onExit);
  fixture.expiry = setTimeout(() => release(fixture), 300000);
  fixture.expiry.unref();
  fixtures.set(page, fixture);
  try {
    const port = await new Promise((resolve, reject) => {
      let output = '';
      const timeout = setTimeout(() => reject(Error('El editor no inició a tiempo')), 30000);
      child.stdout.on('data', chunk => {
        output += chunk.toString();
        const match = output.match(/VISOR_READY (\d+)/);
        if (match) {clearTimeout(timeout); resolve(Number(match[1]));}
      });
      child.stderr.on('data', () => {});
      child.once('error', error => {clearTimeout(timeout); reject(error);});
      child.once('exit', () => {clearTimeout(timeout); reject(Error('El editor terminó antes de iniciar'));});
    });
    await page.setViewportSize({width: 1024, height: 700});
    await page.goto('http://127.0.0.1:' + port + '/', {waitUntil: 'domcontentloaded'});
    await page.getByText('Nuevo', {exact: true}).waitFor();
  } catch (error) {
    release(fixture);
    throw error;
  }
}

export async function run(page) {
  const fixture = fixtures.get(page);
  try {
    await pause(page);
    const header = page.locator('header');
    assert.equal(await header.locator('summary').count(), 1);
    assert.equal(await header.getByText('Proyecto', {exact: true}).count(), 0);
    await page.getByText('Nuevo', {exact: true}).click();
    await pause(page);
    await page.getByRole('button', {name: 'Edición manual', exact: true}).click();
    await page.getByRole('textbox', {name: 'Título del vídeo', exact: true}).fill('Recorrido móvil');
    await page.getByRole('button', {name: 'Guardar', exact: true}).click();
    await page.waitForFunction(() => document.querySelector('.project-name strong').textContent === 'Recorrido móvil');
    await page.getByRole('button', {name: 'Añadir bloque', exact: true}).last().click();
    await page.locator('.clip.image').first().waitFor();
    await pause(page);

    await header.getByRole('button', {name: 'Abrir', exact: true}).click();
    assert.equal(await page.locator('#panelTitle').innerText(), 'Abrir proyecto');
    assert.equal(await page.locator('#confirmDialog').evaluate(el => el.open), false);
    await pause(page);
    await page.locator('#cancelPanel').click();

    await header.getByRole('button', {name: 'Subtítulos', exact: true}).click();
    assert.equal(await page.locator('#panelTitle').innerText(), 'Subtítulos de voz');
    await pause(page);
    await page.locator('#cancelPanel').click();

    await header.getByRole('button', {name: 'Configuración de aplicación'}).click();
    await page.locator('[data-nav=projects]').click();
    await page.locator('[data-sub=video]').click();
    await page.locator('[data-resolution="480p"]').click();
    assert.equal(await page.locator('[data-resolution="480p"]').getAttribute('aria-pressed'), 'true');
    await pause(page);
    await page.locator('#cancelPanel').click();

    await page.setViewportSize({width: 390, height: 700});
    await header.getByRole('button', {name: 'Abrir', exact: true}).click();
    assert.equal(await page.locator('#panelTitle').innerText(), 'Abrir proyecto');
    await pause(page);
    await page.locator('#cancelPanel').click();
    await header.getByRole('button', {name: 'Subtítulos', exact: true}).click();
    assert.equal(await page.locator('#panelTitle').innerText(), 'Subtítulos de voz');
    await pause(page);
  } finally {
    release(fixture);
    fixtures.delete(page);
  }
}
