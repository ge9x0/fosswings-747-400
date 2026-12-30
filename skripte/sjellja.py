"""Prodhon B744_Exterior.xml dhe B744_Interior.xml (animacione, klikime, drita) nga ext_ranges.json, int.json, komandat.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,re,math,uuid
from html import escape
from perbashket import *
from gltf import slug
D=json.load(open(f'{ROOT}/skripte/int.json')); KM=json.load(open(f'{ROOT}/skripte/komandat.json')); EX=json.load(open(f'{ROOT}/skripte/ext_ranges.json')); R=D['ranges']
S=lambda d: re.sub(r'\[(\d+)\]',r'_\1',d.replace('laminar/B747/','~'))
# ------------------------------------------------ variabla që i lexon avionika e Working Title: çelësi ynë = L-ja e saj
ALIAS={}
for i in range(3): ALIAS[f'~flt_mgmt/iru/mode_sel_dial_pos_{i}']=f'B748_IRS_Knob_State:{i+1}'
for i in range(3): ALIAS[f'~hydraulics/dmd_pump/sel_dial_pos_{i}']=f'XMLVAR_HYDRAULICS_DEMAND_{i+1}'
ALIAS['~efis/min_ref_alt/fo/sel_dial_pos']='XMLVAR_Mins_Selector_Baro'   # avionika ka një zgjedhës të vetëm
ALIAS.update({'~electrical/apu/sel_dial_pos':'XMLVAR_APU_StarterKnob_Pos','~electrical/standby_power/sel_dial_pos':'XMLVAR_StandbyPower_Selector','~safety/seat_belts/sel_dial_pos':'WT_SEAT_BELTS_MODE',
 '~nd/mode/capt/sel_dial_pos':'B747_8_MFD_1_NAV_MODE','~nd/mode/fo/sel_dial_pos':'B747_8_MFD_2_NAV_MODE','~efis/baro_ref/capt/sel_dial_pos':'XMLVAR_Baro_Selector_HPA_1','~efis/baro_ref/fo/sel_dial_pos':'XMLVAR_Baro_Selector_HPA_2','~efis/min_ref_alt/capt/sel_dial_pos':'XMLVAR_Mins_Selector_Baro',
 '~toggle_switch/position_29':'AS01B_AUTO_THROTTLE_ARM_STATE','~button_switch/position_82':'WT_748_Yaw_Damper:1','~button_switch/position_83':'WT_748_Yaw_Damper:2','~button_switch/position_73':'XMLVAR_DeiceWindshield:1','~button_switch/position_74':'XMLVAR_DeiceWindshield:2','~button_switch/position_43':'WT_748_FUEL_MAIN_RESERVE_XFER_ON','~button_switch/position_39':'WT_748_RECIRC_LWR'})
LV=lambda d: ALIAS.get(S(d)) or 'B744_'+slug(d)
G=lambda d: f'(L:{LV(d)})'
# ------------------------------------------------ vlera e shfaqur (anim) dhe veprimi, sipas çelësit
A=lambda n,u='Bool': f'(A:{n}, {u})'
VAL={}; ACT={}; KNOB={}; LATCH=set(); FT='(L:B744_fire_fire_ovht_button_pos)'
def ov(d,v,a=None): 
    VAL[d]=v
    if a: ACT[d]=a
B='~button_switch/position_%d'; T='~toggle_switch/position_%d'; AP='~autopilot/button_switch/position_%d'
ov(B%13,A('ELECTRICAL MASTER BATTERY:1'),'1 (>K:TOGGLE_MASTER_BATTERY) 2 (>K:TOGGLE_MASTER_BATTERY)')
for n in(1,2):
    ACT[B%(13+n)]=f'{n} (>K:TOGGLE_EXTERNAL_POWER) (L:EXT_PWR_COMMANDED:{n}) ! (>L:EXT_PWR_COMMANDED:{n})'
    ACT[B%(15+n)]=f'{n} (>K:APU_GENERATOR_SWITCH_TOGGLE)'
for n in(1,2,3,4):
    ov(B%(17+n),f'(L:XMLVAR_Bus{n}ToMain_Connected)',f'1 {n+1} (>K:2:ELECTRICAL_BUS_TO_BUS_CONNECTION_TOGGLE)')
    ov(B%(21+n),A(f'GENERAL ENG MASTER ALTERNATOR:{n}'),f'(>K:TOGGLE_ALTERNATOR{n})')
    ov(B%(29+n),A(f'HYDRAULIC SWITCH:{n}'),f'{n} (>K:HYDRAULIC_SWITCH_TOGGLE)')
    ov(B%(47+n),A(f'FUELSYSTEM VALVE SWITCH:{n}'),f'{n} (>K:FUELSYSTEM_VALVE_TOGGLE)'+(f' (L:WT_748_FUEL_XFEED:{n}) ! (>L:WT_748_FUEL_XFEED:{n})' if n in(2,3) else ''))
    # avionika i lexon këto L: dhe vetë jep K:; po t'i jepnim të dyja, urdhrat anulonin njëri-tjetrin
    ov(B%(67+n),f'(L:B748_Engine_AntiIce_Switch_State:{n}) 0 >',f'(L:B748_Engine_AntiIce_Switch_State:{n}) 0 == if{{ 2 }} els{{ 0 }} (>L:B748_Engine_AntiIce_Switch_State:{n})')
    ov(B%(76+n),A(f'BLEED AIR ENGINE:{n}'),f'{n} (>K:ENGINE_BLEED_AIR_SOURCE_TOGGLE) (L:WT_748_BLEED_ON:{n}) ! (>L:WT_748_BLEED_ON:{n})')
    ov(T%(15+n),A(f'GENERAL ENG STARTER:{n}'),f'(>K:TOGGLE_STARTER{n})')
    ov(T%n,A(f'LIGHT LANDING:{n}'),f'{n} (>K:LANDING_LIGHTS_TOGGLE)')
    f=f'~fuel/fuel_control/toggle_sw_pos_{n-1}'; ov(f,A(f'FUELSYSTEM VALVE SWITCH:{n+4}'),f'{n+4} (>K:FUELSYSTEM_VALVE_TOGGLE)')
for b,p in {52:1,53:2,54:15,55:16,56:3,57:5,58:9,59:13,60:4,61:6,62:10,63:14,64:7,65:11,66:8,67:12}.items():
    ov(B%b,A(f'FUELSYSTEM PUMP SWITCH:{p}'),f'{p} (>K:FUELSYSTEM_PUMP_TOGGLE)'+({6:' (L:WT_748_FUEL_PUMP_2_AFT_ON) ! (>L:WT_748_FUEL_PUMP_2_AFT_ON)',10:' (L:WT_748_FUEL_PUMP_3_AFT_ON) ! (>L:WT_748_FUEL_PUMP_3_AFT_ON)'}.get(p,'')))
ov(B%72,'(L:B748_Wing_AntiIce_Switch_State) 0 >','(L:B748_Wing_AntiIce_Switch_State) 0 == if{ 2 } els{ 0 } (>L:B748_Wing_AntiIce_Switch_State)')
ACT[B%73]='(L:XMLVAR_DeiceWindshield:1) ! (>L:XMLVAR_DeiceWindshield:1)'
ov(B%81,A('BLEED AIR APU'),'(>K:APU_BLEED_AIR_SOURCE_TOGGLE) (L:ELECTRICAL_APU_Bleed) ! (>L:ELECTRICAL_APU_Bleed)')
for i in(87,88): ACT[B%i]='(>K:MASTER_CAUTION_ACKNOWLEDGE) (>K:MASTER_WARNING_ACKNOWLEDGE) (L:B744_MRST) 1 + (>L:B744_MRST)'
# crossfeed 2/3: çelësi është i ekuipazhit, valvulën e lëviz truri i sistemeve (mbyllet me flapsat 10/20)
for n in(2,3): ov(B%(47+n),f'(L:B744_XF_OFF_{n}) !',f'(L:B744_XF_OFF_{n}) ! (>L:B744_XF_OFF_{n})')
# ajri: lartësia e uljes (AUTO/MAN, -1000..14000 ft), valvulat outflow i lëviz truri i sistemeve
ov('~air/landing_alt/button_pos','(L:B744_LDG_MAN) !','(L:B744_LDG_MAN) ! (>L:B744_LDG_MAN)')
VAL['~air/land_alt_sel/rheostat']='(L:B744_LDG_FT) 1000 + 15000 /'; KNOB['~air/land_alt_sel/rheostat']=('(L:B744_LDG_FT) 100 + 14000 min (>L:B744_LDG_FT)','(L:B744_LDG_FT) 100 - -1000 max (>L:B744_LDG_FT)')
for x,n in(('left',1),('right',2)): VAL[f'~air/outflow_valve_{x}/pos']=f'(L:B744_OFV_{n})'
# stabilizatori: 0-15 njësi si në FMC; shiriti i gjelbër ndjek llogaritjen e FMC-së (qendra 3.75-8.25)
VAL['sim/cockpit2/controls/elevator_trim']=VAL['sim/flightmodel2/controls/elevator_trim']='(A:ELEVATOR TRIM POSITION, degrees) 9.5454 + 24.5454 / 2 * 1 - -1 max 1 min'
VAL['~flt_ctrls/elevator_trim/mid/indicator']='(L:B744_TRIM_LO) (L:B744_TRIM_HI) + 2 / 3.75 - 4.5 / 0 max 1 min'
ov(B%0,'(L:B744_ALTN_FLAPS)','(L:B744_ALTN_FLAPS) ! (>L:B744_ALTN_FLAPS)')
for i in(1,2): ACT[B%i]=f'(L:B744_ALTN_GEAR_{i}) ! d (>L:B744_ALTN_GEAR_{i}) if{{ 1 (>K:EMERGENCY_GEAR_EXTENSION_SET) (>K:GEAR_DOWN) }}'; VAL[B%i]=f'(L:B744_ALTN_GEAR_{i})'
for i,(v,k) in {5:('LIGHT TAXI:2','2 (>K:TOGGLE_TAXI_LIGHTS)'),6:('LIGHT TAXI:3','3 (>K:TOGGLE_TAXI_LIGHTS)'),7:('LIGHT TAXI:1','1 (>K:TOGGLE_TAXI_LIGHTS)'),8:('LIGHT BEACON','(>K:TOGGLE_BEACON_LIGHTS)'),9:('LIGHT NAV','(>K:TOGGLE_NAV_LIGHTS)'),10:('LIGHT STROBE','(>K:STROBES_TOGGLE)'),11:('LIGHT WING','(>K:TOGGLE_WING_LIGHTS)'),12:('LIGHT LOGO','(>K:TOGGLE_LOGO_LIGHTS)'),
  23:('AUTOPILOT FLIGHT DIRECTOR ACTIVE:1','1 (>K:TOGGLE_FLIGHT_DIRECTOR)'),24:('AUTOPILOT FLIGHT DIRECTOR ACTIVE:2','2 (>K:TOGGLE_FLIGHT_DIRECTOR)')}.items(): ov(T%i,A(v),k)
ov(T%0,'(L:B744_STORM)','(L:B744_STORM) ! (>L:B744_STORM)')
H=lambda x:f'(>H:B747_8_FMC_1_{x})'
MCP={0:H('AP_THR'),1:H('AP_SPD'),2:H('AP_LNAV'),3:H('AP_VNAV'),4:H('AP_FLCH'),5:H('AP_HEADING_HOLD')+' (>H:B747_8_FMC_1_AP_HEADING_SEL)',6:H('AP_VSPEED'),7:H('AP_ALT_HOLD'),8:H('AP_LOC'),9:H('AP_APR'),10:'(A:AUTOPILOT MASTER, Bool) ! if{ 1 (>L:B744_CMD_ON) } els{ (L:AP_APR_ARMED) (A:AUTOPILOT APPROACH ACTIVE, Bool) or if{ (L:B744_CMD_ON) 1 | (>L:B744_CMD_ON) } } (A:AUTOPILOT MASTER, Bool) (L:B744_DIS_BAR) or ! if{ (>K:AP_MASTER) }',11:'(A:AUTOPILOT MASTER, Bool) ! if{ 2 (>L:B744_CMD_ON) } els{ (L:AP_APR_ARMED) (A:AUTOPILOT APPROACH ACTIVE, Bool) or if{ (L:B744_CMD_ON) 2 | (>L:B744_CMD_ON) } } (A:AUTOPILOT MASTER, Bool) (L:B744_DIS_BAR) or ! if{ (>K:AP_MASTER) }',12:'(A:AUTOPILOT MASTER, Bool) ! if{ 4 (>L:B744_CMD_ON) } els{ (L:AP_APR_ARMED) (A:AUTOPILOT APPROACH ACTIVE, Bool) or if{ (L:B744_CMD_ON) 4 | (>L:B744_CMD_ON) } } (A:AUTOPILOT MASTER, Bool) (L:B744_DIS_BAR) or ! if{ (>K:AP_MASTER) }',13:H('AP_SPEED_MACH_TOGGLE'),14:'(L:B744_DIS_BAR) ! d (>L:B744_DIS_BAR) (A:AUTOPILOT MASTER, Bool) and if{ (>K:AP_MASTER) }',15:H('AP_SPEED_INTERVENTION'),16:H('AP_ALT_INTERVENTION')}
MCP[5]='(>K:AP_WING_LEVELER_ON)'   # HDG HOLD; AP_HEADING_SEL i WT jep HDG SEL (matur në lojë)
for i,c in MCP.items(): ACT[AP%i]=c
VAL[AP%14]='(L:B744_DIS_BAR)'
HOLD={}
CMDA={'~afcs/mcp/'+k:MCP[i] for k,i in dict(thr=0,spd=1,lnav=2,vnav=3,flch=4,hdg_hold=5,vs=6,alt_hold=7,loc=8,app=9,cmd_L=10,cmd_C=11,cmd_R=12,ias_mach_sel=13,dis_bar=14,ias_push=15,alt_push=16).items()}
CMDD={'~afcs/mcp/'+k:AP%i for k,i in dict(thr=0,spd=1,lnav=2,vnav=3,flch=4,hdg_hold=5,vs=6,alt_hold=7,loc=8,app=9,cmd_L=10,cmd_C=11,cmd_R=12,ias_mach_sel=13,dis_bar=14,ias_push=15,alt_push=16).items()}
CMDA['~afcs/mcp/hdg_sel']=H('AP_HEADING_SELECT')
# EFIS / ND / EICAS
for s,n in(('capt',1),('fo',2)):
    for k,h in dict(wxr='WXR',sta='STA',wpt='WPT',arpt='ARPT',data='DATA',pos='POS',terr='TERR').items(): CMDA[f'~nd/{k}/{s}/switch']=f'(>H:AS01B_MFD_{n}_{h})'; CMDD[f'~nd/{k}/{s}/switch']=f'~nd/{k}/{s}/switch_pos'
    CMDA[f'~nd/center/{s}/switch']=f'(>H:AS01B_MFD_{n}_AUTOPILOT_CTR)'; CMDA[f'~nd/traffic/{s}/switch']=f'(>H:AS01B_MFD_{n}_TFC)'
    CMDA[f'~efis/dh/{s}/reset_switch']=f'(>H:AS01B_MFD_{n}_Mins_Press) (>H:B747_8_PFD_{n}_Mins_Press)'
    CMDA[f'~efis/baro_std/{s}/switch']=f'{n} (>K:BAROMETRIC_STD_PRESSURE)'
    ACT[f'~efis/fpv/{s}/switch_pos']=f'(>H:B747_8_PFD_{n}_FPV)'; ACT[f'~efis/meters/{s}/switch_pos']=f'(>H:B747_8_PFD_{n}_MTRS)'
    p='pilot' if n==1 else 'copilot'; q='LR'[n-1]
    for j in(1,2):
        VAL[f'sim/cockpit2/EFIS/EFIS_{j}_selection_{p}']=f'2 (L:XMLVAR_NAV_AID_SWITCH_{q}{j}_State) -'
        KNOB[f'^instruments/EFIS_{j}_{p}_sel_up']=(f'(L:XMLVAR_NAV_AID_SWITCH_{q}{j}_State) 1 - 0 max (>L:XMLVAR_NAV_AID_SWITCH_{q}{j}_State)',f'(L:XMLVAR_NAV_AID_SWITCH_{q}{j}_State) 1 + 2 min (>L:XMLVAR_NAV_AID_SWITCH_{q}{j}_State)')
    rn=f'L:B747_8_MFD_{n}_Range'; VAL[f'~nd/range/{s}/sel_dial_pos']=f'({rn}) 5 - 0 max 6 min'; KNOB[f'~nd/range/{s}/sel_dial_pos']=(f'({rn}) 1 + 5 max 11 min (>{rn})',f'({rn}) 1 - 5 max 11 min (>{rn})')
    d=f'~efis/baro/{s}/set_dial_pos'; KNOB[d]=(f'{n} (>K:KOHLSMAN_INC) (L:B744_BARO_{n}) 0.01 + (>L:B744_BARO_{n})',f'{n} (>K:KOHLSMAN_DEC) (L:B744_BARO_{n}) 0.01 - (>L:B744_BARO_{n})'); VAL[d]=f'(L:B744_BARO_{n})'
    d=f'~efis/ref_alt/{s}/set_dial_pos'; KNOB[d]=(f'(>H:AS01B_MFD_{n}_Mins_INC) (>H:B747_8_PFD_{n}_Mins_INC) (L:B744_MINS_{n}) 1 + (>L:B744_MINS_{n})',f'(>H:AS01B_MFD_{n}_Mins_DEC) (>H:B747_8_PFD_{n}_Mins_DEC) (L:B744_MINS_{n}) 1 - (>L:B744_MINS_{n})'); VAL[d]=f'(L:B744_MINS_{n})'
for k,h in dict(eng='eng',stat='stat',elec='elec',fuel='fuel',ecs='ecs',hyd='hyd',drs='drs',gear='gear',canc='canc_rcl',rcl='canc_rcl').items(): ACT[f'~dsp/{k}/switch_pos']=f'(>H:B747_8_EICAS_2_EICAS_PUSH_{h}) '+(f'(L:B744_{k.upper()}) 1 + (>L:B744_{k.upper()})' if k in('canc','rcl') else '(L:B744_SYN) {0} == if{{ 0 }} els{{ {0} }} (>L:B744_SYN)'.format('eng stat elec fuel ecs hyd drs gear'.split().index(k)+1))
# MCP rrotullat
KNOB.update({'~afcs/mcp/ias_up':('(L:XMLVAR_AirSpeedIsInMach) if{ (>K:AP_MACH_VAR_INC) } els{ (>K:AP_SPD_VAR_INC) } (L:B744_K_IAS) 0.05 + (>L:B744_K_IAS)','(L:XMLVAR_AirSpeedIsInMach) if{ (>K:AP_MACH_VAR_DEC) } els{ (>K:AP_SPD_VAR_DEC) } (L:B744_K_IAS) 0.05 - (>L:B744_K_IAS)'),
 '~afcs/mcp/hdg_up':('(>K:HEADING_BUG_INC) (L:B744_K_HDG) 1 + (>L:B744_K_HDG)','(>K:HEADING_BUG_DEC) (L:B744_K_HDG) 1 - (>L:B744_K_HDG)'),
 '~afcs/mcp/alt_up':('3 100 (>K:2:AP_ALT_VAR_INC) (L:B744_K_ALT) 100 + (>L:B744_K_ALT)','3 100 (>K:2:AP_ALT_VAR_DEC) (L:B744_K_ALT) 100 - (>L:B744_K_ALT)'),
 '~afcs/mcp/vs_dn':('(>K:AP_VS_VAR_DEC)','(>K:AP_VS_VAR_INC)'),
 '~afcs/mcp/bank_up':('(L:B744_BANK) 1 + 5 min d (>L:B744_BANK) (>K:AP_MAX_BANK_SET)','(L:B744_BANK) 1 - 0 max d (>L:B744_BANK) (>K:AP_MAX_BANK_SET)'),
 '^instruments/barometer_up':('3 (>K:KOHLSMAN_INC)','3 (>K:KOHLSMAN_DEC)'),'B744/isfd/baro_up':('3 (>K:KOHLSMAN_INC) 0 (>L:B744_ISFD_STD)','3 (>K:KOHLSMAN_DEC) 0 (>L:B744_ISFD_STD)'),
 '^flight_controls/rudder_trim_right':('(>K:RUDDER_TRIM_RIGHT)','(>K:RUDDER_TRIM_LEFT)'),'^flight_controls/aileron_trim_right':('(>K:AILERON_TRIM_RIGHT)','(>K:AILERON_TRIM_LEFT)'),
 '~gear/autobrakes/sel_dial_pos':('0 (>L:B744_AB_DIS) (>K:INCREASE_AUTOBRAKE_CONTROL)','0 (>L:B744_AB_DIS) (>K:DECREASE_AUTOBRAKE_CONTROL)'),
 '~electrical/apu/sel_dial_pos':('(L:XMLVAR_APU_StarterKnob_Pos) 1 + 2 min d (>L:XMLVAR_APU_StarterKnob_Pos) 2 == if{ (>K:APU_STARTER) } els{ 17 (>K:FUELSYSTEM_PUMP_ON) }','(L:XMLVAR_APU_StarterKnob_Pos) 1 - 0 max d (>L:XMLVAR_APU_StarterKnob_Pos) 0 == if{ (>K:APU_OFF_SWITCH) 17 (>K:FUELSYSTEM_PUMP_OFF) }')})
for n in(1,2):
    KNOB[f'^radios/actv_nav{n}_coarse_up']=(f'(>K:NAV{n}_RADIO_WHOLE_INC)',f'(>K:NAV{n}_RADIO_WHOLE_DEC)'); KNOB[f'^radios/actv_nav{n}_fine_up']=(f'(>K:NAV{n}_RADIO_FRACT_INC)',f'(>K:NAV{n}_RADIO_FRACT_DEC)')
    KNOB[f'^radios/actv_adf{n}_hundreds_thous_up']=(f'(>K:ADF{"2" if n==2 else ""}_100_INC)',f'(>K:ADF{"2" if n==2 else ""}_100_DEC)'); KNOB[f'^radios/actv_adf{n}_ones_tens_up']=(f'(>K:ADF{"2" if n==2 else ""}_1_INC)',f'(>K:ADF{"2" if n==2 else ""}_1_DEC)')
VAL.update({'~gear/autobrakes/sel_dial_pos':'(L:B744_AB_DIS) if{ 2 } els{ (A:AUTO BRAKE SWITCH CB, Number) d 2 >= + }','~autopilot/bank_limit/sel_dial_pos':'(L:B744_BANK)',
 '~autopilot/ias_mach/rheostat':'(L:B744_K_IAS)','~autopilot/heading/degrees':'(L:B744_K_HDG)','~autopilot/heading/altitude_dial_ft':'(L:B744_K_ALT)',
 '~hydraulics/dmd_pump/sel_dial_pos_3':'(L:XMLVAR_HYDRAULICS_DEMAND_4) 3 == if{ -1 } els{ (L:XMLVAR_HYDRAULICS_DEMAND_4) }'})
KNOB['~hydraulics/dmd_pump/sel_dial_pos_3']=('(L:XMLVAR_HYDRAULICS_DEMAND_4) 3 == if{ 0 } els{ (L:XMLVAR_HYDRAULICS_DEMAND_4) 1 + 2 min } (>L:XMLVAR_HYDRAULICS_DEMAND_4)','(L:XMLVAR_HYDRAULICS_DEMAND_4) d 0 == if{ 3 } els{ d 3 != if{ 1 - } } (>L:XMLVAR_HYDRAULICS_DEMAND_4)')
KNOB['~hydraulics/dmd_pump/sel_dial_pos_3']=(KNOB['~hydraulics/dmd_pump/sel_dial_pos_3'][0],'(L:XMLVAR_HYDRAULICS_DEMAND_4) s0 0 == if{ 3 } els{ l0 3 == if{ 3 } els{ l0 1 - } } (>L:XMLVAR_HYDRAULICS_DEMAND_4)')
SPD='(L:XMLVAR_AirSpeedIsInMach) if{ (A:AUTOPILOT MACH HOLD VAR:1, Mach) 100 * near } els{ (A:AUTOPILOT AIRSPEED HOLD VAR:1, Knots) near }'; ALT='(A:AUTOPILOT ALTITUDE LOCK VAR:3, feet) near'; HDG='(A:AUTOPILOT HEADING LOCK DIR, degrees) near'; VS='(A:AUTOPILOT VERTICAL HOLD VAR, feet per minute) near'
DRUM={'~autopilot/heading/degrees':HDG,'~autopilot/heading/altitude_dial_ft':ALT,'~autopilot/ias_dial_value':SPD,'~autopilot/vvi_fpm':VS+' abs'}
VAL['sim/cockpit2/autopilot/vvi_dial_fpm']=VS; VAL['~cockpit2/autopilot/vvi_dial_fpm']=VS
# levat dhe komandat
# reversi: secila levë motorin e vet, në tokë dhe me levën e shtytjes te IDLE; pesë shkallë deri te min_throttle_limit
REV=lambda n,d:f'(A:GENERAL ENG THROTTLE LEVER POSITION:{n}, percent) 1 < (A:SIM ON GROUND, Bool) and if{{ (L:B744_REV_{n}) (A:GENERAL ENG THROTTLE LEVER POSITION:{n}, percent) 0 < * '+('1 + 5 min' if d>0 else '1 - 0 max')+f' d (>L:B744_REV_{n}) -820 * (>K:THROTTLE{n}_SET) }}'
TL=lambda n:f'(L:XMLVAR_ThrottlePosition_{n})'
for n in(1,2,3,4):
    VAL[f'~autothrottle/lever_anim_{n-1}']=TL(n)+' 0 max'; VAL[f'~engine/throttle_reversor_{n-1}']=f'(A:GENERAL ENG THROTTLE LEVER POSITION:{n}, percent) 20 / 0 min -1 max'; VAL[f'sim/cockpit2/engine/actuators/throttle_jet_rev_ratio_{n-1}']=VAL[f'~engine/throttle_reversor_{n-1}']
    KNOB[f'sim/flightmodel/engine/ENGN_thro_{n-1}']=(f'(>K:THROTTLE{n}_INCR)',f'(>K:THROTTLE{n}_DECR)')
    KNOB[f'sim/cockpit2/engine/actuators/throttle_jet_rev_ratio_{n-1}']=(REV(n,1),REV(n,-1))
VAL['sim/cockpit2/engine/actuators/throttle_jet_rev_ratio_all']=TL(2)
KNOB['sim/cockpit2/engine/actuators/throttle_jet_rev_ratio_all']=tuple(' '.join(REV(n,d) for n in(1,2,3,4)) for d in(1,-1))
KNOB['sim/cockpit2/controls/flap_ratio']=('(>K:FLAPS_INCR)','(>K:FLAPS_DECR)'); VAL['sim/cockpit2/controls/flap_ratio']='(A:FLAPS HANDLE INDEX, Number) 6 /'
SB='(A:SPOILERS ARMED, Bool)'; SH='(A:SPOILERS HANDLE POSITION, percent over 100)'
VAL['~flt_ctrls/speedbrake_lever']=f'{SH} 0.02 > if{{ 0.15 {SH} 0.85 * + }} els{{ {SB} 0.125 * }}'
KNOB['~flt_ctrls/speedbrake_lever']=(f'{SH} 0.02 < {SB} ! and if{{ (>K:SPOILERS_ARM_ON) }} els{{ (>K:SPOILERS_ARM_OFF) {SH} 0.1 + 1 min 16383 * near (>K:SPOILERS_SET) }}',f'{SH} 0.02 < if{{ (>K:SPOILERS_ARM_OFF) 0 (>K:SPOILERS_SET) }} els{{ {SH} 0.1 - 0 max 16383 * near (>K:SPOILERS_SET) }}')
VAL['~actuator/gear_handle']='(A:GEAR HANDLE POSITION, Bool) if{ 0 } els{ (A:GEAR TOTAL PCT EXTENDED, percent) 1 > if{ 2 } els{ (L:B744_GEAR_OFF) if{ 1 } els{ 2 } } }'
KNOB['~actuator/gear_handle']=('(>K:GEAR_UP) 0 (>L:B744_GEAR_OFF)','(A:GEAR HANDLE POSITION, Bool) ! (L:B744_GEAR_OFF) ! and if{ 1 (>L:B744_GEAR_OFF) } els{ (>K:GEAR_DOWN) 0 (>L:B744_GEAR_OFF) }')
VAL['~flt_ctrls/parking_brake_ratio']=A('BRAKE PARKING POSITION'); KNOB['~flt_ctrls/parking_brake_ratio']=('(>K:PARKING_BRAKES)',)*2
# ---- kontrollet që më parë vetëm lëviznin (kuptimi i pozicioneve: etiketat e panelit dhe AOM f.281-283)
SP=lambda x:'(L:'+LV('laminar/B747/'+x+'/sel_dial_pos')+')'
KNOB['sim/cockpit2/controls/flap_ratio']=('(L:B744_ALTN_FLAPS) ! if{ (>K:FLAPS_INCR) }','(L:B744_ALTN_FLAPS) ! if{ (>K:FLAPS_DECR) }')   # në ARM leva nuk komandon më
KNOB['~actuator/gear_handle']=('(A:SIM ON GROUND, Bool) (L:'+LV('laminar/B747/gear_lock_ovrd/position')+') ! and if{ } els{ (>K:GEAR_UP) 0 (>L:B744_GEAR_OFF) }',KNOB['~actuator/gear_handle'][1])   # bllokimi i levës në tokë, LOCK OVRD e liron
BC='(L:'+LV('laminar/B747/toggle_switch/position[8]')+')'; BS='(>L:'+LV('laminar/B747/toggle_switch/position[8]')+')'; ACT.pop(T%8,None)
VAL[T%8]=f'(A:LIGHT BEACON, Bool) if{{ {BC} 0 == if{{ 1 }} els{{ {BC} }} }} els{{ 0 }}'
KNOB[T%8]=(f'{VAL[T%8]} 1 + 1 min d {BS} 0 != (>K:BEACON_LIGHTS_SET)',f'{VAL[T%8]} 1 - -1 max d {BS} 0 != (>K:BEACON_LIGHTS_SET)')
for q,n in(('left',1),('right',2)): VAL[f'~rmi_{q}/captain/bearing']=f'(L:B744_radios_actuators_RMI_{q}_use_adf_pilot) if{{ (A:ADF RADIAL:{n}, degrees) }} els{{ (A:NAV RELATIVE BEARING TO STATION:{n}, degrees) }}'
for x in('flap_lever','speedbrake_lever'): VAL[f'~flt_ctrls/{x}_detent']='0'
VAL['~actuator/gear_handle_detent']='0'
hide=lambda c:f'(L:B744_YOKE_HIDE) if{{ 0 }} els{{ {c} }}'
VAL.update({'sim/cockpit2/controls/yoke_pitch_ratio':'(A:YOKE Y POSITION, Position)','sim/cockpit2/controls/yoke_roll_ratio':'(A:YOKE X POSITION, Position)','sim/cockpit2/controls/yoke_heading_ratio':'(A:RUDDER PEDAL POSITION, Position)','sim/cockpit2/controls/left_brake_ratio':'(A:BRAKE LEFT POSITION, Position)','sim/cockpit2/controls/right_brake_ratio':'(A:BRAKE RIGHT POSITION, Position)',
 'sim/cockpit2/controls/aileron_trim':'(A:AILERON TRIM PCT, percent over 100)','sim/cockpit2/controls/rudder_trim':'(A:RUDDER TRIM PCT, percent over 100)',
 '~hydraulics/indicators/hydraulic_pressure_1_2_4':'(A:HYDRAULIC PRESSURE:1, psi)','sim/cockpit2/gauges/indicators/heading_electric_deg_mag_pilot':'(A:WISKEY COMPASS INDICATION DEGREES, degrees)',
 '~rmi_left/captain/bearing':'(A:NAV RELATIVE BEARING TO STATION:1, degrees)','~rmi_right/captain/bearing':'(A:NAV RELATIVE BEARING TO STATION:2, degrees)','sim/cockpit2/gauges/actuators/barometer_setting_in_hg_pilot':'(A:KOHLSMAN SETTING HG:3, inHg)',
 '~fltInst/capt/clock_chr_seconds':'(L:B744_CHR_1) 60 %','~fltInst/fo/clock_chr_seconds':'(L:B744_CHR_2) 60 %','~misc/cockpit_door_ratio':'(L:B744_DOOR)'})
ACT['~misc/cockpit_door_ratio']='(L:B744_DOOR) ! (>L:B744_DOOR)'
VAL['~flt_mgmt/txpdr/mode_sel_pos']='(L:XMLVAR_Transponder_Mode) 0 == if{ 0 } els{ (L:XMLVAR_Transponder_Mode) 1 + }'
XM='(L:XMLVAR_Transponder_Mode) {} d (>L:XMLVAR_Transponder_Mode) 0 == if{{ 1 }} els{{ 4 }} (>A:TRANSPONDER STATE:1, Enum)'
KNOB['~flt_mgmt/txpdr/mode_sel_pos']=(XM.format('1 + 3 min'),XM.format('1 - 0 max'))
def oct2(lo,s):  # dy shifra oktale të transponderit me bartje
    g=f'(A:TRANSPONDER CODE:1, Number) s0 '+('100 / flr' if not lo else '100 %')+f' s1 10 / flr 8 * l1 10 % + {64+s} + 64 % s2 8 / flr 10 * l2 8 % + s3 '
    c='l0 100 / flr 100 * l3 +' if lo else 'l3 100 * l0 100 % +'
    return g+c+' s4 1000 / flr 4096 * l4 100 / flr 10 % 256 * + l4 10 / flr 10 % 16 * + l4 10 % + (>K:XPNDR_SET)'
for i,(k) in enumerate(('12','34')): KNOB[f'~flt_mgmt/transponder_code/digts_{k}_dial_pos']=(oct2(i,1)+f' (L:B744_XP{k}) 1 + (>L:B744_XP{k})',oct2(i,-1)+f' (L:B744_XP{k}) 1 - (>L:B744_XP{k})'); VAL[f'~flt_mgmt/transponder_code/digts_{k}_dial_pos']=f'(L:B744_XP{k})'
ACT['~flt_mgmt/transponder/ident_btn_pos']='(>K:XPNDR_IDENT_ON)'
CMDA['^transponder/transponder_ident']='(>K:XPNDR_IDENT_ON)'
# radiot: secili panel zgjedh VHF L/R/C (COM1/2/3)
# 1-3 VHF L/R/C (COM1/2/3), 4-5 HF L/R (kHz te L:B744_HF_A_n / S_n: simulatori s'ka radio HF). Paneli i fikur nuk komandon gjë, përveç HF SENS.
HFS=lambda n:f'(L:B744_HF_S_{n})'
HFK={('MHz',1):'100 + d 29999 > if{ 28000 - }',('MHz',-1):'100 - d 2000 < if{ 28000 + }',('khz',1):'s8 100 / flr 100 * l8 100 % 1 + 100 % +',('khz',-1):'s8 100 / flr 100 * l8 100 % 99 + 100 % +'}
for p in 'LCR':
    sel=f'(L:B744_RTP_{p})'; ON_=lambda c,p=p: f'(L:B744_RTP_{p}_OFF) ! if{{ {c} }}'
    com=lambda e,k,d: ' '.join(f'{sel} {n} == if{{ (>K:{e.format("" if n==1 else n)}) }}' for n in(1,2,3))+' '+' '.join(f'{sel} {n+3} == if{{ {HFS(n)} {HFK[k,d]} (>L:B744_HF_S_{n}) }}' for n in(1,2))
    for k,e in(('MHz','WHOLE'),('khz','FRACT')):
        d=f'~comm/rtp_{p}/freq_{k}/sel_dial_pos'; KNOB[d]=(ON_(com('COM{}_RADIO_'+e+'_INC',k,1))+f' (L:B744_RTP_{p}_{k}) 1 + (>L:B744_RTP_{p}_{k})',ON_(com('COM{}_RADIO_'+e+'_DEC',k,-1))+f' (L:B744_RTP_{p}_{k}) 1 - (>L:B744_RTP_{p}_{k})'); VAL[d]=f'(L:B744_RTP_{p}_{k})'
    swp=' '.join(f'{sel} {n} == if{{ (>K:COM{n}_RADIO_SWAP) }}' for n in(1,2,3))+' '+' '.join(f'{sel} {n+3} == if{{ (L:B744_HF_A_{n}) s8 {HFS(n)} (>L:B744_HF_A_{n}) l8 (>L:B744_HF_S_{n}) }}' for n in(1,2))
    CMDA[f'~rtp_{p}/freq_txfr/sel_switch']=ON_(f'(E:SIMULATION TIME, second) (L:B744_TXT_{p}) - abs 1 > if{{ (E:SIMULATION TIME, second) (>L:B744_TXT_{p}) {swp} }}')   # një ndërrim në sekondë
    for r,n in(('vhf_L',1),('vhf_R',2),('vhf_C',3),('hf_L',4),('hf_R',5)): CMDA[f'~rtp_{p}/{r}/sel_switch']=ON_(f'{n} (>L:B744_RTP_{p})')
    CMDA[f'~rtp_{p}/am/sel_switch']=ON_(' '.join(f'{sel} {n+3} == if{{ (L:B744_HF_AM_{n}) ! (>L:B744_HF_AM_{n}) }}' for n in(1,2)))
    HOLD[f'~rtp_{p}/off_switch']=f'L:B744_RTP_{p}_OFB'
OBS='(L:'+LV('laminar/B747/toggle_switch/position[14]')+')'; NOOBS={'L':f'{OBS} -1 !=','R':f'{OBS} 1 !=','C':'1'}
for p in 'LCR':
    KNOB[f'~ap_{p}/ptt/sel_switch_up']=(f'1 (>L:B744_PTT_{p})',f'-1 (>L:B744_PTT_{p})')
VAL['~ap/toggle_sw_pos_0']='(L:B744_PTT_L)'; VAL['~ap/toggle_sw_pos_2']='(L:B744_PTT_R) (L:B744_PTT_C) + 1 min -1 max'; VAL['~ap/toggle_sw_pos_1']='(L:B744_PTT_C)'
TXORD=['vhf_L','vhf_C','vhf_R','flt','cab','pa','hf_L','hf_R','sat_L','sat_R']
for a,p in enumerate('LCR'):
    for i,x in enumerate(TXORD):
        ev={'vhf_L':'0 (>K:PILOT_TRANSMITTER_SET)','vhf_R':'1 (>K:PILOT_TRANSMITTER_SET)','vhf_C':'2 (>K:PILOT_TRANSMITTER_SET)'}.get(x,''); ev=f'{NOOBS[p]} if{{ {ev} }}' if ev else f'(L:B744_CABN_{p}) 1 + 1000 % (>L:B744_CABN_{p})' if x=='cab' else ''
        CMDA[f'~ap_{p}/{x}/xmt_sel_switch']=f'{i} (>L:B744_XMT_{p}) '+ev; VAL[f'~ap/button_sw_pos_{a*10+i}']=f'(L:B744_XMT_{p}) {i} =='; ACT[f'~ap/button_sw_pos_{a*10+i}']=CMDA[f'~ap_{p}/{x}/xmt_sel_switch']
    for x in TXORD+['app_mkr','spkr','vor_adf']: CMDA[f'~ap_{p}/{x}/audio_sel_switch']=f'(L:B744_AUD_{p}_{x}) ! (>L:B744_AUD_{p}_{x})'
CMDA.update({'^engines/TOGA_power':'(>K:AUTO_THROTTLE_TO_GA)','~autopilot/button_switch/autothrottle_disco_L':'(>K:AUTO_THROTTLE_DISCONNECT)','~autopilot/button_switch/autothrottle_disco_R':'(>K:AUTO_THROTTLE_DISCONNECT)','~autopilot/button_switch/yoke_disengage_capt':'(>K:AUTOPILOT_DISENGAGE_TOGGLE)','~autopilot/button_switch/yoke_disengage_fo':'(>K:AUTOPILOT_DISENGAGE_TOGGLE)',
 '~flt_ctrls/stab_trim_up_capt':'(>K:ELEV_TRIM_UP)','~flt_ctrls/stab_trim_up_fo':'(>K:ELEV_TRIM_UP)','~flt_ctrls/stab_trim_dn_capt':'(>K:ELEV_TRIM_DN)','~flt_ctrls/stab_trim_dn_fo':'(>K:ELEV_TRIM_DN)','^operation/toggle_yoke':'(L:B744_YOKE_HIDE) ! (>L:B744_YOKE_HIDE)','^radios/RMI_L_tog':'(L:B744_radios_actuators_RMI_left_use_adf_pilot) ! (>L:B744_radios_actuators_RMI_left_use_adf_pilot)','^radios/RMI_R_tog':'(L:B744_radios_actuators_RMI_right_use_adf_pilot) ! (>L:B744_radios_actuators_RMI_right_use_adf_pilot)',
 '~flt_mgmt/transponder/sel_dial':'(L:B744_flt_mgmt_transponder_sel_dial_pos) ! (>L:B744_flt_mgmt_transponder_sel_dial_pos)','B744/isfd/baro_std':'3 16211 (>K:2:KOHLSMAN_SET) 1 (>L:B744_ISFD_STD)','B744/isfd/app':'(L:B744_ISFD_APP) ! (>L:B744_ISFD_APP)','B744/isfd/hp_in':'(L:B744_ISFD_IN) ! (>L:B744_ISFD_IN)','B744/isfd/att_rst':'1 (>L:B744_ISFD_RST)','B744/isfd/bright_up':'(L:B744_ISFD_DIM) 1 - 0 max (>L:B744_ISFD_DIM)','B744/isfd/bright_dn':'(L:B744_ISFD_DIM) 1 + 8 min (>L:B744_ISFD_DIM)',
 '~toggle_sun_visor/up_down/capt':'(L:B744_toggle_switch_position_31) ! (>L:B744_toggle_switch_position_31)','~toggle_sun_visor/up_down/fo':'(L:B744_toggle_switch_position_32) ! (>L:B744_toggle_switch_position_32)'})
for s,n in(('capt',1),('fo',2)): CMDA[f'~fltInst/{s}/clock_chrono_switch']=f'(L:B744_CHR_RUN_{n}) 1 + 3 % d (>L:B744_CHR_RUN_{n}) 0 == if{{ 0 (>L:B744_CHR_{n}) }}'; CMDD[f'~fltInst/{s}/clock_chrono_switch']=f'~fltInst/{s}/clock_chr_sw_pos'; CMDA[f'~fltInst/{s}/clock_date_switch']=f'(L:B744_CLK_DATE_{n}) ! (>L:B744_CLK_DATE_{n})'; CMDD[f'~fltInst/{s}/clock_date_switch']=f'~fltInst/{s}/clock_date_sw_pos'
WX='L_tfr L_wx L_wxt L_map L_gcs R_tfr R_wx R_wxt R_map R_gcs lrt rrt test'.split()
for i,x in enumerate(WX):
    d=f'~wxr/button_pos_{i}'; g=i//5 if i<10 else None
    if x[2:]=='gcs': HOLD['~wxr/panel/'+x]=f'L:B744_WXG_{g}'; VAL[d]=f'(L:B744_WXG_{g})'   # GC: i pavarur nga modaliteti, vepron sa mbahet
    elif x in('lrt','rrt'): CMDA['~wxr/panel/'+x]=f'{int(x=="rrt")} (>L:B744_WXT)'; VAL[d]=f'(L:B744_WXT) {int(x=="rrt")} =='
    elif g is not None: CMDA['~wxr/panel/'+x]=f'{i%5} (>L:B744_WXR_{g})'; VAL[d]=f'(L:B744_WXR_{g}) {i%5} =='
    else: CMDA['~wxr/panel/'+x]=f'(L:B744_WXB_{i}) ! (>L:B744_WXB_{i})'; VAL[d]=f'(L:B744_WXB_{i})'
for i,s in enumerate('LR'):
    KNOB[f'~wxr/panel/{s}_tilt_up']=(f'(L:B744_wxr_tilt_knob_{i}) 1 + 15 min (>L:B744_wxr_tilt_knob_{i})',f'(L:B744_wxr_tilt_knob_{i}) 1 - -15 max (>L:B744_wxr_tilt_knob_{i})'); KNOB[f'~wxr/panel/{s}_gain_up']=(f'(L:B744_wxr_gain_knob_{i}) 0.1 + 1 min (>L:B744_wxr_gain_knob_{i})',f'(L:B744_wxr_gain_knob_{i}) 0.1 - 0 max (>L:B744_wxr_gain_knob_{i})')
for n in(1,2,3,4):
    k=f'~fire/engine{n:02d}/ext_switch'; g=f'~fire/engine0{n}/ext_switch'; CMDA[f'~fire/engine{n}/ext_switch_arm']=CMDA[f'~fire/engine0{n}/ext_switch_arm']=f'(L:B744_FIRE_ARM_{n}) ! d (>L:B744_FIRE_ARM_{n}) if{{ (A:FUELSYSTEM VALVE SWITCH:{n+4}, Bool) if{{ {n+4} (>K:FUELSYSTEM_VALVE_CLOSE) }} }}'
    VAL[g+'/pos_arm']=f'(L:B744_FIRE_ARM_{n})'; VAL[g+'/pos_disch']=f'(L:B744_FIRE_DIS_{n})'
    for z in(f'~fire/engine{n}/ext_switch',g):
        u=(f'(L:B744_FIRE_ARM_{n}) if{{ (L:B744_FIRE_DIS_{n}) 1 + 1 min d (>L:B744_FIRE_DIS_{n}) abs if{{ {n} (>K:ENGINE_FIRE_EXTINGUISHER_DISCHARGE) }} }}'); w=u.replace('1 + 1 min','1 - -1 max')
        KNOB[z+'_B']=(u,w); KNOB[z+'_A']=(w,u)
for x,n in(('vorL',1),('vorR',2)):
    for y,e in(('coarse','WHOLE'),('ccoarse','WHOLE'),('fine','FRACT')): KNOB[f'~fms1/radio/{x}_freq_{y}_up']=(f'(>K:NAV{n}_RADIO_{e}_INC)',f'(>K:NAV{n}_RADIO_{e}_DEC)')
    KNOB[f'~fms1/radio/{x}_course_up']=(f'(>K:VOR{n}_OBI_INC)',f'(>K:VOR{n}_OBI_DEC)')
KNOB['~fms1/radio/ils_course_up']=('(>K:VOR3_OBI_INC)','(>K:VOR3_OBI_DEC)')
# FMS / CDU
# emrat e komandave XP ndjekin pozicionin fizik, jo etiketën: këtu janë etiketat e vërteta të CDU-së së 747-400
FK={'minus':'PLUSMINUS','period':'DOT','slash':'DIV','space':'SP','del':'DEL','clear':'CLR','execute':'EXEC','index':'INIT','fpln':'RTE','clb':'DEPARR','crz':'ATC','des':'VNAV','dir_intc':'FIX','legs':'LEGS','dep_arr':'HOLD','hold':'FMCCOMM','prog':'PROG','fix':'MENU','navrad':'NAVRAD','prev_pg':'PREVPAGE','next_pg':'NEXTPAGE'}
def fms(c):
    m=re.match(r'(?:~fms(\d)|\^FMS)/(.+)',c)
    if not m: return None
    n=m.group(1); k=m.group(2); k=re.sub(r'^(ls_key/|func_key/|button/|key/|alphanum/)','',k); q=re.sub('^key_','',k).lower(); kk=q.split('/')[-1]
    x=re.fullmatch(r'(?:ls_)?([lr])_?([1-6])',kk) or re.fullmatch(r'([lr])([1-6])',q.replace('/','').replace('ls_key',''))
    if x: b=x.group(1).upper()+x.group(2)
    elif re.fullmatch(r'[a-z0-9]',kk): b=kk.upper()
    else: b=FK.get(kk) or FK.get(kk.replace('key_',''))
    return f'(>H:B747_8_FMC_{n}_BTN_{b})' if b else ''
# ------------------------------------------------ treguesit
bus='(L:B744_PWR)'; sw=lambda i:VAL.get(B%i) or G('laminar/B747/button_switch/position[%d]'%i)
N1=lambda n:f'(A:TURB ENG N1:{n}, percent)'; pr=lambda n:f'(A:HYDRAULIC PRESSURE:{n}, psi) 900 <'
ANN={0:'(L:B744_MC)',1:'(L:B744_MW)',10:sw(13)+' !',11:'(A:EXTERNAL POWER AVAILABLE:1, Bool) (A:EXTERNAL POWER ON:1, Bool) ! and',12:'(A:EXTERNAL POWER ON:1, Bool)',13:'(A:EXTERNAL POWER AVAILABLE:2, Bool) (A:EXTERNAL POWER ON:2, Bool) ! and',14:'(A:EXTERNAL POWER ON:2, Bool)',74:'0',104:'(L:B748_Irs_On_Bat)',79:'(A:HYDRAULIC PRESSURE:4, psi) 900 <',64:'0',65:sw(73)+' !',66:sw(74)+' !',67:sw(82)+' !',68:sw(83)+' !',72:sw(75)+' !',73:sw(76)+' !',2:'0',3:sw(3),8:sw(11)+' !',9:sw(12)+' !'}
for n in(1,2): ANN[13+2*n]=f'(A:APU PCT RPM, percent) 95 > (A:APU GENERATOR ACTIVE:{n}, Bool) ! and'; ANN[14+2*n]=f'(A:APU GENERATOR ACTIVE:{n}, Bool)'
for n in(1,2,3,4):
    ANN[18+n]=sw(17+n)+' !'; ANN[22+n]=f'(A:GENERAL ENG GENERATOR ACTIVE:{n}, Bool) !'; ANN[26+n]=N1(n)+' 15 <'; ANN[30+n]=f'(A:HYDRAULIC SWITCH:{n}, Bool) ! {N1(n)} 15 < or'; ANN[3+n]=sw(6+n)+' !'
    ANN[39+n]=f'(A:FUELSYSTEM VALVE OPEN:{n}, percent) 50 <'; ANN[59+n]=f'0'; ANN[74+n]=sw(76+n)+' !'; ANN[104+n]=pr(n); ANN[108+n]=f'(L:XMLVAR_HYDRAULICS_DEMAND_{n}) 0 =='; ANN[112+n]=f'(L:B744_FIRE_DIS_{n}) abs 0 >'; ANN[117+n]='0'; ANN[121+n]=f'(A:GENERAL ENG STARTER ACTIVE:{n}, Bool)'
for i,p in enumerate([1,2,15,16,3,5,9,13,4,6,10,14,7,11,8,12]): ANN[44+i]=(f'(A:FUELSYSTEM PUMP SWITCH:{p}, Bool) !' if i>3 else f'(A:FUELSYSTEM PUMP SWITCH:{p}, Bool) (A:FUELSYSTEM TANK LEVEL:{1 if i<2 else 8}, percent) 1 < and')
FTL='(L:B744_TEST)'
for n in(1,2,3,4): ANN[26+n]+=f' (L:B744_DRV_{n}) or'
# dritat e MCP-së: të ndezura kur modaliteti është i armuar ose aktiv (AP_LNAV_ARMED / AP_VNAV_ARMED të WT rrinë 1 edhe kur është aktiv)
_CMD=lambda b,def_: f'(A:AUTOPILOT MASTER, Bool) (L:B744_CMD_ON) {b} & 0 != '+('(L:B744_CMD_ON) 0 == or ' if def_ else '')+'and'
ANN.update({257:'(L:AP_THR_ACTIVE)',258:'(L:AP_SPD_ACTIVE)',259:'(L:AP_LNAV_ARMED) (L:AP_LNAV_ACTIVE) or',260:'(L:AP_VNAV_ARMED) (L:AP_VNAV_ACTIVE) or',261:'(L:AP_FLCH_ACTIVE)',262:'(L:AP_HEADING_LOCK_ACTIVE)',263:'(L:AP_VS_ACTIVE)',264:'(L:AP_ALT_HOLD_ACTIVE)',265:'(L:AP_LOC_ARMED) (L:AP_LOC_ACTIVE) or',266:'(L:AP_APR_ARMED) (A:AUTOPILOT APPROACH ACTIVE, Bool) or',267:_CMD(1,True),268:_CMD(2,False),269:_CMD(4,False)})
ANN.update({69:'(L:B744_FZN)',71:'(L:B744_FPK_1) (L:B744_FPK_2) or (L:B744_FPK_3) or',2:'(L:B744_GPWS) 0 >',35:FTL,36:FTL,37:'(L:B744_CGO_D)',38:'(L:B744_JET) 0 > '+sw(46)+' and',39:'(L:B744_JET) 0 > '+sw(47)+' and'})
def rtp_lights():
    f=f'{U}plugins/xtlua_keysystems/scripts/B747.90.xt.lighting/B747.90.xt.lighting.lua'; r={}
    if os.path.exists(f):
        for m in re.finditer(r'annun_brightness_ratio\[(\d+)\]\s*=[^\n]*?annun\.(?:a|b)\.(\w+)',open(f,errors='replace').read()): r[int(m.group(1))]=m.group(2)
    return r
AN=rtp_lights()
SHT={'L':(1,4),'R':(2,5),'C':(3,)}   # radiot e veta; OFFSIDE ndizet te ai që merr radion e tjetrit dhe te i zoti i saj
HM=lambda q,p: '('+f'L:B744_RTP_{q}'+f') {SHT[p][0]} =='+(f' (L:B744_RTP_{q}) {SHT[p][1]} == or' if len(SHT[p])>1 else '')
OFFS=lambda p: f'(L:B744_RTP_{p}_OFF) ! {HM(p,p)} ! '+' '.join(f'(L:B744_RTP_{q}_OFF) ! {HM(q,p)} and or' for q in 'LCR' if q!=p)+' and'
for i,n in AN.items():
    if 126<=i<150:
        m=re.search(r'rtp_([LCR])_(\w+)',n)
        if m:
            p,x=m.groups(); c=re.search(r'vhf_([LCR])',x); h=re.search(r'hf_([LR])',x)
            ANN[i]=f'(L:B744_RTP_{p}_OFF) ! (L:B744_RTP_{p}) {dict(L=1,R=2,C=3)[c.group(1)]} == and' if c else f'(L:B744_RTP_{p}_OFF) ! (L:B744_RTP_{p}) {dict(L=4,R=5)[h.group(1)]} == and' if h else OFFS(p) if 'offside' in x else f'(L:B744_RTP_{p}_OFF)' if 'off' in x else f'(L:B744_RTP_{p}_OFF) ! (L:B744_RTP_{p}) 4 == (L:B744_HF_AM_1) and (L:B744_RTP_{p}) 5 == (L:B744_HF_AM_2) and or and'
    elif i>=150:
        m=re.search(r'ap_([LCR])_(\w+?)_(xmt|call|audio|aud)',n)
        if m and m.group(3)=='xmt' and m.group(2) in TXORD: ANN[i]=f'(L:B744_XMT_{m.group(1)}) {TXORD.index(m.group(2))} =='
        elif m and m.group(3)=='call' and m.group(2) in TXORD: ANN[i]=f'(L:B744_CALL_{TXORD.index(m.group(2))})'
        elif m and m.group(3)=='audio': ANN[i]=f'(L:B744_AUD_{m.group(1)}_{m.group(2)})'
def lit(d):
    s=S(d); m=re.search(r'_(\d+)$',s); i=int(m.group(1)) if m else 0
    if 'annunciator/brightness' in s: return f'{ANN.get(i,"0")} (L:B744_TEST) or {bus} * (L:{LV("laminar/B747/toggle_switch/position[13]")}) -1 == if{{ 0.35 * }}'   # IND LTS: TEST / BRT / DIM
    if 'avionics_on' in s: return bus
    if 'instrument_brightness_ratio_manual' in s: return f'(L:B744_switches_instrument_brightness_ratio_{i}) {bus} *'
    if 'panel_brightness_ratio_0' in s: return f'(L:B744_switches_instrument_brightness_ratio_6) (L:B744_switches_instrument_brightness_ratio_8) max {bus} *'
    if 'panel_brightness_ratio' in s: return f'(L:B744_switches_panel_brightness_ratio_{i if i<4 else 0}) {bus} *'
    if 'engine_fires' in s: return (f'(A:ENG ON FIRE:{i+1}, Bool) ' if i<4 else '0 ')+f'(L:B744_TEST) or {FT} or {bus} *'
    if 'exec_light' in s: return '(L:FMC_EXEC_ACTIVE)'
    if 'spill' in s: return f'0.6 {bus} *'
    return bus
# ------------------------------------------------ XML
esc=lambda c: escape(re.sub(r'\s+',' ',c).strip(),quote=False)
UT=lambda t,**k: f'<UseTemplate Name="{t}">'+''.join(f'<{a}>{esc(str(b))}</{a}>' for a,b in k.items())+'</UseTemplate>'
out=[]; KLK=' (L:B744_CLK) 1 + 1000 % (>L:B744_CLK)</LEFT_SINGLE_CODE>'.replace('>L','&gt;L'); comp=lambda n,b: out.append(f'<Component ID="{n}" Node="{n}">{b.replace("</LEFT_SINGLE_CODE>",KLK)}</Component>')
def anim(name,expr,lo,hi,lag=0,wrap=False,node=None):
    c=f'{expr} {-lo:g} + {100/((hi-lo) or 1):.8g} *' if lo else f'{expr} {100/((hi-lo) or 1):.8g} *'
    if wrap: c+=' 100 % 100 + 100 %'
    k=dict(ANIM_NAME=name,ANIM_CODE=c,ANIM_LENGTH=100)
    if lag: k['ANIM_LAG']=lag
    if wrap: k['ANIM_WRAP']='True'
    out.append(f'<Component ID="A_{name}">'+UT('ASOBO_GT_Anim_Code',**k)+'</Component>')
def lods(emri):   # skripte/lod.py: pa nivele të lehta loja nuk e vizaton kabinën nga jashtë
    import lod; b=emri.split('/')[-1]; L=lod.LODB if 'Interior' in b else lod.LODJ
    for i in range(1,len(L)+1): assert os.path.exists(f'{MOD}/{emri}_LOD{i}.gltf'),'mungon LOD: python3 skripte/lod.py'
    return ''.join(f'<LOD minSize="{m}" ModelFile="{f}.gltf"/>' for m,f in zip([100]+[x[0] for x in L[:-1]]+[0],[b]+[f'{b}_LOD{i}' for i in range(1,len(L)+1)]))
def dok(emri,guid,extra):
    s=f'<?xml version="1.0" encoding="utf-8"?>\n<ModelInfo guid="{{{guid}}}" version="1.1">\n<LODS>{lods(emri)}</LODS>\n<Behaviors>\n<Include ModelBehaviorFile="Asobo\\Common.xml"/>\n<Include ModelBehaviorFile="Asobo\\Generic.xml"/>\n'+'\n'.join(out)+'\n</Behaviors>\n</ModelInfo>\n'
    open(f'{MOD}/{emri}.xml','w').write(s); print(emri,'komponentë',len(out)); out.clear()
upd=lambda i,c,f=0,once=False: out.append(f'<Component ID="{i}">'+UT('ASOBO_GT_Update',UPDATE_CODE=c,**({'FREQUENCY':f} if f else {}),**({'UPDATE_ONCE':'True'} if once else {}))+'</Component>')
FSH=lambda x:f'1 (L:B744_WPP_{x}) 6.283185 * cos - 2 /'
guid=lambda n:str(uuid.uuid5(uuid.NAMESPACE_DNS,'fosswings.b744.'+n))
# ---------------- jashtë
P=lambda n,u='percent over 100':f'(A:{n}, {u})'
E={}
# këmbët 1 dhe 3 të modelit janë DJATHTAS, kurse pikat e kontaktit 1 dhe 3 janë majtas (matur me prova/rrotat.py)
cg=[('CENTER',0,0),('RIGHT',1,2),('LEFT',2,1),('RIGHT',3,4),('LEFT',4,3)]
PK={int(m[1]):[float(x) for x in m[2].split(',')] for m in re.finditer(r'^point\.(\d+) = (.*)$',open(f'{ROOT}/projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/flight_model.cfg').read(),re.M)}
def BOSHT(i,p):
    """këndi i boshtit të rrotave: në ajër i anuar (rrota e pasme poshtë), pranë tokës drejtohet aq sa lejon lartësia e këmbës, në tokë rri paralel me tokën"""
    _,x,l,y=PK[p][:4]; mx,k=(8,24) if i<3 else (53,28)
    return f'(A:PLANE ALT ABOVE GROUND, feet) {y:g} + (A:PLANE PITCH DEGREES, radians) sin {-x:g} * + (A:PLANE BANK DEGREES, radians) sin {l:g} * + 0 max {k} * (A:PLANE PITCH DEGREES, degrees) + {mx} min -12 max'
for s,i,p in cg:
    E[f'gear/deploy_ratio[{i}]']=P(f'GEAR {s} POSITION'); cc=P(f'CONTACT POINT COMPRESSION:{p}')
    E[f'gear/tire_vertical_deflection_mtr[{i}]']=f'{cc} {.5 if i==0 else .7} *'
    E[f'gear/tire_rotation_angle_deg[{i}]']=f'(A:{s} WHEEL ROTATION ANGLE, degrees)'
    E[f'gear/eagle_claw_angle_deg[{i}]']=BOSHT(i,p) if i else '0'; E[f'engines/throttle_used_ratio[{i}]']='0'
st='(A:GEAR STEER POSITION:0, percent over 100) 70 *'
E['gear/tire_steer_actual_deg[0]']=st
for i in(1,2): E[f'gear/tire_steer_actual_deg[{i}]']=f'{st} s0 abs 20 - 0 max 0.26 * l0 0 > if{{ -1 }} els{{ 1 }} *'
ail='(A:AILERON POSITION, Position)'; out_ok='(A:FLAPS HANDLE INDEX, Number) 1 >'
E.update({'flt_ctrls/l_aileron_inner':f'{ail} 10 *','flt_ctrls/r_aileron_inner':f'{ail} -10 *','flt_ctrls/l_aileron_outer':f'{ail} 25 * {out_ok} *','flt_ctrls/r_aileron_outer':f'{ail} -25 * {out_ok} *'})
for x in('rudder_lwr_pos','rudder_upr_pos'): E['flt_ctrls/'+x]='(A:RUDDER POSITION, Position) 30 *'
for x in('l_elev_inner','r_elev_inner','l_elev_outer','r_elev_outer'): E['flt_ctrls/'+x]='(A:ELEVATOR POSITION, Position) -20 *'
for i in range(3,11): E[f'flt_ctrls/spoilers[{i}]']=P('SPOILERS LEFT POSITION' if i<7 else 'SPOILERS RIGHT POSITION')+' 45 *'
for i in(1,2): E[f'controls/slat{i}_deploy_ratio']=P('LEADING EDGE FLAPS LEFT PERCENT')
for i in(1,2,3,4): E[f'flt_ctrls/flaps[{i}]']=f'(A:TRAILING EDGE FLAPS {"LEFT" if i<3 else "RIGHT"} ANGLE, degrees)'
E['controls/elevator_trim']='(A:ELEVATOR TRIM PCT, percent over 100)'
for i in(0,1): E[f'wing/wing_tip_deflection_deg[{i}]']=f'(A:WING FLEX PCT:{i+1}, percent over 100) 14 * -13 max 25 min'
for i in range(4): E[f'engines/engine_rotation_angle_deg[{i}]']=f'(L:B744_FAN_{i+1})'; E[f'engines/thrust_reverser_deploy_ratio[{i}]']=P(f'TURB ENG REVERSE NOZZLE PERCENT:{i+1}')
E['misc/door_open_ratio[0]']=P('INTERACTIVE POINT OPEN:0')
for i in range(15): E[f'B744_DOOR_{i}']=P(f'INTERACTIVE POINT OPEN:{i}')   # dyert.py
# dyert e 747-400F: pikat e ndërveprimit sipas renditjes te konfig.py (IPF)
EF={f'misc/custom_slider_ratio[{k}]':P(f'INTERACTIVE POINT OPEN:{i}') for k,i in {0:0,9:1,11:2,8:3,7:4,10:7,6:8}.items()}
# dritat e kabinës së pasagjerëve: normalisht fik; niveli nga tableti (0/1/2) dhe vetëm me rrymë AC, jo nga bateria
KABINA_DR='(A:EXTERNAL POWER ON:1, Bool) (A:EXTERNAL POWER ON:2, Bool) or (A:APU GENERATOR ACTIVE:1, Bool) or (A:APU GENERATOR ACTIVE:2, Bool) or '+' '.join(f'(A:GENERAL ENG GENERATOR ACTIVE:{n}, Bool) or' for n in(1,2,3,4))+' (L:B744_CAB) 2 / 1 min * d *'
def jashte(emri,gid,ex,lit,E):
    miss=[]
    for d,(lo,hi) in ex.items():
        k=d.replace('sim/flightmodel2/','').replace('sim/cockpit2/','').replace('laminar/B747/','')
        if k not in E: miss.append(k); continue
        anim(slug(d),E[k],lo,hi,wrap='rotation_angle' in k)
    # FREQUENCY e shabllonit është 1 herë/s: pa 60 ventilatorët kërcejnë. Shpejtësia e dukshme kufizohet, përndryshe 80°/kuadër duket si e ndalur.
    upd('B744_FANS','(E:SIMULATION TIME, second) s0 (L:B744_T0) - 0 max 0.2 min s1 l0 (>L:B744_T0) '+' '.join(f'(L:B744_FAN_{n}) {N1(n)} s2 196.8 * l2 15 * 900 + min l1 * + 360 % (>L:B744_FAN_{n})' for n in(1,2,3,4)),60)
    for n in json.load(open(f'{ROOT}/skripte/{lit}')): comp(n,UT('ASOBO_GT_Material_Emissive_Code',EMISSIVE_CODE=KABINA_DR))
    for x in 'LR': anim('B744_WIPER_'+x,FSH(x),0,1)
    dok(emri,guid(gid),''); print('pa vlerë jashtë:',emri,miss)
jashte('B744_Exterior','exterior',EX,'ext_lit.json',E)
if os.path.exists(f'{ROOT}/skripte/f_ranges.json'): jashte('../../FossWings_B744F/model/B744F_Exterior','exteriorF',json.load(open(f'{ROOT}/skripte/f_ranges.json')),'f_lit.json',{**E,**EF})
# ---------------- brenda
VK={S(d):d for d in R}
def value(d):
    s=S(d); b=s.split('@')[0]
    if '@' in s and b in DRUM: return DRUM[b]
    return VAL.get(b) or G(d.split('@')[0])
for d,(lo,hi) in R.items():
    s=S(d); b=s.split('@')[0]; v=value(d)
    if '@' in s and b in DRUM:
        L=float(s.split('@')[1]); anim(slug(d.replace('@','_LOOP')),f'{v} {L:g} %',lo,hi); continue
    if '@' in s: d=d.replace('@','_LOOP')
    pl=re.search(r'set_dial_pos|heading/degrees$|altitude_dial_ft$|display_brightness|barometer_setting|heading_electric|bearing$|clock_chr_seconds|ias_mach/rheostat|freq_(MHz|khz)/sel_dial|digts_\d+_dial|vvi_dial_fpm$',s)
    anim(slug(d),v,lo,hi,lag=0 if pl or re.search('yoke|brake_ratio|lever|trim|throttle',s) else 400,wrap=bool(pl))
dyn=D['dyn']
def near(pos,flt,lim):
    b=None
    for d,ps in dyn.items():
        if re.search(flt,d):
            for p in ps:
                q=math.dist(p,pos)
                if q<lim and (b is None or q<b[0]): b=(q,d)
    return b[1] if b else None
LATCHRE=re.compile(r'cover|toggle_switch/position(?!_2[01]$)|^~button_switch/position_(?!1[4-7]$|2[6-9]$|86$|8[78]$)|toggle_sw_pos|RMI_|gear_lock|visor|sel_dial_pos')
stat={'veprim':0,'gjenerik':0,'pa':[]}
IDX=re.compile(r'\[(\d+)\]')
def tip(c): 
    t=' '.join(x for x in c['args'] if '/' not in x and not re.fullmatch(r'-?[\d.]+',x)); t=re.sub(r'^(hand|button|rotate\w*|left_right|up_down|four_arrows|knob\w*|small|large)\s*','',t.strip()); t=re.sub(r'\b(hand|button|rotate_\w+|left_right|up_down|four_arrows|none)\b','',t)
    return re.sub(r'[^A-Za-z0-9 /&-]','',t).strip().replace('  ',' ') or 'Control'
KAP=[(c['pos'],re.search(r'cover(\d+)',' '.join(c['args']))[1]) for _,c in D['clicks'] if 'switch_cover' in ' '.join(c['args'])]
for node,c in D['clicks']:
    a=[S(x).replace('sim/','^',1) if x.startswith('sim/') and c['cmd'].startswith('command') else S(x) for x in c['args'] if '/' in x and re.match(r'[\w~^]',x) and x.split('/')[0] in('laminar','sim','B744')]
    raw=[x for x in c['args'] if x.split('/')[0] in('laminar','sim','B744')]; t=tip(c); cmd=c['cmd']
    if cmd in('device','drag_xy') or not a: 
        if cmd=='drag_xy' and a and 'ovhd_map_light' in a[0]:   # rrota ndryshon ku drejtohet drita e hartës: 0 tabela, 1 prehri, 2 paneli i përparmë
            m='L:B744_MAPA_'+('1' if 'capt' in a[0] else '2'); comp(node,UT('ASOBO_GT_Interaction_WheelAndContinuousLeft',CLOCKWISE_CODE=f'({m}) 1 + 3 % (>{m})',ANTICLOCKWISE_CODE=f'({m}) 2 + 3 % (>{m})',SWITCH_DIRECTION='Horizontal',TOOLTIPID='Overhead Map Light Aim')); stat['veprim']+=1; continue
        if cmd=='drag_xy' and a and 'yoke' in a[0]: comp(node,UT('ASOBO_GT_Interaction_LeftSingle_Code',LEFT_SINGLE_CODE='(L:B744_YOKE_HIDE) ! (>L:B744_YOKE_HIDE)',TOOLTIPID='Yoke'))
        continue
    k=a[0]
    if cmd=='command':
        f=fms(k) if k.startswith('~fms') else None
        mp=[x for x in KM.get(raw[0],[]) if x in R]; d=CMDD.get(k); d=VK.get(d) if d else (mp[0] if mp else None)
        if d is None and not f and k not in CMDA: d=near(c['pos'],'cover' if 'cover' in k else r'position|switch_pos|button|btn|sw_pos',.022)
        act=f or CMDA.get(k)
        if act is None and d: act=ACT.get(S(d))
        if f=='' or(act is None and d is None): stat['pa'].append(k); continue
        kv=next((n for q,n in KAP if 'cover' not in k and math.dist(q,c['pos'])<.004),None); kl=kv and LV(f'laminar/B747/button_switch_cover/position[{int(kv)}]')   # kapaku i mbyllur: klikimi e hap, nuk e shtyp çelësin
        KP=(lambda x: f'(L:{kl}) 0.5 > if{{ {x} }} els{{ 1 (>L:{kl}) }}') if kl else (lambda x: x)
        if k in HOLD: comp(node,UT('ASOBO_GT_Interaction_LeftSingle_Leave_Code',LEFT_SINGLE_CODE=f'1 (>{HOLD[k]})'+(f' 1 (>L:{LV(d)})' if d and S(d) not in VAL else ''),LEFT_LEAVE_CODE=f'0 (>{HOLD[k]})'+(f' 0 (>L:{LV(d)})' if d and S(d) not in VAL else ''),TOOLTIPID=t+(' (hold 2 s for OFF)' if 'rtp' in k else ''))); stat['veprim']+=1; continue
        if act: stat['veprim']+=1
        else: stat['gjenerik']+=1
        own=d is not None and S(d) not in VAL
        if own and LATCHRE.search(S(d)):
            l=LV(d); lo,hi=R[d]
            g=f'(L:{l}) {hi:g} == if{{ {0 if lo==0 else lo:g} }} els{{ {hi:g} }} (>L:{l})'
            if act and f'(>L:{l})' in act: g=''
            comp(node,UT('ASOBO_GT_Interaction_LeftSingle_Code',LEFT_SINGLE_CODE=KP(f'{act or ""} {g}'),TOOLTIPID=t))
        elif own and act and f'(>L:{LV(d)})' not in act or own and not act:
            comp(node,UT('ASOBO_GT_Interaction_LeftSingle_Leave_Code',LEFT_SINGLE_CODE=KP(f'1 (>L:{LV(d)}) {act or ""}'),LEFT_LEAVE_CODE=f'0 (>L:{LV(d)})',TOOLTIPID=t))
        else: comp(node,UT('ASOBO_GT_Interaction_LeftSingle_Code',LEFT_SINGLE_CODE=KP(act),TOOLTIPID=t))
        continue
    if cmd=='toggle':
        d='~misc/cockpit_door_ratio'; comp(node,UT('ASOBO_GT_Interaction_LeftSingle_Code',LEFT_SINGLE_CODE=ACT[d],TOOLTIPID=t)); stat['veprim']+=1; continue
    # rrotulla, leva, çelësa me shumë pozicione
    if cmd in('axis_knob','drag_rotate','drag_axis'): d=raw[0]
    else:
        mp=[x for x in KM.get(raw[0],[])+(KM.get(raw[1],[]) if len(raw)>1 else []) if x in R]; d=mp[0] if mp else None
    kn=KNOB.get(k) or (KNOB.get(S(d)) if d else None)
    if kn is None and 'fms' in k: 
        n=re.search(r'fms(\d)',k); d=f'laminar/B747/fms{n.group(1)}/display_brightness'
    if kn is None and d is None: d=near(c['pos'],r'dial|knob|rheostat|vol|sel_pos|sw_pos',.03)
    if kn is None:
        if d is None: stat['pa'].append(k); continue
        l=LV(d); lo,hi=R.get(d,(0,1)); step=1 if (hi-lo)>=2 and cmd!='axis_knob' or 'sel_dial_pos' in d or 'sel_pos' in d or 'switch_pos' in d else (hi-lo)/20 or .05
        if S(d).startswith('sim/') is False or 1: kn=(f'(L:{l}) {step:g} + {hi:g} min (>L:{l})',f'(L:{l}) {step:g} - {lo:g} max (>L:{l})')
        stat['gjenerik']+=1
    else: stat['veprim']+=1
    comp(node,UT('ASOBO_GT_Interaction_WheelAndContinuousLeft',CLOCKWISE_CODE=kn[0],ANTICLOCKWISE_CODE=kn[1],SWITCH_DIRECTION='Vertical' if cmd in('drag_rotate','command_switch_up_down') else 'Horizontal',TOOLTIPID=t))
for n,d in D['lit']: comp(n,UT('ASOBO_GT_Material_Emissive_Code',EMISSIVE_CODE=lit(d)))
VIS={'~autopilot/vert_spd/window_open':'(L:AP_VS_ACTIVE)','~autopilot/ias_mach/window_open':'(L:XMLVAR_SpeedIsManuallySet)','~autopilot/vert_speed/show_thousands':VS+' abs 1000 >=','show_thousands':ALT+' 1000 >=','show_tenThousands':ALT+' 10000 >=','mach_dec':'(L:XMLVAR_AirSpeedIsInMach)'}
nov=set()
# Dukshmëria e nyjës duhet të përfshijë edhe prindërit: një fëmijë me kod '1' mbetej i dukshëm kur prindi fshihej (pika e Mach-ut mbi shifrën e parë të IAS).
GN=json.load(open(f'{MOD}/B744_Interior.gltf'))['nodes']; PRI={c:i for i,n in enumerate(GN) for c in n.get('children',[])}; NR={n.get('name'):i for i,n in enumerate(GN)}; VK={}
def me_prinder(n):
    L=[]; i=NR.get(n)
    while i is not None:
        c=VK.get(GN[i].get('name')); i=PRI.get(i)
        if c and c!='1' and c not in L: L.append(c)
    return ' '.join(L)+' and'*(len(L)-1) if L else '1'
for n,v in D['vis']:
    s=S(v[3]); e=VIS.get(s) or next((x for q,x in VIS.items() if not q.startswith('~') and q in s),None)
    if e is None: nov.add(s); continue
    h,lo,hi=v[0],v[1],v[2]; cond=f'{e} s0 {lo:g} >= l0 {hi:g} <= and'; VK[n]=(cond+' !') if h=='hide' else '1'
for n in VK: comp(n,UT('ASOBO_GT_Visibility_Code',VISIBILITY_CODE=me_prinder(n)))
# gjendja: rryma, sinkronizimet, ora
RA='(A:PLANE ALT ABOVE GROUND MINUS CG, feet)'; V='(A:VERTICAL SPEED, feet per minute)'
# GPWS: 1 sink rate, 2 pull up, 3 gear, 4 flaps, 5 too low terrain, 6 don't sink, 7 glideslope. Zarfet 3-5: ata të avionikës WT (Honeywell).
IAS='(A:AIRSPEED INDICATED, knots)'; AL='(A:INDICATED ALTITUDE, feet)'; GR='(A:GEAR HANDLE POSITION, Bool)'; LF='(A:FLAPS HANDLE INDEX, Number) 5 >='; DN=f'{V} -100 <'; CLB='(L:B744_GP_TO)'
GO,FO='(L:B744_button_switch_position_5) !','(L:B744_button_switch_position_4) !'; GSD='(A:NAV GLIDE SLOPE ERROR:3, degrees) -0.41 /'
def zgjidh(L): return f'{L[0][0]} if{{ {L[0][1]} }} els{{ {zgjidh(L[1:]) if len(L)>1 else 0} }}'
GPC=[(f'(A:SIM ON GROUND, Bool) {RA} 2450 > or',0),(f'{V} neg {RA} 1.9 * 1600 + >',2),(f'{V} neg {RA} 1.6 * 1000 + > {RA} 10 > and',1),
 (f'{CLB} {RA} 50 > and {DN} and {GR} {LF} and ! and {RA} (L:B744_GP_PK) {AL} - 300 min 10 - 11.54 * < and',6),
 (f'{CLB} ! {GR} ! and {DN} and {IAS} 190 < and {RA} 500 < and {GO} and',3),(f'{CLB} ! {GR} ! and {DN} and {IAS} 190 >= and {RA} {IAS} 190 - 8.333 * 500 + 1000 min < and {GO} and',5),
 (f'{CLB} ! {GR} and {LF} ! and {DN} and {IAS} 159 < and {RA} 245 < and {FO} and',4),(f'{CLB} ! {GR} and {LF} ! and {DN} and {IAS} 159 >= and {RA} {IAS} 159 - 8.297 * 245 + 1000 min < and {FO} and',5),
 (f'(L:B744_TCF) (L:B744_button_switch_position_6) ! and {CLB} ! and {V} -300 < and',5),
 (f'(A:NAV HAS GLIDE SLOPE:3, Bool) {GR} and (L:B744_GSI) ! and {RA} 1000 < and {RA} 30 > and {GSD} 1.3 > and {RA} 150 {GSD} 1.3 - 80 * - > and',7)]
upd('B744_GPWS',f'(A:SIM ON GROUND, Bool) if{{ 1 (>L:B744_GP_TO) {AL} (>L:B744_GP_PK) }} {RA} 1000 > if{{ 0 (>L:B744_GP_TO) }} {V} 0 > if{{ {AL} (>L:B744_GP_PK) }} '
 f'(L:B744_button_switch_position_3) if{{ {RA} 1000 < (A:SIM ON GROUND, Bool) ! and if{{ 1 (>L:B744_GSI) }} 0 (>L:B744_button_switch_position_3) }} {RA} 1000 > (A:SIM ON GROUND, Bool) or if{{ 0 (>L:B744_GSI) }} '
 f'{zgjidh(GPC)} (L:B744_FX_GP) ! * (>L:B744_GPWS) (A:ENG ON FIRE:1, Bool) (A:ENG ON FIRE:2, Bool) or (A:ENG ON FIRE:3, Bool) or (A:ENG ON FIRE:4, Bool) or (L:B744_FIRE_X) or {FT} {bus} * or (>L:B744_FIRE)',4)
# fshirëset: 0 OFF, 1 LOW, 2 HIGH; kur fiket, krahu e mbyll harkun dhe ndalet në pushim. Zëri në çdo kthim.
WIP='(E:SIMULATION TIME, second) s0 (L:B744_WPT) - 0 max 0.2 min s1 l0 (>L:B744_WPT) '
for x in 'LR':
    k=SP('antiice/wndshlsd_wiper_'+x)+f' {bus} *'; p=f'(L:B744_WPP_{x})'
    WIP+=f'{k} 0 > {p} 0 > or if{{ {p} s2 l1 {k} 1 > if{{ 1.15 }} els{{ 0.75 }} * + s3 l2 0.5 < l3 0.5 >= and l3 1 >= or if{{ (L:B744_WPS) 1 + 1000 % (>L:B744_WPS) }} l3 1 >= if{{ {k} 0 > if{{ l3 1 - }} els{{ 0 }} }} els{{ l3 }} (>L:B744_WPP_{x}) }} '
upd('B744_FSHIRESE',WIP,30)
for x in 'LR': anim('B744_WIPER_'+x,FSH(x),0,1)
upd('B744_STATE',f'(A:ELECTRICAL MAIN BUS VOLTAGE:6, volts) 18 > (>L:B744_PWR) (L:{LV("laminar/B747/toggle_switch/position[13]")}) 1 == (>L:B744_TEST) '+' '.join(f'1 (>A:BUS LOOKUP INDEX, Number) (A:BUS CONNECTION ON:{n+1}, Bool) (>L:XMLVAR_Bus{n}ToMain_Connected)' for n in(1,2,3,4))+' (L:XMLVAR_APU_StarterKnob_Pos) 2 == (A:APU PCT RPM, percent) 5 > and if{ 1 (>L:XMLVAR_APU_StarterKnob_Pos) } '+' '.join(f'(L:B744_CHR_RUN_{n}) 1 == if{{ (L:B744_CHR_{n}) 0.25 + (>L:B744_CHR_{n}) }}' for n in(1,2)),4)
D1=['ELECTRICAL_APU_Bleed','AS01B_AUTO_THROTTLE_ARM_STATE','XMLVAR_StandbyPower_Selector','WT_748_RECIRC_LWR','WT_748_TRIM_AIR_L','WT_748_TRIM_AIR_R','XMLVAR_BattToHotBatt_Connected','XMLVAR_DeiceWindshield:1','XMLVAR_DeiceWindshield:2','WT_748_FUEL_XFEED:2','WT_748_FUEL_XFEED:3','WT_748_FUEL_PUMP_2_AFT_ON','WT_748_FUEL_PUMP_3_AFT_ON','WT_748_Yaw_Damper:1','WT_748_Yaw_Damper:2']+[f'WT_748_PACK_ON:{n}' for n in(1,2,3)]+[f'WT_748_BLEED_ON:{n}' for n in(1,2,3,4)]
LAT=[7,8,9,10,11,12,37,38,40,45,75,76]  # 34/35 (outflow MAN) dhe 41 (HI FLOW) nisin të fikur
always=' '.join(f'0.6 (>L:B744_switches_panel_brightness_ratio_{i})' for i in range(4))+' '+' '.join(f'0.9 (>L:B744_switches_instrument_brightness_ratio_{i})' for i in range(12))+' 0.6 (>L:B744_switches_instrument_brightness_ratio_6) 0.6 (>L:B744_switches_instrument_brightness_ratio_8) 1 (>L:B744_RTP_L) 2 (>L:B744_RTP_R) 3 (>L:B744_RTP_C) 2 (>L:B744_XMT_R) 1 (>L:B744_XMT_C) 5 (>L:B744_BANK) 1 (>K:AVIONICS_MASTER_1_SET) 1 (>K:AVIONICS_MASTER_2_SET) '
always+=' '.join(f'1 (>L:{x})' for x in D1 if x not in('ELECTRICAL_APU_Bleed','AS01B_AUTO_THROTTLE_ARM_STATE','WT_748_FUEL_PUMP_2_AFT_ON','WT_748_FUEL_PUMP_3_AFT_ON'))+' '+' '.join(f'1 (>L:{LV(f"laminar/B747/button_switch/position[{i}]")})' for i in LAT)+' '+' '.join(f'1 (>L:{LV(f"laminar/B747/air/pack_ctrl/sel_dial_pos[{i}]")})' for i in range(3))
run='(A:GENERAL ENG COMBUSTION:1, Bool) if{ '+' '.join(f'2 (>L:B748_IRS_Knob_State:{n})' for n in(1,2,3))+' '+' '.join(f'1 (>L:XMLVAR_HYDRAULICS_DEMAND_{n})' for n in(1,2,3,4))+' 1 (>L:AS01B_AUTO_THROTTLE_ARM_STATE) 1 (>L:WT_748_FUEL_PUMP_2_AFT_ON) 1 (>L:WT_748_FUEL_PUMP_3_AFT_ON) 1 (>L:WT_SEAT_BELTS_MODE) 3 (>L:XMLVAR_Transponder_Mode) '+' '.join(f'(A:HYDRAULIC SWITCH:{n}, Bool) ! if{{ {n} (>K:HYDRAULIC_SWITCH_TOGGLE) }}' for n in(1,2,3,4))+' '+' '.join(f'(A:LIGHT {a}, Bool) ! if{{ {i} (>K:{e}) }}' for a,i,e in [(f'LANDING:{n}',n,'LANDING_LIGHTS_TOGGLE') for n in(1,2,3,4)]+[('TAXI:1',1,'TOGGLE_TAXI_LIGHTS'),('NAV',1,'TOGGLE_NAV_LIGHTS'),('LOGO',1,'TOGGLE_LOGO_LIGHTS'),('STROBE',1,'STROBES_TOGGLE')])+' }'   # nisja nga pista: dritat e ngritjes
# pa asnjë burim AC, bateria mban vetëm zbarat e veta (jo gjithë avionin); më së shumti 6 prova
# karroca GPU e lojës: thirret një herë kur bateria ndizet në parking me motorët fikur; REQUEST_POWER_SUPPLY e dytë do ta largonte
upd('B744_GPU_THIRR','(A:SIM ON GROUND, Bool) ! (A:GROUND VELOCITY, knots) 2 > or if{ 0 (>L:B744_GPU) } els{ (L:B744_GPU) ! (A:ATC ON PARKING SPOT, Bool) and (A:BRAKE PARKING POSITION, Bool) and (A:ELECTRICAL MASTER BATTERY:1, Bool) and (A:GENERAL ENG COMBUSTION:1, Bool) ! and (A:GENERAL ENG COMBUSTION:4, Bool) ! and if{ 1 (>L:B744_GPU) 0 (>K:REQUEST_POWER_SUPPLY) } }',1)
upd('B744_DCISOL','4 (>A:BUS LOOKUP INDEX, Number) (A:BUS CONNECTION ON:6, Bool) (L:B744_DCISO) ! == if{ 0 (>L:B744_ISO_N) } els{ (L:B744_ISO_N) 6 < if{ (L:B744_ISO_N) 1 + (>L:B744_ISO_N) 4 6 (>K:2:ELECTRICAL_BUS_TO_BUS_CONNECTION_TOGGLE) } }',1)
# ---- ndriçimi: ekranet ndjekin rrotullat e tyre; sensori i dritës i ul natën si në avionin real (faktorët janë vlerësim yni)
BR=lambda i: f'(L:B744_switches_instrument_brightness_ratio_{i})'
FM=lambda n: '(L:'+LV(f'laminar/B747/fms{n}/display_brightness')+') 12.5 * 1 min'   # rrotulla e CDU-së shkon 0..0.08
for n,b in {'PFD1':BR(2),'ND1':BR(0),'ND2':BR(3),'PFD2':BR(5),'EICAS1':BR(9),'EICAS2':BR(10),'CDU1':FM(1),'CDU2':FM(2),'CDU3':FM(3),'ISFD':'0.9 (L:B744_ISFD_DIM) 0.1 * -','EFB':'0.7'}.items(): comp('SCREEN_'+n,UT('ASOBO_GT_Material_Emissive_Code',EMISSIVE_CODE=f'{b} (L:B744_AMB) *'))
upd('B744_AMBIENT','(E:TIME OF DAY, enum) s0 1 == if{ 1 } els{ l0 3 == if{ 0.12 } els{ 0.4 } } (>L:B744_AMB)',2)
# dritat e kabinës (LIGHT CABIN) janë gjithmonë të lidhura; fuqinë e jep potenciometri i secilës rrotull. STORM i çon të gjitha në maksimum.
FL=lambda k: f'(L:B744_light_flood_rheostat_{k})'
# drita e taksimit: vetëm me rrotën e hundës poshtë e të bllokuar; RWY TURNOFF: edhe në tokë (celësi nuk lëviz)
upd('B744_DRITA_TAXI','(A:GEAR CENTER POSITION, percent) 99 > 100 * s0 14 (>K:2:LIGHT_POTENTIOMETER_SET) l0 (A:SIM ON GROUND, Bool) * 15 (>K:2:LIGHT_POTENTIOMETER_SET)',2)
upd('B744_DRITA','(A:LIGHT CABIN, Bool) ! if{ 1 (>K:CABIN_LIGHTS_ON) } '+' '.join(f'{e} (L:B744_STORM) max 100 * near s0 (L:B744_POT_{n}) l0 != if{{ l0 (>L:B744_POT_{n}) l0 {n} (>K:2:LIGHT_POTENTIOMETER_SET) }}' for n,e in {1:FL('overhead'),3:FL('captain_panel'),4:FL('first_officer_panel'),5:FL('mcp_panel'),6:FL('aisle_stand'),7:'(L:B744_light_map_rheostat_captain) (L:B744_MAPA_1) 0 == * (L:B744_light_chart_rheostat_captain) max',9:'(L:B744_light_map_rheostat_observer)',8:'(L:B744_light_map_rheostat_first_officer) (L:B744_MAPA_2) 0 == * (L:B744_light_chart_rheostat_first_officer) max',**{10+i*2+k:f'(L:B744_light_map_rheostat_{w}) (L:B744_MAPA_{i+1}) {k+1} == *' for i,w in enumerate(('captain','first_officer')) for k in(0,1)}}.items()),5)
# ekranet INBD / LWR: i njëjti xham, tekstura tjetër (ekrane_shtese.py). Capt INBD: EICAS NORM PFD; F/O: PFD NORM EICAS. Capt LWR: EICAS-PRI NORM ND; F/O e kundërt.
CI,FI,CLW,FLW=(SP('flt_inst/'+x) for x in('capt_inbd_display','fo_inbd_display','capt_lwr_display','fo_lwr_display'))
LND1=f'{CLW} 2 =='; LND2=f'{LND1} ! {FLW} 0 == and'; LPRI=f'{LND1} {FLW} 0 == or ! {CLW} 0 == {FLW} 2 == or and'
for n,(c,b) in {'ND1':(f'{CI} 1 ==',0),'ND1_EICAS2':(f'{CI} 0 ==',0),'ND1_PFD1':(f'{CI} 2 ==',0),'ND2':(f'{FI} 1 ==',3),'ND2_EICAS2':(f'{FI} 2 ==',3),'ND2_PFD2':(f'{FI} 0 ==',3),
  'EICAS2':(f'{LND1} {LND2} or {LPRI} or !',10),'EICAS2_ND1':(LND1,10),'EICAS2_ND2':(LND2,10),'EICAS2_EICAS1':(LPRI,10)}.items():
    k='SCREEN_'+n; e=UT('ASOBO_GT_Visibility_Code',VISIBILITY_CODE=c); i=next((i for i,x in enumerate(out) if x.startswith(f'<Component ID="{k}" ')),None)
    if i is None: comp(k,e+UT('ASOBO_GT_Material_Emissive_Code',EMISSIVE_CODE=f'{BR(b)} (L:B744_AMB) *'))
    else: out[i]=out[i].replace('</Component>',e+'</Component>')
# burimet, audioja, dritat e shenjave, kontrasti i radarit
AL='B744_ap_L_'; VL=lambda x:f'(L:{LV(f"laminar/B747/ap_L/{x}/audio_vol")})'; RC=SP('ap_L/vor_adf_rcvr'); FT_=SP('ap_L/nav_filter'); NS=SP('safety/no_smoking')
lid=[f'{SP("flt_inst/air_data_src/"+s)} 2 * (>L:B748_Air_Data_Source_Knob_State:{n}) {SP("flt_inst/irs_src/"+s)} (>L:B748_IRS_Source_Knob_State:{n})' for s,n in(('capt',1),('fo',2))]
lid+=[f'{BR(b)} 100 * (L:B744_wxr_gain_knob_{n-1}) 2 * 1 min * near (>L:WT_MFD_{n}_CONTRAST)' for n,b in((1,1),(2,4))]
lid.append(f'{NS} 2 == {NS} 1 == (A:GEAR HANDLE POSITION, Bool) and or (A:CABIN NO SMOKING ALERT SWITCH, Bool) != if{{ (>K:CABIN_NO_SMOKING_ALERT_SWITCH_TOGGLE) }}')
MIC=lambda p,x: f'(L:B744_AUD_{p}_{x})'+(f' (L:B744_XMT_{p}) {TXORD.index(x)} == or' if x in TXORD else '')+(f' {NOOBS[p]} and' if p!='C' else '')   # mikrofoni i zgjedhur dëgjon edhe pa dritën e gjelbër
AV=lambda p,x: f'{MIC(p,x)} (L:{LV(f"laminar/B747/ap_{p}/{x}/audio_vol")}) *'
MX=lambda x: f"{AV('L',x)} {AV('R',x)} max {AV('C',x)} max"; ON=lambda x: f"{MIC('L',x)} {MIC('R',x)} or {MIC('C',x)} or"
for n,x in((1,'vhf_L'),(2,'vhf_R'),(3,'vhf_C')): lid.append(f'{ON(x)} s0 (L:B744_RX_{n}) l0 != if{{ l0 (>L:B744_RX_{n}) l0 (>K:COM{n}_RECEIVE_SELECT) }}')
VL=MX
for i,(e,v) in enumerate({'COM1_VOLUME_SET':VL('vhf_L'),'COM2_VOLUME_SET':VL('vhf_R'),'COM3_VOLUME_SET':VL('vhf_C'),'NAV1_VOLUME_SET_EX1':VL('vor_adf'),'NAV2_VOLUME_SET_EX1':VL('vor_adf'),'ADF_VOLUME_SET':VL('vor_adf'),'NAV3_VOLUME_SET_EX1':VL('app_mkr'),'NAV4_VOLUME_SET_EX1':VL('app_mkr')}.items()): lid.append(f'{v} 100 * near s0 (L:B744_AV_{i}) l0 != if{{ l0 (>L:B744_AV_{i}) l0 (>K:{e}) }}')
IDK=lambda k: ' '.join(f'(L:B744_AUD_{p}_vor_adf) {SP(f"ap_{p}/nav_filter")} 0 != and {SP(f"ap_{p}/vor_adf_rcvr")} {k} == and'+(' or' if p!='L' else '') for p in 'LRC')
IDN=[(IDK(k),a,e) for k,a,e in((0,'NAV SOUND:1','RADIO_VOR1_IDENT_TOGGLE'),(1,'NAV SOUND:2','RADIO_VOR2_IDENT_TOGGLE'),(2,'ADF SOUND:1','RADIO_ADF_IDENT_TOGGLE'),(3,'ADF SOUND:2','RADIO_ADF2_IDENT_TOGGLE'))]
APK=lambda ks,f: ' '.join(f'{MIC(p,"app_mkr")} '+' '.join(f'{SP(f"ap_{p}/app_rcvr")} {k} =='+(' or' if i else '') for i,k in enumerate(ks))+' and'+(f' {SP(f"ap_{p}/nav_filter")} 0 != and' if f else '')+(' or' if p!='L' else '') for p in 'LRC')
IDN+=[(APK((0,1),1),'NAV SOUND:3','RADIO_VOR3_IDENT_TOGGLE'),(APK((2,),1),'NAV SOUND:4','RADIO_VOR4_IDENT_TOGGLE')]   # APP: ILS L/C = NAV 3, ILS R = NAV 4; MKR veç
for i,(c,a,e) in enumerate(IDN): lid.append(f'{c} s0 (L:B744_ID_{i}) l0 != if{{ l0 (>L:B744_ID_{i}) (A:{a}, Bool) l0 != if{{ (>K:{e}) }} }}')
lid.append(APK((3,),0)+' s0 (L:B744_ID_M) l0 != if{ l0 (>L:B744_ID_M) (A:MARKER SOUND, Bool) l0 != if{ (>K:MARKER_SOUND_TOGGLE) } }')
upd('B744_LIDHJE',' '.join(lid),4)
FILL=' '.join(f'{v} (>L:{LV("laminar/B747/"+d+"/sel_dial_pos")})' for d,v in {'flt_inst/capt_inbd_display':1,'flt_inst/fo_inbd_display':1,'flt_inst/capt_lwr_display':1,'flt_inst/fo_lwr_display':1,'flt_inst/eiu_src/capt':1,'flt_inst/eiu_src/fo':2,'flt_inst/eiu_src/ctr_pnl':1,
  'flt_inst/flt_dir_src/fo':2,'flt_inst/nav_src/fo':3,'flt_inst/irs_src/fo':2,'flt_inst/air_data_src/fo':1,'safety/no_smoking':1,'ap_L/nav_filter':1,'ap_R/nav_filter':1,'ap_C/nav_filter':1}.items())
FILL+=' '+' '.join(f'1 (>L:{LV(f"laminar/B747/fltInst/{s}/clock_et_sel_pos")})' for s in('capt','fo'))+' 1 (>L:B744_WXR_0) 1 (>L:B744_WXR_1) 0.5 (>L:B744_wxr_gain_knob_0) 0.5 (>L:B744_wxr_gain_knob_1) '
FILL+=' '.join(f'1 (>L:{LV("laminar/B747/"+d+"/sel_dial_pos")})' for d in('electrical/stby_ignit','electrical/auto_ignit','air/equip_cooling'))+' '
FILL+=' '.join(f'0 (>L:B744_{v})' for v in ['FZN','FEC','SMOKE','TCF']+[f'F{k}_{n}' for k,N in(('PK','123'),('FCC','123'),('FMC','12'),('EIU','123'),('ADC','13'),('IRS','123'),('XP','12'),('WX','12'),('CA','12')) for n in N])+' '
FILL+=' '.join(f'0.7 (>L:{LV(f"laminar/B747/ap_{p}/{x}/audio_vol")})' for p in 'LCR' for x in TXORD+['app_mkr','spkr','vor_adf'])+' '+' '.join(f'-1 (>L:B744_AV_{i})' for i in range(8))+' '+' '.join(f'-1 (>L:B744_RX_{n})' for n in(1,2,3))+' 1 (>L:B744_AUD_R_vhf_R) '+' '.join(f'{v} (>L:B744_HF_{k})' for k,v in {'A_1':8891,'S_1':5598,'A_2':8864,'S_2':5649,'SENS_1':50,'SENS_2':50}.items())+' '+' '.join(f'500 (>L:B744_comm_rtp_{p}_hf_sens_ctrl_rheostat)' for p in 'LCR')+' '+' '.join(f'0 (>L:B744_CALL_{i})' for i in range(10))
always=' '.join(f'-1 (>L:B744_POT_{n})' for n in(1,3,4,5,6,7,8,9,10,11,12,13))+' '+FILL+' 1 (>L:B744_AUD_L_vhf_L) 1 (>L:B744_AMB) 0.25 (>L:B744_light_flood_rheostat_overhead) '+' '.join(f'0.2 (>L:B744_light_flood_rheostat_{k})' for k in('captain_panel','first_officer_panel','mcp_panel','aisle_stand'))+' '+' '.join(f'0.072 (>L:{LV(f"laminar/B747/fms{n}/display_brightness")})' for n in(1,2,3))+' '+always
upd('B744_INIT',always+' '+run,once=True)
sys.path.insert(0,f'{ROOT}/skripte'); import klikimet; klikimet.shto(out,esc,UT,f'{ROOT}/projekti/PackageSources/html_ui/Pages/VCockpit/Instruments/FossWings/B744/EFB/B744_KLIK.js')
for i in range(432): comp(f'EFBT_{i:03d}',UT('ASOBO_GT_Interaction_LeftSingle_Code',LEFT_SINGLE_CODE=f'{i} (>L:B744_EFB_XY) (L:B744_EFB_N) 1 + 1000 % (>L:B744_EFB_N)',TOOLTIPID='Tablet'))   # prekja e tabletit
dok('B744_Interior',guid('interior'),'')
print('klikime me veprim',stat['veprim'],'gjenerike',stat['gjenerik'],'pa hartë',len(stat['pa']),stat['pa'][:60]); print('vis pa vlerë',nov); print('annun RTP/AP',len(AN))
