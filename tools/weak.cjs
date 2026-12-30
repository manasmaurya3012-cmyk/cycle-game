// A weak connection: one part of the program and one file of the city fail at first (the game must still open), or fail for good (a button must be offered).
// usage: node tools/weak.cjs once|never [picture.jpg]     PORT=8123. Ends with 1 if anything is wrong
const { chromium } = require('playwright'), [, , how = 'once', pic] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 915, height: 412 } }), n = { 'src/glow.js': 0, 'assets/moves.json': 0, 'assets/people/b_m06_limbs.bin': 0 }; p.setDefaultTimeout(100000); let loads = 0; p.on('load', () => loads++);
  for (const f in n) await p.route('**/' + f + '*', (r) => ++n[f] === 1 || how === 'never' ? r.fulfill({ status: 503, body: 'busy' }) : r.continue()); await p.goto(`http://localhost:${process.env.PORT || 8123}/index.html?gfx=low&scale=.3`);
  let ok; if (how === 'once') ok = await p.waitForSelector('#start.home').then(() => true, () => false); else ok = await p.waitForSelector('#err button', { timeout: 40000 }).then((e) => e.isVisible(), () => false); if (pic) await p.screenshot({ path: pic, type: 'jpeg', quality: 90 }); console.log(ok ? 'ok   ' : 'WRONG', how, JSON.stringify(n), 'loads', loads, await p.evaluate(() => document.getElementById('err').textContent)); await b.close(); process.exit(ok ? 0 : 1);
})();
