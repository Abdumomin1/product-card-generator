/**
 * Transparent card overlays for doors: node tools/render_door_overlays.js <output folder> [rect|circle|small]
 * One PNG 1080x1080 per door of data/door_cards.json: factory logo, country badge, bottom panel with specs, drawn by
 * card/cardgen.js. The interiors are made elsewhere (Antigravity) and only get the overlay on top, so no text is typed there.
 * Needs Playwright with Chromium.
 */
const fs = require('fs'), path = require('path'), http = require('http');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..'), OUT = process.argv[2];
const MIME = { '.js': 'text/javascript; charset=utf-8', '.png': 'image/png', '.woff2': 'font/woff2' };
if (!OUT) { console.error('usage: node tools/render_door_overlays.js <output folder>'); process.exit(1); }

(async () => {
  const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/door_cards.json'), 'utf8'));
  const srv = http.createServer((q, r) => {
    const u = decodeURIComponent(q.url.split('?')[0]);
    if (u === '/') { r.setHeader('content-type', 'text/html; charset=utf-8'); return r.end('<meta charset="utf-8"><script src="/card/cardgen.js"></script>'); }
    const f = path.join(ROOT, u);
    if (!f.startsWith(ROOT + path.sep) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
    r.setHeader('content-type', MIME[path.extname(f)] || 'application/octet-stream');
    fs.createReadStream(f).pipe(r);
  }).listen(0, '127.0.0.1');
  await new Promise((res) => srv.once('listening', res));
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto('http://127.0.0.1:' + srv.address().port + '/');
    fs.mkdirSync(OUT, { recursive: true });
    for (const door of cfg.doors) {
      if (door.wait) { console.log('skip:', door.file, '-', door.wait); continue; }
      const logo = cfg.logos[door.factory];
      if (!logo) throw new Error('no official logo for ' + door.factory);
      const url = await page.evaluate(async ({ door, logo, country, flag, logoTab }) => {
        await CardGen.init();
        if (!await CardGen.asset(logo)) throw new Error('logo not loaded: ' + logo);
        const d = { title: door.title, compact: true, country, flag, facts: [{ value: door.th + ' мм', caption: 'Толщина' }].concat(door.facts), brand: { logo, logoTab, logoSource: 'docs/logos.md' } };
        // the template is opaque: draw it over black and over white and recover the transparency
        const layer = (color) => {
          const f = document.createElement('canvas'); f.width = f.height = 1080;
          const fg = f.getContext('2d'); fg.fillStyle = color; fg.fillRect(0, 0, 1080, 1080);
          const o = document.createElement('canvas'); CardGen.render(o, f, d);
          return o.getContext('2d').getImageData(0, 0, 1080, 1080);
        };
        const b = layer('#000'), bp = b.data, wp = layer('#fff').data;
        for (let i = 0; i < bp.length; i += 4) {
          const a = 255 - Math.max(0, Math.min(255, Math.round((wp[i] + wp[i + 1] + wp[i + 2] - bp[i] - bp[i + 1] - bp[i + 2]) / 3)));
          for (let j = 0; j < 3; j++) bp[i + j] = a ? Math.min(255, Math.round(bp[i + j] * 255 / a)) : 0;
          bp[i + 3] = a;
        }
        const out = document.createElement('canvas'); out.width = out.height = 1080; out.getContext('2d').putImageData(b, 0, 0);
        return out.toDataURL('image/png');
      }, { door, logo, country: cfg.country, flag: process.argv[3] || cfg.flag, logoTab: cfg.logoTab });
      fs.writeFileSync(path.join(OUT, door.file + '.png'), Buffer.from(url.split(',')[1], 'base64'));
      console.log('overlay:', door.file);
    }
  } finally { await browser.close(); srv.close(); }
})().catch((e) => { console.error(e); process.exit(1); });
