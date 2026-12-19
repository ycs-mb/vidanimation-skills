// Headless Motion Canvas render: start vite editor, press RENDER via Playwright.
// CHROME_PATH env overrides the Chromium executable (Playwright's own download
// timed out on this machine; /opt/meta-chromium/chrome is the fallback).
import {chromium} from 'playwright';
import sparticuz from '@sparticuz/chromium';
import {spawn} from 'node:child_process';
import {readdirSync, existsSync, mkdirSync} from 'node:fs';

const OUT = 'output/project';
// Playwright's own Chromium download timed out twice on this machine and the
// system Chromium is policy-locked, so default to the npm-packaged build.
const chromePath = process.env.CHROME_PATH || (await sparticuz.executablePath());

const vite = spawn('./node_modules/.bin/vite', ['--port', '9000', '--host', '127.0.0.1', '--strictPort'], {
  stdio: ['ignore', 'pipe', 'pipe'],
  detached: true,
});
vite.stdout.on('data', d => process.stdout.write(`[vite] ${d}`));
vite.stderr.on('data', d => process.stderr.write(`[vite] ${d}`));

async function waitForServer(url, timeoutMs = 60000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    try {
      const r = await fetch(url);
      if (r.ok) return;
    } catch {}
    await new Promise(r => setTimeout(r, 500));
  }
  throw new Error(`vite did not come up at ${url}`);
}

function frameCount() {
  if (!existsSync(OUT)) return 0;
  return readdirSync(OUT).filter(f => f.endsWith('.png')).length;
}

let browser;
try {
  await waitForServer('http://127.0.0.1:9000/');
  console.log('vite up');
  browser = await chromium.launch({
    executablePath: chromePath,
    args: [...sparticuz.args, '--no-sandbox', '--disable-dev-shm-usage'],
  });
  const page = await browser.newPage({viewport: {width: 1600, height: 1000}});
  page.on('console', m => console.log(`[page:${m.type()}]`, m.text()));
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto('http://127.0.0.1:9000/', {waitUntil: 'networkidle', timeout: 60000});
  await page.waitForTimeout(4000);
  mkdirSync('screenshots', {recursive: true});
  await page.screenshot({path: 'screenshots/editor-before.png'});
  console.log('BODY TEXT:', JSON.stringify((await page.locator('body').innerText()).slice(0, 500)));
  const buttons = await page.getByRole('button').allInnerTexts();
  console.log('BUTTONS:', JSON.stringify(buttons));
  const renderBtn = page.getByRole('button', {name: /render/i}).first();
  console.log('render button count:', await page.getByRole('button', {name: /render/i}).count());
  await renderBtn.click({timeout: 15000});
  console.log('clicked RENDER, frames before:', frameCount());

  const t0 = Date.now();
  let last = -1, stable = 0;
  while (Date.now() - t0 < 240000) {
    await page.waitForTimeout(2000);
    const n = frameCount();
    console.log(`frames: ${n} (${Math.round((Date.now() - t0) / 1000)}s)`);
    if (n > 0 && n === last) {
      if (++stable >= 3) break;
    } else {
      stable = 0;
    }
    last = n;
  }
  await page.screenshot({path: 'screenshots/editor-after.png'});
  console.log('final frame count:', frameCount());
  if (existsSync(OUT)) console.log('sample files:', readdirSync(OUT).sort().slice(0, 3), readdirSync(OUT).sort().slice(-3));
} finally {
  await browser?.close().catch(() => {});
  try { process.kill(-vite.pid, 'SIGTERM'); } catch { vite.kill('SIGTERM'); }
}
