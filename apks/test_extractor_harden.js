// 验证 xhs_note_extractor.js：真岛全文 / 截断岛 / og 兜底 三案例
const fs = require('fs');
const path = require('path');

const html = fs.readFileSync(path.join(__dirname, 'xhs_note.html'), 'utf8');
const src = fs.readFileSync(
  path.join(__dirname, '..', 'app', 'src', 'main', 'assets', 'xhs_note_extractor.js'),
  'utf8'
).replace(/^\/\*[\s\S]*?\*\//, ''); // 剥头注释：return 后跨行注释会触发 ASI

// 抽出含 __INITIAL_STATE__ 的 script 文本
const m = html.match(/window\.__INITIAL_STATE__=[\s\S]*?<\/script>/);
if (!m) { console.error('FAIL: island script not found in xhs_note.html'); process.exit(1); }
const scriptText = m[0].replace(/<\/script>\s*$/, '');

function makeMeta(map) {
  return Object.keys(map).map((prop) => ({
    getAttribute: (k) => (k === 'property' ? prop : k === 'content' ? map[prop] : null),
  }));
}

function run(scripts, metas) {
  const fakeDoc = {
    scripts,
    getElementsByTagName: (t) => (t === 'meta' ? metas : []),
  };
  const fakeWindow = {};
  // 用 var __r = 赋值接住 IIFE 值，避免 return 后注释触发 ASI
  const fn = new Function('document', 'window', 'var __r = ' + src + '; return __r;');
  return fn(fakeDoc, fakeWindow);
}

let pass = 0, fail = 0;
function check(name, cond, detail) {
  if (cond) { pass++; console.log('PASS:', name); }
  else { fail++; console.log('FAIL:', name, detail || ''); }
}

// 案例 A：真岛全文
const a = run([{ textContent: scriptText }], []);
check('A urls>=2', (a.urls || []).length >= 2, JSON.stringify(a).slice(0, 200));
check('A images>=1', (a.image_urls || []).length >= 1, JSON.stringify(a).slice(0, 200));
check('A title', !!(a.content && a.content.title), JSON.stringify(a.content));

// 案例 B：截断岛（砍到 55%，noteData 在前部应可修复）
const cut = Math.floor(scriptText.length * 0.55);
const b = run([{ textContent: scriptText.slice(0, cut) }], []);
check('B truncated: recovered or fallback', (b.urls || []).length + (b.image_urls || []).length >= 1,
  JSON.stringify(b).slice(0, 200));

// 案例 C：岛全坏 + og 元素兜底
const c = run([{ textContent: 'window.__INITIAL_STATE__={garbage,,,,' }],
  makeMeta({ 'og:title': 'OG标题', 'og:image': 'https://img.example/og.jpg' }));
check('C og fallback image', (c.image_urls || [])[0] === 'https://img.example/og.jpg', JSON.stringify(c).slice(0, 200));
check('C og fallback title', c.content && c.content.title === 'OG标题', JSON.stringify(c.content));

console.log(`\n${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
