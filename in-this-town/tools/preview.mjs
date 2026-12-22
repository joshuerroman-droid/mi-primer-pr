import { openPage } from './browser.mjs';
const [,, models, out, cam='0,3,12', t='0,1.5,0', w='1080', h='1080'] = process.argv;
const { page, close } = await openPage('preview.html', { width:+w, height:+h, query: `?m=${models}&cam=${cam}&t=${t}` });
await page.screenshot({ path: out }); await close();
