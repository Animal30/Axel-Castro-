# Portadas v2 (Nahuel 16-12 22:43):
#  v1: mismo cuadro c1 f164 y estilo cov5, texto "MÁS DE 40 AÑOS / ACOMPAÑANDO A PERSONAS / A CUMPLIR EL SUEÑO / DE SU PRIMERA MOTO".
#  v3: cuadro EXACTO de su captura (salida 0:01.433 = c5 frame 291 @60) con la tipografia de los SUBTITULOS
#      (estilo S de s.ass: Barlow Bold 84 blanco, borde negro 6, sombra 2, palabra activa roja), en el lugar del subtitulo.
import sys, os, subprocess
sys.path.insert(0, '/home/user/bn/cov5'); import cov5
def grab(k, f):
    src = f'/home/user/jf/cov/cand/{k}_f{f}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/home/user/jf/raw/{k}.mp4', '-vf', f'select=eq(n\\,{f})', '-frames:v', '1', src], check=True)
    return src
def lines_cov(v, k, f, L, top, out=None):
    base = f'/home/user/jf/cov/{v}_base.png'; cov5.base(grab(k, f), base, 1.0)
    out = out or f'/home/user/jf/cov/portada-{v}.png'
    y = top; src = base
    for text, size, gap in L:
        b = cov5.title(src, out, text=text, size=size, bottom=y + gap + int(size * 0.72), cx=540); src = out; y = b[3]
        print(v, text, b)
    return out
R = '{\\c&H463BFB&}'; W = '{\\c&HFFFFFF&}'
def sub_cov(v, k, f, text, out=None, mv=760):
    base = f'/home/user/jf/cov/{v}_base.png'; cov5.base(grab(k, f), base, 1.0)
    out = out or f'/home/user/jf/cov/portada-{v}.png'
    hdr = open('/home/user/sub1/s.ass').read().split('[Events]')[0].replace(',700,1', f',{mv},1')
    ass = f'/home/user/jf/cov/{v}_cov.ass'
    open(ass, 'w').write(hdr + '[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n'
                         f'Dialogue: 0,0:00:00.00,0:00:05.00,S,,0,0,0,,{text}\n')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', base, '-vf', f'ass={ass}', '-frames:v', '1', out], check=True)
    return out
if __name__ == '__main__':
    age = os.environ.get('AGE', '84')
    for v in sys.argv[1:]:
        if v == 'v1':
            lines_cov('v1', 'c1', 164, [('MÁS DE 40 AÑOS', 118, 0), ('ACOMPAÑANDO A PERSONAS', 86, 24),
                                        ('A CUMPLIR EL SUEÑO', 86, 18), ('DE SU PRIMERA MOTO', 86, 18)], 880)
        if v == 'v3':
            sub_cov('v3', 'c5', 291, f'ESTA ES MI {R}RECOMENDACIÓN{W}\\NCON {age} AÑOS',
                    out=None if age == '84' else f'/home/user/jf/cov/portada-v3-{age}.png')
