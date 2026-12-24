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
background:radial-gradient(110% 120% at 30% 0%,#1b3156 0%,#0c1627 48%,#0a1220 100%)}
.frame{position:absolute;inset:22px;border:1px solid rgba(201,162,90,.38)}
.frame:before,.frame:after{content:"";position:absolute;width:30px;height:30px;border:1.5px solid #c9a25a}
.frame:before{left:-1px;top:-1px;border-right:0;border-bottom:0}.frame:after{right:-1px;bottom:-1px;border-left:0;border-top:0}
.l{position:absolute;left:84px;top:0;bottom:0;width:600px;display:flex;flex-direction:column;justify-content:center}
.logo{width:150px;margin-bottom:46px}
.k{font-size:17px;letter-spacing:.34em;text-transform:uppercase;color:#ecd49a;font-weight:500}
h1{font-family:'Cormorant Garamond',serif;font-weight:400;font-size:112px;line-height:1;margin-top:18px;letter-spacing:-.01em}
h1 em{color:#ecd49a}
.rule{width:90px;height:1px;background:linear-gradient(90deg,#c9a25a,transparent);margin:30px 0}
.from{font-family:'Cormorant Garamond',serif;font-style:italic;font-size:31px;color:rgba(255,255,255,.82)}
.env{position:absolute;right:92px;top:170px;width:420px;height:280px;filter:drop-shadow(0 34px 44px rgba(0,0,0,.55));transform:rotate(-5deg)}
.env .b{position:absolute;inset:0;border-radius:7px;background:linear-gradient(160deg,#fbf8f0,#e9e1ce)}
.env .f{position:absolute;inset:0;border-radius:7px;background:linear-gradient(to top right,#f4eee0 49.6%,rgba(0,0,0,.08) 50%,transparent 50.6%) left/50.2% 100% no-repeat,linear-gradient(to top left,#f1ead9 49.6%,rgba(0,0,0,.08) 50%,transparent 50.6%) right/50.2% 100% no-repeat}
.env .f:after{content:"";position:absolute;left:0;right:0;bottom:0;height:52%;background:linear-gradient(180deg,#f7f2e6,#ece4d1);clip-path:polygon(0 100%,50% 0,100% 100%)}
.env .fl{position:absolute;left:0;right:0;top:0;height:58%;background:linear-gradient(180deg,#fdfaf3,#eee6d4);clip-path:polygon(0 0,100% 0,50% 100%);filter:drop-shadow(0 3px 3px rgba(0,0,0,.14))}
.env .s{position:absolute;left:50%;top:58%;transform:translate(-50%,-50%)}
.d{position:absolute;border-radius:50%;background:#ecd49a}
</style></head><body><div class="frame"></div>
${Array.from({length:46},(_,i)=>{const r=(n)=>(Math.sin((i+1)*n)*10000)%1;const a=Math.abs;return `<i class="d" style="left:${a(r(12.9))*1200}px;top:${a(r(78.2))*630}px;width:${2+a(r(3.3))*4}px;height:${2+a(r(3.3))*4}px;opacity:${.12+a(r(5.7))*.4}"></i>`}).join('')}
<div class="l"><img class="logo" src="${logo}"><div class="k">Un mensaje para usted</div><h1>Felices <em>fiestas</em></h1><div class="rule"></div><div class="from">De parte de Ignacio Magni y equipo</div></div>
<div class="env"><div class="b"></div><div class="f"></div><div class="fl"></div><div class="s">${seal(112,42)}</div></div></body></html>`;
const fav = (n) => `<!doctype html><html><head><meta charset="utf-8">${fonts}<style>*{margin:0}body{width:${n}px;height:${n}px;background:transparent;display:grid;place-items:center}
.bg{width:${n}px;height:${n}px;border-radius:${n*.22}px;background:radial-gradient(circle at 30% 20%,#1b3156,#0a1220 75%);display:grid;place-items:center}</style></head><body><div class="bg">${seal(n*.74, n*.3)}</div></body></html>`;
(async () => { const b = await chromium.launch();
  let p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(og, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, 'og-regalo.jpg'), type: 'jpeg', quality: 88 });
  for (const [n, name] of [[512, 'favicon.png'], [180, 'apple-touch-icon.png'], [48, 'favicon-48.png']]) {
    p = await b.newPage({ viewport: { width: 512, height: 512 }, deviceScaleFactor: 1 });
    await p.setViewportSize({ width: 512, height: 512 }); await p.setContent(fav(512), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
    const buf = await p.screenshot({ omitBackground: true, clip: { x: 0, y: 0, width: 512, height: 512 } });
    fs.writeFileSync(path.join(__dirname, name + '.tmp.png'), buf);
  }
  await b.close(); })();
