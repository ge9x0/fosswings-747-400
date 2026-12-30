"""Liveritë e Ultimate Modification -> dosje texture.X (vetëm skedarët që ndryshojnë; të tjerët vijnë nga fallback)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from perbashket import *; import teksturat,glob
from concurrent.futures import ProcessPoolExecutor
S=glob.glob('/mnt/ssd2/b744-burime/liveri/*/liveries/')[0]
L={'KLM':('KLM  [ PH - BFR ]','KLM PH-BFR','PH-BFR','KLM','KLM'),'QFA':('Qantas (ER) VH-OEH','Qantas VH-OEH','VH-OEH','QANTAS','QANTAS'),'UAL':('UAL Unicon N127UA','United Airlines N127UA','N127UA','UNITED','UNITED'),'UBG':('[400 GE] United Airlines Battleship Grey 421 4K','United Battleship Grey N121UA','N121UA','UNITED','UNITED')}
E=U+'objects/new_model/747_exterior/'; FL={}
for f in glob.glob(E+'**/*.obj',recursive=True):
    h=open(f,encoding='latin-1').read(6000); m=re.search(r'^TEXTURE\s+(\S.*)$',h,re.M)
    if m: FL.setdefault(os.path.splitext(os.path.basename(m[1].strip()))[0],set()).update(re.findall(r'^(NORMAL_METALNESS)',h,re.M))
class O: pass
def nje(a):
    k,f=a; out=f'{SIM}/texture.{k}'; b=os.path.splitext(os.path.basename(f))[0]; o=O(); o.flags=FL.get(b,set()); d=os.path.dirname(f); o.tex={'TEXTURE':os.path.basename(f)}
    if os.path.exists(f'{d}/{b}_NML.png'): o.tex['TEXTURE_NORMAL']=b+'_NML.png'
    teksturat.konverto(d,o,out,8192 if b=='Exterior_Fuselage_Paint' else 2048 if re.search('detail_2|pylon',b) else 4096); return k,b,'NML' if len(o.tex)>1 else ''
if __name__=='__main__':
    os.nice(10); J=[]
    for k,v in L.items():
        os.makedirs(f'{SIM}/texture.{k}',exist_ok=True); open(f'{SIM}/texture.{k}/texture.cfg','w').write('[fltsim]\nfallback.1=..\\texture\n')
        J+=[(k,f) for f in glob.glob(glob.escape(S+v[0])+'/objects/new_model/747_exterior/**/*.png',recursive=True) if not f.endswith('_NML.png') and '/PW/' not in f]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(nje,sorted(J,key=lambda a:'Paint' not in a[1])): print(*r)
    open(f'{ROOT}/skripte/livery.txt','w').write('\n'.join('|'.join((v[1],k,v[2],v[3],v[4])) for k,v in L.items())+'\nShtepi||N744FW||FOSS WINGS\n')
