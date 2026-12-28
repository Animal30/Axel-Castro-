# Historia de CarMax para la última semana del año (1080x1920), solo autos, estilo de las demás historias.
# Uso: python3 semana.py FONDOS_DIR OUT_DIR
#   FONDOS_DIR = carmax/historias/consignacion-y-parte-de-pago/fuentes (x = Trailblazer frente al local; ver FONDOS en gen2.py)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen2 as S2

G = S2.G

def ultima_semana():
    # Trailblazer frente al local: cielo arriba; el borde de la fachada sube hacia la derecha,
    # la cápsula termina en y 647, 53 px arriba de la "A" blanca (y 700). Letras naranjas del cartel desde y 719 (x 270-720) y "AUTO" blanco desde y 630 (x 770-1080); auto desde y 1048
    img = S2.bg('x'); y = S2.chica(img, 262, 'ÚLTIMA SEMANA DEL AÑO', 54)
    y = S2.big(img, y + 12, '¿Y TODAVÍA NO', 116)
    y = S2.big(img, y + 8, 'TENÉS TU AUTO?', 116)
    G.info_pill(img, y + 18, 'Te esperamos en Octavio Pinto 2585', size=36)
    return img

if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    ultima_semana().convert('RGB').save(f'{out}/carmax-historia-ultima-semana-del-ano.jpg', quality=95, subsampling=0)
    print('ok')
