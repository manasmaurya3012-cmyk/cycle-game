// The Turning slider: is it in the settings, does it act at once, is it kept after the game is opened again? And does a tap on a fast road stay small?
// usage: node tools/turning.cjs [slider|old] [picture.png]     old: a save from before the slider     Ends with 1 if anything is wrong
const { chromium, devices } = require('playwright'), [, , part = 'slider', pic] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), c = await b.newContext({ ...devices['Pixel 7 landscape'] }), p = await c.newPage(); p.setDefaultTimeout(80000); const bad = [], say = (ok, t) => { console.log(ok ? 'ok  ' : 'BAD ', t); if (!ok) bad.push(t); }; p.on('pageerror', (e) => say(false, 'error ' + e.message));
  const open = async () => { await p.goto(`http://localhost:${process.env.PORT || 8123}/index.html?scale=.3&gfx=low`); await p.waitForFunction(() => window.game && !document.getElementById('go').disabled, null, { polling: 300 }); await p.locator('#go').tap(); await p.waitForFunction(() => document.getElementById('start').hidden); await p.waitForTimeout(300); };
  let n; const row = p.locator('label.set', { hasText: 'Turning' });
  await open(); const d = await p.evaluate(() => ({ s: window.game.S.turn })); say(d.s === 1, 'starts at ' + d.s);
  const now = () => p.evaluate(async () => { const { curve, turning } = await import(new URL('src/turn.js', location.href).href); return { S: window.game.S.turn, k: turning.k, c: +curve(14, .3, 7.6).toFixed(4), kept: JSON.parse(localStorage.getItem('kesar-bay-1'))?.set?.turn }; });
  if (part === 'slider') { await p.evaluate(() => { window.game.ui.show('set'); }); await row.waitFor(); const i = row.locator('input'); if (pic) await p.screenshot({ path: pic });
  const word = () => row.locator('em').textContent(), one = await now();
  const box = await i.boundingBox(); await p.touchscreen.tap(box.x + box.width - 3, box.y + box.height / 2); await p.waitForTimeout(200); n = await now(); say(n.S === 2 && n.k === 2 && n.c > one.c * 1.6 && n.kept === 2, `tap at the right end: ${await word()} ${JSON.stringify(n)}`);
  await p.touchscreen.tap(box.x + 3, box.y + box.height / 2); await p.waitForTimeout(200); n = await now(); say(n.S === .4 && n.k === .4 && n.c < one.c * .6 && n.kept === .4, `tap at the left end: ${await word()} ${JSON.stringify(n)}`);
  await p.touchscreen.tap(box.x + box.width * .72, box.y + box.height / 2); await p.waitForTimeout(200); n = await now(); const want = n.S; console.log('     between:', await word(), want); await open(); n = await now(); say(n.S === want && n.k === want, 'after opening again ' + JSON.stringify(n));
  } else { await p.evaluate(() => { window.game.game.save(); const w = JSON.parse(localStorage.getItem('kesar-bay-1')); delete w.set.turn; localStorage.setItem('kesar-bay-1', JSON.stringify(w)); window.game.game.off = true; }); await open(); n = await now(); say(n.S === 1 && n.k === 1, 'a save from before the slider: ' + JSON.stringify(n)); }
  await b.close(); process.exit(bad.length ? 1 : 0);
})();
