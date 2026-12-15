# Benelli Cruiser 502 - presentacion v7 (Nahuel 15-12 17:15): vuelve 'suspension' antes de 'monoshock' (solo se saca 'cuenta con'),
# y la toma del parabrisa va recortada siguiendo la moto para que quede centrada (antes se iba a la izquierda).
# v6 (Nahuel 15-12 16:45): musica de la presentacion de la Hilux SRV 4x4 2008 de CarMax = Eurythmics 'Sweet Dreams'
# (upload 72e8139d, desde 0 s como la Hilux y la Ranger 2014), bajita, y todavia mas baja alrededor del motor: se va antes y vuelve despacio.
# Niveles v6: MUSL -23, intro +4 dB, -1.5 dB desde 23 s -> musica ~-35 dBFS bajo la voz (la Hilux ~-37, v5 Masego ~-33).
# v5 (Nahuel 15-12 16:03): sin 'Ademas' antes de 'cuenta con un motor', sin 'cuenta con suspension' (arranca en 'monoshock'),
# portada = cuadro exacto de su captura (c09 frame 374 @60fps) con 'BENELLI CRUISER' arriba de su cabeza, musica nueva (MUS) BAJA y en SILENCIO
# mientras arranca y acelera la moto (solo motor y escape). Resto igual que v4 (pres4.py).
import json,subprocess,re,os,sys
sys.path.insert(0,'/home/user/ex/build')
import ex8
from PIL import Image
B='/home/user/bn'; tmp=B+'/t7'; os.makedirs(tmp,exist_ok=True); ex8.tmp=tmp
def src(k): return f'{B}/c{k}.mp4'
def txp(k): return f'{B}/tx/{k}.json'
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]);sys.exit(1)
VF="fps=30,hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.8:3:3:0,eq=contrast=1.04:saturation=1.05"
# (clip audio, a0, a1, silent, pic)  pic None = imagen nativa del mismo clip; (clip,start,speed) = b-roll
RUNS=[('11',6.30,8.30,True,None),               # llega en la moto, solo musica
      ('09',0.70,4.50,False,None),               # gancho
      ('09',4.50,7.65,'eng',None),               # arranca y acelera: sonido real de la moto (sin subtitulos)
      ('11',11.98,17.52,False,None),             # onda espectacular / supercomoda y muy potente (a camara)
      ('12',1.00,5.06,False,('03',3.0,0.80)),    # (sin 'Ademas', corte en el cierre de la k de 'cuenta') motor 502 cc, mucha traccion -> motor
      ('11',18.758,20.30,False,('06',0.0,0.85)), # 'suspension monoshock' (sin 'cuenta con': corte al empezar la s) -> basculante
      ('11',20.30,21.64,False,('04',0.0,0.85)),  # solo "doble freno de disco" (Nahuel: el doble disco es solo adelante) -> disco
      ('11',24.62,25.96,False,('11c',27.3,1.0)), # tiene parabrisas -> toma real del parabrisas, recortada y centrada en la moto
      ('11',26.16,28.62,False,('01',0.8,0.85)),  # refrigeracion por agua -> frente con radiador
      ('13',0.10,9.05,False,None)]               # CTA
GAIN={'09':-1.5,'11':-1.0,'12':-0.6,'13':-1.6}   # todos a -16 LUFS (medido), mismo microfono
AF={'12':'highpass=f=120,highshelf=f=3500:g=3'}
COVER=0.5; END=2.4
# parabrisa (11 desde 27.3): la camara gira y la moto se va de 47% a 37% del ancho. Recorte 1588x2824 del 4K (zoom 1.36) cuya x sigue el faro
# (seguido cuadro a cuadro con plantilla, suavizado): (segundos desde 27.3, x del recorte en px del 4K)
PARA_KNOTS=[(0.0,224),(0.1,226),(0.2,226),(0.3,214),(0.4,192),(0.5,170),(0.6,143),(0.7,109),(0.8,76),(0.9,44),(1.0,34),(1.1,22),(1.2,7),(1.3,6)]
def para_x():
    K=PARA_KNOTS; ex=str(K[-1][1])
    for (t0,x0),(t1,x1) in reversed(list(zip(K[:-1],K[1:]))):
        ex=f"if(lt(t,{t1}),{x0}+(t-{t0})*{(x1-x0)/(t1-t0):.2f},{ex})"
    return ex
def build(out):
    parts=[];aud=[]
    for i,(k,a0,a1,sil,pic) in enumerate(RUNS):
        d=a1-a0; f=f'{tmp}/c{i}.mp4'
        if os.environ.get('REUSE') and os.path.exists(f): pass
        elif pic is None:
            sh(f'ffmpeg -v error -y -ss {a0} -i {src(k)} -t {d:.3f} -vf "scale=1080:1920:flags=lanczos,{VF}" -an -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}')
        else:
            bk,bs,sp=pic
            if bk.endswith('c'):
                sh(f'ffmpeg -v error -y -ss {bs} -i {src(bk[:-1])} -t {d:.3f} -vf "crop=w=1588:h=2824:x=\'{para_x()}\':y=77,scale=1080:1920:flags=lanczos,{VF}" -an -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}')
            elif bk.endswith('n'):
                sh(f'ffmpeg -v error -y -ss {bs} -i {src(bk[:-1])} -t {d:.3f} -vf "scale=1080:1920:flags=lanczos,{VF}" -an -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}')
            else:
                sh(f'ffmpeg -v error -y -ss {bs} -i {src(bk)} -t {d*sp+0.05:.3f} -vf "setpts=PTS/{sp},{ex8.broll_vf(d)}" -an -t {d:.3f} -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}')
        parts.append(f)
        fa=f'{tmp}/a{i}.wav'
        if sil=='eng': sh(f'ffmpeg -v error -y -ss {a0} -i {src(k)} -t {d:.3f} -vn -af "highpass=f=30,volume=-0.5dB,afade=t=in:d=0.015,afade=t=out:st={d-0.12:.3f}:d=0.12" -ar 48000 -ac 1 {fa}')
        elif sil: sh(f'ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=mono -t {d:.3f} {fa}')
        else: sh(f'ffmpeg -v error -y -ss {a0} -i {src(k)} -t {d:.3f} -vn -af "{AF.get(k,'highpass=f=90')},volume={GAIN[k]}dB,afade=t=in:d={0.025 if (k,a0)==('11',18.758) else 0.015},afade=t=out:st={d-0.04:.3f}:d=0.04" -ar 48000 -ac 1 {fa}')
        aud.append(fa)
    runoff=[];o=COVER
    for r in RUNS: runoff.append(o); o+=r[2]-r[1]
    total=o+END
    Image.open(os.environ.get('COVERPNG',B+'/cov5/portada-v5.png')).convert('RGB').save(f'{tmp}/cover.png')
    sh(f'ffmpeg -v error -y -loop 1 -framerate 30 -t {COVER} -i {tmp}/cover.png -c:v libx264 -crf 12 -pix_fmt yuv420p {tmp}/cover.mp4')
    ex8.endcard(f'{tmp}/end.mp4')
    open(f'{tmp}/v.txt','w').write(''.join(f"file '{p}'\n" for p in [f'{tmp}/cover.mp4']+parts+[f'{tmp}/end.mp4']))
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/v.txt -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {tmp}/vid.mp4')
    open(f'{tmp}/a.txt','w').write(''.join(f"file '{p}'\n" for p in aud))
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/a.txt -c copy {tmp}/voice_raw.wav')
    sh(f'ffmpeg -v error -y -i {tmp}/voice_raw.wav -af "loudnorm=I=-14:TP=-1.5:LRA=9,adelay={int(COVER*1000)}:all=1,apad=whole_dur={total:.2f}" {tmp}/voice.wav')
    # musica: MUS (archivo) desde MUS0, nivel MUSL LUFS (baja), muda del todo mientras arranca y acelera la moto
    # v5 final (Nahuel 16:32): la musica de la presentacion de la Ranger negra de CarMax (Masego 'Unhinged', upload 2e563d51, desde 31.04 s como la Ranger) bajita:
    # MUS=mus/unhinged.wav MUS0=31.04 MUSL=-20 INTRODB=0 SCR=3 SCA=20 -> musica ~-32 LUFS bajo la voz (-14)
    MUS=os.environ.get('MUS','/home/user/bn/mus/sweetdreams.wav'); MUS0=float(os.environ.get('MUS0','0')); MUSL=float(os.environ.get('MUSL','-23'))
    ei=[i for i,r in enumerate(RUNS) if r[3]=='eng'][0]; E0=runoff[ei]; E1=runoff[ei]+RUNS[ei][2]-RUNS[ei][1]
    # v6: la musica se va en EFO s antes de que arranque la moto, sigue muda EHOLD s despues del motor y vuelve en EFI s (curva suave al cuadrado)
    FO=float(os.environ.get('EFO','0.8')); HOLD=float(os.environ.get('EHOLD','0.4')); FI=float(os.environ.get('EFI','1.6'))
    A=E0-FO; D0=E1+HOLD; D=D0+FI
    env=f"if(lt(t,{A:.3f}),1,if(lt(t,{E0:.3f}),pow(({E0:.3f}-t)/{FO:.3f},2),if(lt(t,{D0:.3f}),0,if(lt(t,{D:.3f}),pow((t-{D0:.3f})/{FI:.3f},2),1))))"
    # intro (portada + llegada en la moto) sin voz: musica +4 dB, baja a su nivel justo antes del gancho
    H=runoff[1]; IG=10**(float(os.environ.get('INTRODB','4'))/20)
    env=f"if(lt(t,{H-0.3:.3f}),{IG:.4f},if(lt(t,{H:.3f}),{IG:.4f}-(t-{H-0.3:.3f})*{(IG-1)/0.3:.4f},1))*{env}"
    # v6: la segunda mitad de Sweet Dreams (desde 23 s) suena mas fuerte: LATEDB la empareja con el principio
    LG=10**(float(os.environ.get('LATEDB','-1.5'))/20); T23=23.0-MUS0
    env=f"if(lt(t,{T23-0.5:.3f}),1,if(lt(t,{T23+0.5:.3f}),1-(t-{T23-0.5:.3f})*{1-LG:.4f},{LG:.4f}))*{env}"
    sh(f'ffmpeg -v error -y -ss {MUS0} -i {MUS} -t {total:.2f} -af "loudnorm=I={MUSL}:TP=-3,afade=t=in:d=0.3,afade=t=out:st={total-1.4:.2f}:d=1.4,volume=eval=frame:volume=\'{env}\'" -ar 48000 -ac 2 {tmp}/bed.wav')
    print('musica baja desde',round(A,2),'muda',round(E0,2),'-',round(D0,2),'vuelve entera en',round(D,2))
    sh(f'ffmpeg -v error -y -i {tmp}/voice.wav -i {tmp}/bed.wav -filter_complex "[1:a][0:a]sidechaincompress=threshold=0.03:ratio={os.environ.get('SCR','3')}:attack={os.environ.get('SCA','20')}:release=350[b];[0:a][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]" -map "[a]" -ar 48000 -c:a aac -b:a 192k {tmp}/mix.m4a')
    subs=[]
    for ri,(k,a0,a1,sil,_) in enumerate(RUNS):
        if sil: continue
        J=json.load(open(txp(k)));ws=[x for x in J['words'] if x.get('type')=='word' and x['start']>=a0-0.05 and x['start']<a1-0.02]
        L=[(re.sub(r'[,.¿?¡!:;"…—\-]+','',x['text']).strip(),x['start']-a0+runoff[ri],x['end']-a0+runoff[ri],bool(re.search(r'[,.?!]$',x['text']))) for x in ws]
        if L: L[-1]=L[-1][:3]+(True,)
        i=0
        while i<len(L):
            s=[x[0].lower() for x in L[i:i+4]]
            if s[:3]==['quinientos','centímetros','cúbicos']: subs.append(('500 centímetros cúbicos',L[i][1],L[i+2][2],L[i+2][3]));i+=3;continue
            if s[:4]==['siete','mil','doscientos','kilómetros']: subs.append(('7.200 kilómetros',L[i][1],L[i+3][2],L[i+3][3]));i+=4;continue
            if s[:4]==['quinientos','dos','centímetros','cúbicos']: subs.append(('502 centímetros cúbicos',L[i][1],L[i+3][2],L[i+3][3]));i+=4;continue
            if s[:2]==['la','anda']: subs.append(('el',L[i][1],L[i][2],L[i][3])); subs.append(('andar',L[i+1][1],L[i+1][2],L[i+1][3])); i+=2; continue
            t={'parabrisas':'parabrisa'}.get(L[i][0].lower(),L[i][0]); subs.append((t,L[i][1],L[i][2],L[i][3]));i+=1
    groups=[];g=[]
    for w in subs:
        if g and (g[-1][3] or len(g)>=3 or w[1]-g[-1][2]>0.35 or (len(' '.join(x[0] for x in g+[w]))>21 and not (len(g)==1 and g[0][0].lower()=='de')) or w[0].lower()=='tan' or (' ' in w[0] and not (len(g)==1 and g[0][0].lower()=='de'))):
            carry=[]
            if g[-1][3]: pass
            elif len(g)>2 and g[-2][0].lower()=='y': carry=g[-2:]; g=g[:-2]
            elif len(g)>1 and g[-1][0].lower() in ('y','de','la','en','con','que','un','el','te','sus','su','por','cuando'): carry=[g.pop()]
            groups.append(g);g=carry
        g.append(w)
    if g: groups.append(g)
    def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
    hdr=open('/home/user/sub1/s.ass').read().split('[Events]')[0].replace(',700,1',',760,1')+"[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    ev=''
    for gi,g in enumerate(groups):
        nxt=groups[gi+1][0][1] if gi+1<len(groups) else 1e9
        for i,w in enumerate(g):
            en=g[i+1][1] if i+1<len(g) else min(w[2]+0.15,nxt-0.02)
            txt=' '.join((f"{{\\c&H463BFB&}}{x[0].upper()}{{\\c&HFFFFFF&}}" if j==i else x[0].upper()) for j,x in enumerate(g))
            ev+=f"Dialogue: 0,{ts(w[1])},{ts(en)},S,,0,0,0,,{txt}\n"
    open(f'{tmp}/s.ass','w').write(hdr+ev)
    sh(f'ffmpeg -v error -y -i {tmp}/vid.mp4 -i {tmp}/mix.m4a -vf "ass={tmp}/s.ass" -map 0:v -map 1:a -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -shortest -movflags +faststart {out}')
    print(out,round(total,1),'s'); print(' | '.join(' '.join(x[0] for x in g) for g in groups))
build(sys.argv[1])
