"""E bardha 246+ digjet në PBR: boja reale reflekton rreth 80-85 %. Ul gamën e albedos së jashtme në 236 (një herë, me shënues .info)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from perbashket import *; from PIL import Image; import numpy as np,glob; from concurrent.futures import ProcessPoolExecutor
Image.MAX_IMAGE_PIXELS=None
def nje(f):
    m=f[:-4]+'.bardhe.info'
    if os.path.exists(m) and os.path.getmtime(m)>=os.path.getmtime(f): return
    im=Image.open(f); s=np.asarray(im.convert('RGB').resize((1024,1024),0)).min(-1); r=(s>=246).mean()
    if r>.005:
        l=[round(i*236/255) for i in range(256)]; n=len(im.getbands()); im.point(l*3+(list(range(256)) if n==4 else [])).save(f,compress_level=1); print(f.split('FossWings_B744/')[1],'%.2f'%r)
    open(m,'w').write('ok')
if __name__=='__main__':
    os.nice(10); F=[f for f in glob.glob(SIM+'/texture*/*_ALBD.png') if re.search('/(EXTERIOR|GE_ENGINE)',f)]
    with ProcessPoolExecutor(3) as ex: list(ex.map(nje,F))
