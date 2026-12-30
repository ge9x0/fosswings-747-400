// FOSS Wings 747-400: mbaj
(function(){/* pilot i thjeshtë: mban ~5 gradë hundë-lartësi dhe krahët drejt për __S sekonda, pastaj pauzë */
var s=function(n,v){return SimVar.SetSimVarValue(n,"number",v)},g=function(n,u){return SimVar.GetSimVarValue(n,u)},t0=Date.now(),I=0;
s("K:PAUSE_OFF",0);s("K:AUTOPILOT_OFF",0);s("K:GEAR_UP",0);SimVar.SetSimVarValue("VELOCITY BODY Z","feet per second",500);SimVar.SetSimVarValue("PLANE ALTITUDE","feet",9000);window.__m=[];
var id=setInterval(function(){var d=(Date.now()-t0)/1000;if(d>__S){clearInterval(id);s("K:PAUSE_ON",0);__m.push("PAUSE alt "+Math.round(g("PLANE ALTITUDE","feet")));return}
var h=9000-g("PLANE ALTITUDE","feet"),vz=g("VERTICAL SPEED","feet per minute"),p=-g("PLANE PITCH DEGREES","degrees"),q=-g("ROTATION VELOCITY BODY X","degrees per second"),r=g("PLANE BANK DEGREES","degrees"),w=g("ROTATION VELOCITY BODY Z","degrees per second");
var ref=Math.max(-2,Math.min(9,4+(Math.max(-1200,Math.min(1200,h*4))-vz)*0.0025));I=Math.max(-.3,Math.min(.3,I+(ref-p)*0.0008));
s("K:ELEVATOR_SET",Math.round(-16383*Math.max(-.7,Math.min(.7,(ref-p)*0.06-q*0.12+I))));s("K:AILERON_SET",Math.round(16383*Math.max(-.4,Math.min(.4,r*0.015))));
s("K:THROTTLE_SET",Math.round(Math.max(3000,Math.min(16383,9000+(280-g("AIRSPEED INDICATED","knots"))*250))));if(Math.round(d*20)%400===0)__m.push(d.toFixed(0)+"s alt "+Math.round(g("PLANE ALTITUDE","feet"))+" ias "+Math.round(g("AIRSPEED INDICATED","knots"))+" n1 "+Math.round(g("TURB ENG N1:1","percent"))+" gear "+g("GEAR HANDLE POSITION","bool")+" flaps "+g("FLAPS HANDLE INDEX","number")+" bank "+r.toFixed(1)+" nose "+p.toFixed(1))},50);return 1})()
