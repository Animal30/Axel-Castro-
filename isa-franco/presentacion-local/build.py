import json,subprocess,re,os,sys
from PIL import Image,ImageDraw,ImageFont
W='/home/user/if'; R=W+'/raw/dji_export_20261201_'
SRC={'03':'164103_1796154063967','04':'164118_1796154078687','05':'164135_1796154095930','06':'164153_1796154113234','07':'164223_1796154143380','12':'164735_1796154455702',
     '01':'164011_1796154011963','02':'164048_1796154048640','08':'164302_1796154182689','09':'164317_1796154197647','13':'164748_1796154468400','14':'164759_1796154479521'}
def src(k): return f'{R}{SRC[k]}_editor.mp4'
FILL={'bueno','eh','ehh','eeh'}
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]);sys.exit(1)
def words(k):
    J=json.load(open(f'{W}/tx/{k}.json'));return [x for x in J['words'] if x.get('type')=='word']
def clean(t): return re.sub(r'[,.¿?¡!:;"…—\-]+','',t).strip()
def norm_sub(ws):
    """ws: list of (text,start,end) -> cleaned subtitle words"""
    out=[];i=0
    L=[(clean(t),s,e) for t,s,e in ws]
    L=[x for x in L if x[0] and x[0].lower() not in FILL]
    while i<len(L):
        t=L[i][0].lower()
        seq=[x[0].lower() for x in L[i:i+4]]
        if seq==['doscientos','ochenta','y','dos']: out.append(('282',L[i][1],L[i+3][2]));i+=4;continue
        if seq[:2]==['cero','kilómetros']: out.append(('0KM',L[i][1],L[i+1][2]));i+=2;continue
        if t=='tancó': 
            d=(L[i][2]-L[i][1])/3
            out+= [('En',L[i][1],L[i][1]+d),('Isa',L[i][1]+d,L[i][1]+2*d),('Franco',L[i][1]+2*d,L[i][2])];i+=1;continue
        if t=='automotore': out.append(('Automotores',L[i][1],L[i][2]));i+=1;continue
        out.append(L[i]);i+=1
    return out
def seg_words(k,t0,t1):
    w=[(x['text'],x['start'],x['end']) for x in words(k) if x['start']>=t0-0.05 and x['end']<=t1+0.05]
    return w
def build(name,segs,brolls,cover,title,title_y,outdir):
    os.makedirs(outdir,exist_ok=True); tmp=f'{W}/build/{name}'; os.makedirs(tmp,exist_ok=True)
    COVER=0.5; off=COVER; subs=[]; parts=[]
    maps=[]; n_run=0
    for i,(k,t0,t1,zoom) in enumerate(segs):
        ws_all=seg_words(k,t0,t1)
        exc=set()
        for ix,w in enumerate(ws_all):
            if w[0].endswith('--'):
                exc.add(ix)
                if ix>0 and clean(ws_all[ix-1][0]).lower() in ('la','el','los'): exc.add(ix-1)
        keep=[w for ix,w in enumerate(ws_all) if ix not in exc]
        runs=[];cur=[]
        for w in keep:
            if cur and (w[1]-cur[-1][2]>0.5 or any(ix in exc and cur[-1][2]<=ws_all[ix][1]<=w[1] for ix in exc)): runs.append(cur);cur=[]
            cur.append(w)
        if cur: runs.append(cur)
        m=[]
        for r,ws in enumerate(runs):
            a=max(ws[0][1]-0.06,0); bb=ws[-1][2]+0.12
            if m and a<m[-1][3]: a=m[-1][3]
            z=zoom if (n_run%2==1) else 1.0
            if len(segs)>0 and zoom==1.0: z=1.0 if n_run%2==0 else 1.08
            cw=2160/z; ch=3840/z; cx=(2160-cw)/2; cy=(3840-ch)*0.25
            vf=f"crop={cw:.0f}:{ch:.0f}:{cx:.0f}:{cy:.0f},scale=1080:1920:flags=lanczos,fps=30,hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.8:3:3:0,eq=contrast=1.04:saturation=1.04"
            af="highpass=f=85,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.04"%(bb-a-0.04)
            f=f'{tmp}/seg{i}_{r}.mp4'
            sh(f'ffmpeg -v error -y -ss {a:.3f} -i {src(k)} -t {bb-a:.3f} -vf "{vf}" -af "{af}" -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 {f}')
            dur=float(subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of csv=p=0 {f}',shell=True))
            for t,s_,e in norm_sub(ws): subs.append((t,s_-a+off,e-a+off))
            m.append((a,off,dur,bb)); parts.append(f); off+=dur; n_run+=1
        maps.append(m)
    def omap(i,t):
        for (a,o,d,bb) in maps[i]:
            if t<=bb: return o+max(0,t-a)
        return maps[i][-1][1]+maps[i][-1][2]
    total=off
    # cover still
    ck,ct=cover; sh(f'ffmpeg -v error -y -ss {ct} -i {src(ck)} -vf "scale=1080:1920:flags=lanczos" -frames:v 1 {tmp}/cover_raw.png')
    from PIL import ImageFilter
    im=Image.open(f'{tmp}/cover_raw.png').convert('RGBA'); small,big=title; FD=os.path.expanduser('~/.fonts/')
    s1=205
    while ImageFont.truetype(FD+'barlow-condensed-Black.ttf',s1).getlength(big)>820: s1-=4
    fb=ImageFont.truetype(FD+'barlow-condensed-Black.ttf',s1)
    cy=title_y
    # texto grande: mascara + degradado rojo + sombra + contorno fino
    mask=Image.new('L',im.size,0); md=ImageDraw.Draw(mask); md.text((540,cy),big,font=fb,fill=255,anchor='mm')
    bb=mask.getbbox(); H=bb[3]-bb[1]
    grad=Image.new('RGBA',im.size); gd=ImageDraw.Draw(grad)
    top=(255,96,78);bot=(190,18,26)
    for y in range(bb[1],bb[3]+1):
        t=(y-bb[1])/max(H,1); gd.line([(0,y),(1080,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3))+(255,))
    shadow=Image.new('RGBA',im.size,(0,0,0,0)); sm=mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.65))
    shadow.paste((0,0,0,255),(0,18),sm); im=Image.alpha_composite(im,shadow)
    edge=mask.filter(ImageFilter.MaxFilter(5)); ol=Image.new('RGBA',im.size,(70,6,10,200)); im=Image.composite(ol,im,edge)
    im.paste(grad,(0,0),mask)
    d=ImageDraw.Draw(im)
    if small:
        fs=ImageFont.truetype(FD+'barlow-condensed-SemiBold.ttf',74); sp=14
        tw=sum(fs.getlength(c)+sp for c in small)-sp; x=540-tw/2; y=bb[1]-70
        for c in small: d.text((x,y),c,font=fs,fill='white',anchor='ls'); x+=fs.getlength(c)+sp
        ly=y-27
        d.line([(540-tw/2-190,ly),(540-tw/2-40,ly)],fill=(255,255,255,235),width=3); d.line([(540+tw/2+40,ly),(540+tw/2+190,ly)],fill=(255,255,255,235),width=3)
    im=im.convert('RGB')
    im.save(f'{tmp}/cover.png'); im.save(f'{outdir}/portada-{name}.png')
    sh(f'ffmpeg -v error -y -loop 1 -framerate 30 -t {COVER} -i {tmp}/cover.png -f lavfi -i anullsrc=r=48000:cl=mono -t {COVER} -c:v libx264 -crf 12 -pix_fmt yuv420p -c:a aac {tmp}/cover.mp4')
    lst=f'{tmp}/list.txt'; open(lst,'w').write(''.join(f"file '{p}'\n" for p in [f'{tmp}/cover.mp4']+parts))
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i {lst} -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k {tmp}/base.mp4')
    # broll
    inputs='';chain='';cur='[0:v]'
    for j,(k,s,length,si,st) in enumerate(brolls):
        at=round(omap(si,st),3)
        bf=f'{tmp}/br{j}.mp4'
        n=int(length*30)
        sh(f'ffmpeg -v error -y -ss {s} -i {src(k)} -t {length+0.1} -vf "scale=1296:2304:flags=lanczos,fps=30,zoompan=z=\'1+0.0007*on\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d=1:s=1080x1920:fps=30,unsharp=5:5:0.6:3:3:0,eq=saturation=1.05" -an -c:v libx264 -crf 12 -pix_fmt yuv420p {bf}')
        inputs+=f' -i {bf}'
        chain+=f"[{j+1}:v]setpts=PTS-STARTPTS+{at}/TB[b{j}];{cur}[b{j}]overlay=enable='between(t,{at},{at+length})':eof_action=pass[o{j}];"
        cur=f'[o{j}]'
    # ass
    ass=f'{tmp}/subs.ass'
    def ts(t): h=int(t//3600);m=int(t%3600//60);s=t%60;return f'{h}:{m:02d}:{s:05.2f}'
    hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,Barlow,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,1,0,1,6,2,2,60,60,560,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    # groups
    groups=[];g=[]
    for w in subs:
        if g and (len(g)>=3 or w[1]-g[-1][2]>0.35 or len(' '.join(x[0] for x in g+[w]))>20): groups.append(g);g=[]
        g.append(w)
    if g: groups.append(g)
    ev=''
    for gi,g in enumerate(groups):
        nxt=groups[gi+1][0][1] if gi+1<len(groups) else 1e9
        for i,w in enumerate(g):
            st=w[1]; en=g[i+1][1] if i+1<len(g) else min(w[2]+0.12,nxt-0.02)
            txt=' '.join((f"{{\\c&H463BFB&}}{x[0].upper()}{{\\c&HFFFFFF&}}" if j==i else x[0].upper()) for j,x in enumerate(g))
            ev+=f"Dialogue: 0,{ts(st)},{ts(en)},S,,0,0,0,,{txt}\n"
    open(ass,'w').write(hdr+ev)
    out=f'{outdir}/{name}.mp4'
    fc=chain+f"{cur}ass={ass}[v]"
    if not brolls: fc=f"[0:v]ass={ass}[v]"
    sh(f'ffmpeg -v error -y -i {tmp}/base.mp4{inputs} -filter_complex "{fc}" -map "[v]" -map 0:a -af loudnorm=I=-14:TP=-1.5:LRA=9 -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart {out}')
    print(name,'total',round(total,1),'->',out,os.path.getsize(out)//1024//1024,'MB'); json.dump(subs,open(f'{tmp}/subs.json','w'),ensure_ascii=False)
    return subs
if __name__=='__main__':
    which=sys.argv[1]; od=sys.argv[2]
    if which=='axel':
        build('axel-presentando-el-local',[('06',0.6,6.7,1.08),('05',0.1,6.9,1.08),('03',0.4,5.8,1.08)],
          [('13',0.4,2.4,0,1.7),('02',3.0,1.6,1,3.5),('08',8.0,1.8,1,5.1),('14',3.3,2.0,2,3.0)],
          ('07',2.0),(None,'NOS MUDAMOS'),470,od)
    else:
        build('jose-presentando-el-local',[('12',15.0,18.9,1.08),('12',77.8,87.9,1.08),('12',88.3,101.4,1.08),('12',101.8,109.3,1.08)],
          [('13',0.4,2.3,0,16.7),('01',4.0,2.2,1,84.3),('08',12.0,2.0,2,92.4),('02',6.0,2.0,2,94.5),('09',0.5,1.9,3,105.8),('08',17.7,1.6,3,107.3)],
          ('12',60),('ISAFRANCO MOTOS','NUEVO LOCAL'),1545,od)
