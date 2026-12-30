"""Shkruan FMC/B744_MOTOR.js (kufijtë N1 dhe modeli i motorit) dhe provon motorin: python3 skripte/n1.py
Kufijtë: FCOM 747-400 CF6-80C2B1F (PI), sipas transkriptimit te "747-400 Ultimate Modification" (CC BY-NC-SA). Motori: engines.cfg dhe flight_model.cfg tanë."""
import re,json,os,math
R=os.path.expanduser('~/Projects/b744-msfs24/projekti/PackageSources/'); O=R+'SimObjects/Airplanes/FossWings_B744/'; C=open(O+'engines.cfg').read(); FL=open(O+'flight_model.cfg').read()
L=open('/mnt/ssd2/b744-burime/ultimate/747-400 Ultimate Modification_V2.01/plugins/xtlua_keysystems/scripts/B747.71.xt.autothrottle/B747.71.xt.autothrottle.lua').read()
v=lambda k,t=C: re.search(rf'^{k}\s*=\s*([^\n;]+)',t,re.M).group(1).strip()
def lua(emri):
    i=L.index('{',L.index('local '+emri+' =')); d=0
    for j in range(i,len(L)):
        d+=(L[j]=='{')-(L[j]=='}')
        if d==0: break
    t=re.sub(r'--[^\n]*','',L[i:j+1]); t=re.sub(r'\bn = 10,','',t); t=re.sub(r'(\w+) = ',r'"\1":',t).replace('nil','null')
    for _ in range(9): t=re.sub(r'\{((?:[^{}"]|\n)*)\}',r'[\1]',t)          # listat; tabelat me emra mbeten objekte
    t=re.sub(r'^\{(?=\s*[\[{])','[',t)
    if t[0]=='[' and t[-1]=='}': t=t[:-1]+']'
    return t
def lexo(emri):
    t=lua(emri)
    for _ in range(4): t=re.sub(r'"n1":\s*\{(.*?)\}\s*\}',lambda m:'"n1":['+m.group(1)+']}',t,flags=re.S)
    return json.loads(re.sub(r',(\s*[\]}])',r'\1',t))
def plot(r):                                          # qelizat bosh marrin vleren me te afert te rreshtit
    o=list(r); 
    for k in range(1,len(o)): o[k]=o[k-1] if o[k] is None else o[k]
    return o
GA=dict(t=lexo('GA_OAT'),h=lexo('GA_PA'),n=lexo('GA_T'),ai=lexo('GA_AI')); CL=dict(t=lexo('CL_TAT'),h=[1000*x for x in lexo('CL_ALT')],n=None,ai=lexo('CL_AI_E'),aw=lexo('CL_AI_EW'))
i=L.index('fill_rows({'); CL['n']=[plot([None if x.strip()=='nil' else float(x) for x in m.split(',')]) for m in re.findall(r'\{ n = 10, ([^}]*?) \}',L[i:L.index('})',i)])]
def mc():
    i=L.index('local MC_N1'); s=L[i:L.index('local MC_AI_ALT')]; o=[]
    for b in re.split(r'\{ alt = ',s)[1:]:
        num=lambda t:[float(x) for x in re.findall(r'-?\d+\.?\d*',t)]
        q=b.index('n1 =')+4; o.append(dict(h=float(b.split(',')[0]),t=num(re.search(r'tat = \{(.*?)\}',b).group(1)),v=num(re.search(r'kias = \{(.*?)\}',b).group(1)),n=[num(x) for x in re.findall(r'\{([^{}]*)\}',b[q:])]))
    return o
MC=dict(b=mc(),h=[1000*x for x in lexo('MC_AI_ALT')],ai=lexo('MC_AI_E'),aw=lexo('MC_AI_EW'))
assert len(GA['n'])==len(GA['t'])==17 and all(len(r)==13 for r in GA['n']) and len(CL['n'])==len(CL['t'])==19 and all(len(r)==10 for r in CL['n'])
assert len(MC['b'])>10 and all(len(b['n'])==len(b['v']) and all(len(r)==len(b['t']) for r in b['n']) for b in MC['b']),[(b['h'],len(b['n']),len(b['v'])) for b in MC['b']]
def T(k):
    t=[[float(x) for x in r.split(':')] for r in v(k).split(',')]; return t[0][1:],[r[0] for r in t[1:]],[r[1:] for r in t[1:]]
A,B=T('n1_and_mach_on_thrust_table'),T('corrected_airflow_table'); S,I,F=float(v('static_thrust')),float(v('inlet_area')),float(v('ThrustSpecificFuelConsumption'))
cd0,cdf,cl0=(float(v(k,FL)) for k in('drag_coef_zero_lift','drag_coef_flaps','lift_coef_at_drag_zero')); DF=[0,0,.08,.16,.38,.58,1]
D=dict(ga=GA,clb=CL,con=MC,motor=dict(S=S,I=I,F=F,idle=float(v('low_idle_n1')),mi=float(v('mach_influence_on_n1')),M=A[0],N=A[1],T=A[2],A=B[2]),aero=dict(clcd=[[cl0,round(cd0+cdf*d+(.0006 if d==0 else 0),4)] for d in DF],e=float(v('oswald_efficiency_factor',FL))))
open(R+'html_ui/Pages/VCockpit/Instruments/FossWings/B744/FMC/B744_MOTOR.js','w').write('// Krijuar nga skripte/n1.py; burimet dhe licenca: LICENSE-CREDITS.txt\nwindow.B744_MOTOR = '+json.dumps(D,separators=(',',':'))+';\n')
# --- prova e motorit
def lin(X,Y,x):
    if x<=X[0]: return Y[0]
    for i in range(1,len(X)):
        if x<=X[i]: return Y[i-1]+(Y[i]-Y[i-1])*(x-X[i-1])/(X[i]-X[i-1])
    return Y[-1]
d2=lambda X,Y,Z,x,y: lin(X,[lin(Y,r,y) for r in Z],x)
def atm(h): t=max(216.65,288.15-.0019812*h); return t,((t/288.15)**5.2559 if h<36089 else .22336*math.exp(-(h-36089)/20806))
def neto(cn,m,h):
    t,d=atm(h); r=1+.2*m*m; dt=d*r**3.5; th=t*r/288.15; a=math.sqrt(1.4*287.05*t)*3.28084; G=d2(A[1],A[0],A[2],cn,m)*S*dt
    return G-a*m*d2(B[1],B[0],B[2],cn,m)*I*dt/math.sqrt(th)/32.174,G,math.sqrt(th),t*r-273.15
if __name__=='__main__':
    print('kufiri              N1    CN1   neto lb')
    for h,m,k in((0,0,'TO'),(0,.25,'TO'),(5000,.42,'CLB'),(10000,.48,'CLB'),(20000,.7,'CLB'),(30000,.84,'CLB'),(35000,.84,'CLB'),(39000,.84,'CLB')):
        _,_,q,tat=neto(100,m,h); n=d2(GA['t'],GA['h'],GA['n'],atm(h)[0]-273.15,h) if k=='TO' else d2(CL['t'],CL['h'],CL['n'],tat,h); print(f'{k:4}{h:6} M{m:<5}{n:8.1f}{n/q:7.1f}{neto(n/q,m,h)[0]:9.0f}')
    for h,w,m in((29000,850e3,.84),(31000,800e3,.85),(35000,650e3,.85),(39000,540e3,.85)):
        cl=w/(1481*atm(h)[1]*m*m*5650); need=(cd0+.0009+(cl)**2/(math.pi*211.4**2/5650*.82))*1481*atm(h)[1]*m*m*5650/4; lo,hi=30,120
        for _ in range(40): c=(lo+hi)/2; lo,hi=(c,hi) if neto(c,m,h)[0]<need else (lo,c)
        x=neto(c,m,h); print(f'lundrim {h} {w:.0f} lb: L/D {w/4/need:.1f}, N1 {c*x[2]:.1f}, karburant gjithsej {4*F*x[1]:.0f} lb/h')
    print('ralanti neto:',[(h,round(neto(c,m,h)[0])) for h,m,c in((0,0,25),(3000,.35,34),(10000,.45,38),(25000,.7,43),(35000,.8,45))])
