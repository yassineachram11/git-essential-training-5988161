const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => { const dir = path.resolve(__dirname, 'fr'); fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve(__dirname, 'v.html')); await p.evaluate(() => document.fonts.ready);
  const only = process.argv[2]; const ts = only ? only.split(',').map(Number) : Array.from({ length: 570 }, (_, i) => i / 30);
  for (let i = 0; i < ts.length; i++) { await p.evaluate(t => render(t), ts[i]); await p.screenshot({ path: only ? path.resolve(__dirname, `chk-${ts[i]}.png`) : `${dir}/${String(i).padStart(4, '0')}.png` }); }
  await b.close(); })();
