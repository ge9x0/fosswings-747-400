"""Makes thumbnails."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *; from PIL import Image
for k in('KLM','QFA','UAL','UBG',''):
    im=Image.open(f'{ROOT}/pamje/livery_{k or "KLM"}_a.png').convert('RGB'); d=f'{SIM}/texture'+(f'.{k}' if k else '')
    for n,(w,h) in dict(thumbnail=(720,405),thumbnail_button=(830,260),thumbnail_side=(930,340),thumbnail_small=(600,216)).items():
        s=max(w/im.width,h/im.height); q=im.resize((round(im.width*s),round(im.height*s)),1); x,y=(q.width-w)//2,(q.height-h)//2; q.crop((x,y,x+w,y+h)).save(f'{d}/{n}.png')
