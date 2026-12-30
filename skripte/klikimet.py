"""Prova automatike e kabinës: nga komponentët e kabinës nxjerr kodin e çdo klikimi, e bën të thirrshëm me L:B744_TST = n (përpara) ose -n (mbrapa)
dhe shkruan EFB/B744_KLIK.js me variablat që duhet të ndryshojnë. Thirret nga sjellja.py."""
import re,json
un=lambda s:s.replace('&gt;','>').replace('&lt;','<').replace('&amp;','&')
I=lambda s,u='number': f'{s}|{u}'
def pamjet():   # ngjarja K -> variabla që tregon se simulatori e pranoi; # = parametri i parë
    W={}
    for i,p in((1,'COM_RADIO'),(2,'COM2_RADIO'),(3,'COM3_RADIO')):
        for s in('WHOLE','FRACT'): W[f'{p}_{s}_']=I(f'COM STANDBY FREQUENCY:{i}','KHz')
        W[f'COM{i}_RADIO_SWAP']=I(f'COM ACTIVE FREQUENCY:{i}','KHz'); W[f'COM{i}_TRANSMIT_SELECT']=I(f'COM TRANSMIT:{i}','bool'); W[f'COM{i}_RECEIVE_SELECT']=I(f'COM RECEIVE EX1:{i}','bool'); W[f'COM{i}_VOLUME_SET']=I(f'COM VOLUME:{i}','percent')
    for i in(1,2): W[f'NAV{i}_RADIO_']=I(f'NAV STANDBY FREQUENCY:{i}','KHz')+'~'+I(f'NAV ACTIVE FREQUENCY:{i}','KHz')
    for i in(1,2,3): W[f'VOR{i}_OBI_']=I(f'NAV OBS:{i}','degrees')
    W.update({'ADF_1':I('ADF ACTIVE FREQUENCY:1','Hz')+'~'+I('ADF STANDBY FREQUENCY:1','Hz'),'ADF2_1':I('ADF ACTIVE FREQUENCY:2','Hz')+'~'+I('ADF STANDBY FREQUENCY:2','Hz')})
    for i in range(1,5): W.update({f'TOGGLE_ALTERNATOR{i}':I(f'GENERAL ENG MASTER ALTERNATOR:{i}','bool'),f'ANTI_ICE_TOGGLE_ENG{i}':I(f'ENG ANTI ICE:{i}','bool'),f'VOR{i}':W.get(f'VOR{i}','')}) if 0 else W.update({f'TOGGLE_ALTERNATOR{i}':I(f'GENERAL ENG MASTER ALTERNATOR:{i}','bool'),f'ANTI_ICE_TOGGLE_ENG{i}':I(f'ENG ANTI ICE:{i}','bool')})
    W.update({'KOHLSMAN':I('KOHLSMAN SETTING MB:#','millibars')+'~L:XMLVAR_Baro#_SavedPressure|number','INCREASE_AUTOBRAKE':I('AUTO BRAKE SWITCH CB'),'DECREASE_AUTOBRAKE':I('AUTO BRAKE SWITCH CB'),'AP_MAX_BANK_SET':I('AUTOPILOT MAX BANK','degrees')+'~L:B744_BANK|number',
     'BAROMETRIC_STD_PRESSURE':'L:XMLVAR_Baro#_ForcedToSTD|number',
     'PILOT_TRANSMITTER_SET':'~'.join(I(f'COM TRANSMIT:{i}','bool') for i in(1,2,3)),
     'RUDDER_TRIM':I('RUDDER TRIM PCT','percent over 100'),'AILERON_TRIM':I('AILERON TRIM PCT','percent over 100'),'ELEV_TRIM':I('ELEVATOR TRIM POSITION','degrees'),'XPNDR_SET':I('TRANSPONDER CODE:1'),'XPNDR_IDENT_ON':I('TRANSPONDER IDENT:1','bool'),
     'AP_MACH_VAR':I('AUTOPILOT MACH HOLD VAR:1','mach'),'AP_SPD_VAR':I('AUTOPILOT AIRSPEED HOLD VAR:1','knots'),'AP_ALT_VAR':I('AUTOPILOT ALTITUDE LOCK VAR:3','feet'),'HEADING_BUG':I('AUTOPILOT HEADING LOCK DIR','degrees'),'AP_VS_VAR':I('AUTOPILOT VERTICAL HOLD VAR','feet per minute'),
     'TOGGLE_EXTERNAL_POWER':I('EXTERNAL POWER ON:#','bool'),'APU_GENERATOR_SWITCH':I('APU GENERATOR SWITCH:#','bool'),'ELECTRICAL_BUS_TO_BUS':'~'.join(f'L:XMLVAR_Bus{i}ToMain_Connected|number' for i in(1,2,3,4)),'HYDRAULIC_SWITCH':I('HYDRAULIC SWITCH:#','bool'),
     'FUELSYSTEM_VALVE_TOGGLE':I('FUELSYSTEM VALVE SWITCH:#','bool'),'FUELSYSTEM_PUMP_TOGGLE':I('FUELSYSTEM PUMP SWITCH:#','bool'),'TOGGLE_STRUCTURAL_DEICE':I('STRUCTURAL DEICE SWITCH','bool'),'WINDSHIELD_DEICE':I('WINDSHIELD DEICE SWITCH','bool'),
     'APU_BLEED_AIR':I('BLEED AIR APU','bool'),'ENGINE_BLEED_AIR':I('BLEED AIR ENGINE:#','bool'),'LANDING_LIGHTS_TOGGLE':I('LIGHT LANDING:#','bool'),'TOGGLE_TAXI_LIGHTS':I('LIGHT TAXI:#','bool'),'BEACON_LIGHTS':I('LIGHT BEACON','bool'),'TOGGLE_NAV_LIGHTS':I('LIGHT NAV','bool'),
     'STROBES_TOGGLE':I('LIGHT STROBE','bool'),'TOGGLE_WING_LIGHTS':I('LIGHT WING','bool'),'TOGGLE_LOGO_LIGHTS':I('LIGHT LOGO','bool'),'TOGGLE_FLIGHT_DIRECTOR':I('AUTOPILOT FLIGHT DIRECTOR ACTIVE:#','bool'),'FLAPS_':I('FLAPS HANDLE INDEX'),'SPOILERS_ARM':I('SPOILERS ARMED','bool')+'~'+I('SPOILERS HANDLE POSITION','percent'),'SPOILERS_SET':I('SPOILERS HANDLE POSITION','percent')+'~'+I('SPOILERS ARMED','bool'),
     'AP_MASTER':I('AUTOPILOT MASTER','bool'),'AUTOPILOT_DISENGAGE':I('AUTOPILOT MASTER','bool'),'AUTO_THROTTLE_DISCONNECT':'L:AS01B_AUTO_THROTTLE_ARM_STATE|number'})
    return W
AP=[I('AUTOPILOT '+x,'bool') for x in('HEADING LOCK','NAV1 LOCK','APPROACH HOLD','VERTICAL HOLD','ALTITUDE LOCK','FLIGHT LEVEL CHANGE','MANAGED SPEED IN MACH')]+['L:AP_VS_ACTIVE|number','L:XMLVAR_SpeedIsManuallySet|number','L:XMLVAR_AirSpeedIsInMach|number','L:B744_SH_PFD1|number']
# këto ndalin motorët, prishin IRS-në ose nuk kthehen: provohen me dorë gjatë fluturimit
DORE=re.compile(r'EXTINGUISHER|B744_FIRE_|EMERGENCY_GEAR|GEAR_UP|GEAR_DOWN|GEAR_OFF|ALTN_GEAR|THROTTLE\d?_|THROTTLE_REVERSE|AUTO_THROTTLE_TO_GA|TOGGLE_STARTER|TOGGLE_MASTER_BATTERY|PARKING_BRAKES|IRS_Knob_State|APU_STARTER|APU_OFF|APU_StarterKnob|button_switch_position_2[6-9]\)|FUELSYSTEM_VALVE_CLOSE|MASTER_(CAUTION|WARNING)_ACK|StandbyPower|TOGGLE_EXTERNAL|EVAC|B744_PTT|YOKE_HIDE|K:AP_MASTER|AUTOPILOT_DISENGAGE')
AJER=re.compile(r'FMC_1_AP_(?!SPEED_MACH)|K:AP_MASTER|AUTOPILOT_DISENGAGE')
def pergatit(c):   # hapat para klikimit, që butoni të ketë çfarë të ndryshojë: "H:..." ngjarje, "L:X=v" ose "K:X=v"
    h=re.search(r'>H:B747_8_FMC_(\d)_BTN_(\w+)\)',c); P=[]
    if h:
        E=lambda *k:[f'H:B747_8_FMC_{h[1]}_BTN_{x}' for x in k]; k=h[2]
        P=E('CLR','CLR','CLR') if k=='EXEC' else E('CLR'); P+=(E('CLR','CLR','MENU') if re.fullmatch('[LR][1-6]',k) else E('A') if k=='CLR' else E('RTE') if k=='NEXTPAGE' else E('RTE','NEXTPAGE') if k=='PREVPAGE' else E('RTE','L','A','T','I','L1','R6') if k=='EXEC' else E('INIT') if k=='MENU' else E('MENU') if re.fullmatch('INIT|RTE|LEGS|DEPARR|HOLD|VNAV|PROG|FIX|ATC|FMCCOMM|NAVRAD',k) else [])
    for x in 'LCR':
        if f'(L:B744_RTP_{x}) 4 ==' in c:
            if 'HF_AM' in c: P=[f'L:B744_RTP_{x}=4']
            elif 'RADIO_SWAP' in c: P=[f'L:B744_RTP_{x}=1','K:COM1_STBY_RADIO_SET_HZ=121500000']
    m=re.search(r'(\d) \(>K:KOHLSMAN_(?:INC|DEC)\)',c)
    if m and m[1] in '12': P=[f'L:XMLVAR_Baro{m[1]}_ForcedToSTD=0']
    m=re.search(r'PFD_(\d)_Mins_Press',c)
    if m: P=[f'H:B747_8_PFD_{m[1]}_Mins_INC']*2
    return [P] if P else []
def shto(out,esc,UT,dst):
    K=[]; upd=[]; W=pamjet(); pa=set()
    for q in out:
        m=re.match(r'<Component ID="(CLK_\w+)"',q)
        if not m or 'ASOBO_GT_Interaction' not in q: continue
        c=[un(x) for x in re.findall(r'<\w+CODE>([^<]*)</',q)]; t=un((re.search(r'<TOOLTIPID>([^<]*)',q) or [0,''])[1])
        lloj='W' if 'ANTICLOCKWISE' in q else 'H' if 'LEAVE_CODE' in q else 'S'
        n=len(K)+1; all_=' '.join(c); w=[]
        for idx,e in re.findall(r'(?:(?<![\w.])(\d+)(?: \d+)? )?\(>K:(?:\d:)?(\w+)\)',all_):
            r=next((W[p] for p in sorted(W,key=len,reverse=True) if e.startswith(p)),None)
            if r: w+=r.replace('#',idx or '1').split('~')
            elif not DORE.search(all_): pa.add(e)
        if 'KOHLSMAN' in all_: w=[x for x in w if '#' not in x]
        for h in re.findall(r'\(>H:(\w+)\)',all_):
            d=(re.search(r'(?:FMC|PFD|MFD|EICAS)_(\d)',h) or [0,'1'])[1]
            if 'BTN_EXEC' in h: w.append('L:FMC_EXEC_ACTIVE|number')
            elif 'BTN_' in h: w.append(f'L:B744_SH_CDU{d}|number')
            elif '_PFD_' in h: w.append(f'L:B744_SH_PFD{d}|number')
            elif '_MFD_' in h: w.append(f'L:B744_SH_MFD{d}|number')
            elif '_FMC_1_AP' in h: w+=AP
        if not w: w=['L:'+x+'|number' for x in re.findall(r'\(>L:([^)]*)\)',all_) if x!='B744_CLK' and 'cover' not in x] or ['L:'+x+'|number' for x in re.findall(r'\(>L:([^)]*)\)',all_) if x!='B744_CLK']
        kv=re.search(r'\(L:(B744_button_switch_cover\w+)\) 0\.5 > if',c[0])
        fl='D' if DORE.search(all_) else 'A' if AJER.search(all_) else 'T'
        tog=1 if lloj=='S' and re.search(r'TOGGLE|\) !|if\{ 0 \} els\{ [1-9]|TOGGLE_FLIGHT',c[0]) else 0
        K.append([n,m[1],t,lloj,fl,list(dict.fromkeys(w))[:12],kv[1] if kv else 0,tog]+pergatit(all_))
        upd.append(f'(L:B744_TST) {n} == if{{ 0 (>L:B744_TST) {c[0]} }}')
        if len(c)>1: upd.append(f'(L:B744_TST) {-n} == if{{ 0 (>L:B744_TST) {c[1]} }}')
    for i in range(0,len(upd),24): out.append(f'<Component ID="B744_TST_{i//24}">'+UT('ASOBO_GT_Update',UPDATE_CODE='(L:B744_TST) 0 != if{ '+' '.join(upd[i:i+24])+' }',FREQUENCY=6)+'</Component>')
    open(dst,'w').write('// Krijuar nga skripte/klikimet.py. [nr, nyja, emri, lloji (S klikim, H mbajtje, W rrotull), ku (T tokë, A ajër, D me dorë), variablat, kapaku, kthehet me klikim, hapat përgatitorë]\nconst KLIK = '+json.dumps(K,ensure_ascii=False,separators=(',',':'))+';\nif (typeof module !== "undefined") module.exports = { KLIK };\n')
    from collections import Counter
    print('prova e kabinës:',len(K),dict(Counter(k[4] for k in K)),'ngjarje pa variabël:',sorted(pa))
