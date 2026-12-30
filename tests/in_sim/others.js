// FOSS Wings 747-400: tjerat
(function(){/* kontrollet jo-CDU nga lista e 82-ve, me përgatitjen e duhur; paneli LCD */
var s=function(n,u,v){return SimVar.SetSimVarValue(n,u,v)},g=function(n,u){return SimVar.GetSimVarValue(n,u||"number")},T=function(n){s("L:B744_TST","number",n)};window.__t=[];
var ND=function(i){return g("L:B747_8_MFD_"+i+"_NAV_MODE")};
s("L:B744_TSTON","number",1);
var X=[
["baro STD 1",function(){s("L:XMLVAR_Baro1_ForcedToSTD","number",0)},function(){s("K:BAROMETRIC_STD_PRESSURE","number",1)},function(){return g("L:XMLVAR_Baro1_ForcedToSTD")}],
["baro F/O knob",function(){s("L:XMLVAR_Baro2_ForcedToSTD","number",0)},function(){T(533)},function(){return g("KOHLSMAN SETTING MB:2","millibars")+g("L:XMLVAR_Baro2_SavedPressure")}],
["HF AM centre",function(){s("L:B744_RTP_C","number",4);s("L:B744_RTP_C_OFF","number",0)},function(){T(366)},function(){return g("L:B744_HF_AM_1")}],
["HF AM left",function(){s("L:B744_RTP_L","number",4);s("L:B744_RTP_L_OFF","number",0)},function(){T(374)},function(){return g("L:B744_HF_AM_1")}],
["HF AM right",function(){s("L:B744_RTP_R","number",5);s("L:B744_RTP_R_OFF","number",0)},function(){T(382)},function(){return g("L:B744_HF_AM_2")}],
["swap centre",function(){s("L:B744_RTP_C","number",3);s("K:COM3_STBY_RADIO_SET_HZ","number",121500000);},function(){T(367)},function(){return g("COM ACTIVE FREQUENCY:3","KHz")}],
["swap right",function(){s("L:B744_RTP_R","number",2);s("K:COM2_STBY_RADIO_SET_HZ","number",122800000)},function(){T(383)},function(){return g("COM ACTIVE FREQUENCY:2","KHz")}],
["zone reset",function(){},function(){T(611)},function(){return g("L:B744_button_switch_position_36")}],
["bus tie 1",function(){},function(){T(592)},function(){return g("L:XMLVAR_Bus1ToMain_Connected")}],
["bus tie 2",function(){},function(){T(593)},function(){return g("L:XMLVAR_Bus2ToMain_Connected")}],
["bus tie 3",function(){},function(){T(594)},function(){return g("L:XMLVAR_Bus3ToMain_Connected")}],
["bus tie 4",function(){},function(){T(595)},function(){return g("L:XMLVAR_Bus4ToMain_Connected")}],
["wing anti-ice",function(){},function(){s("L:B748_Wing_AntiIce_Switch_State","number",g("L:B748_Wing_AntiIce_Switch_State")?0:2)},function(){return g("STRUCTURAL DEICE SWITCH","bool")}],
["ND1 DATA (MAP)",function(){s("H:AS01B_MFD_1_NAV_MODE_2","number",1)},function(){T(353)},function(){return g("L:B744_SH_MFD1")}],
["ND1 POS (MAP)",function(){},function(){T(354)},function(){return g("L:B744_SH_MFD1")}],
["ND2 DATA (MAP)",function(){s("H:AS01B_MFD_2_NAV_MODE_2","number",1)},function(){T(404)},function(){return g("L:B744_SH_MFD2")}],
["ND2 POS (MAP)",function(){},function(){T(355)},function(){return g("L:B744_SH_MFD2")}],
["IAS/MACH",function(){},function(){T(398)},function(){return g("L:XMLVAR_AirSpeedIsInMach")+"/"+g("AUTOPILOT MANAGED SPEED IN MACH","bool")}],
["altimeter 3 (ISFD)",function(){},function(){T(550)},function(){return g("KOHLSMAN SETTING MB:3","millibars")}]
],i=0;
(function f(){if(i>=X.length){s("L:B744_TSTON","number",0);__t.push("FUND nd="+ND(1)+","+ND(2)+" ias "+g("AIRSPEED MACH","mach"));return}var x=X[i++];x[1]();setTimeout(function(){var a=String(x[3]()),t=Date.now();x[2]();(function p(){var b=String(x[3]());if(b!==a){__t.push("PO "+x[0]+" "+a+" -> "+b);setTimeout(f,250)}else if(Date.now()-t>2000){__t.push("JO "+x[0]+" "+a);f()}else setTimeout(p,30)})()},900)})();return 1})()
