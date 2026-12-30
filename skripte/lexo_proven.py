"""Lexon nga simulatori rezultatin e provës së kabinës (vetëm lexim): python3 skripte/lexo_proven.py"""
import re,json,struct,socket,sys,os
sys.path.insert(0,os.path.dirname(__file__)); from kutia import SC
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K=json.loads(re.search(r'const KLIK = (.*);\n',open(R+'/projekti/PackageSources/html_ui/Pages/VCockpit/Instruments/FossWings/B744/EFB/B744_KLIK.js').read())[1]); c=SC(); v={}
for k in K:
    i=k[0]; c.dergo(0x0C,struct.pack('<I',i)+f'L:B744_TR_{i}'.encode().ljust(256,b'\0')+b'number'.ljust(256,b'\0')+struct.pack('<IfI',4,0,0xFFFFFFFF)); c.dergo(0x0E,struct.pack('<IIIIIIII',i,i,0,1,0,0,0,0))
while len(v)<len(K):
    try: t,d=c.merr(3)
    except socket.timeout: break
    if t==8: v[struct.unpack_from('<I',d)[0]]=struct.unpack_from('<d',d,28)[0]
print('punojnë',sum(x==1 for x in v.values()),'| pa përgjigje',sum(x==2 for x in v.values()),'| pa provuar',sum(x==0 for x in v.values()))
for k in K:
    if v.get(k[0])==2: print(k[0],k[1],k[2],k[3],k[5][:4])
