const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => { const fps=+process.env.FPS||60; const T=JSON.parse(fs.readFileSync(path.resolve(__dirname,'timing.json'))).TOTAL; const dir = path.resolve(__dirname, 'fr'); fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve(__dirname, 'v.html')); await p.evaluate(() => document.fonts.ready);
  const only = process.argv[2]; const ts = only ? only.split(',').map(Number) : Array.from({ length: Math.round(T*fps) }, (_, i) => i / fps);
  for (let i = 0; i < ts.length; i++) { await p.evaluate(t => render(t), ts[i]); await p.screenshot({ path: only ? path.resolve(__dirname, `chk-${ts[i]}.png`) : `${dir}/${String(i).padStart(4, '0')}.png` }); }
  await b.close(); })();
