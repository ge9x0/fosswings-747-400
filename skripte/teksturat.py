"""X-Plane (albedo / NML: RG=normal,B=metal,A=shkëlqim / LIT) -> MSFS (ALBD, COMP=AO/rough/metal, NORM DirectX, EMIS)."""
from PIL import Image,ImageFilter; import numpy as np, os; Image.MAX_IMAGE_PIXELS=None
SLOT=dict(ALBD='MTL_BITMAP_DECAL0',COMP='MTL_BITMAP_METAL_ROUGH_AO',NORM='MTL_BITMAP_NORMAL',EMIS='MTL_BITMAP_EMISSIVE')
RRIT={'COCKPIT_OH','COCKPIT_OH1','COCKPIT_PANEL_NEW','COCKPIT_PEDESTAL','COCKPIT_PEDESTAL1'}
def save(a,out,base,kind,size,alpha=True):
    p=f'{out}/{base}_{kind}.png'.upper().replace(out.upper(),out).replace('.PNG','.png')
    if not os.path.exists(p):
        im=Image.fromarray(a)
        if im.width>size: im=im.resize((size,size*im.height//im.width),Image.LANCZOS)
        if im.width<size and base.upper() in RRIT and kind in('ALBD','EMIS'):   # burimi 2K: Lanczos + mprehje e shkrimit, pa detaj të shpikur
            im=im.resize((size,size*im.height//im.width),Image.LANCZOS); A=im.getchannel('A') if im.mode=='RGBA' else None
            im=im.convert('RGB').filter(ImageFilter.UnsharpMask(2.2,85,2)).filter(ImageFilter.UnsharpMask(.8,40,2))
            if A: im.putalpha(A)
        im.save(p,compress_level=1)
        noa='' if kind=='ALBD' and alpha else '<ForceNoAlpha>true</ForceNoAlpha>'
        open(p+'.xml','w').write(f'<BitmapConfiguration><BitmapSlot>{SLOT[kind]}</BitmapSlot>{noa}</BitmapConfiguration>')
    return p
def konverto(src,o,out,size,ssize=None):
    """Kthen dict(ALBD=..,COMP=..,NORM=..,EMIS=..,alpha='OPAQUE|MASK|BLEND')"""
    r={}; t=o.tex.get('TEXTURE')
    if not t: return r
    base=os.path.splitext(os.path.basename(t))[0].replace(' ','_'); ld=lambda n: np.array(Image.open(real(src,n)).convert('RGBA'))
    mk=f'{out}/{base}.info'
    if os.path.exists(mk): return eval(open(mk).read())
    a=ld(t); al=a[...,3]; soft=((al>8)&(al<247)).mean(); hole=(al<=8).mean()
    r['alpha']='OPAQUE' if soft+hole<.002 else ('MASK' if soft<.02 else 'BLEND'); r['soft']=float(soft); r['hole']=float(hole)
    r['ALBD']=save(a,out,base,'ALBD',size)
    n=o.tex.get('TEXTURE_NORMAL')
    if n:
        nb=os.path.splitext(os.path.basename(n))[0].replace('_NML',''); q=ld(n); g=q[...,3].astype(float)/255
        if g.min()>.99: g=g*0+.55     # pa kanal shkëlqimi: bojë gjysmë-mat
        c=np.zeros_like(q); c[...,0]=255; c[...,1]=np.clip((1-g*.85)*255,25,255); c[...,2]=q[...,2] if 'NORMAL_METALNESS' in o.flags else 0; c[...,3]=255
        r['COMP']=save(c[...,:3],out,nb,'COMP',min(ssize or size,size))
        x=q[...,0]/127.5-1; y=q[...,1]/127.5-1; z=np.sqrt(np.clip(1-x*x-y*y,0,1))
        m=np.stack([q[...,0],255-q[...,1],np.clip((z+1)*127.5,0,255).astype(np.uint8)],-1); r['NORM']=save(m,out,nb,'NORM',ssize or size)
    l=o.tex.get('TEXTURE_LIT')
    if l:
        e=ld(l); r['EMIS']=save(e[...,:3],out,os.path.splitext(os.path.basename(l))[0].replace('_LIT',''),'EMIS',min(size,4096 if size>2048 else 2048))
    open(mk,'w').write(repr(r)); return r
def real(d,n):
    for q in(n,os.path.splitext(n)[0]+'.png',os.path.splitext(n)[0]+'.dds'):
        p=os.path.normpath(os.path.join(d,q))
        if os.path.exists(p): return p
        e=os.path.dirname(p); q=next((x for x in (os.listdir(e) if os.path.isdir(e) else ()) if x.lower()==os.path.basename(p).lower()),None)   # paketat X-Plane vijnë nga Windows
        if q: return os.path.join(e,q)
    raise FileNotFoundError(os.path.join(d,n))
