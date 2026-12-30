// FOSS Wings 747-400: ngritje_fmc
(function(){/* ngritje me TO/GA, LNAV/VNAV të armuar nga FMC, AP CMD C në 500 ft, flaps sipas shpejtësisë; lexo __n */
if(window.__nid)clearInterval(window.__nid);window.__n=[];var s=function(n,v){return SimVar.SetSimVarValue(n,"number",v)},g=function(n,u){return SimVar.GetSimVarValue(n,u)},t0=Date.now(),h0=g("PLANE HEADING DEGREES TRUE","degrees"),I=0,air=0,gear=0,ap=0,tg=0,last=-9,alt0=g("PLANE ALTITUDE","feet"),lat0=g("PLANE LATITUDE","degrees"),lon0=g("PLANE LONGITUDE","degrees"),tr=0,fl=0,tl=0;
s("K:PARKING_BRAKE_SET",0);s("K:THROTTLE_SET",8500);
window.__nid=setInterval(function(){var d=(Date.now()-t0)/1000,v=g("AIRSPEED INDICATED","knots"),og=g("SIM ON GROUND","bool"),p=-g("PLANE PITCH DEGREES","degrees"),q=-g("ROTATION VELOCITY BODY X","degrees per second"),b=g("PLANE BANK DEGREES","degrees"),al=g("PLANE ALTITUDE","feet")-alt0,h=g("PLANE HEADING DEGREES TRUE","degrees"),e=((h-h0+540)%360)-180,r=g("ROTATION VELOCITY BODY Y","degrees per second"),N=function(x){__n.push("** "+d.toFixed(0)+"s "+x+" (ias "+v.toFixed(0)+", alt+ "+al.toFixed(0)+")")};
if(!tg&&d>5){tg=1;s("K:AUTO_THROTTLE_TO_GA",0);N("TO/GA")}
if(og){s("K:RUDDER_SET",Math.round(-16383*Math.max(-.5,Math.min(.5,-(e*0.12+r*0.25)))))}else if(!air){air=d;s("K:RUDDER_SET",0);N("AIRBORNE, runway "+Math.round(Math.hypot((g("PLANE LATITUDE","degrees")-lat0)*111320,(g("PLANE LONGITUDE","degrees")-lon0)*83000))+" m")}
if(og&&Math.abs(e)>12){N("deviation, STOP");s("K:THROTTLE_SET",0);clearInterval(__nid);return}
if(!ap){var t=v<130&&og?0:Math.min(13,(tr+=0.13));if(v>=130||!og){I=Math.max(-.4,Math.min(.4,I+(t-p)*0.0012));s("K:ELEVATOR_SET",Math.round(-16383*Math.max(-.9,Math.min(.9,(t-p)*0.07-q*0.12+I))))}if(!og)s("K:AILERON_SET",Math.round(16383*Math.max(-.4,Math.min(.4,b*0.015))))}
if(!gear&&al>120){gear=1;s("K:GEAR_UP",0);N("gear up")}
if(!ap&&al>500){ap=1;s("L:B744_TST",108);setTimeout(function(){s("K:ELEVATOR_SET",0);s("K:AILERON_SET",0)},300);N("CMD C")}
var fi=g("FLAPS HANDLE INDEX","number"),lim=[0,231,211,191,171][fi];if(al>1000&&fi>0&&v>lim&&d-tl>4){tl=d;s("K:FLAPS_DECR",0);N("flaps from position "+fi)}
if(d-last>=5){last=d;__n.push(d.toFixed(0)+"s ias "+v.toFixed(0)+" alt+ "+al.toFixed(0)+" vs "+Math.round(g("VERTICAL SPEED","feet per minute"))+" nose "+p.toFixed(1)+" bank "+b.toFixed(1)+" hdg "+g("PLANE HEADING DEGREES MAGNETIC","degrees").toFixed(0)+" n1 "+g("TURB ENG N1:1","percent").toFixed(0)+" ap "+g("AUTOPILOT MASTER","bool")+" lnav "+g("L:AP_LNAV_ACTIVE","number")+" vnav "+g("L:AP_VNAV_ACTIVE","number")+" spdt "+Math.round(g("AUTOPILOT AIRSPEED HOLD VAR","knots"))+" fl "+fi+" pit "+(-g("AUTOPILOT PITCH HOLD REF","degrees")).toFixed(1))}
},50);return 1})()
