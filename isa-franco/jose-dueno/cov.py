# Portadas de los 3 videos de José: cuadro exacto (por numero, 60 fps) + gancho en 2 lineas estilo cov5
# (Barlow Condensed Black, degradé rojo, borde blanco, sombra suave), justo debajo del menton, sin oscurecer.
import sys, subprocess
sys.path.insert(0, '/home/user/bn/cov5'); import cov5
C = {'v1': ('c1', 164, 'MÁS DE 40 AÑOS', 'VENDIENDO MOTOS', 880),
     'v2': ('c3', 384, 'LA MARCA QUE', 'HONRA A CÓRDOBA', 930),
     'v3': ('c5', 18, 'TIENE 86 AÑOS', 'Y TE DEJA UN CONSEJO', 860)}
def make(v, s1=118, s2=128, gap=26):
    k, f, l1, l2, top = C[v]
    src = f'/home/user/jf/cov/cand/{k}_f{f}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/home/user/jf/raw/{k}.mp4', '-vf', f'select=eq(n\\,{f})', '-frames:v', '1', src], check=True)
    base = f'/home/user/jf/cov/{v}_base.png'; cov5.base(src, base, 1.0)
    out = f'/home/user/jf/cov/portada-{v}.png'
    b1 = cov5.title(base, out, text=l1, size=s1, bottom=top + int(s1 * 0.72), cx=540)
    b2 = cov5.title(out, out, text=l2, size=s2, bottom=b1[3] + gap + int(s2 * 0.72), cx=540)
    print(v, b1, b2)
if __name__ == '__main__':
    SZ = {'v3': (116, 104)}   # 'Y TE DEJA UN CONSEJO' a 128 se salia del cuadro
    for v in sys.argv[1:] or C: make(v, *SZ.get(v, (118, 128)))
