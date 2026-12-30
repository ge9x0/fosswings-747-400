// FOSS Wings 747-400: pjerresi
(function(){/* përgjigjja e pjerrësisë: kursori +40° / -40° në HDG SEL; __b = t, kërkuar, matur, aileroni */
var s=function(n,u,v){return SimVar.SetSimVarValue(n,u,v)},g=function(n,u){return SimVar.GetSimVarValue(n,u)};window.__b=[];clearInterval(window.__cid);clearInterval(window.__bid);
s("K:HEADING_BUG_SET","number",Math.round(g("PLANE HEADING DEGREES MAGNETIC","degrees")));s("H:B747_8_FMC_1_AP_HEADING_SELECT","number",1);var h=0,t0=Date.now(),f=0;
window.__bid=setInterval(function(){var t=(Date.now()-t0)/1000;if(t>8&&!f){f=1;h=g("PLANE HEADING DEGREES MAGNETIC","degrees");s("K:HEADING_BUG_SET","number",Math.round((h+320)%360))}if(t>38)clearInterval(window.__bid);
__b.push([t.toFixed(1),g("AUTOPILOT BANK HOLD REF","degrees").toFixed(1),g("PLANE BANK DEGREES","degrees").toFixed(1),g("AILERON POSITION","percent").toFixed(0),g("AILERON LEFT DEFLECTION PCT","percent").toFixed(0),"|",(-g("AUTOPILOT PITCH HOLD REF","degrees")).toFixed(1),(-g("PLANE PITCH DEGREES","degrees")).toFixed(1),g("ELEVATOR POSITION","percent").toFixed(0),g("ELEVATOR TRIM POSITION","degrees").toFixed(1)].join(" "))},1000);return 1})()
