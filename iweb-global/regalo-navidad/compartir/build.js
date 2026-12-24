// Genera la imagen de vista previa (WhatsApp) y el favicon del regalo. Uso: node build.js
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const logo = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, '..', 'logo.png')).toString('base64');
const fonts = `<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500;1,600&family=Inter:wght@500;600&display=swap" rel="stylesheet">`;
const seal = (s, fs_) => `<div style="width:${s}px;height:${s}px;border-radius:50%;display:grid;place-items:center;position:relative;
  background:radial-gradient(circle at 34% 30%,#ecd49a,#c9a25a 46%,#8e6b2c 100%);
  box-shadow:0 ${s*.07}px ${s*.16}px rgba(0,0,0,.45),inset 0 ${s*.025}px ${s*.035}px rgba(255,255,255,.45),inset 0 -${s*.05}px ${s*.08}px rgba(80,55,15,.45);
  color:#5b4212;font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:600;font-size:${fs_}px;letter-spacing:-.02em">
  <div style="position:absolute;inset:${s*.095}px;border-radius:50%;border:${Math.max(1,s*.012)}px solid rgba(91,66,18,.45)"></div>iW</div>`;
const og = `<!doctype html><html><head><meta charset="utf-8">${fonts}<style>*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;position:relative;font-family:Inter,sans-serif;color:#fff;
background:radial-gradient(90% 120% at 50% 0%,#1b3156 0%,#0c1627 50%,#0a1220 100%)}
.frame{position:absolute;inset:22px;border:1px solid rgba(201,162,90,.38)}
/* WhatsApp recorta al cuadrado central (630x630): todo lo importante va adentro */
.c{position:absolute;left:285px;width:630px;top:0;height:630px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.logo{height:66px;margin-bottom:20px}
.env{position:relative;width:330px;height:210px;filter:drop-shadow(0 22px 30px rgba(0,0,0,.55));margin-bottom:26px}
.env .b{position:absolute;inset:0;border-radius:6px;background:linear-gradient(160deg,#fbf8f0,#e9e1ce)}
.env .f{position:absolute;inset:0;border-radius:6px;background:linear-gradient(to top right,#f4eee0 49.6%,rgba(0,0,0,.08) 50%,transparent 50.6%) left/50.2% 100% no-repeat,linear-gradient(to top left,#f1ead9 49.6%,rgba(0,0,0,.08) 50%,transparent 50.6%) right/50.2% 100% no-repeat}
.env .f:after{content:"";position:absolute;left:0;right:0;bottom:0;height:52%;background:linear-gradient(180deg,#f7f2e6,#ece4d1);clip-path:polygon(0 100%,50% 0,100% 100%)}
.env .fl{position:absolute;left:0;right:0;top:0;height:58%;background:linear-gradient(180deg,#fdfaf3,#eee6d4);clip-path:polygon(0 0,100% 0,50% 100%);filter:drop-shadow(0 3px 3px rgba(0,0,0,.14))}
.env .s{position:absolute;left:50%;top:58%;transform:translate(-50%,-50%)}
h1{font-family:'Cormorant Garamond',serif;font-weight:500;font-size:118px;line-height:.95;letter-spacing:-.01em;white-space:nowrap}
h1 em{color:#ecd49a}
.from{font-family:'Cormorant Garamond',serif;font-style:italic;font-size:34px;color:rgba(255,255,255,.88);margin-top:18px}
.side{position:absolute;top:50%;width:150px;height:1px;background:linear-gradient(90deg,transparent,#c9a25a)}
.d{position:absolute;border-radius:50%;background:#ecd49a}
</style></head><body><div class="frame"></div>
${Array.from({length:60},(_,i)=>{const r=(n)=>Math.abs((Math.sin((i+1)*n)*10000)%1);return `<i class="d" style="left:${r(12.9)*1200}px;top:${r(78.2)*630}px;width:${2+r(3.3)*4}px;height:${2+r(3.3)*4}px;opacity:${.1+r(5.7)*.35}"></i>`}).join('')}
<div class="side" style="left:80px"></div><div class="side" style="right:80px;transform:scaleX(-1)"></div>
<div class="c"><img class="logo" src="${logo}"><div class="env"><div class="b"></div><div class="f"></div><div class="fl"></div><div class="s">${seal(96,36)}</div></div><h1>Felices <em>fiestas</em></h1><div class="from">De parte de Ignacio Magni y equipo</div></div></body></html>`;
const fav = (n) => `<!doctype html><html><head><meta charset="utf-8">${fonts}<style>*{margin:0}body{width:${n}px;height:${n}px;background:transparent;display:grid;place-items:center}
.bg{width:${n}px;height:${n}px;border-radius:${n*.22}px;background:radial-gradient(circle at 30% 20%,#1b3156,#0a1220 75%);display:grid;place-items:center}</style></head><body><div class="bg">${seal(n*.74, n*.3)}</div></body></html>`;
(async () => { const b = await chromium.launch();
  let p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(og, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, 'og-regalo-v2.jpg'), type: 'jpeg', quality: 88 });
  for (const [n, name] of [[512, 'favicon.png'], [180, 'apple-touch-icon.png'], [48, 'favicon-48.png']]) {
    p = await b.newPage({ viewport: { width: 512, height: 512 }, deviceScaleFactor: 1 });
    await p.setViewportSize({ width: 512, height: 512 }); await p.setContent(fav(512), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
    const buf = await p.screenshot({ omitBackground: true, clip: { x: 0, y: 0, width: 512, height: 512 } });
    fs.writeFileSync(path.join(__dirname, name + '.tmp.png'), buf);
  }
  await b.close(); })();
