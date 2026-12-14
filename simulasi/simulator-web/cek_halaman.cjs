// cek_halaman.cjs — cek simulator.html di browser sungguhan (Playwright + Chromium), sesudah bangun.py.
//   node simulasi/simulator-web/cek_halaman.cjs [folder-gambar]
// Menjalankan contoh oval (16×) dan hexagon IARC sampai selesai, memotret layar lebar terang/gelap dan HP,
// mengecek tidak ada geser samping, dan mencetak error halaman. Di sesi Claude cloud Playwright sudah terpasang;
// di laptop: npm i -g playwright && npx playwright install chromium.
// Error "net::ERR_FILE_NOT_FOUND" dari berkas media kursor Blockly wajar saat dibuka dari file://.
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const url = 'file://' + path.join(__dirname, 'simulator.html');
const out = process.argv[2] || path.join(__dirname, 'build', 'cek');
fs.mkdirSync(out, { recursive: true });
const shot = (p, name, full) => p.screenshot({ path: path.join(out, name + '.png'), fullPage: !!full });

async function waitDone(p, maxMs) {
  for (let t = 0; t < maxMs; t += 250) {
    await p.waitForTimeout(250);
    if ((await p.$eval('#state', e => e.dataset.s)) !== 'jalan') break;
  }
  return (await p.$eval('#state', e => e.textContent)) + ' | ' + (await p.$eval('#result', e => e.textContent));
}

(async () => {
  const b = await chromium.launch();
  const errs = [];
  const watch = p => {
    p.on('pageerror', e => errs.push('pageerror: ' + e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  };

  // 1. layar lebar terang: jalankan sampai selesai
  const p = await b.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 });
  watch(p);
  await p.goto(url);
  await p.waitForTimeout(1500);
  await p.selectOption('#spd', '16');
  await p.click('#run');
  console.log('oval  :', await waitDone(p, 10000));
  await shot(p, 'lebar-oval');
  await p.selectOption('#track', 'iarc');
  await p.waitForTimeout(500);
  await p.selectOption('#ex', '1');
  await p.click('#exLoad');
  await p.waitForTimeout(300);
  await p.click('#run');
  console.log('iarc/1:', await waitDone(p, 15000));
  await shot(p, 'lebar-iarc');
  await p.close();

  // 2. gelap lebar + HP terang: tata letak tiap tab
  for (const [name, vp, dark] of [['gelap', { width: 1360, height: 900 }, true], ['hp', { width: 400, height: 860 }, false]]) {
    const q = await b.newPage({ viewport: vp, deviceScaleFactor: 1, colorScheme: dark ? 'dark' : 'light' });
    watch(q);
    await q.goto(url);
    await q.waitForTimeout(1200);
    await q.selectOption('#track', 'iarc');
    await q.waitForTimeout(400);
    await q.click('#camR');
    await q.click('#run');
    await q.waitForTimeout(1800);
    await shot(q, name, name === 'hp');
    const sw = await q.evaluate(() => document.documentElement.scrollWidth);
    console.log(name.padEnd(6), ': lebar halaman', sw, sw > vp.width ? 'GESER SAMPING!' : 'ok');
    for (const tab of ['teks', 'model', 'robot']) {
      if (await q.$('#tb-' + tab)) {
        await q.click('#tb-' + tab);
        await q.waitForTimeout(200);
        await shot(q, name + '-' + tab);
      }
    }
    await q.close();
  }
  await b.close();
  console.log('gambar di', out);
  console.log(errs.length ? errs.join('\n') : 'tanpa error halaman');
})();
