/**
 * Draft cards for AGT wall panels: node tools/render_panels.js
 * Reads incoming/agt-panels/list.json, renders only items with "confirmed": true (several
 * nomenclatures = one product under old and new names, one card), writes incoming/agt-panels/cards/*.jpg. Uses the shared template card/cardgen.js.
 * Photos come from the owner, so the cards go to dealers only after the owner has checked them.
 * --tall: 1080x1440 versions into cards-3x4/ for the bot catalog, whose cells crop photos to 3:4.
 * --angled: the same tall cards with the older photos at an angle (angled/<model>_<art>.webp), into cards-angled/.
 * --angled --square: the angled photos on 1080x1080 cards, into cards-angled-1x1/.
 * Needs Playwright with Chromium.
 */
const fs = require('fs'), path = require('path'), http = require('http');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..'), DIR = 'incoming/agt-panels/';
const ANGLED = process.argv.includes('--angled'), SQUARE = process.argv.includes('--square'), TALL = !SQUARE && (ANGLED || process.argv.includes('--tall')), OUT = ANGLED ? (SQUARE ? 'cards-angled-1x1' : 'cards-angled') : TALL ? 'cards-3x4' : 'cards', EXTRA = TALL ? 360 : 0;   // EXTRA: added photo height, px
const LIFT = 24;   // px: the bottom block is raised, the icons stood too close to the lower edge (the owner, 2026-12-29)

// Factory sources only. Thickness, width, length, material: AGT technical drawings (LB-3771_4, LB-2050_4, LB-2200_4,
// sent by the owner on 2026-12-26, not in git: AGT forbids copying them). E0 and TSE: wall covering certificates
// on the model's page at www.agtwood.com. No Blue Angel: the register at blauer-engel.de lists only AGT laminate.
// LB-2050 is 144 mm by the drawing and the model's page; the 1C names and the factory presentation say 140 mm.
// LB-2200: the drawing states that the product was revised and is now supplied under the code LB-2200-Y.
const BASE = { th: 18, length: 2800, material: 'МДФ', emission: 'E0', tse: true, country: 'Турция' };   // country: the owner's decision, 2026-12-26
const SPECS = {
  'LB-3771': { ...BASE, width: 121 },
  'LB-2050': { ...BASE, width: 144 },
  'LB-2200': { ...BASE, width: 100 },
  // Drawings LB-3783, LB-3821; E0 and TSE: the models' pages at www.agtwood.com, read on 2026-12-28 (the page gives 127 mm for LB-3821)
  'LB-3783': { ...BASE, th: 12, width: 158 },
  'LB-3821': { ...BASE, width: 128 },
  // Size, material, E0 and TSE: the model's page at www.agtwood.com, read on 2026-12-29. No AGT drawing, so no profile badge.
  'LB-2250': { ...BASE, th: 12, width: 115, noProfile: true },
  'LB-5014': { ...BASE, width: 134, noProfile: true },
  // The factory page and two dealers give 195 mm, the 1C name 0,158: no width until the owner settles it.
  'LB-3786': { ...BASE, th: 12, width: null, noProfile: true },
  // End strips: size and material from the AGT brochure of the distributor Richelieu, width also in the 1C name.
  // No drawing, so no profile badge; the certificates are not confirmed for the strips, so no E0 and TSE.
  'LB-3771-A': { ...BASE, width: 35, emission: null, tse: false, strip: true },
  'LB-3771-B': { ...BASE, width: 38, emission: null, tse: false, strip: true },
};
// Surface: the finish is in the 1C name. "Smooth" — the foil of wall panels (agt.com.tr, "3D Duvar Paneli Nedir"),
// "silky to the touch" — Soft Touch and Supramat (AGT general catalog, Supramat page). Details: docs/agt-panels.md.
function surfaceOf(nom) {
  if (/soft\s+touch/i.test(nom)) return { top: 'Гладкая,', bottom: 'шелковистая', value: 'Soft Touch' };
  if (/^supramat\b/i.test(nom)) return { top: 'Матовая,', bottom: 'шелковистая', value: 'Supra mat' };   // two lines: one is too small to read
  if (/\bmatt\b/i.test(nom)) return { top: 'Матовая', bottom: 'поверхность', value: 'Matt' };
  return null;
}
// The photo without camera noise (tools/clean_panels.py), if there is one
function photoOf(it) {
  if (ANGLED) return DIR + 'angled/' + it.model + '_' + it.art + '.webp';
  const clean = DIR + 'clean/' + it.files[0].replace(/\.\w+$/, '.webp');
  return fs.existsSync(path.join(ROOT, clean)) ? clean : DIR + it.files[0];
}
const MIME = { '.js': 'text/javascript; charset=utf-8', '.html': 'text/html', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2' };

(async () => {
  const list = JSON.parse(fs.readFileSync(path.join(ROOT, DIR, 'list.json'), 'utf8')).items;
  const profiles = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/agt_profiles.json'), 'utf8')).profiles;
  const srv = http.createServer((q, r) => {
    const u = decodeURIComponent(q.url.split('?')[0]);
    if (u === '/') { r.setHeader('content-type', 'text/html; charset=utf-8'); return r.end('<meta charset="utf-8"><script src="/brands.js"></script><script src="/card/cardgen.js"></script>'); }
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
    for (const it of list) {
      if (!it.confirmed || !it.nomenclature.length) { console.log('skip:', it.files[0] || it.model + ' ' + it.art, '-', it.note); continue; }
      if (!ANGLED && it.angledOnly) continue;
      if (ANGLED && !fs.existsSync(path.join(ROOT, photoOf(it)))) continue;
      const spec = SPECS[it.model];
      const profile = profiles[it.model];
      if (!spec || (!profile && !spec.strip && !spec.noProfile)) throw new Error('no sourced specs or profile for ' + it.model);
      const url = await page.evaluate(async ({ it, spec, profile, surface, src, EXTRA, ANGLED, LIFT }) => {
        await CardGen.init();
        const brand = Object.assign({}, BRANDS.AGT, { title: it.model + ' {art} {decor}' });
        await CardGen.asset(brand.logo);
        const im = new Image(); im.src = src; await im.decode();
        const t = document.createElement('canvas'); t.width = im.width; t.height = im.height;
        const tg = t.getContext('2d', { willReadFrequently: true }); tg.drawImage(im, 0, 0);
        const id = tg.getImageData(0, 0, t.width, t.height), px = id.data;
        if (it.whiteBackground && !ANGLED) {                   // JPEG without transparency: clear white connected to the border
          const W = t.width, H = t.height, seen = new Uint8Array(W * H), st = [];
          const push = (x, y) => {
            const n = y * W + x;
            if (x < 0 || y < 0 || x >= W || y >= H || seen[n]) return;
            if (Math.min(px[n * 4], px[n * 4 + 1], px[n * 4 + 2]) < 200) return;
            seen[n] = 1; px[n * 4 + 3] = 0; st.push(n);
          };
          for (let x = 0; x < W; x++) { push(x, 0); push(x, H - 1); }
          for (let y = 0; y < H; y++) { push(0, y); push(W - 1, y); }
          while (st.length) { const n = st.pop(), x = n % W, y = (n - x) / W; push(x + 1, y); push(x - 1, y); push(x, y + 1); push(x, y - 1); }
          tg.putImageData(id, 0, 0);
        }
        // bounding box of the panel (opaque pixels)
        let x0 = t.width, y0 = t.height, x1 = 0, y1 = 0, opaque = 0;
        for (let y = 0; y < t.height; y++) for (let x = 0; x < t.width; x++) if (px[(y * t.width + x) * 4 + 3] > 128) {
          opaque++; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
        }
        let w = x1 - x0 + 1, h = y1 - y0 + 1;
        if (it.crop && !ANGLED) { [x0, y0, w, h] = it.crop; opaque = w * h; }   // [x, y, w, h] — the photo has stray pixels around the panel
        const c = document.createElement('canvas'); c.width = 1080; c.height = 1080 + EXTRA;
        const g = c.getContext('2d'); g.imageSmoothingQuality = 'high';
        if (opaque / (w * h) > 0.995) {             // a flat surface shot: fill the card
          const k = Math.max(1080 / w, (862 + EXTRA) / h), sw = 1080 / k, sh = Math.min(h, (1080 + EXTRA) / k);
          g.drawImage(t, x0 + (w - sw) / 2, y0 + (h - sh) / 2, sw, sh, 0, 0, 1080, sh * k);
        } else {                                    // a cut-out panel: whole, on a plain background
          const bg = g.createLinearGradient(0, 0, 0, 862 + EXTRA); bg.addColorStop(0, '#E9E5DD'); bg.addColorStop(1, '#CFC9BE');
          g.fillStyle = bg; g.fillRect(0, 0, 1080, 1080 + EXTRA);
          const k = ANGLED ? (EXTRA ? Math.min(1000 / h, 960 / w) : Math.min((660 - LIFT) / h, 800 / w)) : Math.min((664 - LIFT + EXTRA) / h, (EXTRA ? 440 : 640) / w);
          g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 16; g.shadowOffsetX = 6; g.shadowOffsetY = 8;   // tight: a wide shadow made the edge look blurred
          const cx = spec.country && !ANGLED ? 485 : ANGLED && !EXTRA ? 500 : 540;           // left of center: the panel must not touch the country badge
          if (ANGLED && !EXTRA && w > h) {          // a wide view of the sawn end: between the top badges and the country badge
            const k2 = Math.min(980 / w, 500 / h);
            g.drawImage(t, x0, y0, w, h, 540 - w * k2 / 2, 398 - h * k2 / 2, w * k2, h * k2);
          } else
            g.drawImage(t, x0, y0, w, h, cx - w * k / 2, (ANGLED && !EXTRA ? 500 - LIFT / 2 : ANGLED ? Math.max(590, 180 + h * k / 2) : 506 + (EXTRA - LIFT) / 2) - h * k / 2, w * k, h * k);
        }
        const p = { factory: 'AGT', art: it.art, decor: it.decor, nom: it.nomenclature[0], specs: { th: spec.th } };
        const d = CardGen.cardData(p, brand, { emission: spec.emission, country: spec.country }).data;
        if (profile) { d.profile = profile; d.profileWidth = spec.width; }
        d.bottomLift = LIFT;
        d.facts = [
          { top: 'Длина', bottom: spec.strip ? 'планки' : 'панели', value: spec.length + ' мм' },
          !profile && spec.width && { top: 'Ширина', bottom: spec.strip ? 'планки' : 'панели', value: spec.width + ' мм' },
          { top: 'Материал', bottom: 'основы', value: spec.material },
          surface,                                                     // width is on the profile badge
          spec.tse && { top: 'Сертификат', bottom: 'качества', value: 'TSE' },
        ].filter(Boolean);
        const out = document.createElement('canvas');
        if (EXTRA) {
          // The template is square. Render it over black and over white, recover the badges with their transparency,
          // then put the top ones at the top and the country badge and the bottom panel EXTRA px lower.
          const layer = (color) => {
            const f = document.createElement('canvas'); f.width = f.height = 1080;
            const fg = f.getContext('2d'); fg.fillStyle = color; fg.fillRect(0, 0, 1080, 1080);
            const o = document.createElement('canvas'); CardGen.render(o, f, d);
            return o.getContext('2d').getImageData(0, 0, 1080, 1080);
          };
          const b = layer('#000'), w2 = layer('#fff'), bp = b.data, wp = w2.data;
          for (let i = 0; i < bp.length; i += 4) {
            const a = 255 - Math.max(0, Math.min(255, Math.round((wp[i] + wp[i + 1] + wp[i + 2] - bp[i] - bp[i + 1] - bp[i + 2]) / 3)));
            for (let j = 0; j < 3; j++) bp[i + j] = a ? Math.min(255, Math.round(bp[i + j] * 255 / a)) : 0;
            bp[i + 3] = a;
          }
          const ov = document.createElement('canvas'); ov.width = ov.height = 1080; ov.getContext('2d').putImageData(b, 0, 0);
          out.width = 1080; out.height = 1080 + EXTRA;
          const og = out.getContext('2d'), CUT = 400;      // between the profile badge and the country badge
          og.drawImage(c, 0, 0);
          og.drawImage(ov, 0, 0, 1080, CUT, 0, 0, 1080, CUT);
          og.drawImage(ov, 0, CUT, 1080, 1080 - CUT, 0, CUT + EXTRA, 1080, 1080 - CUT);
        } else CardGen.render(out, c, d);
        return out.toDataURL('image/jpeg', 0.95);
      }, { it, spec, profile, surface: surfaceOf(it.nomenclature[0]), src: '/' + photoOf(it), EXTRA, ANGLED, LIFT });
      const name = [it.model, it.art, it.decor.replace(/ /g, '-')].join('_') + '.jpg';
      fs.mkdirSync(path.join(ROOT, DIR, OUT), { recursive: true });
      fs.writeFileSync(path.join(ROOT, DIR, OUT, name), Buffer.from(url.split(',')[1], 'base64'));
      console.log('card:', name);
    }
  } finally { await browser.close(); srv.close(); }
})().catch((e) => { console.error(e); process.exit(1); });
