# Portadas presentacion v2: Nahuel sonriendo con la moto. Titulo debajo del menton (regla), sticker chico en zona libre.
import sys
sys.path.insert(0,'/home/user/ex/build'); import ex8
from PIL import Image
def make(src,ty,stk_xy,stk_w,out):
    im=ex8.cover_img(src,ty,'BENELLI','CRUISER 502').convert('RGBA')
    # cover_img pega su sticker abajo al centro: rehacemos sin sticker y lo ponemos donde no tape
    _w=ex8.W; ex8.W='/home/user/ex/build/nost'; im=ex8.cover_img(src,ty,'BENELLI','CRUISER 502').convert('RGBA'); ex8.W=_w
    st=Image.open('/mnt/project-files/isa-franco/brand/isafranco-sticker-portadas.png').convert('RGBA'); st=st.crop(st.getbbox()); st=st.resize((stk_w,int(st.height*stk_w/st.width)),Image.LANCZOS)
    im.alpha_composite(st,stk_xy); im.convert('RGB').save(out)
make('cand/full_09.png',int(sys.argv[1]),(40,1470),430,'cand/cov09.png')
make('cand/full_11.png',int(sys.argv[2]),(610,1470),430,'cand/cov11.png')
