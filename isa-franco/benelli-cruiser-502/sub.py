# Subtitulos estilo Exotic/Cygnus (Barlow Bold 84, mayusculas, palabra activa en rojo) sobre video ya editado. Sin "Una belleza" final.
import json,re,subprocess
J=json.load(open('tx.json')); ws=[w for w in J['words'] if w.get('type')=='word' and w['start']<30.5]
L=[(re.sub(r'[,.¿?¡!:;"…]+','',w['text']).strip(),w['start'],w['end']) for w in ws]
PB=[bool(re.search(r'[,.?!]$',w['text'])) for w in ws]
fix={'buscas':'buscás'}
subs=[];i=0
while i<len(L):
    s=[x[0].lower() for x in L[i:i+4]]
    if s[:1]==['quinientos']: subs.append(('500 centímetros cúbicos',L[i][1],L[i+2][2],PB[i+2]));i+=3;continue
    if s[:3]==['siete','mil','doscientos']: subs.append(('7.200 kilómetros',L[i][1],L[i+3][2],PB[i+3]));i+=4;continue
    t=fix.get(L[i][0].lower(),L[i][0]); subs.append((t,L[i][1],L[i][2],PB[i]));i+=1
groups=[];g=[]
for w in subs:
    if g and (g[-1][3] or len(g)>=3 or w[1]-g[-1][2]>0.35 or len(' '.join(x[0] for x in g+[w]))>21 or (len(w[0])>12 and ' ' in w[0]) or w[0].lower() in ('tan',)):
        carry=[]
        if g[-1][3]: pass
        elif len(g)>2 and g[-2][0].lower()=='y': carry=g[-2:]; g=g[:-2]
        elif len(g)>1 and g[-1][0].lower()=='y': carry=[g.pop()]
        groups.append(g);g=carry
    g.append(w)
if g: groups.append(g)
def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,Barlow,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,1,0,1,6,2,2,60,60,700,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
ev=''
for gi,g in enumerate(groups):
    nxt=groups[gi+1][0][1] if gi+1<len(groups) else 1e9
    for i,w in enumerate(g):
        en=g[i+1][1] if i+1<len(g) else min(w[2]+0.25,nxt-0.02)
        txt=' '.join((f"{{\\c&H463BFB&}}{x[0].upper()}{{\\c&HFFFFFF&}}" if j==i else x[0].upper()) for j,x in enumerate(g))
        ev+=f"Dialogue: 0,{ts(w[1])},{ts(en)},S,,0,0,0,,{txt}\n"
open('s.ass','w').write(hdr+ev)
print(' | '.join(' '.join(x[0] for x in g) for g in groups))
subprocess.run(['ffmpeg','-v','error','-y','-i','raw.mp4','-vf','ass=s.ass','-c:v','libx264','-crf','20','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart','out.mp4'],check=True)
