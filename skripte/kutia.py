"""Kutia e zezë: lexon avionin live nga SimConnect (vetëm 127.0.0.1, vetëm lexim).
  python3 skripte/kutia.py            një foto e gjendjes
  python3 skripte/kutia.py 600        regjistron 600 s në kutia/*.csv dhe shkruan çdo ndryshim"""
import socket,struct,sys,time,csv,os
V=[]
def v(e,n,u='number'): V.append((e,n,u))
v('titulli i kohës','ABSOLUTE TIME','seconds'); v('koha sim','SIMULATION TIME','seconds'); v('në tokë','SIM ON GROUND','bool'); v('lartësia','PLANE ALTITUDE','feet'); v('shpejtësia','AIRSPEED INDICATED','knots'); v('pesha','TOTAL WEIGHT','pounds'); v('karburanti','FUEL TOTAL QUANTITY WEIGHT','pounds')
for i in range(1,5):
    for e,n,u in(('N1','TURB ENG N1','percent'),('N2','TURB ENG N2','percent'),('ndezur','GENERAL ENG COMBUSTION','bool'),('FF','TURB ENG FUEL FLOW PPH','pounds per hour'),('EGT','ENG EXHAUST GAS TEMPERATURE','celsius'),('starter','GENERAL ENG STARTER','bool'),('valvula','GENERAL ENG FUEL VALVE','bool'),('gen','GENERAL ENG MASTER ALTERNATOR','bool'),('gaz','GENERAL ENG THROTTLE LEVER POSITION','percent'),('zjarr','ENG ON FIRE','bool')): v(f'M{i} {e}',f'{n}:{i}',u)
    v(f'M{i} fan L',f'L:B744_FAN_{i}')
for k in('EICAS','LCD','EFB'): v(f'gabim {k}',f'L:B744_ERR_{k}')
v('errësira','L:B744_AMB'); v('faqja EICAS','L:B744_SYN'); v('qarku EICAS1','CIRCUIT ON:85','bool'); v('temp salla','L:B744_air_pass_temp_ctrl_rheostat'); v('pot dome','L:B744_POT_1'); v('INBD capt','L:B744_flt_inst_capt_inbd_display_sel_dial_pos'); v('COM1 vol','COM VOLUME:1','percent'); v('hdg true','L:B744_toggle_switch_position_30'); v('T0 L','L:B744_T0'); v('PWR L','L:B744_PWR'); v('test L','L:B744_TEST')
v('bateria','ELECTRICAL MASTER BATTERY:1','bool'); v('volt bateri','ELECTRICAL BATTERY VOLTAGE:1','volts'); v('volt bus','ELECTRICAL MAIN BUS VOLTAGE:1','volts'); v('avionika','CIRCUIT AVIONICS ON','bool'); v('priza','EXTERNAL POWER ON:1','bool'); v('APU','APU PCT RPM','percent')
for x in('NAV','BEACON','STROBE','LANDING','TAXI','LOGO','WING','CABIN','PANEL'): v(x,'LIGHT '+x,'bool'); v(x+' ON','LIGHT %s ON'%x,'bool')
for i in(65,66,68,72): v(f'qarku {i}',f'CIRCUIT ON:{i}','bool')
for i in range(1,18): v(f'pompa {i}',f'FUELSYSTEM PUMP ACTIVE:{i}','bool')
for i in range(1,13): v(f'valv {i}',f'FUELSYSTEM VALVE OPEN:{i}','percent')
v('goma','GEAR HANDLE POSITION','bool'); v('flapsat','FLAPS HANDLE INDEX'); v('spoiler','SPOILERS HANDLE POSITION','percent'); v('frena','BRAKE PARKING POSITION','bool')
v('AP','AUTOPILOT MASTER','bool'); v('AT','AUTOPILOT THROTTLE ARM','bool'); v('hid 1','HYDRAULIC PRESSURE:1','psi')
class SC:
    def __init__(s,port=5111):
        s.k=socket.create_connection(('127.0.0.1',port),5); s.n=0; s.sent={}; s.b=b''
        s.dergo(1,b'B744 Kutia'.ljust(256,b'\0')+struct.pack('<IB3sIIII',0,0,b'XSF',10,0,61259,0),'open')
    def dergo(s,t,d,sh=''):
        s.n+=1; s.sent[s.n]=sh; s.k.sendall(struct.pack('<IIII',16+len(d),4,0xF0000000|t,s.n)+d)
    def merr(s,t=5):
        s.k.settimeout(t)
        while len(s.b)<4 or len(s.b)<struct.unpack_from('<I',s.b)[0]:
            c=s.k.recv(65536)
            if not c: raise EOFError('simulatori e mbylli lidhjen')
            s.b+=c
        n=struct.unpack_from('<I',s.b)[0]; p,s.b=s.b[:n],s.b[n:]; return struct.unpack_from('<I',p,8)[0],p[12:]
def main():
    zgjat=float(sys.argv[1]) if len(sys.argv)>1 else 0
    c=SC(); keq=set(); vl={}
    for i,(e,n,u) in enumerate(V):      # një përkufizim për variabël: një emër i gabuar nuk prish të tjerët
        c.dergo(0x0C,struct.pack('<I',i)+n.encode().ljust(256,b'\0')+u.encode().ljust(256,b'\0')+struct.pack('<IfI',4,0,0xFFFFFFFF),n)
        c.dergo(0x0E,struct.pack('<IIIIIIII',i,i,0,4 if zgjat else 1,0,0,0,0),n)
    t0=time.time(); f=w=None; fund=t0+(zgjat or 6); rresht=t0+2
    if zgjat:
        os.makedirs('kutia',exist_ok=True); f=open(time.strftime('kutia/%Y%m%d-%H%M%S.csv'),'w',newline=''); w=csv.writer(f); w.writerow(['t']+[e for e,_,_ in V]); print('->',f.name)
    while time.time()<fund and (zgjat or len(vl)+len(keq)<len(V)):
        try: t,d=c.merr(2)
        except socket.timeout: continue
        if t==1: ex,sid,_=struct.unpack_from('<III',d); keq.add(c.sent.get(sid,sid)); 
        elif t==2: print('Lidhur me:',d[:256].split(b'\0')[0].decode(errors='replace'))
        elif t==8:
            i=struct.unpack_from('<I',d)[0]; x=struct.unpack_from('<d',d,28)[0]
            if zgjat and V[i][2]=='bool' and i in vl and vl[i]!=x: print('%7.1f %s: %g -> %g'%(time.time()-t0,V[i][0],vl[i],x),flush=True)
            vl[i]=x
        if w and time.time()>=rresht: rresht+=1; w.writerow(['%.1f'%(time.time()-t0)]+[vl.get(i,'') for i in range(len(V))]); f.flush()
    if not zgjat:
        for i,(e,n,u) in enumerate(V): print('%-16s %-44s %s'%(e,n,'%.3f'%vl[i] if i in vl else '--'))
    print('Të refuzuara:',sorted(map(str,keq)) or 'asnjë')
if __name__=='__main__': main()
