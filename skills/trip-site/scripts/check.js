// Checks the finished site in a real browser. Never presses submit on the form.
//   node check.js http://localhost:8000/ [private-words.txt]     private-words.txt: one word per line, keep it out of the repo
const [, , url, words] = process.argv, fs = require('fs');
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), bad = [];
  const need = (ok, what) => { console.log(ok ? 'ok  ' : 'FAIL', what); if (!ok) bad.push(what); };
  for (const width of [320, 390, 1200]) {
    const p = await b.newPage({ viewport: { width, height: 844 } }), errs = [];
    p.on('pageerror', e => errs.push(e.message));
    p.on('response', r => r.status() > 399 && r.url().startsWith(url) && !/favicon/.test(r.url()) && errs.push(r.status() + ' ' + r.url()));
    await p.goto(url); await p.waitForTimeout(1500);
    const wide = () => p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    need(await wide() <= 0, width + 'px: no sideways scroll');
    const empty = new Set(), broken = new Set();
    const look = async () => {
      await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
      await p.evaluate(async () => { for (const e of document.querySelectorAll('main img,.map')) if (e.offsetParent) { e.scrollIntoView(); await new Promise(r => setTimeout(r, 60)); } });
      await p.waitForTimeout(1500);
      const r = await p.evaluate(() => [[...document.querySelectorAll('.map')].filter(m => m.offsetParent && !m.querySelector('canvas,path')).map(m => m.id || m.dataset.w), [...document.querySelectorAll('main img')].filter(i => i.offsetParent && !i.naturalWidth).map(i => i.getAttribute('src'))]);
      r[0].forEach(x => empty.add(x)); r[1].forEach(x => broken.add(x));
    };
    const tabs = await p.locator('.tabs button').count();
    if (!tabs) await look();
    for (let i = 0; i < tabs; i++) { await p.evaluate(i => document.querySelectorAll('.tabs button')[i].click(), i); await look(); }
    need(!empty.size, width + 'px: every map draws ' + [...empty]); need(!broken.size, width + 'px: every picture loads ' + [...broken]);
    need(await wide() <= 0, width + 'px: no sideways scroll with everything open');
    if (await p.locator('#cyb').count()) {
      await p.evaluate(() => { document.querySelector('#cyb').click(); [...document.querySelectorAll('fieldset.pk')].forEach((f, i) => f.querySelectorAll('input')[i % 2].click()); document.querySelector('#rv input')?.click(); document.querySelector('#cys').click(); });
      const n = await p.evaluate(() => { const s = document.querySelector('#cyn'); s.selectedIndex = s.options.length - 1; s.onchange(); return s.value; });
      const [text, form, mail] = await p.evaluate(() => [document.querySelector('#cyx').value, document.querySelector('#cyo')?.href || '', document.querySelector('#cye').href]);
      need(text.startsWith('名字：' + n) && text.includes('【想去】\n') && text.includes('・'), width + 'px: submit text');
      need(!form || new URL(form).searchParams.getAll([...new URL(form).searchParams.keys()].pop())[0] === text, width + 'px: form link carries the whole text, ' + form.length + ' characters');
      console.log('     email goes to', decodeURIComponent(mail.slice(7).split('?')[0]), '| form', form.split('?')[0]);
    }
    need(!errs.length, width + 'px: no errors ' + errs.join(' | ')); await p.close();
  }
  if (words) {
    const h = await (await fetch(url)).text(), w = fs.readFileSync(words, 'utf8').split(/\r?\n/).map(s => s.trim()).filter(Boolean);
    need(w.every(x => !h.includes(x)), 'no private words: ' + w.filter(x => h.includes(x)));
  }
  console.log(bad.length ? bad.length + ' FAILED' : 'ALL OK'); await b.close(); process.exit(bad.length ? 1 : 0);
})();
