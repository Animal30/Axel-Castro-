# Showcases de Navidad (Isa Franco, material del 23-12-2026): solo musica, tomas firmes sin personas, cortes en el pulso.
# Uso: python3 sc.py <moto> <salida.mp4>
# Portada 0.5 s (cuadro heroe + titulo, sin sticker), tomas que cambian sobre los pulsos reales del tema (grilla de librosa),
# logo color sobre blanco 2.4 s con la musica siguiendo y apagandose. 23.976 fps nativos.
import os, sys, json, hashlib
import numpy as np
from scipy.io import wavfile
import pyloudnorm as pyln
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nv
N = nv.N; FPS = nv.FPS; SR = nv.SR
S = {
  # Jingle Bell Rock (Bobby Helms, Deezer 474645692): primera toma en el pulso fuerte de 1.42 s
  'crono110': dict(song='jbr', first=1.42, title=('KELLER', 'CRONO 110'), hero=('0551', 0.0, 345), shots=[
      ('0551', 0.00, 4),   # 3/4 frente, la camara gira
      ('0553', 0.00, 2),   # logo Keller de cerca
      ('0555', 8.80, 2),   # disco delantero
      ('0553', 2.40, 4),   # optica LED -> se abre al frente entero
      ('0570', 2.30, 2),   # tablero que se enciende
      ('0552', 0.00, 2),   # asiento con el logo Keller
      ('0555', 14.50, 2),  # asiento y parrilla
      ('0556', 12.50, 2),  # manubrio y tablero desde arriba
      ('0554', 2.90, 4),   # lateral con la calco CRONO -> parrilla trasera, final
  ]),
  # Run Rudolph Run (Chuck Berry, Deezer 7372854): arranca en el compas de 3.20 s
  'stratus': dict(song='rudolph', first=3.20, title=('KELLER', 'STRATUS PLUS 150'), hero=('0577', 4.9, 345), shots=[
      ('0577', 0.00, 4),   # rueda delantera con disco, sube al frente
      ('0579', 1.10, 4),   # giro lateral (antes de 2.7: despues pasa un peaton lejos)
      ('0578', 7.00, 2),   # tablero
      ('0574', 12.80, 4),  # tanque y asiento (antes de 14.5: despues pasa un auto con conductor)
      ('0574', 24.50, 6),  # tanque y espejo -> motor (antes de 27.1: despues se ve gente dentro del local)
      ('0577', 3.20, 4),   # frente entero, final
  ]),
  # Wizards in Winter (Trans-Siberian Orchestra, Deezer 14615485): entra la banda en 2.43 s
  # portada (28/12, Nahuel): la de 0593 5.2 cortaba la rueda delantera en el borde derecho, y ningun cuadro de 0593 con ese 3/4 la
  # muestra entera. 0581 9.875: 3/4 de frente con la moto entera y centrada (x 44-1022, y 228-1680), sin gente (detector 9.5-10.5).
  # Se baja 165 px y arriba se completa solo cielo (el borde de arriba es cielo liso) para que el titulo no tape el espejo.
  # En el borde izquierdo asoma la punta de la zapatilla del camarografo (x 0-26, y 1415-1470): se borra con LaMa (solo asfalto).
  'quasar': dict(song='wizards', first=2.43, title=('KELLER', 'QUASAR 250'), hero=('0581', 9.875, 330, 165, [(0, 1405, 33, 1478)]), shots=[
      # regla de Nahuel (28/12): la primera toma despues de la portada es la misma toma de la que sale la portada
      ('0581', 8.83, 2),   # 3/4 frente con el baul, la toma de la portada (antes 9.60: desde 9.68 asoma la zapatilla del camarografo)
      ('0593', 0.00, 4),   # frente
      ('0593', 3.20, 4),   # gira a 3/4 frente
      ('0585', 18.30, 2),  # disco delantero
      ('0581', 15.00, 2),  # tanque y tablero
      ('0593', 9.30, 2),   # motor Keller
      ('0594', 0.00, 2),   # calco 250TR y escape
      ('0595', 0.40, 4),   # giro frente a la vidriera con arbolito
      ('0593', 12.90, 2),  # disco trasero
      ('0593', 14.45, 2),  # baul trasero
      ('0595', 5.00, 4),   # 3/4 frente, final
  ]),
}
def erase_rects(path, rects, model=os.environ.get('LAMA_ONNX', f'{N}/lama_fp32.onnx')):
    """borra objetos chicos (rectangulos x0,y0,x1,y1) con LaMa ONNX (entrada 512x512) y pega solo el hueco con borde suave"""
    import cv2, onnxruntime as ort
    sess = ort.InferenceSession(model, providers=['CPUExecutionProvider'])
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32); H, W = im.shape[:2]
    for x0, y0, x1, y1 in rects:
        m = np.zeros((H, W), np.uint8); m[y0:y1, x0:x1] = 1
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        wx = int(np.clip(cx - 256, 0, W - 512)); wy = int(np.clip(cy - 256, 0, H - 512))
        crop = im[wy:wy + 512, wx:wx + 512]; mm = m[wy:wy + 512, wx:wx + 512].astype(np.float32)
        x = (crop * (1 - mm[..., None])).transpose(2, 0, 1)[None] / 255
        out = sess.run(None, {'image': x.astype(np.float32), 'mask': mm[None, None]})[0][0].transpose(1, 2, 0)
        a = cv2.GaussianBlur(cv2.dilate(mm, np.ones((5, 5), np.uint8)), (0, 0), 2)[..., None]
        a = np.maximum(a, mm[..., None])
        im[wy:wy + 512, wx:wx + 512] = crop * (1 - a) + np.clip(out, 0, 255) * a
    cv2.imwrite(path, cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))

def sky_shift(path, dy):
    """baja el cuadro dy px y completa arriba con cielo: color de las primeras filas (suavizado a lo ancho), su degrade vertical y grano"""
    import cv2
    im = cv2.imread(path).astype(np.float32); H, W = im.shape[:2]
    top = cv2.GaussianBlur(im[:16].mean(0, keepdims=True), (0, 0), sigmaX=25, sigmaY=0.1)       # 1 x W x 3
    lo = cv2.GaussianBlur(im[60:76].mean(0, keepdims=True), (0, 0), sigmaX=25, sigmaY=0.1)
    grad = np.clip((top - lo) / 60, -0.08, 0.08)                                                 # por px hacia arriba
    k = np.arange(dy, 0, -1, dtype=np.float32)[:, None, None]                                    # distancia al borde real
    band = top + grad * k
    hp = im[:120] - cv2.GaussianBlur(im[:120], (0, 0), 1.5); sd = float(np.median(np.abs(hp)) * 1.48)
    rng = np.random.default_rng(581); n = cv2.GaussianBlur(rng.normal(0, 1, (dy, W)).astype(np.float32), (0, 0), 0.6)
    band = band + (n / n.std() * sd)[..., None]
    out = np.concatenate([band, im[:H - dy]], 0)
    cv2.imwrite(path, np.clip(out, 0, 255).astype(np.uint8))

def build(key, out):
    c = S[key]; tmp = f'{N}/ts_{key}'; os.makedirs(tmp, exist_ok=True)
    B = json.load(open(f'{N}/mus/sbeats.json'))[c['song']]; beats = np.array(B['beats'])
    k0 = int(np.argmin(np.abs(beats - c['first']))); m0 = beats[k0] - nv.COVER_F / FPS
    # limites de las tomas en tiempo de salida, cuantizados a cuadro
    bi = k0; bounds = [nv.COVER_F]
    for (_, _, nb) in c['shots']:
        bi += nb; tb = beats[bi] if bi < len(beats) else beats[-1] + (bi - len(beats) + 1) * B['per']
        bounds.append(round((tb - m0) * FPS))
    parts = []
    for k, (vc, vs, nb) in enumerate(c['shots']):
        n = bounds[k + 1] - bounds[k]; sf = round(vs * FPS)
        cmd = (f'-ss {(sf - 0.25) / FPS:.4f} -i {N}/mz/{vc}.mp4 -frames:v {n} -vf "scale=1080:1920:flags=lanczos,{nv.GRADE},setsar=1" '
               f'-r 24000/1001 -an -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p')
        f = f'{N}/cache/' + hashlib.md5(cmd.encode()).hexdigest()[:16] + '.mp4'
        if not os.path.exists(f): nv.sh(f'ffmpeg -nostdin -v error -y {cmd} {f}.tmp.mp4 && mv {f}.tmp.mp4 {f}')
        parts.append(f)
    hc, ht, cy = c['hero'][:3]
    nv.sh(f'ffmpeg -nostdin -v error -y -ss {ht} -i {N}/raw/{hc}.mp4 -frames:v 1 -vf "scale=1080:1920:flags=lanczos,{nv.GRADE}" {tmp}/cover_raw.png')
    if len(c['hero']) > 4: erase_rects(f'{tmp}/cover_raw.png', c['hero'][4])
    if len(c['hero']) > 3: sky_shift(f'{tmp}/cover_raw.png', c['hero'][3])
    nv.title_img(Image.open(f'{tmp}/cover_raw.png'), cy, *c['title']).save(f'{tmp}/cover.png')
    nv.sh(f'ffmpeg -nostdin -v error -y -loop 1 -framerate 24000/1001 -i {tmp}/cover.png -frames:v {nv.COVER_F} -c:v libx264 -crf 12 -pix_fmt yuv420p {tmp}/cover.mp4')
    nv.endcard(tmp)
    open(f'{tmp}/v.txt', 'w').write(''.join(f"file '{q}'\n" for q in [f'{tmp}/cover.mp4'] + parts + [f'{tmp}/end.mp4']))
    nv.sh(f'ffmpeg -nostdin -v error -y -f concat -safe 0 -i {tmp}/v.txt -c copy {tmp}/vid.mp4')
    NF = bounds[-1] + nv.END_F; total = NF / FPS
    sr, x = wavfile.read(f'{N}/mus/{c["song"]}.wav'); x = x.astype(np.float32) / 32768
    y = x[int(m0 * SR):int(m0 * SR) + int(total * SR)].copy()
    if len(y) < int(total * SR): y = np.concatenate([y, np.zeros((int(total * SR) - len(y), 2), np.float32)])
    fo = int(1.0 * SR); y[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    fi = int(0.03 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]
    meter = pyln.Meter(SR); L = meter.integrated_loudness(y); y *= 10 ** ((-14.5 - L) / 20)
    wavfile.write(f'{tmp}/mus.wav', SR, y.astype(np.float32))
    nv.sh(f'ffmpeg -nostdin -v error -y -i {tmp}/vid.mp4 -i {tmp}/mus.wav -map 0:v -map 1:a -af "alimiter=limit=0.89:level=disabled:attack=3:release=60" '
          f'-c:v libx264 -crf 20 -maxrate 14M -bufsize 28M -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 24000/1001 '
          f'-c:a aac -b:a 192k -ar 48000 -movflags +faststart {out}')
    json.dump(dict(m0=float(m0), bounds=bounds, shots=c['shots']), open(f'{tmp}/timeline.json', 'w'))
    print(out, round(total, 2), 's', NF, 'cuadros; musica desde', round(m0, 3), 's; tomas', [round((bounds[i + 1] - bounds[i]) / FPS, 2) for i in range(len(c['shots']))])
if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
