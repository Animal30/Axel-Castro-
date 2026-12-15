# Benelli Cruiser 502 - presentacion (Nahuel). Mismo estilo que Exotic (ex8.py): portada 0.5 s, voz -14 LUFS, Inner Bloom ducked, subs Barlow rojo activo, logo color sobre blanco 2.4 s.
import json,subprocess,re,os,sys
sys.path.insert(0,'/home/user/ex/build')
import ex8
from PIL import Image
B='/home/user/bn'; tmp=B+'/t'; os.makedirs(tmp,exist_ok=True); ex8.tmp=tmp
def src(k): return f'{B}/c{k}.mp4'
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]);sys.exit(1)
VF="fps=30,hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.8:3:3:0,eq=contrast=1.04:saturation=1.05"
# (clip audio, a0, a1, silent, pic)  pic None = imagen nativa del mismo clip; (clip,start,speed) = b-roll
RUNS=[('11',6.3,8.3,True,None),
      ('09',0.70,4.50,False,None),
      ('11',11.98,14.95,False,None),
      ('11',15.00,17.50,False,None),
      ('12',0.99,5.05,False,('03',3.0,0.85)),
      ('11',17.75,20.10,False,('03',0.0,0.85)),
      ('11',20.36,23.42,False,('04',0.0,0.85)),
      ('11',24.62,25.95,False,('01',0.5,0.8)),
      ('11',26.18,28.62,False,None),
      ('13',0.10,9.05,False,None)]
COVER=0.5; END=2.4
def build(out):
    parts=[];aud=[]
    for i,(k,a0,a1,sil,pic) in enumerate(RUNS):
        d=a1-a0; f=f'{tmp}/c{i}.mp4'
        if pic is None:
            sh(f'ffmpeg -v error -y -ss {a0} -i {src(k)} -t {d:.3f} -vf "scale=1080:1920:flags=lanczos,{VF}" -an -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}')
        else:
            bk,bs,sp=pic
            sh(f'ffmpeg -v error -y -ss {bs} -i {src(bk)} -t {d*sp+0.05:.3f} -vf "setpts=PTS/{sp},{ex8.broll_vf(d)}" -an -t {d:.3f} -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}')
        parts.append(f)
        fa=f'{tmp}/a{i}.wav'
        if sil: sh(f'ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=mono -t {d:.3f} {fa}')
        else: sh(f'ffmpeg -v error -y -ss {a0} -i {src(k)} -t {d:.3f} -vn -af "highpass=f=90,afade=t=in:d=0.015,afade=t=out:st={d-0.04:.3f}:d=0.04" -ar 48000 -ac 1 {fa}')
        aud.append(fa)
    runoff=[];o=COVER
    for r in RUNS: runoff.append(o); o+=r[2]-r[1]
    total=o+END
    sh(f'ffmpeg -v error -y -ss {os.environ.get("CT","1.0")} -i {src("02")} -vf "scale=1080:1920:flags=lanczos" -frames:v 1 {tmp}/cover_raw.png')
    im=ex8.cover_img(f'{tmp}/cover_raw.png',int(os.environ.get('TY','300')),'BENELLI','CRUISER 502'); im.save(f'{tmp}/cover.png')
    sh(f'ffmpeg -v error -y -loop 1 -framerate 30 -t {COVER} -i {tmp}/cover.png -c:v libx264 -crf 12 -pix_fmt yuv420p {tmp}/cover.mp4')
    ex8.endcard(f'{tmp}/end.mp4')
    open(f'{tmp}/v.txt','w').write(''.join(f"file '{p}'\n" for p in [f'{tmp}/cover.mp4']+parts+[f'{tmp}/end.mp4']))
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/v.txt -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {tmp}/vid.mp4')
    open(f'{tmp}/a.txt','w').write(''.join(f"file '{p}'\n" for p in aud))
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/a.txt -c copy {tmp}/voice_raw.wav')
    sh(f'ffmpeg -v error -y -i {tmp}/voice_raw.wav -af "loudnorm=I=-14:TP=-1.5:LRA=9,adelay={int(COVER*1000)}:all=1,apad=whole_dur={total:.2f}" {tmp}/voice.wav')
    sh(f'ffmpeg -v error -y -ss 63.61 -i /mnt/project-files/uploads/hearth/ea66fe5b-dbfb-4626-b006-504a099de555 -t {total:.2f} -af "loudnorm=I=-25:TP=-3,afade=t=in:d=0.3,afade=t=out:st={total-1.4:.2f}:d=1.4" {tmp}/bed.wav')
    sh(f'ffmpeg -v error -y -i {tmp}/voice.wav -i {tmp}/bed.wav -filter_complex "[1:a][0:a]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[b];[0:a][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]" -map "[a]" -ar 48000 -c:a aac -b:a 192k {tmp}/mix.m4a')
    subs=[]
    for ri,(k,a0,a1,sil,_) in enumerate(RUNS):
        if sil: continue
        J=json.load(open(f'{B}/tx/{k}.json'));ws=[x for x in J['words'] if x.get('type')=='word' and x['start']>=a0-0.05 and x['end']<=a1+0.1]
        L=[(re.sub(r'[,.¿?¡!:;"…—\-]+','',x['text']).strip(),x['start']-a0+runoff[ri],x['end']-a0+runoff[ri],bool(re.search(r'[,.?!]$',x['text']))) for x in ws]
        if L: L[-1]=L[-1][:3]+(True,)
        i=0
        while i<len(L):
            s=[x[0].lower() for x in L[i:i+4]]
            if s[:4]==['quinientos','dos','centímetros','cúbicos']: subs.append(('502 centímetros cúbicos',L[i][1],L[i+3][2],L[i+3][3]));i+=4;continue
            t={'anda':'onda'}.get(L[i][0].lower(),L[i][0]); subs.append((t,L[i][1],L[i][2],L[i][3]));i+=1
    groups=[];g=[]
    for w in subs:
        if g and (g[-1][3] or len(g)>=3 or w[1]-g[-1][2]>0.35 or len(' '.join(x[0] for x in g+[w]))>21 or (' ' in w[0] and not (len(g)==1 and g[0][0].lower()=='de'))):
            carry=[]
            if g[-1][3]: pass
            elif len(g)>2 and g[-2][0].lower()=='y': carry=g[-2:]; g=g[:-2]
            elif len(g)>1 and g[-1][0].lower() in ('y','de','la','en','con','que','un','el','te','sus','su','por','cuando'): carry=[g.pop()]
            groups.append(g);g=carry
        g.append(w)
    if g: groups.append(g)
    def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
    hdr=open('/home/user/sub1/s.ass').read().split('[Events]')[0].replace(',700,1',',840,1')+"[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    ev=''
    for gi,g in enumerate(groups):
        nxt=groups[gi+1][0][1] if gi+1<len(groups) else 1e9
        for i,w in enumerate(g):
            en=g[i+1][1] if i+1<len(g) else min(w[2]+0.15,nxt-0.02)
            txt=' '.join((f"{{\\c&H463BFB&}}{x[0].upper()}{{\\c&HFFFFFF&}}" if j==i else x[0].upper()) for j,x in enumerate(g))
            ev+=f"Dialogue: 0,{ts(w[1])},{ts(en)},S,,0,0,0,,{txt}\n"
    open(f'{tmp}/s.ass','w').write(hdr+ev)
    sh(f'ffmpeg -v error -y -i {tmp}/vid.mp4 -i {tmp}/mix.m4a -vf "ass={tmp}/s.ass" -map 0:v -map 1:a -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -shortest -movflags +faststart {out}')
    print(out,round(total,1),'s'); print(' | '.join(' '.join(x[0] for x in g) for g in groups))
build(sys.argv[1])
