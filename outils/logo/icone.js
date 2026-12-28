// Dessine l'icône Windows à partir des deux SVG : node outils/logo/icone.js (demande Playwright).
// Sous 48 pixels, la version « petit » garde les deux visières bien visibles.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const lire = f => fs.readFileSync(path.join(__dirname, f)).toString('base64');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(), images = [];
  for (const t of [16, 20, 24, 32, 40, 48, 64, 128, 256]) {
    await p.setViewportSize({ width: t, height: t });
    await p.setContent(`<style>*{margin:0}img{display:block;width:${t}px;height:${t}px;object-fit:cover}</style><img src="data:image/svg+xml;base64,${lire(t < 48 ? 'secondvisor-petit.svg' : 'secondvisor.svg')}">`);
    images.push([t, await p.screenshot({ omitBackground: true })]);
  }
  await b.close();
  const tete = Buffer.alloc(6 + 16 * images.length);
  tete.writeUInt16LE(1, 2); tete.writeUInt16LE(images.length, 4);
  let pos = tete.length;
  images.forEach(([t, d], i) => {
    const o = 6 + 16 * i;
    tete[o] = tete[o + 1] = t % 256; tete.writeUInt16LE(1, o + 4); tete.writeUInt16LE(32, o + 6);
    tete.writeUInt32LE(d.length, o + 8); tete.writeUInt32LE(pos, o + 12); pos += d.length;
  });
  fs.writeFileSync(path.join(__dirname, 'secondvisor.ico'), Buffer.concat([tete, ...images.map(x => x[1])]));
})();
