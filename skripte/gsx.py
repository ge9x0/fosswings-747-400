"""Shkruan gsx.cfg (profilin GSX) në dosjet e të dy avionëve. Metra nga origjina e modelit: x djathtas, y para, z lart; drejtimi i derës + në drejtim të orës.
Pikat e shërbimit: Boeing D6-58326-1 Rev F, 5.4.2 dhe 5.4.3 (hunda në y=31.81, toka në z=-5.70). Dyert: nga modeli."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from perbashket import *; import json,numpy as np
from dyert import DYER,Dyert
HUNDA,TOKA=31.81,-5.70; ap=lambda aft,x,h:f'{x:.2f} {HUNDA-aft:.2f} {TOKA+h:.2f}'
g=json.load(open(f'{MOD}/B744_Exterior.gltf')); B=open(f'{MOD}/B744_Exterior.bin','rb').read()
def pragu(em):   # x dhe drejtimi i lëkurës te pragu, nga korniza
    n=next(n for n in g['nodes'] if n['name']==f'Door_{em}_korniza'); a=g['accessors'][g['meshes'][n['mesh']]['primitives'][0]['attributes']['POSITION']]; o=g['bufferViews'][a['bufferView']]['byteOffset']; P=np.frombuffer(B[o:o+12*a['count']],np.float32).reshape(-1,3)
    k=P[P[:,1]<P[:,1].min()+.12]; ana=np.sign(P[:,0].mean()); q=k[np.argsort(k[:,2])]; f=lambda S:S[np.argmax(abs(S[:,0]))]; h=len(q)//3; p0,p1=f(q[:h]),f(q[-h:]); m=(abs(p1[0])-abs(p0[0]))/(p1[2]-p0[2]); r=np.degrees(np.arctan(-m))*ana
    return -ana*(abs(p0[0])+abs(p1[0]))/2,r%360
def dera(sek,em,pos,rr,idx,ceil,gjer,ekstra=''): return f'[{sek}]\npos = {pos[0]:.2f} {pos[1]:.2f} {pos[2]:.2f} {rr:.2f}\ncode = (A:INTERACTIVE POINT OPEN:{idx}, percent) 90 >\nname = {em}\nceiling = {ceil}\nwidth = {gjer}\nembeddedStair = 0\n{ekstra}'
hiq=lambda s:f'[{s}]\nremove = 1\n'
def koka(icao,cargo,pref): return f'''[aircraft]
icaotype = {icao}
parkingbrakestest = 
nosegear = {79.13*.3048:.2f}
ceiling = 2.40
refueling = 0
battery = 1
pushbackraise = 1
pushbackdummyevent = 0
pushbackcheckengines = 0
ignoreicing = 0
iscargo = {cargo}
trafficcones = 1
preferredexit = {pref}
wingrootpos = 3.40 9.30 -2.00
wingtippos = 31.80 -14.70 0.50
fuelpos = {ap(31.89,13.91,4.50)}
waterpos = {ap(38.76,-.87,2.20)}
lavatorypos = {ap(48.77,0,2.67)}
gpupos = {ap(8.15,1.02,2.39)}
bypasspinpos = 0.15 {79.13*.3048+.25:.2f} -3.20
engine1pos = -20.97 -6.61 -2.13
engine2pos = -11.92 2.51 -3.11
engine3pos = 11.92 2.51 -3.11
engine4pos = 20.97 -6.61 -2.13
engine5pos = 0.00 0.00 0.00
engine6pos = 0.00 0.00 0.00
'''
def p(sek,i,em,ceil,w,ek=''):
    d=DYER[i]; x,r=pragu(d[0]); return dera(sek,em,(x,(d[2]+d[3])/2,d[4]),r,i,ceil,w,ek)
P='pigsEnabled = 0\n'
pax='\n'.join([koka('B744',0,0),p('exit1',1,'Door L2',1.9,1.05,P),p('exit2',9,'Door L5',1.9,1.05,P),hiq('exit3'),hiq('exit4'),p('service1',2,'Door R1',1.9,1.05,P),p('service2',13,'Door R5',1.9,1.05,P),p('cargo1',3,'Cargo Fwd',1.7,2.64,P+'uldcode = AKE\n'),p('cargo2',4,'Cargo Aft',1.7,2.64,P+'uldcode = AKE\n'),hiq('cargomain')])
# 747-400F: kufijtë e dyerve nga animacionet e modelit cargo
F='\n'.join([koka('B74F',1,0),dera('exit1','Door L1',(-2.88,22.25,-.60),6,0,1.9,1.05,P),hiq('exit2'),hiq('exit3'),hiq('exit4'),hiq('service1'),hiq('service2'),dera('cargo1','Cargo Fwd',(2.0,18.02,-2.72),0,3,1.7,2.64,P+'uldcode = AKE\n'),dera('cargo2','Cargo Aft',(1.95,-13.73,-2.72),0,4,1.7,2.64,P+'uldcode = AKE\n'),dera('cargomain','Main Deck Side Cargo',(-3.12,-13.43,-.66),0,1,3.0,3.40,P+'uldcode = PMC\n')])
# fspackagetool e lë jashtë gsx.cfg nga dosja SimObject, ndaj shkon me grup kopjimi (PackageDefinitions: gsx_B744, gsx_B744F)
for n,t in(('B744',pax),('B744F',F)): d=f'{ROOT}/projekti/PackageSources/gsx/{n}'; os.makedirs(d,exist_ok=True); open(d+'/gsx.cfg','w').write(t)
if __name__=='__main__': print('\n'.join(l for l in pax.split('\n') if l.startswith(('[','pos'))))
