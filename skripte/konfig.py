"""Prodhon cfg-të e B747-400 për MSFS 2024 nga të dhënat e .acf-së. Njësitë: ft, lb, lon+ para, lat+ djathtas, vert+ lart; origjina = CG e X-Plane."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from perbashket import *; from obj8 import Obj,rot; from gltf import interp; import numpy as np, uuid
acf={}
for l in open(U+'747-400.acf',encoding='latin-1'):
    p=l.split(None,2)
    if len(p)==3 and p[0]=='P': acf[p[1]]=p[2].strip()
F=lambda k: float(acf[k])
tab=lambda hdr,rows: ','.join([hdr]+[':'.join(f'{x:.4g}' for x in r) for r in rows])
M=[0,.1,.2,.3,.4,.5,.6,.7,.8,.9]; N=[0,20,25,30,40,50,55,60,65,70,75,80,85,90,95,100,105,110,115,120]
V='[VERSION]\nmajor = 1\nminor = 0\n\n'
def shkruaj(n,s,d=SIM):
    os.makedirs(d,exist_ok=True); open(f'{d}/{n}','w').write((V if n.endswith('.cfg') and n not in('model.cfg','panel.cfg') else '')+s.strip()+'\n')
kv=lambda s:'\n'.join(' = '.join(x.split('=',1)) for x in s.split() )
# ---------------------------------------------------------------- aircraft
LIV=[l.split('|') for l in open(f'{ROOT}/skripte/livery.txt').read().split('\n') if l.strip()] if os.path.exists(f'{ROOT}/skripte/livery.txt') else [['Shtepi','','N744FW','','FOSS WINGS']]
flt=''.join(f'''
[FLTSIM.{i}]
title = "FOSS Wings 747-400 {n}"
model = ""
panel = ""
sound = ""
soundai = ""
texture = "{t}"
description = "Boeing 747-400 (CF6-80C2B1F)"
wip_indicator = 0
ui_manufacturer = "Boeing"
ui_type = "747-400"
ui_variation = "{n}"
ui_typerole = "Commercial Airliner"
ui_createdby = "FOSS Wings"
ui_thumbnailfile = ""
ui_certified_ceiling = 45100
ui_max_range = 7260
ui_autonomy = 14
ui_fuel_burn_rate = 24000
atc_id = "{reg}"
atc_id_enable = 1
atc_airline = "{al}"
atc_flight_number = "744"
atc_heavy = 1
atc_parking_types = "GATE,RAMP,CARGO"
atc_parking_codes = "{code}"
isAirTraffic = 0
isUserSelectable = 1
canBeUsedByAITraffic = 0
''' for i,(n,t,reg,code,al) in enumerate(LIV))
shkruaj('aircraft.cfg','''[GENERAL]
atc_type = "BOEING"
atc_model = "B744"
Category = "airplane"
performance = "Cruise 0.85 Mach, FL350-FL410\\nMTOW 875,000 lb\\nRange 7,260 nm"
wip_indicator = 0
icao_type_designator = "B744"
icao_manufacturer = "BOEING"
icao_model = "747-400"
icao_engine_type = "Jet"
icao_engine_count = 4
icao_WTC = "H"

[PILOT]
pilot = "Pilot_Male_Uniform"
copilot = "Pilot_Female_Uniform"
pilot_default_animation = "Idle1_PoseAirliner"
copilot_default_animation = "Idle2_PoseAirliner"
pilot_attach_node = "PILOT_0"
copilot_attach_node = "PILOT_1"

[SERVICES]
FUELTRUCK = 1
BAGGAGE_LOADER = 1
CATERING_TRUCK = 1
BOARDING_RAMP = 1
GROUND_POWER_UNIT = 1
PUSHBACK = 1
MARSHALLER = 1
JETWAY = 1

[EFFECTS]
'''+flt)
# ---------------------------------------------------------------- flight_model
gal=round(381552/6.7); T=[('Center',.30,(14.1,0,-7.6)),('Main1',.078,(-11.3,-50,-1.7)),('Main2',.22,(8.1,-20,-5.9)),('Main3',.22,(8.1,20,-5.9)),('Main4',.078,(-11.3,50,-1.7)),('Reserve2',.023,(-25,-75,1.5)),('Reserve3',.023,(-25,75,1.5)),('Stab',.058,(-105,0,8))]
P=[('CtrL','Center',35,'JX'),('CtrR','Center',35,'JX'),('M1Fwd','Main1',25,'J1'),('M1Aft','Main1',25,'J1'),('M2Fwd','Main2',25,'J2'),('M2Aft','Main2',25,'J2'),('O2Fwd','Main2',32,'JX'),('O2Aft','Main2',32,'JX'),('M3Fwd','Main3',25,'J3'),('M3Aft','Main3',25,'J3'),('O3Fwd','Main3',32,'JX'),('O3Aft','Main3',32,'JX'),('M4Fwd','Main4',25,'J4'),('M4Aft','Main4',25,'J4'),('StabL','Stab',30,'Center'),('StabR','Stab',30,'Center'),('ApuPump','Main2',25,'APU')]
OUTL=[3,4,7,8,16,17,51,53,32,33,56,58,43,44,61,63,60]   # numrat e linjave që lexon EICAS-i i Working Title
L={o:(f'L_{p[0]}_out',f'P_{p[0]}',p[3]) for o,p in zip(OUTL,P)}; rest=[]
rest+=[(f'L_{p[0]}_in',p[1],f'P_{p[0]}') for p in P]
for n in(1,2,3,4): rest+=[(f'L_J{n}_X',f'J{n}',f'V_Xfeed{n}'),(f'L_X{n}_JX',f'V_Xfeed{n}','JX'),(f'L_J{n}_V',f'J{n}',f'V_Eng{n}'),(f'L_V{n}_E',f'V_Eng{n}',f'Engine{n}')]
rest+=[('L_R2_V','Reserve2','V_Res2'),('L_VR2_M2','V_Res2','Main2'),('L_R3_V','Reserve3','V_Res3'),('L_VR3_M3','V_Res3','Main3'),('L_M1_V','Main1','V_M1M2'),('L_VM1_M2','V_M1M2','Main2'),('L_M4_V','Main4','V_M4M3'),('L_VM4_M3','V_M4M3','Main3')]
i=1; k=0
for q in rest:
    while i in L: i+=1
    L[i]=q
while max(L)>len(L):
    i=1
    while i in L: i+=1
    k+=1; p=P[(k-1)%16]; L[i]=(f'L_{p[0]}_in{k+1}',p[1],f'P_{p[0]}')
# pompat e motorëve: ushqim me thithje direkt nga depozita e vet, që motori të mos fiket kur s'ka rrymë
for n in(1,2,3,4): L[62+2*n]=(f'L_Thith{n}',f'Main{n}',f'P_Mot{n}'); L[63+2*n]=(f'L_Mot{n}_out',f'P_Mot{n}',f'J{n}')
def tin(t): return ','.join(v[0] for v in L.values() if v[2]==t)
def tout(t): return ','.join(v[0] for v in L.values() if v[1]==t)
fs=['Version = Latest']
for i,(n,r,p) in enumerate(T,1): fs.append(f'Tank.{i} = Name:{n}#Title:{n}#Capacity:{gal*r:.0f}#UnusableCapacity:{8 if r>.05 else 2}#Position:{p[0]},{p[1]},{p[2]}#Priority:{[3,1,1,1,1,2,2,4][i-1]}'+(f'#InputOnlyLines:{tin(n)}' if tin(n) else '')+f'#OutputOnlyLines:{tout(n)}')
fs+=[f'Line.{i} = Name:{L[i][0]}#Source:{L[i][1]}#Destination:{L[i][2]}' for i in sorted(L)]
fs+=[f'Junction.{i} = Name:{n}#InputOnlyLines:'+','.join(v[0] for v in L.values() if v[2]==n and v[1].startswith('P_')) for i,n in enumerate(['J1','J2','J3','J4','JX'],1)]
VAL=['Xfeed1','Xfeed2','Xfeed3','Xfeed4','Eng1','Eng2','Eng3','Eng4','Res2','Res3','M1M2','M4M3']
fs+=[f'Valve.{i} = Name:V_{n}#OpeningTime:2#Circuit:{40+i}' for i,n in enumerate(VAL,1)]
fs+=[f'Pump.{i} = Name:P_{p[0]}#Pressure:{p[2]}#DestinationLine:{L[o][0]}#TankFuelRequired:{p[1]}#Type:Electric#Index:{i}' for i,(o,p) in enumerate(zip(OUTL,P),1)]
fs+=[f'Pump.{17+n} = Name:P_Mot{n}#Pressure:10#DestinationLine:L_Mot{n}_out#TankFuelRequired:Main{n}#Type:EngineDriven#Index:{n}' for n in(1,2,3,4)]
fs+=[f'Engine.{n} = Name:Engine{n}#Index:{n}' for n in(1,2,3,4)]+['APU.1 = Name:APU#FuelBurnRate:120']
xf=','.join(f'OpenValve.V_Xfeed{n}' for n in(1,2,3,4)); en=','.join(f'OpenValve.V_Eng{n}' for n in(1,2,3,4)); al=','.join([f'StartPump.P_{p[0]}' for p in P if 'Stab' not in p[0]]+[f'StartPump.P_Mot{n}' for n in(1,2,3,4)])
fs+=[f'Trigger.1 = Condition:Autostart_Enabled#EffectTrue:{xf},{en},{al}','Trigger.2 = Condition:Autoshutdown_Enabled#EffectTrue:'+(en+','+al).replace('Open','Close').replace('Start','Stop'),
 'Trigger.3 = Condition:APUStarter_On#EffectTrue:StartPump.P_ApuPump',
 f'Trigger.4 = Target:Main2#Threshold:{40000/6.7:.0f}#Condition:TankQuantityBelow#EffectTrue:OpenValve.V_Res2#EffectFalse:CloseValve.V_Res2',
 f'Trigger.5 = Target:Main3#Threshold:{40000/6.7:.0f}#Condition:TankQuantityBelow#EffectTrue:OpenValve.V_Res3#EffectFalse:CloseValve.V_Res3']
ground=-18.7; nose,body,wing=-19.49,-19.28,-20.10
def cp(cls,lon,lat,v,dmg,brk,r,steer,sc,ratio,damp,ext,ret,snd,sp=1): return f'{cls},{lon},{lat},{v},{dmg},{brk},{r},{steer},{sc},{ratio},{damp},{ext},{ret},{snd},0,{290 if cls==1 else 0},{sp}'
pts=[cp(1,79.16,0,nose,2000,0,2.0,70,ground-nose,2.0,.7,13,12,0),cp(1,-10.9,-6.05,body,3000,1,2.1,0,ground-body,1.7,.75,13,13,2,2),cp(1,-10.9,6.05,body,3000,2,2.1,0,ground-body,1.7,.75,13,13,3,2),cp(1,.68,-16.53,wing,3000,1,2.1,0,ground-wing,1.28,.75,13,13,2,2),cp(1,.68,16.53,wing,3000,2,2.1,0,ground-wing,1.28,.75,13,13,3,2)]
sc=lambda x,y,z,s,d=800: cp(2,x,y,z,d,0,0,0,0,0,0,0,0,s)
pts+=[sc(-51,-104,5,5),sc(-51,104,5,6),sc(8.2,-39.1,-15,5),sc(8.2,39.1,-15,6),sc(-21.7,-68.8,-12,5),sc(-21.7,68.8,-12,6),sc(100,0,0,4),sc(70,0,-9.5,4),sc(-60,0,-9,9),sc(-90,0,-3,9),sc(-125,0,40,8)]
# ACAP 7.3: hunda mban 93300 lb (CG para) dhe 37000 lb (CG 33 %) nga 803000 -> CG 3.9 ft para rrotave te 33 % MAC, 8.3 ft te 17 %. Te ne ishte 3 ft dhe hunda ngrihej që në 60 kt.
# Rrotat rrinë te modeli (79.13 / -10.9 / 0.68 ft); krahu, bishti dhe masat zhvendosen DG ft përpara (njësoj si rrotat prapa).
DG=5.3
def balanco(t):
    f=lambda m:m[1]+f'{float(m[2])+DG:g}'
    for rx,n in((r'^(empty_weight_CG_position = )(-?[\d.]+)',1),(r'^((?:wing_pos_apex|htail_pos|vtail_pos)_lon = )(-?[\d.]+)',3),(r'^(station_load\.\d+ = \d+,)(-?[\d.]+)',None),(r'^(Tank\.\d+ = .*?#Position:)(-?[\d.]+)',8),(r'^(aero_center_lift = |fuselage_center_pos = )(-?[\d.]+)',2)):
        t,k=re.subn(rx,f,t,flags=re.M); assert k==n or n is None and k in(11,12),(rx,k)
    return t
FL=[(0,0),(1,1),(5,8),(10,17),(20,27),(25,32),(30,43)]; VF=[-1,280,260,240,230,205,180]; LF=[0,.0,.25,.45,.72,.84,1]; DF=[0,.0,.08,.16,.38,.58,1]
def fl(n,typ,rows,**k): return f'[FLAPS.{n}]\n'+kv(f'type={typ} system_type=1 span-outboard={k["sp"]} extending-time={k["t"]} damaging-speed=300 blowout-speed=340 maneuvering_flaps=0 lift_scalar={k["l"]} drag_scalar={k["d"]} pitch_scalar=1 max_on_ground_position=6')+'\n'+'\n'.join(f'flaps-position.{i} = {r}' for i,r in enumerate(rows))+'\n'
B=[('First',60,0,3,33),('Business',28,0,0,75),('Economy A',12,0,0,120),('Economy B',-30,0,0,130),('Economy C',-68,0,2,102)]
st=['190,85.2,-1.7,10,CAPTAIN,1','190,85.2,1.7,10,FIRST OFFICER,2','170,70,0,10,OBSERVER,0','1870,20,0,3,CABIN CREW,0']+[f'{int(n*195*.75)},{x},{y},{z},{t},0' for t,x,y,z,n in B]+['28000,45,0,-6,FORWARD CARGO,6','24000,-45,0,-6,AFT CARGO,6','4000,-78,0,-4,BULK CARGO,6']
cruise=[(0,.8),(1,1)]
shkruaj('flight_model.cfg',f'''[WEIGHT_AND_BALANCE]
max_gross_weight = 875000
empty_weight = {F('acf/_m_empty'):.0f}
reference_datum_position = 0,0,0
empty_weight_CG_position = -1.0,0,-3
CG_forward_limit = 0.085
CG_aft_limit = 0.33
empty_weight_pitch_MOI = 21500000
empty_weight_roll_MOI = 13800000
empty_weight_yaw_MOI = 34500000
empty_weight_coupled_MOI = 800000
activate_mach_limit_based_on_cg = 0
activate_cg_limit_based_on_mach = 0
max_number_of_stations = 30
'''+'\n'.join(f'station_load.{i} = {s}' for i,s in enumerate(st))+f'''

[CONTACT_POINTS]
static_pitch = 0
static_cg_height = {-ground}
gear_system_type = 1
tailwheel_lock = 0
gear_locked_on_ground = 1
gear_locked_above_speed = -1
max_number_of_points = 30
max_speed_full_steering = 15
max_speed_decreasing_steering = 70
min_available_steering_angle_pct = 0.1
max_speed_full_steering_castering = 15
max_speed_decreasing_steering_castering = 40
'''+'\n'.join(f'point.{i} = {p}' for i,p in enumerate(pts))+'''

[FUEL]
fuel_type = 2
number_of_tank_selectors = 1
electric_pump = 1
engine_driven_pump = 0
fuel_dump_rate = 0.0001

[FUEL_SYSTEM]
'''+'\n'.join(fs)+'''

[AIRPLANE_GEOMETRY]
'''+kv('''wing_area=5650 wing_span=211.4 wing_root_chord=48 wing_camber=1.2 wing_thickness_ratio=0.1 wing_dihedral=7 wing_incidence=2 wing_twist=-3.5 oswald_efficiency_factor=0.82 wing_winglets_flag=1 wing_sweep=37.5 wing_pos_apex_lon=39.8 wing_pos_apex_vert=-5
htail_area=1470 htail_span=72.8 htail_pos_lon=-105 htail_pos_vert=8 htail_incidence=0 htail_sweep=37.5 htail_thickness_ratio=0.09 vtail_area=830 vtail_span=32.2 vtail_sweep=45 vtail_pos_lon=-100 vtail_pos_vert=26 vtail_thickness_ratio=0.1
fuselage_length=225 fuselage_diameter=22 elevator_area=350 aileron_area=222 rudder_area=247 elevator_up_limit=23 elevator_down_limit=17 aileron_up_limit=20 aileron_down_limit=20 rudder_limit=30 rudder_trim_limit=25 elevator_trim_limit=12 spoiler_limit=60
spoilerons_available=1 aileron_to_spoileron_gain=1.2 min_ailerons_for_spoilerons=4 min_flaps_for_spoilerons=0 spoiler_extension_time=1.5 spoiler_handle_available=1 auto_spoiler_available=1 auto_spoiler_auto_retracts=1 auto_spoiler_min_speed=60
positive_g_limit_flaps_up=2.5 positive_g_limit_flaps_down=2 negative_g_limit_flaps_up=-1 negative_g_limit_flaps_down=0 load_safety_factor=1.5 elevator_trim_neutral=0 aileron_to_rudder_scale=0 flap_to_aileron_scale=0 fly_by_wire=0''')+'''
fuselage_center_pos = -8,0,0
elevator_elasticity_table = 0:1,150:1,250:0.8,350:0.55,450:0.35
aileron_elasticity_table = 0:1,150:1,250:0.8,350:0.55,450:0.35
rudder_elasticity_table = 0:1,150:1,200:0.6,300:0.25,400:0.13
elevator_trim_elasticity_table = 0:1,250:1,350:0.8,450:0.6

[AERODYNAMICS]
'''+kv('''lift_coef_pitch_rate=-40 lift_coef_daoa=0 lift_coef_delta_elevator=-1.1 lift_coef_horizontal_incidence=0 lift_coef_flaps=0.92 lift_coef_spoilers=-0.35 drag_coef_zero_lift=0.0165 drag_coef_flaps=0.085 drag_coef_gear=0.018 drag_coef_spoilers=0.055
side_force_slip_angle=-2.6 side_force_roll_rate=1.2 side_force_yaw_rate=12 side_force_delta_rudder=-1.8 pitch_moment_horizontal_incidence=0 pitch_moment_delta_elevator=-6 pitch_moment_delta_trim=-6 pitch_moment_pitch_damping=-1050 pitch_moment_aoa_0=-0.05 pitch_moment_daoa=0 pitch_moment_flaps=-0.12 pitch_moment_gear=-0.004 pitch_moment_spoilers=0.02 pitch_moment_delta_elevator_propwash=0 pitch_moment_pitch_propwash=0
roll_moment_slip_angle=0.45 roll_moment_roll_damping=-2 roll_moment_yaw_rate=-1.8 roll_moment_spoilers=0 roll_moment_delta_aileron=-0.17 roll_moment_delta_rudder=0.2 roll_moment_delta_aileron_trim_scalar=-0.17 yaw_moment_slip_angle=1.35 yaw_moment_roll=0.5 yaw_moment_yaw_damping=-32 yaw_moment_yaw_propwash=0 yaw_moment_delta_aileron=-0.003 yaw_moment_delta_rudder=0.85 yaw_moment_delta_rudder_propwash=0 yaw_moment_delta_rudder_trim_scalar=0.85 compute_aero_center=0 aero_center_lift=-6 lift_coef_at_drag_zero=0.1 lift_coef_at_drag_zero_flaps=0.1''')+'''
lift_coef_aoa_table = -3.15:0,-0.8:-1.2,-0.2:-0.72,-0.1:-0.27,0:0.25,0.05:0.51,0.1:0.77,0.15:1.02,0.2:1.24,0.24:1.36,0.27:1.38,0.32:1.18,0.4:0.9,0.8:0.75,3.15:0
lift_coef_ground_effect_mach_table = 0.054:1.12
lift_coef_mach_table = 0:1,0.7:1.02,0.85:1.04,0.92:0.95
lift_coef_delta_elevator_mach_table = 0:0
lift_coef_daoa_mach_table = 0:0
lift_coef_pitch_rate_mach_table = 0:0
lift_coef_horizontal_incidence_mach_table = 0:0
drag_coef_zero_lift_mach_tab = 0:0,0.8:0,0.84:0.0005,0.86:0.0018,0.88:0.005,0.9:0.012,0.92:0.025,0.95:0.05,1:0.09
side_force_slip_angle_mach_table = 0:0
side_force_delta_rudder_mach_table = 0:0
side_force_yaw_rate_mach_table = 0:0
side_force_roll_rate_mach_table = 0:0
pitch_moment_aoa_table = -3.15:0,-0.8:0.4,-0.2:0.1,0:0,0.2:-0.1,0.27:-0.15,0.4:-0.35,0.8:-0.7,3.15:0
pitch_moment_delta_elevator_aoa_table = -180:-1,-40:0.4,-20:0.7,0:1,14:0.95,20:0.8,40:0.4,180:-1
pitch_moment_horizontal_incidence_aoa_table = 0:1
pitch_moment_daoa_aoa_table = 0:1
pitch_moment_pitch_alpha_table = 0:1
pitch_moment_delta_elevator_mach_table = 0:0
pitch_moment_daoa_mach_table = 0:0
pitch_moment_pitch_rate_mach_table = 0:0
pitch_moment_horizontal_incidence_mach_table = 0:0
pitch_moment_aoa_0_mach_table = 0:0
roll_moment_aoa_table = 0:0
roll_moment_slip_angle_aoa_table = 0:1
roll_moment_roll_rate_aoa_table = 0:1
roll_moment_delta_aileron_aoa_table = 0:1
roll_moment_slip_angle_mach_table = 0:0
roll_moment_delta_rudder_mach_table = 0:0
roll_moment_delta_aileron_mach_table = 0:0
roll_moment_yaw_rate_mach_table = 0:0
roll_moment_roll_rate_mach_table = 0:0
yaw_moment_aoa_table = 0:0
yaw_moment_slip_angle_aoa_table = 0:1
yaw_moment_yaw_rate_aoa_table = 0:1
yaw_moment_delta_rudder_aoa_table = 0:1
yaw_moment_slip_angle_mach_table = 0:0
yaw_moment_delta_rudder_mach_table = 0:0
yaw_moment_delta_aileron_mach_table = 0:0
yaw_moment_yaw_rate_mach_table = 0:0
yaw_moment_roll_rate_mach_table = 0:0
elevator_scaling_table = -1:1,0:0.6,1:1
aileron_scaling_table = 0:1
rudder_scaling_table = 0:1
aileron_load_factor_effectiveness_table = 0:1

[FLIGHT_TUNING]
'''+kv('modern_fm_only=1 cruise_lift_scalar=1 parasite_drag_scalar=1 induced_drag_scalar=1 flap_induced_drag_scalar=0.8 elevator_effectiveness=1 elevator_maxangle_scalar=1 aileron_effectiveness=1 rudder_effectiveness=1 rudder_maxangle_scalar=1 pitch_stability=1 roll_stability=1 yaw_stability=1 pitch_gyro_stability=1 roll_gyro_stability=1 yaw_gyro_stability=1 elevator_trim_effectiveness=1 aileron_trim_effectiveness=1 rudder_trim_effectiveness=1 hi_alpha_on_roll=0 hi_alpha_on_yaw=0 p_factor_on_yaw=0 torque_on_roll=0 gyro_precession_on_yaw=0 engine_wash_on_roll=0 wingflex_scalar=1 wingflex_offset=0 stall_coef_at_min_weight=0.8')+'''

[REFERENCE SPEEDS]
'''+kv(f'full_flaps_stall_speed={110} flaps_up_stall_speed=165 cruise_speed=490 cruise_mach=0.85 crossover_speed=300 max_mach=0.92 max_indicated_speed=365 max_flaps_extended=180 normal_operating_speed=340 airspeed_indicator_max=450 rotation_speed_min=145 climb_speed=340 cruise_alt=35000 takeoff_speed=165 spawn_cruise_altitude=35000 spawn_descent_altitude=10000 best_angle_climb_speed=250 approach_speed=152 best_glide=250 max_gear_extended=270 fly_assistant_use_dynamic_speeds=1')+'''

[INTERACTIVE POINTS]
interactive_point.0 = 0.2,72.2,-9.3,-1.6,2,0,0,-90,0,0,0,0,0,0
interactive_point.1 = 0.2,41.1,-10.4,-1.6,0,0,0,-90,75,0,65,0,0,0
interactive_point.2 = 0.2,72.2,9.3,-1.6,0,0,0,90,75,0,65,0,0,0
interactive_point.3 = 0.1,62.3,8,-8.7,1,0,0,90,0,0,0,0,0,0
interactive_point.4 = 0.1,-43.6,8,-8.6,1,0,0,90,0,0,0,0,0,0
interactive_point.5 = 0.33,-14,-55,-3,3,0,0,90,0,0,0,0,0,0
interactive_point.6 = 0.33,84,10.8,-6.5,4,0,0,45,0,0,0,0,0,0
interactive_point.7 = 0.2,3.1,-10.4,-1.6,2,0,0,-90,0,0,0,0,0,0
interactive_point.8 = 0.2,-29.3,-10.3,-1.6,2,0,0,-90,0,0,0,0,0,0
interactive_point.9 = 0.2,-76.9,-9.1,-1.7,2,0,0,-90,0,0,0,0,0,0
interactive_point.10 = 0.2,41.1,10.4,-1.6,2,0,0,90,0,0,0,0,0,0
interactive_point.11 = 0.2,3.1,10.4,-1.6,2,0,0,90,0,0,0,0,0,0
interactive_point.12 = 0.2,-29.3,10.3,-1.6,2,0,0,90,0,0,0,0,0,0
interactive_point.13 = 0.2,-76.9,9.1,-1.7,2,0,0,90,0,0,0,0,0,0
interactive_point.14 = 0.2,-55.3,8.6,-7.3,1,0,0,90,0,0,0,0,0,0

'''+fl(0,1,[f'{d},{v},{l},{c}' for (n,d),v,l,c in zip(FL,VF,LF,DF)],sp=.7,t=35,l=1,d=1)+'\n'+fl(1,2,[f'{d},{v},{c},{c}' for d,v,c in zip([0,10,25,25,25,25,25],VF,[0,.5,1,1,1,1,1])],sp=.95,t=9,l=.35,d=.05))
# ---------------------------------------------------------------- engines
E=[(8.23,-68.8,-7,-21.69),(0,-39.1,-10.2,8.23),(0,39.1,-10.2,8.23),(0,68.8,-7,-21.69)]
# shtytja bruto dhe ajri: 57160 lb statike me N1 104.3 (FCOM/TCDS), ~12500 lb neto ne kufirin CLB ne FL350 (llogari: skripte/n1.py)
base=lambda n:(n/104)**2.7
FM=[1,.945,.9,.875,.862,.85,.835,.815,.795,.78]
assert len(N)<=20 and len(M)<=10   # SDK: tabelat 2D të motorit më së shumti 11x21 me kokën; me 23 rreshta shtytja në lojë ishte 0 (30.12.2026)
thr=[[n]+[base(n)*f for f in FM] for n in N]; air=[[n]+[15*(n/101)**1.1 for m in M] for n in N]
shkruaj('engines.cfg','[GENERALENGINEDATA]\nengine_type = 1\nfuel_flow_scalar = 1\nmin_throttle_limit = -0.25\nmaster_ignition_switch = 0\nstarter_type = 2\nmax_contrail_temperature = -39.724\n'+'\n'.join(f'Engine.{i} = {e[3]},{e[1]},{e[2]}\nThrustAnglesPitchHeading.{i} = 0,0' for i,e in enumerate(E))+'\n\n[TURBINEENGINEDATA]\n'+kv(f'''fuel_flow_gain=0.002 inlet_area=47 rated_N2_rpm=9827 static_thrust={56700} reverser_available=1 reverser_mach_controlled=0 afterburner_available=0 ThrustSpecificFuelConsumption=0.335 AfterBurnThrustSpecificFuelConsumption=0
epr_max=1.6 epr_tc=5 epr_tuning_constant=1 oil_temp_cooling_constant=0.3 oil_temp_heating_constant=700 oil_temp_tc=0.03 oil_temp_tuning_constant=1 oil_press_max=8640 oil_press_tc=0.8 oil_press_tuning_constant=1 itt_peak_temperature=2100 itt_tc=2 itt_tuning_constant=1 egt_peak_temperature=2060 egt_tc=2 egt_tuning_constant=1 fuel_press_max=5760 fuel_press_tc=2 fuel_press_tuning_constant=1 variable_inlet=0 primary_nozzle_available=0
starter_N1_max_pct=10 starter_N1_rate=8 min_condition_lever_for_combustion=0.01 min_n1_for_combustion=3 min_n2_for_combustion=15 min_n1_for_starter_cutoff=200 min_n2_for_starter_cutoff=50 min_n2_for_apu_bleed_air_cutoff=200 bleed_air_on_n2_tc=0.6 fuel_flow_max_itt_factor=2 fuel_flow_min_itt_factor=0.9 n1_cooling_factor=0.01 n1_normal_tc=0.4 n1_start_max_rate=1.2 n1_start_combustion_max_rate=2
idle_fuel_flow=1350 low_idle_n1=25 low_idle_n2=63 high_n1=106 high_n2=101 high_fuel_flow=19000 min_n2_for_fuel_flow=15 mach_influence_on_n1=8 fuel_flow_max=22000 fuel_flow_controller_p=0.5 fuel_flow_controller_i=0.01 fuel_flow_controller_d=0.1 fuel_flow_controller_iboundary=10 fuel_flow_controller_dboundary=100 max_torque_protection=0 max_n1_protection=117.5 max_n2_protection=112.5 max_egt_protection=3000''')+'''
ignition_auto_type = "Flaps,AntiIce"
n2_from_bleed_air_psi_table = 0:0,5:8,12:20,20:29
N1_to_oil_pressure_table = 0:0,0.25:0.6,0.9:0.95,1:1
mach_0_corrected_commanded_ne_table = 0:1:1.4:4:22.57,0:63:63.3:65.4:80,0.25:78:78.3:79.9:92,0.5:88:88.5:91:100,0.75:95.5:97:100.5:105,0.9:99.5:102:105:107.5,1:101.5:106:108:109
mach_hi_corrected_commanded_ne_table = 0.9:1:1.4:4:22.57,0:60:60.4:62.8:80,0.25:76:76.3:78.2:92,0.5:86:86.6:89:100,0.75:93:95:98.5:105,0.9:97:101:104.5:107.5,1:99:104.5:107.5:109
n2_to_n1_table = 0:0:0.9,0:0:0,10:2:8,20:4:14,30:7:19,40:11:25,50:17:31,60:23:38,70:36:50,80:56:66,90:79:85,100:103:106,110:117:118
density_on_torque_table = 0:1
n1_and_mach_on_thrust_table = '''+tab('0:'+':'.join(map(str,M)),thr)+'\ncorrected_airflow_table = '+tab('0:'+':'.join(map(str,M)),air)+'\n\n[JET_ENGINE]\nthrust_scalar = 1\n\n[DISABLED_CONTROLS]\nDisableMixtureControls = 1\nDisablePropellerControls = 1\n')
# ---------------------------------------------------------------- drita
def dritat(f):
    o=Obj(f,OFF); r=[]
    for n in o.nodes:
        for p,R,T,h in n.lights:
            q=(np.array(p[2:5],float)@R.T+T); m=n
            while m is not None:
                if m.keys:
                    v=1 if 'deploy' in (m.dref or '') else (0 if m.keys[0][0]<=0<=m.keys[-1][0] else m.keys[0][0])
                    q=q@rot(m.axis,interp(m.keys,v)).T if m.kind=='R' else q+interp(m.keys,v)
                q=q@m.R.T+m.T; m=m.parent
            r.append((p[1],-q[2]/.3048,q[0]/.3048,q[1]/.3048,p[5:]))
    return r
DR=dritat(U+'objects/'+acf_objs()[60]); LD=[]; seen=set()
# Këndi: + = majtas (si te avionët e tjerë), hundë-poshtë +. Majat e krahëve ndjekin kockën LIGHT_TIP_* të modelit.
def ld(t,i,p,rot_,fx,pot=0,node=''): LD.append(f'Type:{t}#Index:{i}#LocalPosition:{p[0]:.2f},{p[1]:.2f},{p[2]:.2f}#LocalRotation:{rot_[0]},{rot_[1]},{rot_[2]}#EffectFile:{fx}#Node:{node}#PotentiometerIndex:{pot}#EmMesh:'.replace('#Node:#','#').replace('#EmMesh:',''))
for n,x,y,z,pr in DR:
    k=(re.sub('_(size|sp|dir|core|glow|flare)','',n),round(x/2),round(y/2))
    if k in seen: continue
    seen.add(k); p=(x,y,z)
    if 'nav_left' in n: ld(3,1,(0,0,0),(0,0,45),'LIGHT_ASOBO_NavigationRed',node='LIGHT_TIP_L')
    elif 'nav_right' in n: ld(3,1,(0,0,0),(0,0,-45),'LIGHT_ASOBO_NavigationGreen',node='LIGHT_TIP_R')
    elif 'nav_tail' in n: ld(3,1,(-122.2,0,6.75),(0,0,180),'LIGHT_ASOBO_NavigationWhite')
    elif 'beacon' in n and z<0: ld(1,1,(15.33,-.02,-11.86),(0,0,0),'LIGHT_ASOBO_BeaconBelly')   # vendet: qendrat e xhamave te B744_Exterior, jo dritat e burimit (ishin deri 1.1 m larg)
    elif 'strobe' in n:
        if abs(y)<5: ld(2,1,(-121.75,0,6.06),(0,0,180),'LIGHT_ASOBO_StrobeSimple')
        else: ld(2,1,(0,0,0),(0,0,90 if y<0 else -90),'LIGHT_ASOBO_StrobeSimple',node='LIGHT_TIP_L' if y<0 else 'LIGHT_TIP_R')
ld(1,1,(65.41,-.02,15.3),(0,0,0),'LIGHT_ASOBO_BeaconTop')
print('drita jashtë:',len(LD),[ (a,round(b,1),round(c,1),round(d,1)) for a,b,c,d,_ in DR if 'generic_sp' in a or 'landing_sp' in a or 'taxi_sp' in a])
sp=[(b,c,d) for a,b,c,d,_ in DR if a.endswith('landing_sp') or a.endswith('taxi_sp') or 'generic_sp' in a]
wing=sorted([(b,c,d) for a,b,c,d,_ in DR if a.endswith('landing_sp')],key=lambda p:p[1]); nose=[p for p in sp if abs(p[1])<=5]
json_l=dict(wing=wing,nose=nose)
def anet(side): 
    w=[p for p in wing if p[1]*side>0]; w=sorted(w,key=lambda p:-abs(p[1])); return w or [(20,side*18,-6)]
for s,(o,i_) in {-1:(1,3),1:(2,4)}.items():
    w=[(29.6,s*19.29,-4.46),(31.0,s*17.73,-4.56)]; ld(5,o,w[0],(4,0,-s*8),'LIGHT_ASOBO_LandingLarge'); ld(5,i_,w[-1],(4,0,-s*8),'LIGHT_ASOBO_LandingLarge')
    q=nose[0] if nose else (78,0,-12); ld(6,2 if s<0 else 3,(q[0],q[1]+s,q[2]),(4,0,-s*50),'LIGHT_ASOBO_TaxiLarge',15)
    ld(8,1,(20,s*11,2),(0,0,-s*125),'LIGHT_ASOBO_WingLarge'); ld(9,1,(-105,s*32,9.5),(-35,0,s*75),'LIGHT_ASOBO_LogoLightLarge')
q=nose[0] if nose else (78,0,-12); ld(6,1,q,(6,0,0),'LIGHT_ASOBO_TaxiLarge',14)
# kabina: potenciometrat 7-8 harta/chart, 1 dome, 2 paneli, 3 kapiteni, 4 F/O, 5 glareshield, 6 konsola
for (x,y,z),pt,r in [((83,0,13.6),1,(90,0,0)),((79,-2.2,13.5),1,(90,0,0)),((86.6,-1.7,11.1),3,(60,0,0)),((86.6,1.7,11.1),4,(60,0,0)),((86.2,0,11.0),5,(50,0,0)),((85,0,13.2),6,(90,0,0)),((84.9,-2.9,13.7),7,(70,0,0)),((84.9,2.9,13.7),8,(70,0,0)),((81.5,0,14.2),9,(75,0,0)),((84.9,-2.5,13.7),10,(88,0,0)),((84.9,-2.3,13.7),11,(45,0,0)),((84.9,2.5,13.7),12,(88,0,0)),((84.9,2.3,13.7),13,(45,0,0))]: ld(10,1,(x,y,z),r,'LIGHT_ASOBO_CockpitSpot',pt)
# ---------------------------------------------------------------- systems
bus=['TIE_BUS','AC_BUS_1','AC_BUS_2','AC_BUS_3','AC_BUS_4','BATTERY_BUS','AVIONICS_BUS','CAPT_XFER_BUS','FO_XFER_BUS','STANDBY_BUS','UTILITY_BUS','GROUND_HANDLING','APU_HOT_BATT_BUS']; con={2:'1',3:'1',4:'1',5:'1',6:'4',7:'6',8:'4',9:'3',10:'6',11:'4',12:'1'}
C={}
def c(i,t,b,p=20,n=None): C[i]=f'circuit.{i} = Type:CIRCUIT_{t}#Connections:bus.{b}#Power:{p*.7:g},{p},20#Name:{n or t.replace(":","_")}'
for i,(t,b,p) in enumerate([('GENERAL_PANEL',7,40),('AVIONICS:1',7,60),('PITOT_HEAT',2,40),('AUTOPILOT',7,30),('XPNDR',7,10),('MARKER_BEACON',7,5),('ADC_AHRS',7,20),('AUDIO',7,10),('ADF_DME',7,10),('GEAR_MOTOR',2,20),('GEAR_WARNING',7,5),('STALL_WARNING',7,5),('AUTO_BRAKES',7,5),('AUTO_FEATHER',7,1),('NAV:1',7,10),('NAV:2',7,10),('COM:1',7,10),('COM:2',7,10),('COM:3',7,10),('APU_STARTER',6,60)],1): c(i,t,b,p)
for i in range(1,18): c(20+i,f'FUEL_PUMP:{i}',[1,1,2,2,3,3,3,3,4,4,4,4,5,5,1,1,6][i-1],25,f'FuelPump{i}')
c(38,'NAV:3',7,10); c(39,'NAV:4',7,10); c(40,'FLAP_MOTOR:1',3,20)
for i in range(1,13): c(40+i,f'FUEL_VALVE:{i}',6,3,f'FuelValve{i}')
for i in range(1,9): c(52+i,f'HYDRAULIC_PUMP:{i}',[2,3,4,5][(i-1)%4],20)
for i in range(1,5): c(60+i,f'STARTER:{i}',6,10)
lt=[('LIGHT_NAV:1',6),('LIGHT_BEACON:1',6),('LIGHT_STROBE:1',2),('LIGHT_LANDING:1',2),('LIGHT_LANDING:2',3),('LIGHT_LANDING:3',4),('LIGHT_LANDING:4',5),('LIGHT_TAXI:1',2),('LIGHT_TAXI:2',3),('LIGHT_TAXI:3',4),('LIGHT_WING:1',2),('LIGHT_LOGO:1',3),('LIGHT_CABIN:1',6),('LIGHT_PANEL:1',6),('LIGHT_GLARESHIELD:1',6),('LIGHT_PEDESTAL:1',6)]
for i,(t,b) in enumerate(lt,65): c(i,t,b,15)
scr=['PFD1','PFD2','ND1','ND2','EICAS1','EICAS2','CDU1','CDU2','CDU3','ISFD','LCD']
for i in range(81,136):
    n=i-81; nm=scr[n] if n<len(scr) else ('IRS%d'%(i-124) if 125<=i<=127 else 'ADC%d'%(i-132) if 133<=i<=135 else f'REZ{i}'); b=[10,9,10,9,10,9,10,9,3,6,6][n] if n<len(scr) else 7
    C[i]=f'circuit.{i} = Type:CIRCUIT_XML#Connections:bus.{b}#Power:{"10,15" if "REZ" not in nm else "0,0"},20#Name:{nm}'
el=['max_battery_voltage = 28','generator_alternator_voltage = 28','max_generator_alternator_amps = 3000','electric_always_available = 0','apu_pct_rpm_per_second = 0.022']+[f'bus.{i} = '+(f'Connections:bus.{con[i]}#' if i in con else '')+f'Name:{n}' for i,n in enumerate(bus,1)]
el+=['battery.1 = Connections:bus.6#Capacity:80#Voltage:curve.1#Name:Main_Battery','battery.2 = Connections:bus.13#Capacity:80#Voltage:curve.1#Name:APU_Battery']
el+=[f'alternator.{i} = Connections:bus.{i+1}#iEng:{i-1}#RatedVoltage:28#Load:curve.2#Name:IDG_{i}' for i in(1,2,3,4)]+[f'alternator.{i} = Connections:bus.{b}#IsOnAPU:True#RatedVoltage:28#Load:curve.3#Name:APU_GEN_{i-4}' for i,b in((5,2),(6,5))]
el+=[f'externalpower.{i} = Connections:bus.{b}#RatedVoltage:28.5#Load:3000#Name:EXT_PWR_{i}' for i,b in((1,1),(2,4))]+['curve.1 = 0:21,0.1:22.8,0.5:24.2,0.9:25.1,1:25.6','curve.2 = 0:0,0.2:0,0.45:3000,1:3000','curve.3 = 0:0,0.5:60,0.95:3000,1:3000']+[C[i] for i in sorted(C)]
shkruaj('systems.cfg','[LIGHTS]\n'+'\n'.join(f'lightdef.{i} = {l.rstrip("#")}' for i,l in enumerate(LD))+'''

[BRAKES]
parking_brake = 1
toe_brakes_scale = 0.62
differential_braking_scale = 1
hydraulic_system_scalar = 0
auto_brakes = 5
rto_disabled_on_takeoff = 1
autobrakes_disabled_on_braking = 1

[ELECTRICAL]
'''+'\n'.join(el)+'''

[HYDRAULIC_SYSTEM]
normal_pressure = 3000
electric_pumps = 4
engine_map = 1,1,1,1
ailerons_require_hydraulics = 1
elevator_require_hydraulics = 1
rudder_require_hydraulics = 1
spoilers_require_hydraulics = 1

[PNEUMATIC_SYSTEM]
max_pressure = 45
bleed_air_scalar = 1
apu_max_pressure = 42

[PRESSURIZATION]
design_cabin_pressure = 10.92
max_pressure_differential = 9.4

[PITOT_STATIC]
vertical_speed_time_constant = 1
pitot_heat = 1

[VACUUM_SYSTEM]
max_pressure = 5.15
vacuum_type = 2
electric_backup_pressure = 4.9
engine_map = 1,1,1,1
suction_gain = 0.85
suction_min = 4.05

[STALL_WARNING]
type = 2
stick_shaker = 1

[DEICE_SYSTEM]
structural_deice_type = 1
structural_deice_rate = 0.01
windshield_deice_rate = 0.01

[RADIOS]
Audio.1 = 1
Com.1 = 1,1
Com.2 = 1,1
Com.3 = 1,1
Nav.1 = 1,1,1
Nav.2 = 1,1,1
Nav.3 = 1,1,1
Nav.4 = 1,1,1
Adf.1 = 1
Adf.2 = 1
Transponder.1 = 1
Marker.1 = 1

[GEAR_WARNING_SYSTEM]
gear_warning_available = 1
pct_throttle_limit = 0.05
flap_limit_idle = 26
flap_limit_power = 31

[AUTOPILOT]
'''+kv('autopilot_available=1 pitch_pid_reset_mode=2 roll_pid_reset_mode=2 flight_director_available=1 default_vertical_speed=0 autothrottle_available=1 autothrottle_arming_required=1 autothrottle_takeoff_ga=1 autothrottle_max_rpm=106 autothrottle_managed_by_plane=1 pitch_takeoff_ga=8 max_pitch=20 max_pitch_acceleration=1 max_pitch_velocity_lo_alt=2 max_pitch_velocity_hi_alt=1.5 max_pitch_velocity_lo_alt_breakpoint=20000 max_pitch_velocity_hi_alt_breakpoint=28000 max_bank=25,15 max_bank_acceleration=5 max_bank_velocity=10 max_throttle_rate=0.1 yaw_damper_gain=1 default_pitch_mode=3 default_bank_mode=2 nav_proportional_control=16 nav_integrator_control=0.17 nav_integrator_boundary=2.5 gs_proportional_control=25 gs_integrator_control=0.33 gs_integrator_boundary=0.7 use_no_default_bank=1 use_no_default_pitch=1 min_vertical_speed_ref=-8000 max_vertical_speed_ref=6000 max_altitude_ref=50000 auto_max_bank=0 auto_max_bank_max_angle=25 auto_max_bank_min_angle=15 auto_disengage_with_pilot_input=0 min_flight_time_for_ap=0'))
# ---------------------------------------------------------------- panel, kamera, tjera
g=[('SCREEN_PFD1',784,784,'FossWings/B744/FMC/B744_PFD.html?Index=1',46,32,876,848),('SCREEN_PFD2',784,784,'FossWings/B744/FMC/B744_PFD.html?Index=2',40,34,0,0),('SCREEN_ND1',784,784,'FossWings/B744/FMC/B744_MFD.html?Index=1',46,30,0,0),('SCREEN_ND2',784,784,'FossWings/B744/FMC/B744_MFD.html?Index=2',51,35,0,0),('SCREEN_EICAS1',784,784,'FossWings/B744/FMC/B744_MFD.html?Index=3',54,17,0,0),('SCREEN_EICAS2',784,784,'FossWings/B744/FMC/B744_MFD.html?Index=4',102,36,0,0),('SCREEN_CDU1',940,800,'FossWings/B744/FMC/B744_CDU.html?Index=1',50,30,0,0),('SCREEN_CDU2',940,800,'FossWings/B744/FMC/B744_CDU.html?Index=2',40,16,0,0),('SCREEN_CDU3',940,800,'FossWings/B744/FMC/B744_CDU.html?Index=3',0,0,0,0)]
pn='// FOSS Wings 747-400. Avionika: Working Title 747-8i e simulatorit bazë, vetëm me referencë.\n[VCOCKPITS]\n\n'; k=1
for t,w,h,u,mt,ml,_,_ in g:
    pn+=f'[VCockpit{k:02d}]\nsize_mm = {w},{h}\npixel_size = {w},{h}\ntexture = {t}\nhtmlgauge00 = {u}, {-ml},{-mt},{w+2*ml},{h+2*mt}\n'+(f'htmlgauge01 = FossWings/B744/SYS/B744_EICAS.html?Index={t[-1]}, 0,0,{w},{h}\n' if 'EICAS' in t else '')+'\n'; k+=1   # EICAS-i ynë mbulon atë të 747-8, që vazhdon poshtë për FMC-në
pn+=f'[VCockpit{k:02d}]\nsize_mm = 512,478\npixel_size = 512,478\ntexture = SCREEN_ISFD\nhtmlgauge00 = FossWings/B744/ISFD/B744_ISFD.html, 0,0,512,478\n\n[VCockpit{k+1:02d}]\nsize_mm = 1024,256\npixel_size = 1024,256\ntexture = SCREEN_LCD\nhtmlgauge00 = FossWings/B744/LCD/B744_LCD.html, 0,0,1024,256\n\n[VCockpit{k+2:02d}]\nsize_mm = 1200,900\npixel_size = 1200,900\ntexture = SCREEN_EFB\nhtmlgauge00 = FossWings/B744/EFB/B744_EFB.html, 0,0,1200,900\n'
shkruaj('panel.cfg',pn,SIM+'/panel')
X=lambda n,b:f'\t<Instrument>\n\t\t<Name>{n}</Name>\n\t\t<Electric><Simvar name="CIRCUIT ON:{b}" unit="Bool"/></Electric>\n\t</Instrument>\n'
shkruaj('panel.xml','<?xml version="1.0" encoding="utf-8"?>\n<PlaneHTMLConfig>\n'+''.join(X(n,b) for n,b in[('WTB748_PFD_1',81),('WTB748_PFD_2',82),('WTB748_MFD_1',83),('WTB748_MFD_2',84),('WTB748_MFD_3',85),('WTB748_MFD_4',86),('WTB748_CDU_1',87),('WTB748_CDU_2',88),('WTB748_CDU_3',89),('B747_8_SAI',90),('B744_LCD',91)])+'</PlaneHTMLConfig>',SIM+'/panel')
eye=(104.11-18.958,-1.707,11.245+.6)
def cam(i,t,cat,sub,item,xyz,pbh,zoom=.6,orig='Virtual Cockpit',hk=''):
    return f'[CAMERADEFINITION.{i}]\nTitle = "{t}"\nGuid = "{{{str(uuid.uuid5(uuid.NAMESPACE_DNS,"b744fw"+t)).upper()}}}"\nDescription = ""\nOrigin = "{orig}"\nMomentumEffect = 1\nSnapPbhAdjust = "Swivel"\nSnapPbhReturn = 0\nPanPbhAdjust = "Swivel"\nPanPbhReturn = 0\nTrack = "None"\nShowAxis = "YES"\nAllowZoom = 1\nInitialZoom = {zoom}\nSmoothZoomTime = 2\nZoomPanScalar = 1\nShowWeather = 1\nXyzAdjust = 1\nShowLensFlare = 0\nCategory = "{cat}"\nSubCategory = "{sub}"\nSubCategoryItem = "{item}"\n{hk}PitchPanRate = 20\nHeadingPanRate = 60\nInitialXyz = {",".join(map(str,xyz))}\nInitialPbh = {",".join(map(str,pbh))}\nNodesToHide = ""\nClipMode = "Minimum"\nBoundingBoxRadius = 0.1\n\n'
IN=[('Pilot','Pilot','DefaultPilot',(0,0,0),(8,0,0),.5),('CloseUp Pilot','Pilot','ClosePilot',(0,-.1,.25),(12,0,0),.6),('Landing Pilot','Pilot','LandingPilot',(0,.04,.05),(6,0,0),.6),('Copilot','Pilot','CoPilot',(1.06,0,0),(8,0,0),.5),
('PFD and ND','Instrument','IFR',(.1,-.42,.45),(14,0,0),.8),('EICAS','Instrument','Instrument01',(.52,-.4,.45),(14,0,0),.8),('MCP','Instrument','Instrument02',(.52,-.2,.35),(8,0,0),.9),('CDU','Instrument','Instrument03',(.33,-.35,.42),(42,0,0),.9),('Throttle Quadrant','Instrument','Instrument04',(.52,-.25,0),(50,0,0),.7),('Radio Panels','Instrument','Instrument05',(.52,-.35,-.05),(70,0,0),.8),('Overhead','Instrument','Instrument06',(.52,-.35,-.2),(-55,0,0),.6),('Overhead Lights','Instrument','Instrument07',(.52,-.1,.1),(-50,0,0),1),('Tablet','Instrument','Instrument08',(-.1,-.09,.18),(47,-65,0),.95),
('QuickView Left','Quickview','QuickviewLeft',(0,0,0),(5,0,-70),.5),('QuickView Right','Quickview','QuickviewRight',(0,0,0),(5,0,60),.5),('QuickView Down','Quickview','QuickviewDown',(.3,0,0),(45,0,20),.5),('QuickView Up','Quickview','QuickviewUp',(.4,0,0),(-45,0,20),.5)]
EX=[('Wing Left',(-9,2.5,-6),(5,0,-150)),('Wing Right',(9,2.5,-6),(5,0,150)),('Tail',(0,15,-37),(12,0,0)),('Landing Gear',(-9,-4.5,-14),(-3,0,25))]
cm='[VIEWS]\neyepoint = %.3f,%.3f,%.3f\n\n'%eye+''.join(cam(i,t,'Cockpit',s,it,x,p,z) for i,(t,s,it,x,p,z) in enumerate(IN))+''.join(cam(len(IN)+i,t,'Aircraft','FixedOnPlane',f'FixedOnPlane{i+1}',x,p,.6,'Center') for i,(t,x,p) in enumerate(EX))
shkruaj('cameras.cfg',cm.replace('SubCategory = "FixedOnPlane"','SubCategory = "FixedOnPlaneExternal"'))
G=lambda n,s:f'[{n}]\n'+kv(s)+'\n\n'
# tre altimetra: kapiteni, F/O dhe ISFD; pa këtë listë i treti nuk e pranon rrotullën BARO
shkruaj('cockpit.cfg','[ATTITUDE_INDICATORS]\nattitude_indicator.0 = 2\nattitude_indicator.1 = 2\n\n[TURN_INDICATORS]\nturn_indicator.0 = 2,2\n\n[ALTIMETERS]\naltimeter.0 = 1\naltimeter.1 = 1\naltimeter.2 = 1\n\n'+G('FUEL_FLOW','min=0 max=24000 green_start=0 green_end=22000')+G('FUEL_QUANTITY','min=0 max=57000')+G('OIL_PRESSURE','min=0 lowLimit=10 low_red_start=0 low_red_end=10 green_start=10 green_end=80 max=100')+G('OIL_TEMPERATURE','min=-20 green_start=0 green_end=160 highLimit=175 max=200')+G('EGT_TEMPERATURE','min=0 max=1000 highLimit=960')+G('AIRSPEED','min=0 lowLimit=110 white_start=110 white_end=180 green_start=165 green_end=365 highLimit=365 max=450')+G('TURBINE_NG','min=0 max=117.5 highLimit=117.5'))
shkruaj('ai.cfg','''[TAKEOFF]
[WAYPOINT]
[LANDING]
flareAngle = 2.5
[SIMPLIFIEDSIM]
verticalSpeedAccelerationAugmentationPerFrame = 0.8
[STICKANDRUDDER]
rudderGroundPID = 0.045, 0.001, 0.1, 1.0, 1.0
throttleGroundPID = 1.0, 0.01, 10.0, 1.0, 20.0
brakeDifferentialPID = 2.7, 0.001, 10.0, 1.0, 5.0
throttleDifferentialPID = 12.0, 0.001, 25.0, 10.0, 40.0
throttlePID = 20.0, 1.0, 15.0, 20.0, 1000.0
pitchPID = 2.0, 0.2, 5.0, 5.0, 100.0
rollPID = 1.0, 0.1, 0.8, 8.0, 100.0
headingPID = 2.0, 0.01, 2.0, 0.4, 3.0
verticalSpeedPID = 0.5, 0.005, 0.2, 300.0, 1000.0
nav_ex1PID = 2.4, 0.05, 20.0, 0.02, 50.0
nav_yawPID = 0.14, 0.01, 0.001, 0.25, 360.0
glideSlopePID = 5.0, 0.1, 4.0, 2.0, 60.0
flightLevelPID = 100.0, 1.0, 20.0, 20.0, 1000.0''')
# pa këto PID autopiloti lidhet, por timoni rri në 0 dhe avioni bie (matur në lojë 30.12.2026)
assert all(k in open(SIM+'/ai.cfg').read() for k in('pitchPID','rollPID','glideSlopePID','nav_ex1PID'))
shkruaj('gameplay.cfg','[KEYBOARD_RESPONSE]\nelevator = 150, 250\naileron = 150, 250\nrudder = 150, 250\n\n'+G('FORCEFEEDBACK','stick_shaker_magnitude=5000 stick_shaker_direction=0 stick_shaker_period=111111'))
shkruaj('model.cfg','''[model.options]
withExterior_showInterior=true
withExterior_showInterior_hideFirstLod=false
withInterior_forceFirstLod=true
withInterior_showExterior=true

[models]
normal=B744_Exterior.xml
interior=B744_Interior.xml''',MOD)
# gjendjet e nisjes
def flt(emri,on,taxi=0,strobe=0):
    b=str(bool(on)); t='[SimVars.0]\nSimOnGround=True\n\n'
    for n in(1,2,3,4): t+=f'[Engine Parameters.{n}.0]\nThrottleLeverPct=0\nPropellerLeverPct=1\nMixtureLeverPct={int(on)}\nPct Engine RPM={0.63 if on else 0}\nGeneratorSwitch=True\nFuelPumpSwitch={b}\nEngineMasterSwitch={b}\nEGT_DegR={1350 if on else 519}\n\n'
    t+='[FuelSystem.0]\n'+''.join(f'Valve.{i}={bool(i<5 or (on and i<9))}\n' for i in range(1,len(VAL)+1))+''.join(f'Pump.{i}={bool(on and P[i-1][0][:4] not in("Stab","ApuP"))}\n' for i in range(1,len(P)+1))+''.join(f'Pump.{17+n}=True\n' for n in(1,2,3,4))
    t+=f'\n[Systems.0]\nBatterySwitch={b}\nFlightDirector={b}\nAuxPowerUnitSwitch=False\nSeatBeltsSwitch={b}\n\n[Switches.0]\nBeaconLights={b}\nNavLights={b}\nTaxiLights={bool(taxi)}\nLandingLights={bool(strobe)}\nStrobeLights={bool(strobe)}\n\n[AutoPilot.0]\nMasterSwitch=False\nYawDamper={b}\n\n[Controls.0]\nSpoilersHandle=000.00\nFlapsHandle={"050.00" if strobe else "000.00"}\nGear1=100.00\nGear2=100.00\nGear3=100.00\nParkingBrake=100.00\n'
    shkruaj(emri,t)
flt('hangar.flt',0); flt('apron.flt',0); flt('taxi.flt',1,1); flt('runway.flt',1,1,1)
# ngarkesa: qendra e rëndesës duhet brenda +2.5..-3.76 ft
W0=F('acf/_m_empty'); w=[(W0,-1.0)]+[(float(a[0]),float(a[1])) for a in(x.split(',') for x in st)]
for f in(0,.35,1):
    q=w+[(f*gal*r*6.7,p[0]) for _,r,p in T]; m=sum(a for a,_ in q); print('karburant',f,'pesha',round(m),'CG lon',round(sum(a*b for a,b in q)/m,2))
print('linja',len(L),'pompa',len(P),'qarqe',len(C),'drita',len(LD))

# ================================================================ 747-400F
# Peshat: Boeing D6-58326-1 Rev F, 2.1.7 (GE, 875 000 lb). Pozicionet e kuvertës: figura 2.4.5 (29 paleta), krahët të matur nga shkalla e figurës.
# Kabina, tingujt dhe teksturat merren nga avioni bazë; variantet i njeh JS-i nga numri i stacioneve të ngarkesës (11 këtu, 12 me pasagjerë).
import shutil
SF=os.path.dirname(SIM)+'/FossWings_B744F'
F_ST=['190,85.2,-1.7,10,CAPTAIN,1','190,85.2,1.7,10,FIRST OFFICER,2','170,70,0,10,OBSERVER,0']+[f'{int(203000*k)},{x},0,{z},{n},6' for n,x,z,k in(('MAIN DECK 1-7',69.7,2,.14),('MAIN DECK 8-13',34.4,2,.15),('MAIN DECK 14-19',3.2,2,.19),('MAIN DECK 20-27',-33.2,2,.25),('MAIN DECK 28-29',-68.5,2,.06),('FORWARD CARGO',45,-6,.09),('AFT CARGO',-45,-6,.11),('BULK CARGO',-55,-5,.01))]
F_OEW=363954-190-190-170
F_IP="""0.2,73.2,-9.3,-2.1,0,0,0,-90,75,0,65,0,0,0
0.03,-44,-10.5,-2.1,1,0,0,-90,0,0,0,0,0,0
0.2,78.1,6.5,7.7,2,0,0,90,0,0,0,0,0,0
0.05,59.1,10,-9,1,0,0,90,0,0,0,0,0,0
0.05,-45,10,-9,1,0,0,90,0,0,0,0,0,0
0.33,-14,-55,-3,3,0,0,90,0,0,0,0,0,0
0.33,84,10.8,-6.5,4,0,0,45,0,0,0,0,0,0
0.015,96,0,-2.1,1,0,0,0,0,0,0,0,0,0
0.1,-55.4,9.8,-7.6,1,0,0,90,0,0,0,0,0,0""".split('\n')
F_LIV=[('Cargolux LX-KCL','CLX','LX-KCL','CARGOLUX','CARGOLUX'),('UPS N583UP','UPS','N583UP','UPS','UPS'),('Nippon Cargo JA02KZ','NCA','JA02KZ','NCA','NIPPON CARGO'),('JAL Cargo JA402J','JLC','JA402J','JAL','JAPANAIR'),('Shtepi N744CF','','N744CF','','FOSS WINGS')]
def sub(rx,r,t,n=1):
    q,k=re.subn(rx,lambda m:r,t,flags=re.M|re.S); assert k==n,(rx,k); return q
if os.path.exists(f'{SF}/model/B744F_Exterior.gltf'):
    os.makedirs(SF,exist_ok=True); rd=lambda n: open(f'{SIM}/{n}').read()
    for n in('engines.cfg','systems.cfg','cameras.cfg','cockpit.cfg','ai.cfg','gameplay.cfg','hangar.flt','apron.flt','taxi.flt','runway.flt'): shutil.copyfile(f'{SIM}/{n}',f'{SF}/{n}')
    for d in('panel','sound'): shutil.copytree(f'{SIM}/{d}',f'{SF}/{d}',dirs_exist_ok=True)
    fm=rd('flight_model.cfg'); fm=sub(r'^empty_weight = \d+',f'empty_weight = {F_OEW}',fm)
    for ax,v in(('pitch',21500000),('roll',13800000),('yaw',34500000)): fm=sub(rf'^empty_weight_{ax}_MOI = \d+',f'empty_weight_{ax}_MOI = {round(v*F_OEW/W0)}',fm)   # në raport me peshën bosh
    fm=sub(r'^station_load\.0 = .*?(?=\n\n)','\n'.join(f'station_load.{i} = {x}' for i,x in enumerate(F_ST)),fm); fm=sub(r'^interactive_point\.0 = .*?(?=\n\n)','\n'.join(f'interactive_point.{i} = {x}' for i,x in enumerate(F_IP)),fm)
    open(f'{SF}/flight_model.cfg','w').write(fm)
    ac=rd('aircraft.cfg').split('[FLTSIM.0]'); blk='[FLTSIM.0]'+ac[1].split('[FLTSIM.1]')[0]; h=ac[0]
    for a,b in(('MTOW 875,000 lb\\nRange 7,260 nm','MTOW 875,000 lb\\nMax payload 271,046 lb'),('atc_model = "B744"','atc_model = "B744F"'),('icao_model = "747-400"','icao_model = "747-400F"')): assert a in h,a; h=h.replace(a,b)
    h=h.replace('CATERING_TRUCK = 1','CATERING_TRUCK = 0'); o=LIV[0]; body=''
    for i,(n,t,reg,code,al) in enumerate(F_LIV):
        b=blk.replace('[FLTSIM.0]',f'[FLTSIM.{i}]').replace('747-400 '+o[0],'747-400F '+n).replace(f'texture = "{o[1]}"',f'texture = "{t}"').replace('Boeing 747-400 (','Boeing 747-400F (').replace('ui_type = "747-400"','ui_type = "747-400F"').replace(f'ui_variation = "{o[0]}"',f'ui_variation = "{n}"').replace('Commercial Airliner','Cargo Transport').replace('ui_max_range = 7260','ui_max_range = 4445').replace(f'atc_id = "{o[2]}"',f'atc_id = "{reg}"').replace(f'atc_airline = "{o[4]}"',f'atc_airline = "{al}"').replace('"GATE,RAMP,CARGO"','"CARGO,RAMP"').replace(f'atc_parking_codes = "{o[3]}"',f'atc_parking_codes = "{code}"')
        assert o[2] not in b,b; body+=b.rstrip()+'\n\n'
    open(f'{SF}/aircraft.cfg','w').write(h+body); os.makedirs(SF+'/model',exist_ok=True); os.makedirs(SF+'/texture',exist_ok=True)
    m=open(f'{MOD}/model.cfg').read().replace('normal=B744_Exterior.xml','normal=B744F_Exterior.xml').replace('interior=B744_Interior.xml',r'interior=..\..\FossWings_B744\model\B744_Interior.xml'); assert m.count('FossWings_B744')==1; open(SF+'/model/model.cfg','w').write(m)
    open(SF+'/texture/texture.cfg','w').write('[fltsim]\nfallback.1=..\\..\\FossWings_B744\\texture\n')
    w=[(F_OEW,-1.0)]+[(float(a[0]),float(a[1])) for a in(x.split(',') for x in F_ST)]
    for f in(0,.35,.9):
        q=w+[(f*gal*r*6.7,p[0]) for _,r,p in T]; m=sum(a for a,_ in q); print('400F karburant',f,'pesha',round(m),'CG lon',round(sum(a*b for a,b in q)/m,2))
for q in{f'{SIM}/flight_model.cfg',f'{SF}/flight_model.cfg'}:
    if os.path.exists(q): t=balanco(open(q).read()); open(q,'w').write(t)
import gsx
