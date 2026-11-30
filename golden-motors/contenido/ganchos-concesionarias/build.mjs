// Uso: node build.mjs <carpeta-fuentes> <carpeta-salida>
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const FONTS = path.resolve(process.argv[2]);
const OUT = path.resolve(process.argv[3]);
const F = (pkg, file) => 'file://' + path.join(FONTS, 'node_modules/@fontsource', pkg, 'files', file);

const INK = '#14110F';
const PAPER = '#F4F1EA';
const ACCENT = '#E8590C';
const FOOT = 'Ganchos para concesionarias';

const cats = [
  { n: 1, title: 'Ganchos de curiosidad', range: '1-8', tag: 'ÚSALO PARA CRECER', hooks: [
    'Lo que nadie te cuenta antes de comprar un [usado / 0 km].',
    'La pregunta incómoda que tenés que hacerle a cualquier vendedor de autos.',
    'Si hoy tuviera que comprarme un auto, miraría esto primero.',
    'Parece un detalle menor… hasta que ves [el kilometraje / el historial de services].',
    'Esta revisión de 2 minutos cambia cómo mirás cualquier auto.',
    'Apuesto a que estás mirando [la publicación del auto] al revés.',
    'Lo que ojalá supiera cuando compré mi primer auto.',
    'Si te llevás una sola cosa de esta recorrida, que sea esto.' ] },
  { n: 2, title: 'Ganchos de miedo', range: '9-16', tag: 'ÚSALO PARA CONVERTIR', hooks: [
    'Si no revisás [esto] antes de comprar, podés terminar pagando de más.',
    'Dos errores que arruinan la compra de un usado.',
    'Nunca compres un auto sin pedir [el historial de services]… a menos que [condición].',
    'Esta señal de alerta te dice que un usado conviene dejarlo pasar.',
    'Esto te está costando plata ahora mismo: [seguir con un auto que está en el taller].',
    'Seguí postergando el cambio de auto y dentro de un año vas a estar igual, con más arreglos.',
    'El auto barato de hoy puede salirte caro en arreglos mañana.',
    'Estás a una mala compra de un gasto grande, y no lo ves.' ] },
  { n: 3, title: 'Ganchos de confianza', range: '17-24', tag: 'ÚSALO PARA CONVERTIR', hooks: [
    'Este [modelo] tiene [km] y [services al día]. Mirá cómo está por dentro.',
    'Te muestro todo del auto: lo bueno y lo que tenés que saber.',
    'Así revisamos cada auto antes de ponerlo en el salón.*',
    'Entrega de [modelo] hoy: así sale de [concesionaria].',
    '[Nombre del cliente] se llevó su [modelo] hoy. Esto fue lo que más le importó.*',
    'Pedime lo que quieras ver de este auto y te lo muestro en cámara.',
    '[X] años vendiendo autos en [ciudad]: esto es lo que más nos preguntan.',
    'Este es el auto, esta es la dirección y esta es la forma de coordinar una visita.' ],
    note: '* Solo si es cierto en esa concesionaria.' },
  { n: 4, title: 'Ganchos de empatía', range: '25-32', tag: 'ÚSALO PARA CONECTAR', hooks: [
    'Si odiás ir de concesionaria en concesionaria, mirá esto.',
    'Busqué por todos lados un [tipo de auto] hasta que apareció este.',
    'Si buscás [tipo de auto] en [ciudad], esto te ahorra tiempo.',
    'A mí también me daba miedo comprar un usado sin saber en quién confiar.',
    'Sé exactamente cómo se siente mandar mensajes por un auto y que nadie te conteste.',
    'Esto es para vos si estás por resignarte y comprar el primero que encuentres.',
    'Nadie te explicó cómo se compra un auto sin estrés. Te lo explico acá.',
    'Mirá esto si estás cansado de [autos que no son como en las fotos].' ] },
  { n: 5, title: 'Ganchos de sorpresa', range: '33-40', tag: 'ÚSALO PARA CRECER', hooks: [
    'El truco más subestimado para [comprar un usado].',
    'Nadie habla de [el kilometraje real], pero explica [la diferencia de precio].',
    'Casi todos miran [el color]. Fijate en [el estado del motor].',
    'Este [modelo] tiene [equipamiento] y muchos ni se dan cuenta.',
    'Cambiamos una sola cosa en la publicación del auto y llegaron más consultas.*',
    'Lo más simple, mostrar el auto completo en video, fue lo que mejor funcionó.',
    'No vas a creer cuánto cambia [una buena foto de portada] en [una publicación de auto].',
    'Esto va a cambiar cómo mirás [un usado que parece igual a otro].' ],
    note: '* Solo si pasó de verdad.' },
  { n: 6, title: 'Ganchos de polémica', range: '41-48', tag: 'ÚSALO PARA CONECTAR', hooks: [
    '"Un 0 km siempre conviene más" está mal. Acá va el porqué.',
    '[Comprar por el precio más bajo] no sirve… a menos que [condición].',
    'Dejá de [comparar solo precios]. En serio.',
    'Lo que te enseñaron sobre [comprar un auto usado] ya caducó.',
    'Esto le va a molestar a más de un vendedor, pero hay que decirlo.',
    'La verdad sobre [los usados baratos] que casi nadie del rubro cuenta.',
    '"[Comprá el más barato]" es el peor consejo para [elegir un auto].',
    'Dejamos de [competir solo por precio] y [mostramos cada auto completo]. Esto pasó.' ] },
];

const TOTAL = 2 + cats.length + 1; // portada + cómo usarlos + 6 categorías + cuidados

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
// [campo] queda resaltado
const hl = (s) => esc(s).replace(/\[([^\]]+)\]/g, '<span class="ph">$1</span>');

const css = `
@font-face{font-family:'Anton';font-weight:400;src:url('${F('anton', 'anton-latin-400-normal.woff2')}') format('woff2');}
@font-face{font-family:'Inter';font-weight:500;src:url('${F('inter', 'inter-latin-500-normal.woff2')}') format('woff2');}
@font-face{font-family:'Inter';font-weight:600;src:url('${F('inter', 'inter-latin-600-normal.woff2')}') format('woff2');}
@font-face{font-family:'Inter';font-weight:700;src:url('${F('inter', 'inter-latin-700-normal.woff2')}') format('woff2');}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:'Inter',sans-serif;background:${PAPER};color:${INK};position:relative}
.slide{position:absolute;inset:0;padding:96px 90px 0 90px}
.top{display:flex;justify-content:space-between;align-items:center;font-size:32px;font-weight:600;color:#6B645B;letter-spacing:.02em}
.tag{background:${INK};color:#fff;font-size:32px;font-weight:700;padding:12px 24px;border-radius:999px;letter-spacing:.03em}
h1{font-family:'Anton',sans-serif;font-weight:400;font-size:94px;line-height:1.04;text-transform:uppercase;margin-top:36px;white-space:nowrap}
.bar{height:12px;width:300px;background:${ACCENT};margin:22px 0 30px 0;border-radius:6px}
ol{list-style:none}
li{display:flex;gap:26px;align-items:flex-start;margin-bottom:18px}
.num{font-weight:700;color:${ACCENT};font-size:34px;min-width:58px;line-height:1.26}
.txt{font-weight:500;font-size:var(--fs,35px);line-height:1.26}
.ph{background:#FFE3D1;color:#9A3A07;padding:0 8px;border-radius:8px;font-weight:600}
.note{position:absolute;left:90px;right:90px;bottom:112px;font-size:32px;color:#6B645B;font-weight:500}
.foot{position:absolute;left:90px;right:90px;bottom:48px;display:flex;justify-content:space-between;font-size:32px;font-weight:600;color:#6B645B}
/* portada */
.dark{background:${INK};color:#fff}
.dark .top,.dark .foot{color:#B9B2A8}
.cover h1{font-size:158px;line-height:1;margin-top:150px;color:#fff}
.cover h1 em{font-style:normal;color:${ACCENT}}
.cover p{font-size:46px;line-height:1.3;font-weight:500;margin-top:44px;color:#E8E2D8;max-width:780px}
.swipe{position:absolute;left:120px;bottom:120px;font-size:38px;font-weight:700;color:${ACCENT}}
.cover{padding-left:120px;padding-right:120px}
.cover .foot{left:120px;right:120px}
`;

function shell(inner, dark = false) {
  return `<!doctype html><html lang="es"><head><meta charset="utf-8"><style>${css}</style></head><body class="${dark ? 'dark' : ''}">${inner}</body></html>`;
}
const foot = (i) => `<div class="foot"><span>${FOOT}</span><span>${i}/${TOTAL}</span></div>`;

const slides = [];

// 1 portada
slides.push(shell(`
<div class="slide cover">
  <div class="top"><span>PARA VENDER AUTOS</span></div>
  <h1><em>48</em><br>ganchos<br>para vender<br>autos</h1>
  <p>Listos para copiar. Adaptados a concesionarias.</p>
  <div class="swipe">DESLIZÁ →</div>
  ${foot(1)}
</div>`, true));

// 2 cómo usarlos
slides.push(shell(`
<div class="slide">
  <div class="top"><span>EMPEZÁ ACÁ</span></div>
  <h1>Cómo usarlos</h1><div class="bar"></div>
  <ol>
    <li><span class="num">01</span><span class="txt" style="--fs:42px">Elegí el gancho según el objetivo: <b>crecer</b>, <b>convertir</b> o <b>conectar</b>.</span></li>
    <li style="margin-top:34px"><span class="num">02</span><span class="txt" style="--fs:42px">Reemplazá los <span class="ph">[campos]</span> por los datos reales del auto.</span></li>
    <li style="margin-top:34px"><span class="num">03</span><span class="txt" style="--fs:42px">Decilo en los primeros segundos del video, con el auto en cámara.</span></li>
  </ol>
  ${foot(2)}
</div>`));

// 3-8 categorías
cats.forEach((c, k) => {
  const idx = 3 + k;
  const start = (k * 8) + 1;
  const items = c.hooks.map((h, j) => {
    const n = String(start + j).padStart(2, '0');
    return `<li><span class="num">${n}</span><span class="txt">${hl(h)}</span></li>`;
  }).join('');
  slides.push(shell(`
<div class="slide">
  <div class="top"><span>${String(c.n).padStart(2, '0')} / 06 · GANCHOS ${c.range}</span><span class="tag">${c.tag}</span></div>
  <h1>${esc(c.title)}</h1><div class="bar"></div>
  <ol id="list">${items}</ol>
  ${c.note ? `<div class="note">${esc(c.note)}</div>` : ''}
  ${foot(idx)}
</div>`));
});

// 9 cuidados
slides.push(shell(`
<div class="slide">
  <div class="top"><span>ANTES DE USARLOS</span></div>
  <h1 style="white-space:normal">Usalos con cuidado</h1><div class="bar"></div>
  <ol>
    <li><span class="num">01</span><span class="txt" style="--fs:38px"><b>Precios, cuotas o financiación:</b> solo con datos confirmados. Si hay financiación, Meta pide una categoría especial de anuncios.</span></li>
    <li style="margin-top:20px"><span class="num">02</span><span class="txt" style="--fs:38px"><b>Los que llevan *</b> se usan solo si son ciertos en esa concesionaria.</span></li>
    <li style="margin-top:20px"><span class="num">03</span><span class="txt" style="--fs:38px"><b>Miedo y polémica:</b> que el motivo sea real y se pueda mostrar en el video.</span></li>
    <li style="margin-top:20px"><span class="num">04</span><span class="txt" style="--fs:38px"><b>Polémica:</b> probala primero en orgánico, antes de ponerle plata.</span></li>
  </ol>
  ${foot(9)}
</div>`));

fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
let i = 0;
for (const html of slides) {
  i++;
  const file = path.join(OUT, `slide-${String(i).padStart(2, '0')}.html`);
  fs.writeFileSync(file, html);
  await page.goto('file://' + file);
  await page.evaluate(() => document.fonts.ready);
  // ajustar el tamaño si la lista se pasa del espacio disponible
  const fit = await page.evaluate(() => {
    const list = document.getElementById('list');
    if (!list) return null;
    const note = document.querySelector('.note');
    const limit = (note ? note.getBoundingClientRect().top : document.querySelector('.foot').getBoundingClientRect().top) - 14;
    let fs = 35;
    const txt = [...document.querySelectorAll('.txt')];
    while (list.getBoundingClientRect().bottom > limit && fs > 32) {
      fs -= 0.5;
      txt.forEach((t) => t.style.setProperty('--fs', fs + 'px'));
    }
    return { fs, over: list.getBoundingClientRect().bottom > limit };
  });
  if (fit) console.log(`slide ${i}: fuente ${fit.fs}px${fit.over ? '  ← SE PASA' : ''}`);
  await page.screenshot({ path: path.join(OUT, `ganchos-${String(i).padStart(2, '0')}.png`) });
}
await browser.close();
console.log('listo', i, 'tarjetas');
