import json,subprocess,re,os,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W='/home/user/cy'; R=W+'/raw/dji_export_20261211_'
SRC={'01':'145424_1797171906091','02':'145522_1797171865034','03':'145536_1797171852559','04':'145556_1797171837362','05':'145608_1797171828442','06':'145620_1797171817466','07':'145656_1797171808261','08':'145710_1797171798803','09':'145730_1797171788795','10':'145744_1797171779402','11':'150012_1797171766388','12':'150112_1797171745354','13':'150300_1797171728849','14':'150636_1797171718746'}
def src(k): return f'{R}{SRC[k]}_editor.mp4'
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]);sys.exit(1)
tmp=W+'/build/t'; os.makedirs(tmp,exist_ok=True)
VF="fps=30,hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.8:3:3:0,eq=contrast=1.04:saturation=1.05"
# runs: (audio clip, a0, a1, talk)  ; cuts: (run idx, t0, t1, pic) pic=None talking / (clip,start,speed)
RUNS=[('01',0.12,4.45,(0.44,1.3)),('13',0.0,2.65,None),('11',1.15,6.55,None),('14',0.05,3.58,(0.45,1.3))]
CUTS=[(0,0.12,4.45,None),(1,0.0,2.65,('05',0.2,0.55)),
      (2,1.15,2.65,("02",0.9,0.7)),(2,2.65,4.85,('07',0.2,1.0)),(2,4.85,6.55,('06',0.4,0.8)),
      (3,0.05,3.58,None)]
COVER=0.5; END=2.4
def talk_vf(k,fx,z,t0,d):
    cw=2160/z; ch=3840/z; cx=max(0,min(2160-cw,fx*2160-cw/2)); cy=max(0,min(3840-ch,0.33*3840-0.3*ch))
    return f"crop={cw:.0f}:{ch:.0f}:{cx:.0f}:{cy:.0f},scale=1080:1920:flags=lanczos,{VF}"
def broll_vf(d):
    return f"scale=1296:2304:flags=lanczos,fps=60,zoompan=z='1.0+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=60,fps=30,unsharp=5:5:0.7:3:3:0,eq=contrast=1.04:saturation=1.06"
def build(out,cover_cfg):
    parts=[];offs=[];o=COVER
    for i,(ri,t0,t1,pic) in enumerate(CUTS):
        d=t1-t0;f=f'{tmp}/c{i}.mp4'
        if pic is None:
            k,_,_,tk=RUNS[ri]; sh(f'ffmpeg -v error -y -ss {t0} -i {src(k)} -t {d:.3f} -vf "{talk_vf(k,tk[0],tk[1],t0,d)}" -an -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}')
        else:
            bk,bs,sp=pic; sd=d*sp
            sh(f'ffmpeg -v error -y -ss {bs} -i {src(bk)} -t {sd+0.05:.3f} -vf "setpts=PTS/{sp},{broll_vf(d)}" -an -t {d:.3f} -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}')
        parts.append(f)
    # audio per run
    aud=[]
    for ri,(k,a0,a1,_) in enumerate(RUNS):
        f=f'{tmp}/a{ri}.wav'; d=a1-a0
        sh(f'ffmpeg -v error -y -ss {a0} -i {src(k)} -t {d:.3f} -vn -af "highpass=f=90,afade=t=in:d=0.015,afade=t=out:st={d-0.04:.3f}:d=0.04" -ar 48000 -ac 1 {f}'); aud.append(f)
    runoff=[];o=COVER
    for (k,a0,a1,_) in RUNS: runoff.append(o); o+=a1-a0
    total=o+END
    # cover
    ck,ct,ty,sm,big=cover_cfg
    sh(f'ffmpeg -v error -y -ss {ct} -i {src(ck)} -vf "scale=1080:1920:flags=lanczos" -frames:v 1 {tmp}/cover_raw.png')
    im=cover_img(f'{tmp}/cover_raw.png',ty,sm,big); im.save(f'{tmp}/cover.png')
    sh(f'ffmpeg -v error -y -loop 1 -framerate 30 -t {COVER} -i {tmp}/cover.png -c:v libx264 -crf 12 -pix_fmt yuv420p {tmp}/cover.mp4')
    endcard(f'{tmp}/end.mp4')
    open(f'{tmp}/v.txt','w').write(''.join(f"file '{p}'\n" for p in [f'{tmp}/cover.mp4']+parts+[f'{tmp}/end.mp4']))
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/v.txt -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {tmp}/vid.mp4')
    open(f'{tmp}/a.txt','w').write(''.join(f"file '{p}'\n" for p in aud))
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/a.txt -c copy {tmp}/voice_raw.wav')
    # voice to -14 LUFS, delayed by cover; music bed under with ducking
    sh(f'ffmpeg -v error -y -i {tmp}/voice_raw.wav -af "loudnorm=I=-14:TP=-1.5:LRA=9,adelay={int(COVER*1000)}:all=1,apad=whole_dur={total:.2f}" {tmp}/voice.wav')
    sh(f'ffmpeg -v error -y -i {W}/bed.wav -t {total:.2f} -af "loudnorm=I=-30:TP=-3,afade=t=in:d=0.3,afade=t=out:st={total-1.4:.2f}:d=1.4" {tmp}/bed.wav')
    sh(f'ffmpeg -v error -y -i {tmp}/voice.wav -i {tmp}/bed.wav -filter_complex "[1:a][0:a]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[b];[0:a][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]" -map "[a]" -ar 48000 -c:a aac -b:a 192k {tmp}/mix.m4a')
    # subs
    subs=[]
    fix={'keiller':'Keller'}
    for ri,(k,a0,a1,_) in enumerate(RUNS):
        J=json.load(open(f'{W}/tx/{k}.json'));ws=[x for x in J['words'] if x.get('type')=='word' and x['start']>=a0-0.05 and x['end']<=a1+0.1]
        L=[(re.sub(r'[,.¿?¡!:;"…—\-]+','',x['text']).strip(),x['start'],x['end']) for x in ws]
        L=[x for x in L if x[0]]
        i=0
        while i<len(L):
            seq=[x[0].lower() for x in L[i:i+4]]
            if seq[:2]==['ciento','cincuenta']: subs.append(('150',L[i][1]-a0+runoff[ri],L[i+1][2]-a0+runoff[ri]));i+=2;continue
            if seq[:4]==['dos','millones','y','medio']: subs.append(('2 millones y medio',L[i][1]-a0+runoff[ri],L[i+3][2]-a0+runoff[ri]));i+=4;continue
            t=L[i][0]; t=fix.get(t.lower(),t); t='100' if t.lower()=='cien' else t
            subs.append((t,L[i][1]-a0+runoff[ri],L[i][2]-a0+runoff[ri]));i+=1
    ass=f'{tmp}/s.ass'
    def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
    hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,Barlow,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,1,0,1,6,2,2,60,60,840,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    groups=[];g=[]
    for w in subs:
        if g and (len(g)>=3 or w[1]-g[-1][2]>0.35 or len(' '.join(x[0] for x in g+[w]))>20): groups.append(g);g=[]
        g.append(w)
    if g: groups.append(g)
    ev=''
    for gi,g in enumerate(groups):
        nxt=groups[gi+1][0][1] if gi+1<len(groups) else 1e9
        for i,w in enumerate(g):
            en=g[i+1][1] if i+1<len(g) else min(w[2]+0.12,nxt-0.02)
            txt=' '.join((f"{{\\c&H463BFB&}}{x[0].upper()}{{\\c&HFFFFFF&}}" if j==i else x[0].upper()) for j,x in enumerate(g))
            ev+=f"Dialogue: 0,{ts(w[1])},{ts(en)},S,,0,0,0,,{txt}\n"
    open(ass,'w').write(hdr+ev)
    overlay_png(f'{tmp}/ov.png')
    sh(f'ffmpeg -v error -y -i {tmp}/vid.mp4 -i {tmp}/mix.m4a -loop 1 -i {tmp}/ov.png -filter_complex "[2:v]format=rgba,fade=t=in:st={COVER}:d=0.3:alpha=1[o];[0:v][o]overlay=enable=\'between(t,{COVER},{total-END})\':shortest=1[v1];[v1]ass={ass}[v]" -map "[v]" -map 1:a -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -shortest -movflags +faststart {out}')
    print(out,round(total,1),'s',os.path.getsize(out)//1024//1024,'MB'); print(' '.join(x[0] for x in subs))
def endcard(path):
    lg=Image.open(W+'/logo/isafranco-logo-color.png').convert('RGB').crop((23,711,921,902)); w=860; lg=lg.resize((w,int(lg.height*w/lg.width)),Image.LANCZOS)
    bg=Image.new('RGB',(1080,1920),(255,255,255)); bg.paste(lg,((1080-w)//2,(1920-lg.height)//2)); bg.save(f'{tmp}/end.png')
    sh(f'ffmpeg -v error -y -loop 1 -framerate 30 -t {END} -i {tmp}/end.png -vf "zoompan=z=\'1.0+0.015*on/30\':d=1:s=1080x1920:fps=30,fade=t=in:d=0.35" -c:v libx264 -crf 12 -pix_fmt yuv420p {path}')
def overlay_png(path):
    FD=os.path.expanduser('~/.fonts/'); im=Image.new('RGBA',(1080,1920),(0,0,0,0))
    def line(parts,cy,size,font,sp):
        f=ImageFont.truetype(FD+font,size); tot=sum(f.getlength(c)+sp for t,col in parts for c in t)-sp
        lay=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(lay); x=540-tot/2
        for t,col in parts:
            for c in t: d.text((x,cy),c,font=f,fill=col,anchor='ls'); x+=f.getlength(c)+sp
        sh=lay.filter(ImageFilter.GaussianBlur(6)); a=sh.split()[3].point(lambda v:int(v*0.8)); blk=Image.new('RGBA',im.size,(0,0,0,255)); blk.putalpha(a)
        return Image.alpha_composite(Image.alpha_composite(Image.new('RGBA',im.size,(0,0,0,0)),blk),lay)
    im=Image.alpha_composite(im,line([('NUEVO INGRESO',(255,255,255,255))],480,52,'barlow-condensed-SemiBold.ttf',12))
    im.save(path)
def soften(path):
    import numpy as np
    base=Image.open(path).convert('RGB'); bl=base.filter(ImageFilter.GaussianBlur(22))
    arr=np.asarray(base).astype('int32'); r,g,bch=arr[...,0],arr[...,1],arr[...,2]
    red=(r>g*1.5+10)&(r>bch*1.5+10)
    yy,xx=np.mgrid[0:1920,0:1080]
    reg=(xx>820)&(yy<880)
    jeep=(reg&~red).astype('uint8')*255
    jm=Image.fromarray(jeep).filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(26))
    j=np.asarray(jm).astype('float32')/255
    rr=np.sqrt(((xx-540)/640)**2+((yy-1130)/900)**2)
    w1=np.clip((rr-0.78)/(1.1-0.78),0,1)*0.65
    w=np.clip(np.maximum(w1,j),0,1)
    m=Image.fromarray((w*255).astype('uint8')).filter(ImageFilter.GaussianBlur(18))
    return Image.composite(bl,base,m)
def cover_img(path,cy,small,big):
    im=soften(path).convert('RGBA'); FD=os.path.expanduser('~/.fonts/')
    s1=205
    while ImageFont.truetype(FD+'barlow-condensed-Black.ttf',s1).getlength(big)>820: s1-=4
    fb=ImageFont.truetype(FD+'barlow-condensed-Black.ttf',s1)
    mask=Image.new('L',im.size,0); ImageDraw.Draw(mask).text((540,cy),big,font=fb,fill=255,anchor='mm')
    bb=mask.getbbox(); H=bb[3]-bb[1]
    grad=Image.new('RGBA',im.size); gd=ImageDraw.Draw(grad); top=(255,96,78);bot=(190,18,26)
    for y in range(bb[1],bb[3]+1):
        t=(y-bb[1])/max(H,1); gd.line([(0,y),(1080,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3))+(255,))
    shadow=Image.new('RGBA',im.size,(0,0,0,0)); sm=mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.7))
    shadow.paste((0,0,0,255),(0,18),sm); im=Image.alpha_composite(im,shadow)
    edge=mask.filter(ImageFilter.MaxFilter(5)); im=Image.composite(Image.new('RGBA',im.size,(255,255,255,235)),im,edge) if False else Image.composite(Image.new('RGBA',im.size,(255,255,255,230)),im,edge)
    im.paste(grad,(0,0),mask); d=ImageDraw.Draw(im)
    fs=ImageFont.truetype(FD+'barlow-condensed-SemiBold.ttf',74); sp=14
    tw=sum(fs.getlength(c)+sp for c in small)-sp; x=540-tw/2; y=bb[1]-70
    for c in small: d.text((x,y),c,font=fs,fill='white',anchor='ls'); x+=fs.getlength(c)+sp
    ly=y-27; d.line([(540-tw/2-190,ly),(540-tw/2-40,ly)],fill=(255,255,255,235),width=3); d.line([(540+tw/2+40,ly),(540+tw/2+190,ly)],fill=(255,255,255,235),width=3)
    f3=ImageFont.truetype(FD+'barlow-condensed-Black.ttf',118); sp3=16; tx='ISA FRANCO'; tw3=sum(f3.getlength(c)+sp3 for c in tx)-sp3
    lay=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(lay); x=540-tw3/2
    for c in tx: dl.text((x,430),c,font=f3,fill=(255,255,255,255),anchor='ls'); x+=f3.getlength(c)+sp3
    shd=lay.filter(ImageFilter.GaussianBlur(9)); a=shd.getchannel('A').point(lambda v:int(v*0.75)); blk=Image.new('RGBA',im.size,(0,0,0,255)); blk.putalpha(a)
    im=Image.alpha_composite(Image.alpha_composite(im,blk),lay)
    return im.convert('RGB')
if __name__=='__main__':
    out=sys.argv[1]
    build(out,('02',3.55,1520,'KELLER','CYGNUS 150'))
