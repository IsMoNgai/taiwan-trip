// Offline maps: one page per route map of the finished site -> offline-1.jpg ... and a PDF.
//   npm i playwright && npx playwright install chromium
//   node offline.js http://localhost:8000/ OUTDIR trip-offline-maps.pdf
const [, , url, out, pdf] = process.argv, fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const p = await b.newPage({ viewport: { width: 400, height: 900 }, deviceScaleFactor: 3 });
  await p.goto(url); await p.waitForTimeout(1500);
  await p.addStyleTag({ content: '.cur,#cys,.leaflet-control-zoom{display:none!important}.map{border-radius:0!important}' });
  const pages = [], n = await p.locator('#days > section').count();
  for (let i = 0; i < n; i++) {
    const s = p.locator('#days > section').nth(i), tabs = await s.locator('.tabs button').count();
    for (let t = 0; t < Math.max(1, tabs); t++) {
      if (tabs) { await s.locator('.tabs button').nth(t).click(); await p.waitForTimeout(900); }
      const m = s.locator('.map:not(.wm)').locator('visible=true');
      if (!await m.count()) continue;
      const img = (await m.first().screenshot({ type: 'jpeg', quality: 85 })).toString('base64');
      pages.push(await s.evaluate((e, [img, tab]) => {
        const x = s => s.replace(/[&<]/g, c => ({ '&': '&amp;', '<': '&lt;' })[c]), seen = q => [...e.querySelectorAll(q)].filter(v => v.offsetParent && !v.closest('.sp'));
        const li = seen('.t li').map(l => { const o = l.querySelector('time'), d = l.querySelector('div'); return `<tr><td><b>${x(o ? o.textContent : '')}</b><td><b>${x(d.querySelector('b').textContent)}</b><br>${x(d.querySelector('span')?.textContent || '')}` });
        return `<h1>${x(e.querySelector('.date').textContent)} ${x(e.querySelector('h2').textContent)}${tab == null ? '' : '（' + x(e.querySelectorAll('.tabs button')[tab].firstChild.textContent) + '）'}</h1><img src="data:image/jpeg;base64,${img}">` +
          seen('.up,.stay').map(v => `<p>${x(v.textContent)}</p>`).join('') + `<table>${li.join('')}</table><small>這是示意圖，不能導航。路線 © OpenStreetMap 貢獻者</small>`;
      }, [img, tabs ? t : null]));
    }
  }
  const css = '@page{size:400px 860px;margin:0}body{margin:0;font:14px/1.45 "Noto Sans TC","Noto Sans CJK TC",sans-serif;color:#0d1b2a;background:#fff}section{width:400px;height:860px;padding:16px;box-sizing:border-box;overflow:hidden;break-after:page}h1{font-size:19px;margin:0 0 8px}img{width:100%}p{margin:4px 0}td{padding:3px 8px 3px 0;vertical-align:top;border-top:1px solid #cfd9e3}small{color:#4a5b6d}';
  await p.setContent(`<meta charset="utf-8"><style>${css}</style>` + pages.map(h => `<section>${h}</section>`).join(''));
  const long = await p.evaluate(() => [...document.querySelectorAll('section')].map((s, i) => s.scrollHeight > s.clientHeight ? i + 1 : 0).filter(Boolean));
  if (long.length) console.log('text is cut off on page', long.join(', '), '- shorten that day or raise 860px');
  await p.pdf({ path: path.join(out, pdf), preferCSSPageSize: true, printBackground: true });
  for (let i = 0; i < pages.length; i++) await p.locator('section').nth(i).screenshot({ path: path.join(out, `offline-${i + 1}.jpg`), type: 'jpeg', quality: 80 });
  console.log(pages.length, 'pages', Math.round(fs.statSync(path.join(out, pdf)).size / 1024), 'KB, pictures 1200 x 2580');
  await b.close();
})();
