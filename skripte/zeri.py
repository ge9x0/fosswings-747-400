"""Zërat origjinalë (paketa FMOD e Matt726) -> WAV 16-bit mono + sound.xml me WwiseData=False."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import subprocess,wave,numpy as np
from concurrent.futures import ThreadPoolExecutor
from perbashket import *
SRC=f'{ROOT}/zeri/burim'; DST=SIM+'/sound'; os.makedirs(DST,exist_ok=True); SR=44100
def lexo(f,af=''):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'{SRC}/{f}.ogg']+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True); assert r.returncode==0,(f,r.stderr[:200]); return np.frombuffer(r.stdout,np.float32).copy()
def shkr(n,x,peak=.8):
    x=x*(peak/max(1e-6,np.abs(x).max())); w=wave.open(f'{DST}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def loop(x,s=.35):
    k=int(min(s*SR,len(x)//4)); t=np.linspace(0,np.pi/2,k); y=x[:len(x)-k].copy(); y[:k]=x[:k]*np.sin(t)+x[len(x)-k:]*np.cos(t); return y   # mbyllje pa kërcitje
LOOP={'eng_idle':'engineGE/geidle','eng_whine':'engineGE/gewhine','eng_roar':'engineGE/geroar','eng_intake':'engineGE/geintake','eng_exh':'engineGE/geexaust','apu':'apu/apu','roll':'ambience/groundroll','wind':'ambience/wind2','rev':'engine_other/rev','flaps':'ambience/slats_transit','geartr':'ambience/nose_transit','hyd':'ambience/Hydraulic_LO','pack':'ambience/pack_ext','avion':'cockpit/avionics_new'}
ONE={'eng_start':'engineGE/gestart2','eng_spool':'engineGE/gestart1','eng_shut':'engineGE/geshut','apu_start':'apu/apu_start','apu_stop':'apu/apu_stop','td1':'ambience/touchdown','td2':'ambience/touchdown2','flaplev':'cockpit/flap1_2','gearlev':'cockpit/gear_lever2_1','klik1':'cockpit/button','klik2':'cockpit/switch1_1','pbrk':'cockpit/park_brake_set','mcaut':'warnings/master_caution','mwarn':'warnings/master_warning_new','zjarr':'warnings/fire','apdis':'warnings/autopilot_disco','stall':'warnings/stall','ovsp':'warnings/master_warning','sink':'warnings/sinkrate','pull':'warnings/pullup','lowgear':'warnings/toolowgear','bank':'warnings/bankangle','mins':'warnings/minimums','appmin':'warnings/approaching_minimums','lowflap':'warnings/toolowflaps','lowterr':'warnings/toolowterrain','dsink':'warnings/dontsinkcurrent','gslope':'warnings/glideslope','wiper':'ambience/wipers1','chime':'warnings/hichime',
 'tc1':'warnings/traffic_traffic','tc2':'warnings/climb','tc3':'warnings/descend','tc4':'warnings/maintain_vs','tc5':'warnings/monitor_vs','tc6':'warnings/clear_of_conflict','tc7':'warnings/adjust_vs','tc8':'warnings/increase_climb','tc9':'warnings/increase_descent','tc10':'warnings/climb_now','tc11':'warnings/descend_now','tc12':'warnings/crossing_climb','tc13':'warnings/crossing_descend'}
for h in(2500,1000,500,400,300,200,100,50,40,30,20,10): ONE[f'h{h}']=f'warnings/{h}'
VOL={'wiper':.35,'avion':.25,'hyd':.4,'pack':.4}
def nje(a):
    n,f,l=a; x=lexo(f); y=loop(x) if l else x; shkr(n,y,VOL.get(n,.8))
    if n.startswith('eng_') : z=lexo(f,'lowpass=f=1800,lowpass=f=3200' if n!='eng_whine' else 'lowpass=f=5000'); shkr(n+'_in',loop(z) if l else z,.55)
with ThreadPoolExecutor(4) as ex: list(ex.map(nje,[(n,f,1) for n,f in LOOP.items()]+[(n,f,0) for n,f in ONE.items()]))
# tonet e interfonit (350+440 Hz dhe 440+480 Hz, sipas manualit), zhurma HF dhe uji i xhamave: të sintetizuara nga ne
_t=np.arange(SR*2)/SR; _r=np.random.default_rng(744); ton=lambda a,b: np.sin(2*np.pi*a*_t)+np.sin(2*np.pi*b*_t)
def zhurme(lo,hi,s=6):
    n=SR*s; X=np.fft.rfft(_r.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,n)
shkr('dial',ton(350,440),.3); shkr('ring',ton(440,480),.3)
_k=np.arange(SR*6)/SR; shkr('hfst',zhurme(300,2700)*(.75+.25*np.sin(2*np.pi*_k/3)),.35); shkr('washer',zhurme(900,6000,2),.3)
N1='TURB ENG N1'
pc=lambda k,v,u,i,pts:f'<{k} SimVar="{v}" Units="{u}"'+(f' Index="{i}"' if i is not None else '')+'>'+''.join(f'<Point SimValue="{a}" Output="{b}"/>' for a,b in pts)+f'</{k}>'
def S(ev,f,attr='',body='',vp=None): return f'\t\t<Sound WwiseData="false" WwiseEvent="{ev}" FileName="{f}" {attr}'+(f' ViewPoint="{vp}"' if vp else '')+(f'>{body}</Sound>' if body else '/>')
# shtresat e motorit sipas N1: (slot, skedar, vëllimi, lartësia)
LAY=[('combustion','eng_idle',[(0,0),(8,35),(25,70),(45,45),(70,15),(110,5)],[(0,.55),(25,1),(110,1.6)]),
 ('jet_whine','eng_whine',[(0,0),(12,12),(25,40),(55,60),(90,65),(110,70)],[(0,.35),(25,.62),(60,1),(110,1.55)]),
 ('prop','eng_intake',[(0,0),(30,5),(60,40),(90,85),(110,100)],[(0,.6),(60,.9),(110,1.15)]),
 ('non_combustion','eng_roar',[(0,0),(40,8),(70,45),(95,95),(110,100)],[(0,.7),(70,.95),(110,1.15)]),
 ('rotor','eng_exh',[(0,0),(20,20),(50,40),(80,80),(110,100)],[(0,.7),(50,.9),(110,1.2)])]
st,tr=[],[]
for n in(1,2,3,4):
    for sl,f,v,p in LAY:
        for vp,s,k in(('Outside','',1),('Inside','_in',.5)):
            st.append(S(f'eng{n}_{sl}',f+s,f'EngineIndex="{n}" StateOff="true" StateStart="true" StateOn="true" Continuous="true" FadeOutType="1" FadeOutTime="0.5"'+(' FullScaleDistance="120"' if vp=='Outside' else ''),pc('PitchCurve',N1,'PERCENT',n,p)+pc('VolumeCurve',N1,'PERCENT',n,[(a,round(b*k,1)) for a,b in v]),vp))
    st.append(S(f'eng{n}_starter','eng_spool',f'EngineIndex="{n}" StateOff="false" StateStart="true" StateOn="false" Continuous="false"'))
    tr.append(S(f'eng{n}_combustion_start','eng_start',f'EngineIndex="{n}" StateFrom="Start" StateTo="On"')); tr.append(S(f'eng{n}_shutdown','eng_shut',f'EngineIndex="{n}" StateFrom="On" StateTo="Off"'))
R=lambda a,b=None:'<Range'+(f' LowerBound="{a}"' if a is not None else '')+(f' UpperBound="{b}"' if b is not None else '')+'/>'
Q=lambda v,u,a=None,b=None,i=None:f'<Requires SimVar="{v}" Units="{u}"'+(f' Index="{i}"' if i is not None else '')+f'>{R(a,b)}</Requires>'
QL=lambda v,a=None,b=None:f'<Requires LocalVar="{v}">{R(a,b)}</Requires>'
sv=lambda v,u,i=None:f'SimVar="{v}" Units="{u}"'+(f' Index="{i}"' if i is not None else ''); lv=lambda v:f'LocalVar="{v}"'
C='Continuous="true" FadeOutType="1" FadeOutTime="0.6"'; O='Continuous="false"'; s=[]
s.append(S('custom_misc_sound_01','apu',f'{C} '+sv('APU PCT RPM','PERCENT'),R(60)+pc('PitchCurve','APU PCT RPM','PERCENT',None,[(60,.7),(100,1)])+pc('VolumeCurve','APU PCT RPM','PERCENT',None,[(60,10),(100,60)])))
s.append(S('custom_misc_sound_02','apu_start',f'{O} '+sv('APU PCT RPM','PERCENT'),R(1,58)+QL('XMLVAR_APU_StarterKnob_Pos',1)))
s.append(S('custom_misc_sound_03','apu_stop',f'{O} '+sv('APU PCT RPM','PERCENT'),R(5,90)+QL('XMLVAR_APU_StarterKnob_Pos',None,0)))
s.append(S('custom_misc_sound_04','rev',f'{C} '+sv('TURB ENG REVERSE NOZZLE PERCENT','PERCENT',2),R(20)+pc('VolumeCurve',N1,'PERCENT',2,[(25,0),(50,50),(90,100)])))
s.append(S('custom_misc_sound_05','flaps',f'Continuous="true" ContinuousStopDelay="0.4" FadeOutType="1" FadeOutTime="0.4" '+sv('TRAILING EDGE FLAPS LEFT PERCENT','PERCENT')+' Derived="true" AbsoluteValue="true"',R(.2)))
s.append(S('custom_misc_sound_06','geartr',f'{C} '+sv('GEAR TOTAL PCT EXTENDED','PERCENT'),R(2,98)))
s.append(S('custom_misc_sound_07','pack',f'{C} '+lv('B744_PACK_FLOW'),R(.5),'Outside'))
s.append(S('custom_misc_sound_08','avion',f'{C} '+lv('B744_PWR'),R(.5),'Inside'))
s.append(S('custom_instrument_sound_01','klik1',f'{O} '+lv('B744_CLK'),'','Inside'))
s.append(S('custom_instrument_sound_02','flaplev',f'{O} '+sv('FLAPS HANDLE INDEX','NUMBER'),'','Inside'))
s.append(S('custom_instrument_sound_03','gearlev',f'{O} '+sv('GEAR HANDLE POSITION','BOOL'),'','Inside'))
s.append(S('custom_instrument_sound_04','pbrk',f'{O} '+sv('BRAKE PARKING POSITION','BOOL'),'','Inside'))
RA='PLANE ALT ABOVE GROUND MINUS CG'
for i,h in enumerate((2500,1000,500,400,300,200,100,50,40,30,20,10),1): s.append(S(f'custom_warning_cockpit_sound_{i:02d}',f'h{h}',f'{O} '+sv(RA,'FEET'),R(h-(3 if h<100 else 12),h)+Q('VERTICAL SPEED','FEET PER MINUTE',None,-60)+QL('B744_PWR',.5),'Inside'))
W='custom_warning_headset_sound_%02d'
s.append(S(W%1,'mcaut',f'{O} '+lv('B744_MC'),R(.5),'Inside')); s.append(S(W%2,'mwarn',f'{O} '+lv('B744_MW'),R(.5),'Inside'))
s.append(S(W%3,'zjarr',f'{C} '+lv('B744_FIRE'),R(.5),'Inside')); s.append(S(W%4,'apdis',f'{O} '+sv('AUTOPILOT MASTER','BOOL'),R(None,.5)+QL('B744_PWR',.5),'Inside'))
AIR=Q('SIM ON GROUND','BOOL',None,.5)+QL('B744_PWR',.5)
s.append(S(W%5,'sink',f'{O} '+lv('B744_GPWS'),R(.5,1.5)+AIR,'Inside')); s.append(S(W%6,'pull',f'{C} '+lv('B744_GPWS'),R(1.5,2.5)+AIR,'Inside')); s.append(S(W%7,'lowgear',f'{O} '+lv('B744_GPWS'),R(2.5,3.5)+AIR,'Inside'))
s.append(S(W%8,'bank',f'{O} '+sv('PLANE BANK DEGREES','DEGREES')+' AbsoluteValue="true"',R(36)+AIR,'Inside'))
for n,f,k in((9,'lowflap',4),(10,'lowterr',5),(11,'dsink',6),(12,'gslope',7)): s.append(S(W%n,f,f'{O} '+lv('B744_GPWS'),R(k-.5,k+.5)+AIR,'Inside'))
# TCAS dhe minimumet: B744_400.js i nxjerr nga avionika te L:B744_TCAS dhe L:B744_MINS. Vendet kanë numra 01-12 për çdo lloj.
for k in range(1,14): s.append(S(f'custom_sound_{k:02d}' if k<13 else 'custom_instrument_sound_08',f'tc{k}',f'{O} '+lv('B744_TCAS'),R(k-.5,k+.5)+QL('B744_PWR',.5),'Inside'))
s.append(S('custom_instrument_sound_05','mins',f'{O} '+lv('B744_MINS'),R(1.5,2.5)+AIR,'Inside')); s.append(S('custom_instrument_sound_06','appmin',f'{O} '+lv('B744_MINS'),R(.5,1.5)+AIR,'Inside'))
s.append(S('custom_instrument_sound_07','chime',f'{O} '+sv('CABIN SEATBELTS ALERT SWITCH','BOOL'),'','Inside'))
LVC=lambda v:f'<VolumeCurve LocalVar="{v}"><Point SimValue="0" Output="0"/><Point SimValue="100" Output="100"/></VolumeCurve>'
s.append(S('custom_misc_sound_09','dial',f'{C} '+lv('B744_TON'),R(.5,1.5)+LVC('B744_TONV'),'Inside')); s.append(S('custom_misc_sound_10','ring',f'{C} '+lv('B744_TON'),R(1.5,2.5)+LVC('B744_TONV'),'Inside'))
s.append(S('custom_misc_sound_11','hfst',f'{C} '+lv('B744_HFV'),R(.5)+LVC('B744_HFV'),'Inside')); s.append(S('custom_instrument_sound_09','chime',f'{O} '+lv('B744_GONG'),'','Inside'))
for k,i in((12,20),(13,21)): s.append(S(f'custom_misc_sound_{k}' if k<13 else 'custom_rain_sound_02','washer',f'{C} '+lv(f'B744_toggle_switch_position_{i}'),R(.5)+QL('B744_PWR',.5),'Inside'))
s.append(S('custom_rain_sound_01','wiper',f'{O} '+lv('B744_WPS'),'','Inside'))
g=[S('GROUND_ROLL','roll',sv('GROUND VELOCITY','KNOTS'),pc('PitchCurve','GROUND VELOCITY','KNOTS',None,[(0,.5),(80,.95),(160,1.2)])+pc('VolumeCurve','GROUND VELOCITY','KNOTS',None,[(0,0),(5,8),(60,45),(150,90)]))]+[S(k,f) for k,f in(('CENTER_TOUCHDOWN','td1'),('LEFT_TOUCHDOWN','td2'),('RIGHT_TOUCHDOWN','td2'))]
w=[S('WIND_SOUND','wind',sv('AIRSPEED INDICATED','KNOTS'),pc('PitchCurve','AIRSPEED INDICATED','KNOTS',None,[(0,.6),(250,1),(400,1.2)])+pc('VolumeCurve','AIRSPEED INDICATED','KNOTS',None,[(40,0),(150,18),(250,38),(340,55)]),'Inside')]
m=[S('STALL_WARNING','stall'),S('OVERSPEED_WARNING_SOUND','ovsp')]
sec=lambda n,x:f'\t<{n}>\n'+'\n'.join(x)+f'\n\t</{n}>\n'
open(DST+'/sound.xml','w').write('<?xml version="1.0" encoding="utf-8"?>\n<!-- Tingujt: FMOD SoundPack 747-400 nga Matt726, pershtatur per MSFS 2024 -->\n<SoundInfo Version="0.1">\n'+sec('EngineSoundStates',st)+sec('EngineSoundTransitions',tr)+sec('GroundSounds',g)+sec('WindSounds',w)+sec('MiscellaneousSounds',m)+sec('SimVarSounds',s)+'</SoundInfo>\n')
import xml.dom.minidom as X; X.parse(DST+'/sound.xml'); miss={f for f in __import__('re').findall(r'FileName="([^"]+)"',open(DST+'/sound.xml').read()) if not os.path.exists(f'{DST}/{f}.wav')}; print('zëra',len(st+tr+g+w+m+s),'mungojnë',miss)
