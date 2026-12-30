"""Pamje e çdo liverie: glTF i përkohshëm me teksturat e dosjes texture.X -> pamje/livery_X.png"""
import subprocess as _sp
if _sp.run(['pgrep','-f','FlightSimulator2024.exe'],capture_output=True).stdout: raise SystemExit('MSFS është hapur: renderimi do të mbushte RAM-in')
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from perbashket import *; import json,subprocess
from concurrent.futures import ThreadPoolExecutor
BL=os.path.expanduser('~/Apps/blender-4.5.18-linux-x64/blender')
def nje(k):
    g=json.load(open(MOD+'/B744_Exterior.gltf')); d=f'{SIM}/texture.{k}'; have=set(os.listdir(d)) if k else set()
    g['images']=[i for i in g['images']]
    for i in g['images']:
        n=i['uri'].replace('\\','/').split('/')[-1]; i['uri']=(f'../texture.{k}/' if n in have else '../texture/')+n
    f=f'{MOD}/_pamje_{k}.gltf'; json.dump(g,open(f,'w'))
    a=dict(gltf=[f],out=f'{ROOT}/pamje/livery_{k or "BAZE"}_',res=[1280,720],cams={'a':[[-46,9,46],[0,3.5,2],38]},sun=3.2)
    r=subprocess.run(['nice',BL,'-b','-P',f'{ROOT}/skripte/render.py','--',json.dumps(a)],capture_output=True,text=True); os.remove(f); return k,r.returncode,r.stderr[-200:]
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(nje,sys.argv[1:]): print(r)
