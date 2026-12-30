"""Kontroll i paketës: layout.json, teksturat, nyjet dhe animacionet që përmend XML-ja, seksionet e karburantit/rrymës."""
import json,os,re,sys
P=sys.argv[1]; bad=0
def e(*a):
    global bad; bad+=1; print('GABIM',*a)
L={f['path'].lower():f['size'] for f in json.load(open(P+'/layout.json'))['content']}
F={os.path.relpath(os.path.join(d,f),P).lower():os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk(P) for f in fs}
for k,v in F.items():
    if k not in('layout.json','manifest.json') and L.get(k)!=v: e('layout',k,v,L.get(k))
for k in L: 
    if k not in F: e('mungon',k)
    if k.endswith(('.info','.py')): e('skedar i tepërt',k)
A=P+'/SimObjects/Airplanes/FossWings_B744/'; tx={x.lower() for x in os.listdir(A+'texture')}; mats=set()
for m in('B744_Exterior','B744_Interior','B744F_Exterior'):
    dm='../FossWings_B744F/model' if 'B744F' in m else 'model'; g=json.load(open(A+f'{dm}/{m}.gltf')); x=open(A+f'{dm}/{m}.xml').read(); N={n.get('name') for n in g['nodes']}; AN={a['name'] for a in g.get('animations',[])}; mats|={q['name'] for q in g['materials']}
    if len(N)!=len(g['nodes']): e('emra nyjesh të dyfishtë',m,len(g['nodes'])-len(N))
    for n in set(re.findall(r'Node="([^"]+)"',x))-N: e(m,'nyje',n)
    xa=set(re.findall(r'<ANIM_NAME>([^<]+)',x))
    for n in xa-AN: e(m,'animacion',n)
    for n in AN-xa: e(m,'animacion pa sjellje',n)
    for i in g.get('images',[]):
        u=i.get('uri','').replace('\\','/').split('/')[-1].lower()
        if u not in tx and u.split('.')[0] not in {t.split('.')[0] for t in tx}: e(m,'teksturë',u)
    print(m,'nyje',len(N),'anim',len(AN),'imazhe',len(g.get('images',[])),'bin',os.path.getsize(A+f'{dm}/{m}.bin')//2**20,'MB', 'uid',sum('ASOBO_unique_id' in n.get('extensions',{}) for n in g['nodes']))
x=open(A+'sound/sound.xml').read(); sn={t.lower() for t in os.listdir(A+'sound')}
for f in set(re.findall(r'FileName="([^"]+)"',x)):
    if f.lower()+'.wav' not in sn: e('zë',f)
AF=P+'/SimObjects/Airplanes/FossWings_B744F/'
for q in(A,AF):
    for f in('gsx.cfg','aircraft.cfg','flight_model.cfg','engines.cfg','systems.cfg','panel/panel.cfg','model/model.cfg','sound/sound.xml'):
        d=os.path.dirname(q+f)
        if not os.path.isdir(d) or os.path.basename(f).lower() not in [x.lower() for x in os.listdir(d)]: e('mungon',q[-16:]+f)
for t in re.findall(r'^texture = "(\w+)"',open(AF+'aircraft.cfg').read(),re.M):
    if not any(q.lower()=='texture.'+t.lower() for q in os.listdir(AF)): e('livery cargo pa dosje',t)
p=open(A+'panel/panel.cfg').read()
for t in re.findall(r'^texture *= *(\S+)',p,re.M):
    if t not in mats: e('ekran pa material',t)
s=open(A+'flight_model.cfg').read(); K={}
for k,i,b in re.findall(r'^(Tank|Line|Pump|Valve|Junction|Engine|APU|Trigger)\.(\d+) = (.*)$',s,re.M): K.setdefault(k,[]).append((int(i),dict(x.split(':',1) for x in b.split('#'))))
nm={d['Name'] for k in K if k!='Trigger' for _,d in K[k]}
for k in K:
    if sorted(i for i,_ in K[k])!=list(range(1,len(K[k])+1)): e('indekse me vrima',k)
for _,d in K['Line']:
    for q in('Source','Destination'):
        if d[q] not in nm: e('linjë',d)
ln={d['Name']:d for _,d in K['Line']}
for _,d in K['Tank']+K['Junction']:
    for q,side in(('InputOnlyLines','Destination'),('OutputOnlyLines','Source')):
        for l in filter(None,d.get(q,'').split(',')):
            if l not in ln or ln[l][side]!=d['Name']: e(d['Name'],q,l)
for _,d in K['Pump']:
    if ln[d['DestinationLine']]['Source']!=d['Name']: e('pompë',d)
for _,d in K['Trigger']:
    for t in re.findall(r'\w+\.(\w+)',d.get('EffectTrue','')+','+d.get('EffectFalse','')):
        if t not in nm: e('trigger',t)
for t in re.findall(r'^texture = "(\w+)"',open(A+'aircraft.cfg').read(),re.M):
    d=next((q for q in os.listdir(A) if q.lower()=='texture.'+t.lower()),None)
    if not d: e('livery pa dosje',t); continue
    base={x.split('.')[0] for x in tx}; f=[x.lower() for x in os.listdir(A+d)]
    if not any(x.startswith('exterior_fuselage_paint_albd') for x in f): e('livery pa trup',t)
    for x in f:
        if x.split('.')[0] not in base and x!='texture.cfg': e('teksturë liverie e panjohur',t,x)
    print('livery',t,len(f),'skedarë')
for u in re.findall(r'(FossWings/\S+?\.html)',open(A+'panel/panel.cfg').read()):
    if not os.path.exists(P+'/html_ui/Pages/VCockpit/Instruments/'+u): e('instrument',u)
# rryma dhe pompat: gabimet që e lanë avionin pa motorë
sy=open(A+'systems.cfg').read(); fm=open(A+'flight_model.cfg').read(); qf=set(re.findall(r'CIRCUIT_FUEL_PUMP:(\d+)#',sy))
for n,lo,hi,mv in re.findall(r'^circuit\.(\d+) = .*?Power:([\d.]+),([\d.]+),([\d.]+)',sy,re.M):
    if not 18<=float(mv)<=24 or float(lo)>float(hi): e('qark me tension minimal të gabuar',n,mv)
for n,t,ix in re.findall(r'^Pump\.(\d+) = .*?Type:(\w+)#Index:(\d+)',fm,re.M):
    if t=='Electric' and ix not in qf: e('pompë pa qark',n,ix)
if len(re.findall('Type:EngineDriven',fm))<4: e('motorë pa ushqim me thithje')
print('gabime',bad)
