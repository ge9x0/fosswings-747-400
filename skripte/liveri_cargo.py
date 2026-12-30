"""Liveritë e 747-400F nga paketa 747-400_drop_inside_aircraft: trupi dhe bishti. Motorët dhe krahët kanë UV tjetër, mbeten nga modeli ynë."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from perbashket import *; import teksturat
from concurrent.futures import ProcessPoolExecutor
S='/mnt/ssd2/b744-burime/cargo/747-400/liveries/'; SF=os.path.dirname(SIM)+'/FossWings_B744F'
L={'CLX':'[B74F] Cargolux LX-KCL_by_Darcos_06','UPS':'O(B74F)_UPS','NCA':'O(B74F)_NCA','JLC':'O(B74F)_JALcargo'}
class O: flags=set()
def nje(a):
    k,b,size=a; o=O(); o.tex={'TEXTURE':b+'.png'}; r=teksturat.konverto(f'{S}{L[k]}/objects/74F_exterior',o,f'{SF}/texture.{k}',size); os.remove(f'{SF}/texture.{k}/{b}.info'); return k,b,r['alpha']
if __name__=='__main__':
    os.nice(10)
    for k in L: os.makedirs(f'{SF}/texture.{k}',exist_ok=True); open(f'{SF}/texture.{k}/texture.cfg','w').write('[fltsim]\nfallback.1=..\\texture\nfallback.2=..\\..\\FossWings_B744\\texture\n')
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(nje,[(k,b,s) for k in L for b,s in(('Exterior_Fuselage_NEW',8192),('Exterior_Fuselage',4096))]): print(*r)
