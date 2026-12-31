// Genera la imagen de vista previa (WhatsApp) y el favicon del regalo de Iron Bird Fitness. Uso: node build.js
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const b64 = f => 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, f)).toString('base64');
const logo = b64('logo.png'), dark = b64('ave-oscura.png');
const fonts = `<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,500&family=Inter:wght@500;600&display=swap" rel="stylesheet">`;
const seal = s => `<div style="width:${s}px;height:${s}px;border-radius:50%;display:grid;place-items:center;position:relative;
  background:radial-gradient(circle at 34% 30%,#ff7a7d,#ec1d24 48%,#9c0f15 100%);
  box-shadow:0 ${s*.07}px ${s*.16}px rgba(0,0,0,.5),inset 0 ${s*.025}px ${s*.035}px rgba(255,255,255,.45),inset 0 -${s*.05}px ${s*.08}px rgba(70,5,8,.55)">
  <div style="position:absolute;inset:${s*.085}px;border-radius:50%;border:${Math.max(1,s*.012)}px solid rgba(96,10,14,.45)"></div>
  <img src="${dark}" style="width:${s*.6}px;opacity:.85"></div>`;
const og = `<!doctype html><html><head><meta charset="utf-8">${fonts}<style>*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;position:relative;color:#fff;background:radial-gradient(90% 120% at 50% 0%,#4a1114 0%,#1c0e0f 50%,#110a0b 100%)}
.frame{position:absolute;inset:22px;border:1px solid rgba(236,29,36,.4)}
.c{position:absolute;left:285px;width:630px;top:0;height:630px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.logo{height:92px;margin-bottom:18px}
.env{position:relative;width:310px;height:196px;filter:drop-shadow(0 22px 30px rgba(0,0,0,.6));margin-bottom:24px}
.env .b{position:absolute;inset:0;border-radius:6px;background:linear-gradient(160deg,#fbf8f1,#ebe3d0)}
.env .f{position:absolute;inset:0;border-radius:6px;background:linear-gradient(to top right,#f6f0e2 49.6%,rgba(0,0,0,.08) 50%,transparent 50.6%) left/50.2% 100% no-repeat,linear-gradient(to top left,#f3ecdb 49.6%,rgba(0,0,0,.08) 50%,transparent 50.6%) right/50.2% 100% no-repeat}
.env .f:after{content:"";position:absolute;left:0;right:0;bottom:0;height:52%;background:linear-gradient(180deg,#f9f4e8,#eee6d3);clip-path:polygon(0 100%,50% 0,100% 100%)}
.env .fl{position:absolute;left:0;right:0;top:0;height:58%;background:linear-gradient(180deg,#fdfaf3,#f0e8d6);clip-path:polygon(0 0,100% 0,50% 100%);filter:drop-shadow(0 3px 3px rgba(0,0,0,.14))}
.env .s{position:absolute;left:50%;top:58%;transform:translate(-50%,-50%)}
h1{font-family:'Cormorant Garamond',serif;font-weight:500;font-size:88px;line-height:.98;white-space:nowrap}
h1 em{color:#ff8a8d}
.from{font-family:'Cormorant Garamond',serif;font-style:italic;font-size:29px;color:rgba(255,255,255,.9);margin-top:16px}
.side{position:absolute;top:50%;width:150px;height:1px;background:linear-gradient(90deg,transparent,#ec1d24)}
.d{position:absolute;border-radius:50%;background:#ffc9ca}
</style></head><body><div class="frame"></div>
${Array.from({length:60},(_,i)=>{const r=n=>Math.abs((Math.sin((i+1)*n)*10000)%1);return `<i class="d" style="left:${r(12.9)*1200}px;top:${r(78.2)*630}px;width:${2+r(3.3)*4}px;height:${2+r(3.3)*4}px;opacity:${.1+r(5.7)*.3}"></i>`}).join('')}
<div class="side" style="left:80px"></div><div class="side" style="right:80px;transform:scaleX(-1)"></div>
<div class="c"><img class="logo" src="${logo}"><div class="env"><div class="b"></div><div class="f"></div><div class="fl"></div><div class="s">${seal(92)}</div></div><h1>Happy <em>New Year</em></h1><div class="from">From Coach Sam and the Iron Bird Fitness team</div></div></body></html>`;
const fav = (n, r, s) => `<!doctype html><html><head><meta charset="utf-8"><style>*{margin:0}body{width:${n}px;height:${n}px;background:transparent;display:grid;place-items:center}
.bg{width:${n}px;height:${n}px;border-radius:${r}px;background:radial-gradient(circle at 30% 20%,#4a1114,#110a0b 78%);display:grid;place-items:center}</style></head><body><div class="bg">${seal(s)}</div></body></html>`;
(async () => { const b = await chromium.launch();
  let p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(og, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, 'og-gift.jpg'), type: 'jpeg', quality: 88 });
  for (const [n, r, s, f] of [[512, 112, 380, 'favicon.png'], [180, 40, 134, 'apple-touch-icon.png']]) {
    p = await b.newPage({ viewport: { width: n, height: n } }); await p.setContent(fav(n, r, s), { waitUntil: 'networkidle' });
    fs.writeFileSync(path.join(__dirname, f), await p.screenshot({ omitBackground: true })); }
  await b.close(); })();
