// FOSS Wings 747-400: ajri
(function(){/* e çon avionin në 8000 ft / 280 kt, lidh autopilotin dhe mat 40 s mbajtjen; lexo pastaj __a.join("\n") */
window.__a=[];var s=function(n,u,v){return SimVar.SetSimVarValue(n,u,v)},g=function(n,u){return SimVar.GetSimVarValue(n,u)},i=0,m=0;
s("K:PAUSE_OFF","number",0);s("K:AP_ALT_VAR_SET_ENGLISH","number",8000);s("K:AP_SPD_VAR_SET","number",280);s("K:PARKING_BRAKE_SET","number",0);s("K:THROTTLE_SET","number",9000);s("K:GEAR_UP","number",0);
s("PLANE ALTITUDE","feet",8000);s("VELOCITY BODY Z","feet per second",530);
setTimeout(function(){s("VELOCITY BODY Z","feet per second",530);s("PLANE PITCH DEGREES","degrees",-3);s("K:AUTOPILOT_ON","number",0)},800);
(function t(){var h=g("INDICATED ALTITUDE","feet");if(i>10)m=Math.max(m,Math.abs(h-8000));__a.push(i*2+"s alt "+Math.round(h)+" ias "+Math.round(g("AIRSPEED INDICATED","knots"))+" nose "+(-g("PLANE PITCH DEGREES","degrees")).toFixed(1)+" requested "+(-g("AUTOPILOT PITCH HOLD REF","degrees")).toFixed(1)+" rudder "+g("ELEVATOR DEFLECTION PCT","percent").toFixed(1)+" bank "+g("PLANE BANK DEGREES","degrees").toFixed(1)+" ap "+g("AUTOPILOT MASTER","bool"));
if(++i<21)setTimeout(t,2000);else __a.push("END largest error after 20 s: "+Math.round(m)+" ft "+(m<200?"PASSED":"FAILED"))})();return 1})()
