#!/usr/bin/env python3
"""Durell sample reels builder. usage: build.py spec.json
spec: {name, out_dir, audio:{src, start, dur, fade_out}, shots:[{src, ss, dur, zoom, cx, cy, hlg, flip}],
       texts:[{t0, t1, lines:[{text, font, size, color}], y}] , extra_audio:[{src, ss, dur, at, gain}]}
"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONTS = {'mont': '/root/durell/fonts/Montserrat.ttf', 'anton': '/root/durell/fonts/Anton.ttf'}
RAW = '/root/durell/raw/'


def font(name, size):
    f = ImageFont.truetype(FONTS[name], size)
    if name == 'mont':
        f.set_variation_by_name('ExtraBold')
    return f


def text_png(item, path):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = item['y']
    boxes = []
    for ln in item['lines']:
        size = ln['size']
        while True:
            f = font(ln.get('font', 'mont'), size)
            bb = d.textbbox((0, 0), ln['text'], font=f)
            w, h = bb[2] - bb[0], bb[3] - bb[1]
            if w <= 960 or size < 40:
                break
            size -= 4
        boxes.append((ln, f, (W - w) // 2 - bb[0], y - bb[1], h))
        y += h + ln.get('gap', 22)
    # soft shadow
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for ln, f, x, yy, h in boxes:
        sd.text((x, yy + 6), ln['text'], font=f, fill=(0, 0, 0, 230))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)
    for ln, f, x, yy, h in boxes:
        d.text((x, yy), ln['text'], font=f, fill=ln.get('color', '#FFFFFF'),
               stroke_width=ln.get('stroke', 5), stroke_fill=(20, 0, 10, 210))
    img.save(path)


def shot_filter(s):
    vf = []
    if s.get('hlg', True):
        vf.append('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
                  'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.95:contrast=1.03')
    z = s.get('zoom', 1.0)
    cx, cy = s.get('cx', 0.5), s.get('cy', 0.5)
    # crop to 9:16 at zoom, centred at cx,cy (fractions of the displayed frame)
    vf.append(f"crop=w='min(iw,ih*9/16)/{z}':h='min(iw,ih*9/16)/{z}*16/9':"
              f"x='max(0,min(iw-ow,{cx}*iw-ow/2))':y='max(0,min(ih-oh,{cy}*ih-oh/2))'")
    vf.append(f'scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS}')
    vf.append('unsharp=5:5:0.6:5:5:0')
    if s.get('hflip'):
        vf.append('hflip')
    return ','.join(vf)


def main(spec_path):
    sp = json.load(open(spec_path))
    work = f"/root/durell/work/{sp['name']}"
    os.makedirs(work, exist_ok=True)
    parts = []
    for i, s in enumerate(sp['shots']):
        out = f'{work}/shot{i:02d}.mp4'
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(s['ss']), '-t', str(s['dur'] + 0.2), '-i', RAW + s['src'],
               '-vf', shot_filter(s), '-an', '-frames:v', str(round(s['dur'] * FPS)),
               '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-pix_fmt', 'yuv420p', out]
        parts.append((cmd, out))
    procs = []
    for cmd, out in parts:
        if sp.get('reuse') and os.path.exists(out):
            continue
        procs.append(subprocess.Popen(cmd))
        if len(procs) >= 4:
            procs.pop(0).wait()
    for p in procs:
        p.wait()
    with open(f'{work}/list.txt', 'w') as fh:
        for _, out in parts:
            fh.write(f"file '{out}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{work}/list.txt',
                    '-c', 'copy', f'{work}/video.mp4'], check=True)
    total = sum(round(s['dur'] * FPS) for s in sp['shots']) / FPS

    # text overlays
    inputs = ['-i', f'{work}/video.mp4']
    fc = []
    last = '0:v'
    for k, t in enumerate(sp['texts']):
        p = f'{work}/text{k:02d}.png'
        text_png(t, p)
        inputs += ['-loop', '1', '-t', str(total), '-i', p]
        idx = k + 1
        t0, t1 = t['t0'], t['t1']
        fin = '' if t0 == 0 else f'fade=in:st={t0}:d=0.15:alpha=1,'
        yexp = '0' if t0 == 0 else f"18*max(0,1-(t-{t0})/0.18)"
        fc.append(f"[{idx}:v]format=rgba,{fin}fade=out:st={t1 - 0.12}:d=0.12:alpha=1[t{k}]")
        fc.append(f"[{last}][t{k}]overlay=x=0:y='{yexp}':enable='between(t,{t0},{t1})'[v{k}]")
        last = f'v{k}'
    # audio
    a = sp['audio']
    ai = len(sp['texts']) + 1
    inputs += ['-ss', str(a['start']), '-t', str(total), '-i', a['src']]
    afc = f"[{ai}:a]volume={a.get('gain', 1.0)},afade=t=out:st={total - a.get('fade_out', 1.0)}:d={a.get('fade_out', 1.0)}[am]"
    fc.append(afc)
    amix_in = ['[am]']
    for j, e in enumerate(sp.get('extra_audio', [])):
        ei = ai + 1 + j
        inputs += ['-ss', str(e['ss']), '-t', str(e['dur']), '-i', RAW + e['src']]
        ms = int(e['at'] * 1000)
        fc.append(f"[{ei}:a]volume={e.get('gain', 1.0)},afade=t=in:d=0.3,adelay={ms}|{ms},apad[e{j}]")
        amix_in.append(f'[e{j}]')
    if len(amix_in) > 1:
        fc.append(''.join(amix_in) + f"amix=inputs={len(amix_in)}:normalize=0:duration=first[amx]")
        amap = '[amx]'
    else:
        amap = '[am]'
    fc.append(f"{amap}loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    out = f"{sp['out_dir']}/{sp['out_name']}.mp4"
    os.makedirs(sp['out_dir'], exist_ok=True)
    cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(fc), '-map', f'[{last}]',
           '-map', '[aout]', '-t', str(total), '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
           '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print('wrote', out, total)


if __name__ == '__main__':
    main(sys.argv[1])
