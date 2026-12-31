// Genera la imagen de vista previa (WhatsApp) y el favicon del regalo de List With Liaison. Uso: node build.js
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const b64 = f => 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, f)).toString('base64');
const logo = b64('logo.png'), dark = b64('icono-oscuro.png');
const fonts = `<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,500&family=Manrope:wght@500;600&display=swap" rel="stylesheet">`;
const seal = s => `<div style="width:${s}px;height:${s}px;border-radius:50%;display:grid;place-items:center;position:relative;
  background:radial-gradient(circle at 34% 30%,#8ff0df,#0bcdb3 48%,#07806f 100%);
  box-shadow:0 ${s*.07}px ${s*.16}px rgba(0,0,0,.45),inset 0 ${s*.025}px ${s*.035}px rgba(255,255,255,.5),inset 0 -${s*.05}px ${s*.08}px rgba(4,60,52,.5)">
  <div style="position:absolute;inset:${s*.085}px;border-radius:50%;border:${Math.max(1,s*.012)}px solid rgba(8,45,42,.4)"></div>
  <img src="${dark}" style="width:${s*.46}px;opacity:.82;margin-top:-${s*.02}px"></div>`;
const og = `<!doctype html><html><head><meta charset="utf-8">${fonts}<style>*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;position:relative;color:#fff;background:radial-gradient(90% 120% at 50% 0%,#2a4747 0%,#102725 52%,#0a1a19 100%)}
.frame{position:absolute;inset:22px;border:1px solid rgba(11,205,179,.35)}
.c{position:absolute;left:285px;width:630px;top:0;height:630px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.logo{height:44px;margin-bottom:26px}
.env{position:relative;width:330px;height:210px;filter:drop-shadow(0 22px 30px rgba(0,0,0,.55));margin-bottom:26px}
.env .b{position:absolute;inset:0;border-radius:6px;background:linear-gradient(160deg,#fbf8f1,#ebe3d0)}
.env .f{position:absolute;inset:0;border-radius:6px;background:linear-gradient(to top right,#f6f0e2 49.6%,rgba(0,0,0,.08) 50%,transparent 50.6%) left/50.2% 100% no-repeat,linear-gradient(to top left,#f3ecdb 49.6%,rgba(0,0,0,.08) 50%,transparent 50.6%) right/50.2% 100% no-repeat}
.env .f:after{content:"";position:absolute;left:0;right:0;bottom:0;height:52%;background:linear-gradient(180deg,#f9f4e8,#eee6d3);clip-path:polygon(0 100%,50% 0,100% 100%)}
.env .fl{position:absolute;left:0;right:0;top:0;height:58%;background:linear-gradient(180deg,#fdfaf3,#f0e8d6);clip-path:polygon(0 0,100% 0,50% 100%);filter:drop-shadow(0 3px 3px rgba(0,0,0,.14))}
.env .s{position:absolute;left:50%;top:58%;transform:translate(-50%,-50%)}
h1{font-family:'Cormorant Garamond',serif;font-weight:500;font-size:88px;line-height:.98;white-space:nowrap}
h1 em{color:#7fe9d8}
.from{font-family:'Cormorant Garamond',serif;font-style:italic;font-size:28.5px;color:rgba(255,255,255,.9);margin-top:18px}
.side{position:absolute;top:50%;width:150px;height:1px;background:linear-gradient(90deg,transparent,#0bcdb3)}
.d{position:absolute;border-radius:50%;background:#bff5ec}
</style></head><body><div class="frame"></div>
${Array.from({length:60},(_,i)=>{const r=n=>Math.abs((Math.sin((i+1)*n)*10000)%1);return `<i class="d" style="left:${r(12.9)*1200}px;top:${r(78.2)*630}px;width:${2+r(3.3)*4}px;height:${2+r(3.3)*4}px;opacity:${.1+r(5.7)*.3}"></i>`}).join('')}
<div class="side" style="left:80px"></div><div class="side" style="right:80px;transform:scaleX(-1)"></div>
<div class="c"><img class="logo" src="${logo}"><div class="env"><div class="b"></div><div class="f"></div><div class="fl"></div><div class="s">${seal(96)}</div></div><h1>Happy <em>New Year</em></h1><div class="from">From Michael Lenis and the List With Liaison team</div></div></body></html>`;
const fav = `<!doctype html><html><head><meta charset="utf-8"><style>*{margin:0}body{width:512px;height:512px;background:transparent;display:grid;place-items:center}
.bg{width:512px;height:512px;border-radius:112px;background:radial-gradient(circle at 30% 20%,#2a4747,#0a1a19 78%);display:grid;place-items:center}</style></head><body><div class="bg">${seal(380)}</div></body></html>`;
(async () => { const b = await chromium.launch();
  let p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(og, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, 'og-gift-v2.jpg'), type: 'jpeg', quality: 88 });
  p = await b.newPage({ viewport: { width: 512, height: 512 } }); await p.setContent(fav, { waitUntil: 'networkidle' });
  fs.writeFileSync(path.join(__dirname, 'favicon.png'), await p.screenshot({ omitBackground: true }));
  await p.setViewportSize({ width: 180, height: 180 }); await p.setContent(fav.replace(/512px/g, '180px').replace('112px', '40px').replace(seal(380), seal(134)), { waitUntil: 'networkidle' });
  fs.writeFileSync(path.join(__dirname, 'apple-touch-icon.png'), await p.screenshot({ omitBackground: true }));
  await b.close(); })();
