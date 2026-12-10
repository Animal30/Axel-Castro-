// Nate static ads (same format as the LWL set): 2 carousels x 6 cards + 1 portrait. Run: node build.js
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const OUT=path.join(__dirname,'out');fs.mkdirSync(OUT,{recursive:true});
const O='#FF7A1A';
const C={dark:'#0b0b0b',cream:'#f4efe7',brown:'#1a120c',orange:O};
const logo=(bg)=>`<div class="logo ${bg==='cream'||bg==='orange'?'dk':''}"><b>NATE</b> VELAZQUEZ <i>·</i> NUTRITION COACH</div>`;
const ck=`<svg viewBox="0 0 24 24" width="30" height="30"><rect rx="6" width="24" height="24" fill="#3a2a1e"/><path d="M6 12.5l4 4 8-9" stroke="${O}" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const hl=(s)=>s.replace(/\[(.+?)\]/g,'<em>$1</em>');
function card(c){
 const bg=c.bg;let inner='';
 if(c.type==='hero') inner=`<div class="mid"><div class="eye">${c.eye}</div><h1>${hl(c.h)}</h1><div class="bar"></div><p>${c.p}</p></div>`;
 if(c.type==='q') inner=`<div class="mid"><div class="qm">${c.icon||'?'}</div><h1>${hl(c.h)}</h1><p>${c.p}</p></div>`;
 if(c.type==='list') inner=`<div class="mid"><h2>${hl(c.h)}</h2><div class="list">${c.items.map(i=>`<div class="it">${ck}<span>${i}</span></div>`).join('')}</div></div>`;
 if(c.type==='big') inner=`<div class="mid"><div class="bar top"></div><h1 class="xl">${hl(c.h)}</h1></div>`;
 if(c.type==='body') inner=`<div class="mid"><h1>${hl(c.h)}</h1><div class="bar"></div><p class="dk">${c.p}</p></div>`;
 if(c.type==='myth') inner=`<div class="mid"><div class="tag">${c.tag}</div><h1 class="m">${hl(c.h)}</h1><div class="fact"><span>FACT</span>${c.p}</div></div>`;
 if(c.type==='cta') inner=`<div class="mid c"><h1>${hl(c.h)}</h1><p>${c.p}</p><div class="btn">${c.btn} →</div><div class="handle">@_natevelazquez</div></div>`;
 return `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body class="${bg}">${logo(bg)}${inner}</body></html>`;
}
const CSS=`*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1350px;font-family:Inter,sans-serif;position:relative;overflow:hidden}
.dark{background:${C.dark};color:#fff}.cream{background:${C.cream};color:#141414}.brown{background:${C.brown};color:#fff}.orange{background:${O};color:#141414}
.logo{position:absolute;top:70px;left:80px;font-size:22px;letter-spacing:.14em;color:#d8d8d8;font-weight:500}.logo b{color:${O};font-weight:800}.logo i{font-style:normal;color:#777;margin:0 6px}
.logo.dk{color:#3a3a3a}.orange .logo b{color:#141414}
.mid{position:absolute;left:80px;right:80px;top:50%;transform:translateY(-50%)}.mid.c{text-align:center}.mid.c p{margin-top:34px}
.eye{font-size:24px;font-weight:700;letter-spacing:.16em;color:#bdbdbd;margin-bottom:26px}
h1{font-size:104px;line-height:1.02;font-weight:900;letter-spacing:-.025em}h1.xl{font-size:118px}h1.m{font-size:88px}
h2{font-size:80px;font-weight:900;letter-spacing:-.02em;margin-bottom:40px}
em{font-style:normal;color:${O}}.cream em{color:#d4610c}.orange em{color:#fff}
.bar{width:90px;height:9px;border-radius:5px;background:#555;margin:44px 0 40px}.bar.top{margin:0 0 50px}.cream .bar{background:#2b2b2b}
p{font-size:40px;line-height:1.45;color:#bdbdbd}.cream p{color:#6a645c}p.dk{color:#3d3d3d}.orange p{color:#2a1608}
.qm{width:104px;height:104px;border-radius:50%;background:#2b2b2b;color:#fff;font-size:58px;font-weight:800;display:flex;align-items:center;justify-content:center;margin-bottom:50px}
.cream h1{margin-bottom:46px}
.list{display:flex;flex-direction:column;gap:18px}.it{display:flex;align-items:center;gap:26px;background:rgba(255,255,255,.07);border-radius:16px;padding:26px 30px;font-size:36px;font-weight:600}
.tag{display:inline-block;font-size:26px;font-weight:800;letter-spacing:.12em;color:${O};border:3px solid ${O};border-radius:40px;padding:10px 26px;margin-bottom:40px}
.fact{margin-top:56px;font-size:40px;line-height:1.45;color:#e6e6e6;border-left:8px solid ${O};padding-left:34px}.fact span{display:block;font-size:24px;font-weight:800;letter-spacing:.16em;color:${O};margin-bottom:10px}
.btn{display:inline-block;margin-top:56px;background:#141414;color:#fff;font-size:40px;font-weight:700;padding:30px 60px;border-radius:60px}
.handle{margin-top:36px;font-size:32px;font-weight:700;color:#141414}`;

const SETS={
 'coaching':[
  {type:'hero',bg:'dark',eye:'1:1 NUTRITION COACHING',h:'What Does a [Nutrition Coach] Actually Do?',p:'Short answer: builds a plan around your real life, then checks in every week. Swipe for the rest.'},
  {type:'q',bg:'cream',h:'Another diet. Same result, [right?]',p:"That's what everyone expects. Here's what's actually different."},
  {type:'list',bg:'brown',h:'Included in [Coaching]',items:['A plan built around food you eat now','Calorie and protein targets for your goal','Weekly check-ins, reviewed by Nate','Changes when your week gets busy','Messaging support between check-ins','A plan for weekends and eating out']},
  {type:'big',bg:'dark',h:'The plan is the easy part. [The follow-up] is what works.'},
  {type:'body',bg:'cream',h:'And You Keep [the Food You Love]',p:"Nothing is banned. We set portions and protein around what you already eat, so the plan holds up on a busy Tuesday and at a birthday dinner."},
  {type:'cta',bg:'orange',h:'Ask Nate Anything About [Coaching]',p:'3 quick questions. A call within 24 hours.',btn:'Apply Now'},
 ],
 'myths':[
  {type:'hero',bg:'dark',eye:'MYTH VS FACT',h:'3 Things People Get [Wrong] About Losing Fat',p:"Most diets fail for the same 3 reasons. None of them is willpower."},
  {type:'myth',bg:'dark',tag:'MYTH 1',h:'You have to cut out the [foods you love].',p:'Banned foods are the ones you end up bingeing. A plan that includes them is the one you keep.'},
  {type:'myth',bg:'brown',tag:'MYTH 2',h:'You just need more [willpower].',p:"The people who keep the weight off built a system that doesn't need willpower at all."},
  {type:'myth',bg:'dark',tag:'MYTH 3',h:'Messed up? [Start over] on Monday.',p:"One off day doesn't erase a good week. You adjust and keep going."},
  {type:'list',bg:'brown',h:'What [Actually] Works',items:['A plan built around your real week','Someone checking in every week','Small changes, not restarts','Food you like, in the right amounts']},
  {type:'cta',bg:'orange',h:'Want a Plan You Can [Actually Keep?]',p:'Tap Apply Now. 3 quick questions. Nate calls you within 24 hours.',btn:'Apply Now'},
 ]};
const PORTRAIT=`<!doctype html><html><head><meta charset="utf-8"><style>${CSS}
.ph{position:absolute;inset:0 0 auto 0;height:820px;background:url(file://${__dirname}/nate.jpg) center 12%/cover}
.ph:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,11,11,0) 35%,rgba(11,11,11,.55) 70%,${C.dark} 100%)}
.pill{white-space:nowrap;position:absolute;top:34px;left:50%;transform:translateX(-50%);background:#0b0b0b;color:#fff;font-size:19px;letter-spacing:.12em;padding:11px 22px;border-radius:10px;font-weight:600}.pill b{color:${O}}
.bot{position:absolute;left:70px;right:70px;top:800px;text-align:center}.bot h1{font-size:84px}.bot p{font-size:34px;margin-top:26px;color:#cfcfcf}
.bot .btn{background:${O};color:#141414;font-size:36px;padding:26px 54px;margin-top:44px}.fine{position:absolute;bottom:46px;width:100%;text-align:center;font-size:22px;color:#777}
</style></head><body class="dark"><div class="ph"></div><div class="pill"><b>NATE</b> VELAZQUEZ · NUTRITION COACH</div>
<div class="bot"><h1>A Real Coach. <em>A Plan You'll Keep.</em></h1><p>Work with Nate directly. Built around the food you already eat, with a check-in every week.</p><div class="btn">Apply Now →</div></div>
<div class="fine">1:1 online coaching · Results vary by person</div></body></html>`;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
 for(const [k,cards] of Object.entries(SETS)) for(let i=0;i<cards.length;i++){const f=path.join(OUT,`_${k}.html`);fs.writeFileSync(f,card(cards[i]));await pg.goto('file://'+f);await pg.waitForTimeout(150);await pg.screenshot({path:path.join(OUT,`${k}-0${i+1}.png`)});fs.unlinkSync(f)}
 const f=path.join(OUT,'_p.html');fs.writeFileSync(f,PORTRAIT);await pg.goto('file://'+f);await pg.waitForTimeout(400);await pg.screenshot({path:path.join(OUT,'portrait-real-coach.png')});fs.unlinkSync(f);
 await b.close();console.log(fs.readdirSync(OUT).join(' '))})();
