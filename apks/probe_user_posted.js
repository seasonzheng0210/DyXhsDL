// 临时验证脚本：真实游客会话 + 页面内签名直调 user_posted（不加载 profile SSR 页）
const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
    locale: 'zh-CN',
  });
  const page = await ctx.newPage();
  await page.goto('https://www.xiaohongshu.com/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(4000);

  const cookies = await ctx.cookies('https://www.xiaohongshu.com');
  const names = cookies.map((c) => c.name);
  const a1 = cookies.find((c) => c.name === 'a1');
  const webId = cookies.find((c) => c.name === 'webId');
  console.log('cookie names:', names.join(','));
  console.log('a1:', a1 ? a1.value : 'NONE');
  console.log('webId:', webId ? webId.value : 'NONE');
  console.log('page has INITIAL_STATE:', await page.evaluate(() => typeof window.__INITIAL_STATE__ !== 'undefined'));

  const fs = require('fs');
  fs.writeFileSync('probe_cookies.json', JSON.stringify(cookies, null, 2));
  console.log('cookies dumped to probe_cookies.json');

  const result = await page.evaluate(async () => {
    const out = {};
    out.signer = typeof window._webmsxyw;
    const q = 'num=30&cursor=&user_id=64b411bb000000001001e569&image_formats=jpg,webp,avif';
    const path = '/api/sns/web/v1/user_posted?' + q;
    let sign = null;
    try {
      sign = window._webmsxyw(path, null);
    } catch (e) {
      out.err = 'sign: ' + e.message;
      return out;
    }
    out.signKeys = Object.keys(sign || {});
    out.signSample = {};
    for (const k of Object.keys(sign || {})) out.signSample[k] = String(sign[k]).slice(0, 30);
    const h = {
      'x-s': sign['X-s'] || sign['x-s'] || sign.xs || '',
      'x-t': String(sign['X-t'] || sign['x-t'] || sign.xt || ''),
      'x-s-common': sign['X-s-common'] || sign['x-s-common'] || sign.xs_common || '',
      'x-b3-traceid': Array.from({ length: 16 }, () => Math.floor(Math.random() * 16).toString(16)).join(''),
      'x-xray-traceid': Array.from({ length: 32 }, () => Math.floor(Math.random() * 16).toString(16)).join(''),
    };
    out.sentXs = h['x-s'].slice(0, 30);
    try {
      const r = await fetch('https://edith.xiaohongshu.com' + path, { headers: h, credentials: 'include' });
      const text = await r.text();
      out.status = r.status;
      out.len = text.length;
      out.head = text.slice(0, 500);
    } catch (e) {
      out.err = 'fetch: ' + e.message;
    }
    return out;
  });
  console.log('RESULT:', JSON.stringify(result, null, 2));
  await browser.close();
})().catch((e) => {
  console.error('FATAL', e);
  process.exit(1);
});
