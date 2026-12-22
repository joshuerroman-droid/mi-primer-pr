import { chromium } from 'playwright';
import { startServer } from './server.mjs';
export async function openPage(htmlPath, {width=1080, height=1920, query=''} = {}) {
  const server = await startServer();
  const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.type(), m.text()); });
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${port}/${htmlPath}${query}`);
  await page.waitForFunction('window.__ready === true', null, { timeout: 180000 });
  return { page, close: async () => { await browser.close(); server.close(); } };
}
