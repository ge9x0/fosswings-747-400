"""Ekzekuton çdo kod RPN të dy modeleve me një simulator të rremë: kap stivë bosh, if{ pa mbyllur, vlera të mbetura; pastaj provon logjikën e re."""
import re,os,math,sys
os.chdir(os.path.expanduser('~/Projects/b744-msfs24')); M='projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/model/'
un=lambda s:s.replace('&gt;','>').replace('&lt;','<').replace('&amp;','&')
TOK=re.compile(r'\(\*.*?\*\)|\(>?[A-Z]:[^)]*\)|els\{|if\{|\}|[^\s{}]+')
OP2={'+':lambda a,b:a+b,'-':lambda a,b:a-b,'*':lambda a,b:a*b,'/':lambda a,b:a/b if b else 0,'%':lambda a,b:math.fmod(a,b) if b else 0,'min':min,'max':max,'==':lambda a,b:float(abs(a-b)<1e-9),'!=':lambda a,b:float(abs(a-b)>=1e-9),'<':lambda a,b:float(a<b),'>':lambda a,b:float(a>b),'<=':lambda a,b:float(a<=b),'>=':lambda a,b:float(a>=b),'and':lambda a,b:float(bool(a) and bool(b)),'or':lambda a,b:float(bool(a) or bool(b)),'pow':lambda a,b:a**b,'&':lambda a,b:int(a)&int(b),'|':lambda a,b:int(a)|int(b)}
OP1={'cos':math.cos,'sin':math.sin,'!':lambda a:float(not a),'neg':lambda a:-a,'/-/':lambda a:-a,'abs':abs,'near':lambda a:float(round(a)),'flr':math.floor,'int':int,'sqrt':lambda a:math.sqrt(max(a,0)),'dnor':lambda a:a%360,'cei':math.ceil}
class Gab(Exception): pass
def norm(k): return re.sub(r'\s*,.*','',k).strip()
def nis(c,V):
    T=TOK.findall(c); st=[]; R={}; ev=[]
    def pop():
        if not st: raise Gab('stivë bosh')
        return st.pop()
    def blok(i):   # kthen indeksin e } që mbyll bllokun
        n=1
        while n:
            if i>=len(T): raise Gab('if{ pa }')
            n+=T[i] in('if{','els{'); n-=T[i]=='}'; i+=1
        return i
    def ec(i,j):
        while i<j:
            t=T[i]; i+=1
            if t.startswith('(*'): continue
            if t.startswith('(>'):
                k=norm(t[2:-1])
                if k[0]=='K':
                    m=re.match(r'K:(\d):',k); n=int(m[1]) if m else (1 if st else 0); ev.append((re.sub(r'K:\d:','K:',k),[pop() for _ in range(n)][::-1]))
                elif k[0]=='H': ev.append((k,[]))
                else: V[k]=pop(); ev.append((k,[V[k]]))
            elif t[0]=='(' and re.match(r'\([A-Z]:',t): st.append(float(V.get(norm(t[1:-1]),0)))
            elif t=='if{':
                e=blok(i); q=pop(); els=e<len(T) and T[e]=='els{'; e2=blok(e+1) if els else e
                if q: ec(i,e-1)
                elif els: ec(e+1,e2-1)
                i=e2
            elif t in OP2: b=pop(); a=pop(); st.append(OP2[t](a,b))
            elif t in OP1: st.append(OP1[t](pop()))
            elif t=='d': st.append(st[-1]) if st else pop()
            elif t=='r': b=pop(); a=pop(); st.extend([b,a])
            elif t=='p': pop()
            elif t=='?': q=pop(); b=pop(); a=pop(); st.append(a if q else b)
            elif t=='quit': return
            elif re.fullmatch(r's\d+',t): R[t[1:]]=st[-1] if st else pop()
            elif re.fullmatch(r'sp\d+',t): R[t[2:]]=pop()
            elif re.fullmatch(r'l\d+',t): st.append(R[t[1:]])
            elif re.fullmatch(r'-?(\d+\.?\d*|\.\d+)(e-?\d+)?',t): st.append(float(t))
            else: raise Gab('fjalë e panjohur '+t)
    ec(0,len(T)); return st,ev
bad=0; n=0; KOD={}
for f in('Exterior','Interior'):
    x=open(M+f'B744_{f}.xml').read()
    for cid,b in re.findall(r'<Component ID="([^"]*)"[^>]*>(.*?)</Component>',x,re.S):
        for tag,c in re.findall(r'<(\w*CODE)>([^<]*)</',b):
            c=un(c); KOD.setdefault((cid,tag),c); val=tag in('ANIM_CODE','EMISSIVE_CODE','VISIBILITY_CODE')
            for d in(0,1,2,50):
                n+=1
                try:
                    V=type('V',(dict,),{'get':lambda s,k,z=0,d=d:dict.get(s,k,d)})(); st,_=nis(c,V)
                    if val and len(st)<1: raise Gab(f'asnjë vlerë')
                    if val and len(st)!=1: raise Gab(f'{len(st)} vlera')
                except (Gab,KeyError,OverflowError) as e: bad+=1; print('GABIM',cid,tag,repr(e),c[:170]) if bad<15 else 0; break
print('ekzekutime',n)
def ok(t,c,x=''):
    global bad; print(('OK    ' if c else 'GABIM ')+t,'' if c else x); bad+=not c
def duket(V): return sorted(k[0][7:] for k,c in KOD.items() if k[1]=='VISIBILITY_CODE' and k[0].startswith('SCREEN_') and nis(c,dict(V))[0][0])
P='L:B744_flt_inst_%s_display_sel_dial_pos'; B={P%'capt_inbd':1,P%'fo_inbd':1,P%'capt_lwr':1,P%'fo_lwr':1}
ok('NORM: çdo ekran i veti',duket(B)==['EICAS2','ND1','ND2'],duket(B))
ok('capt INBD PFD, F/O INBD EICAS',duket({**B,P%'capt_inbd':2,P%'fo_inbd':2})==['EICAS2','ND1_PFD1','ND2_EICAS2'])
for a,b,r in((2,1,'EICAS2_ND1'),(1,0,'EICAS2_ND2'),(0,1,'EICAS2_EICAS1'),(1,2,'EICAS2_EICAS1'),(2,0,'EICAS2_ND1'),(2,2,'EICAS2_ND1'),(0,0,'EICAS2_ND2')):
    d=duket({**B,P%'capt_lwr':a,P%'fo_lwr':b}); ok(f'LWR {a}/{b}: vetëm {r}',d==[r,'ND1','ND2'] ,d)
V={}; nis(KOD['B744_INIT','UPDATE_CODE'],V); ok('nisja: selektorët në NORM dhe burimet e F/O te R',all(V[k]==1 for k in B) and V['L:B744_flt_inst_irs_src_fo_sel_dial_pos']==2,V)
_,e=nis(KOD['B744_LIDHJE','UPDATE_CODE'],V); ok('burimet: ADC 0/2, IRS 0/2',[V['L:B748_Air_Data_Source_Knob_State:1'],V['L:B748_Air_Data_Source_Knob_State:2'],V['L:B748_IRS_Source_Knob_State:1'],V['L:B748_IRS_Source_Knob_State:2']]==[0,2,0,2])
K=lambda e,n:[a for k,a in e if k=='K:'+n]; ok('volumi 70 dërgohet një herë',K(e,'COM1_VOLUME_SET')==[[70.0]] and not K(nis(KOD['B744_LIDHJE','UPDATE_CODE'],V)[1],'COM1_VOLUME_SET'),e)
V['L:B744_AUD_L_vor_adf']=1; e=nis(KOD['B744_LIDHJE','UPDATE_CODE'],V)[1]; ok('VOR/ADF: identi i VOR L',len(K(e,'RADIO_VOR1_IDENT_TOGGLE'))==1 and not K(e,'RADIO_ADF_IDENT_TOGGLE'),e)
ok('nisja: STBY IGN NORM, AUTO IGN BOTH, EQUIP COOLING NORM',all(V[f'L:B744_{k}_sel_dial_pos']==1 for k in('electrical_stby_ignit','electrical_auto_ignit','air_equip_cooling')))
c=next(c for (n,t),c in KOD.items() if 'K:GEAR_UP' in c); ok('leva e rrotave e bllokuar në tokë, LOCK OVRD e liron',not K(nis(c,{'A:SIM ON GROUND':1})[1],'GEAR_UP') and K(nis(c,{'A:SIM ON GROUND':1,'L:B744_gear_lock_ovrd_position':1})[1],'GEAR_UP')!=[] and K(nis(c,{})[1],'GEAR_UP')!=[])
u=[c for (n,t),c in KOD.items() if n=='CLK_661']; W={'A:LIGHT BEACON':0}; e=nis(u[0],W)[1]; ok('BEACON OFF → BOTH ndez',K(e,'BEACON_LIGHTS_SET')==[[1.0]],(u,e))
CK=lambda n,t='LEFT_SINGLE_CODE': KOD[n,t]
V={}; nis(KOD['B744_INIT','UPDATE_CODE'],V); T0={'E:SIMULATION TIME':100}
for k,v in T0.items(): V[k]=v
nis(CK('CLK_378'),V); ok('RTP L: HF L zgjidhet',V['L:B744_RTP_L']==4)
nis(CK('CLK_430','CLOCKWISE_CODE'),V); nis(CK('CLK_539','CLOCKWISE_CODE'),V); ok('HF: rrotullat 5598 -> 5699 kHz',V['L:B744_HF_S_1']==5699,V['L:B744_HF_S_1'])
nis(CK('CLK_539','CLOCKWISE_CODE'),V); ok('HF: dy shifrat e fundit pa bartje',V['L:B744_HF_S_1']==5600,V['L:B744_HF_S_1'])
V['L:B744_HF_S_1']=2050; nis(CK('CLK_430','ANTICLOCKWISE_CODE'),V); ok('HF: brezi 2-30 MHz',V['L:B744_HF_S_1']==29950,V['L:B744_HF_S_1'])
nis(CK('CLK_377'),V); ok('HF: ndërrimi',(V['L:B744_HF_A_1'],V['L:B744_HF_S_1'])==(29950,8891)); nis(CK('CLK_377'),V); ok('  bllokuar për 1 s',V['L:B744_HF_A_1']==29950); V['E:SIMULATION TIME']=102; nis(CK('CLK_377'),V); ok('  pastaj punon',V['L:B744_HF_A_1']==8891)
nis(CK('CLK_376'),V); ok('AM te HF L',V['L:B744_HF_AM_1']==1); V['L:B744_RTP_L_OFF']=1; nis(CK('CLK_382'),V); ok('RTP i fikur nuk zgjedh',V['L:B744_RTP_L']==4); V['L:B744_RTP_L_OFF']=0
nis(CK('CLK_380'),V); ok('RTP OFF mbahet, nuk fiket menjëherë',V['L:B744_RTP_L_OFB']==1 and V['L:B744_RTP_L_OFF']==0); nis(CK('CLK_380','LEFT_LEAVE_CODE'),V)
nis(CK('CLK_685','CLOCKWISE_CODE'),V); nis(CK('CLK_687','ANTICLOCKWISE_CODE'),V); ok('PTT L dhe C veç e veç',(V['L:B744_PTT_L'],V['L:B744_PTT_C'],V.get('L:B744_PTT_R',0))==(1,-1,0))
W=dict(V); W['L:B744_AUD_L_vhf_L']=0; W['L:B744_XMT_L']=0; W['L:B744_RX_1']=-1; e=nis(KOD['B744_LIDHJE','UPDATE_CODE'],W)[1]; ok('mikrofoni i zgjedhur dëgjon pa dritën e gjelbër',K(e,'COM1_RECEIVE_SELECT')==[[1.0]],K(e,'COM1_RECEIVE_SELECT'))
W['L:B744_toggle_switch_position_14']=-1; e=nis(KOD['B744_LIDHJE','UPDATE_CODE'],W)[1]; ok('OBS AUDIO CAPT heq panelin L',K(e,'COM1_RECEIVE_SELECT')==[[0.0]],K(e,'COM1_RECEIVE_SELECT'))
W=dict(V); W['L:B744_AUD_L_app_mkr']=1; W['L:B744_ap_L_app_rcvr_sel_dial_pos']=2; e=nis(KOD['B744_LIDHJE','UPDATE_CODE'],W)[1]; ok('APP R: identi i ILS R, jo MKR',len(K(e,'RADIO_VOR4_IDENT_TOGGLE'))==1 and not K(e,'RADIO_VOR3_IDENT_TOGGLE') and not K(e,'MARKER_SOUND_TOGGLE'),e)
W['L:B744_ap_L_app_rcvr_sel_dial_pos']=3; e=nis(KOD['B744_LIDHJE','UPDATE_CODE'],W)[1]; ok('APP MKR: vetëm marker',len(K(e,'MARKER_SOUND_TOGGLE'))==1,e)
W={}; e=nis(CK('CLK_591'),W)[1]; ok('kapaku i mbyllur: DRIVE DISC nuk vepron, kapaku hapet',W=={'L:B744_button_switch_cover_position_10':1.0} or not any(k=='L:B744_DRV_1' for k,_ in e),e); e2=nis(CK('CLK_591'),W)[1]; ok('  i hapur: vepron',e2!=e and len(e2)>0,e2)
KP=sum('button_switch_cover_position' in c and n not in('CLK_%03d'%i for i in list(range(550,555))+list(range(559,573))+[547]) for (n,t),c in KOD.items() if t=='LEFT_SINGLE_CODE'); ok('20 çelësa me roje',KP==20,KP)
nis(CK('CLK_545','CLOCKWISE_CODE'),V); V['L:B744_light_map_rheostat_captain']=1; e=nis(KOD['B744_DRITA','UPDATE_CODE'],V)[1]; ok('drita e hartës ndryshon drejtim',[100.0,10.0] in K(e,'LIGHT_POTENTIOMETER_SET') and [100.0,7.0] not in K(e,'LIGHT_POTENTIOMETER_SET'),K(e,'LIGHT_POTENTIOMETER_SET'))
off={i:c for (n,t),c in KOD.items() for i in [n] if t=='EMISSIVE_CODE' and '(L:B744_RTP_L_OFF) ! (L:B744_RTP_L) 1 == (L:B744_RTP_L) 4 == or ! ' in c}; ok('drita OFFSIDE e RTP L ekziston',len(off)>=1,len(off))
if off:
    c=next(iter(off.values())); o=lambda **x: nis(c,{'L:B744_PWR':1,'L:B744_RTP_L':1,'L:B744_RTP_R':2,'L:B744_RTP_C':3,**{'L:B744_RTP_'+k:v for k,v in x.items()}})[0][0]>0; ok('OFFSIDE: normale fikur, L te VHF C ndez, C te VHF L ndez',(o(),o(L=3),o(C=1),o(R=1,R_OFF=1))==(False,True,True,False),(o(),o(L=3),o(C=1)))
g=KOD['B744_GPWS','UPDATE_CODE']; NR='A:PLANE ALT ABOVE GROUND MINUS CG'
def gp(**x):
    V={NR:x.get('ra',400),'A:VERTICAL SPEED':x.get('vs',-700),'A:AIRSPEED INDICATED':x.get('ias',150),'A:GEAR HANDLE POSITION':x.get('gear',1),'A:FLAPS HANDLE INDEX':x.get('fl',6),'A:NAV HAS GLIDE SLOPE:3':1,'A:NAV GLIDE SLOPE ERROR:3':x.get('gs',0),'A:INDICATED ALTITUDE':x.get('alt',400),'L:B744_GP_TO':x.get('to',0),'L:B744_GP_PK':x.get('pk',400),'L:B744_button_switch_position_3':x.get('inh',0),'L:B744_button_switch_position_4':x.get('fo',0),'L:B744_button_switch_position_5':x.get('go',0),'L:B744_TCF':x.get('tcf',0),'L:B744_button_switch_position_6':x.get('tovr',0),'A:SIM ON GROUND':x.get('gnd',0)}
    nis(g,V); return V['L:B744_GPWS'],V
for t,x,r in(('afrim normal',{},0),('rrota lart, 150 kt',dict(gear=0),3),('rrota lart, 230 kt',dict(gear=0,ias=230),5),('GEAR OVRD',dict(gear=0,go=1),0),('flaps 10',dict(fl=3,ra=200),4),('flaps 10, 200 kt',dict(fl=3,ias=200),5),('FLAP OVRD',dict(fl=3,ra=200,fo=1),0),
  ('nën glideslope 2 pika',dict(gs=-.82),7),('mbi glideslope',dict(gs=.82),0),('G/S INHIBIT',dict(gs=-.82,inh=1),0),('humbje 60 ft pas ngritjes',dict(to=1,gear=0,pk=460),6),('ngjitje pas ngritjes',dict(to=1,gear=0,vs=2000,ias=170),0),('sink rate',dict(vs=-1800),1),('pull up',dict(vs=-3500),2),('në tokë',dict(gnd=1,gs=-.9),0),('nën kufirin e terrenit',dict(tcf=1,ra=300),5),('TERR OVRD',dict(tcf=1,ra=300,tovr=1),0),('terreni në ngjitje',dict(tcf=1,ra=300,vs=500),0),('terreni pas ngritjes',dict(tcf=1,ra=300,to=1),0)): v,_=gp(**x); ok('GPWS '+t,v==r,v)
ok('G/S INHIBIT hiqet mbi 1000 ft',gp(ra=1200,inh=1)[1]['L:B744_GSI']==0 and gp(gs=-.82,inh=1)[1]['L:B744_button_switch_position_3']==0)
w=KOD['B744_FSHIRESE','UPDATE_CODE']; bk=[m for m in re.findall(r'\((A:[^,)]*VOLTAGE[^,)]*|L:[^)]*)',w)]; V={'E:SIMULATION TIME':0}
for b in bk: V.setdefault(b,0)
for b in bk:
    if 'VOLTAGE' in b or 'PWR' in b: V[b]=28 if 'VOLT' in b else 1
sw='L:B744_antiice_wndshlsd_wiper_L_sel_dial_pos'; V[sw]=1; kr=lambda n:[(V.__setitem__('E:SIMULATION TIME',V['E:SIMULATION TIME']+1/30),nis(w,V),V.get('L:B744_WPP_L',0))[2] for _ in range(n)]
h=kr(300); a0=V.get('L:B744_WPS',0); V[sw]=0; h2=kr(90); ok('fshirësja LOW: 10 s = 7-8 cikle, 14-16 zëra',max(h)>.9 and 14<=a0<=16,(max(h),a0)); ok('fshirësja ndalet në pushim',h2[-1]==0 and max(h2)<=1,h2[-3:]); ok('fshirësja R nuk lëviz',V.get('L:B744_WPP_R',0)==0)
print('KALUAN' if not bad else f'{bad} GABIME'); sys.exit(bool(bad))
