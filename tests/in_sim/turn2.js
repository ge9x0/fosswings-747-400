// FOSS Wings 747-400: kthe2
(function(){/* kthen avionin në pistën 35 me rrota poshtë, edhe pas përplasjes */
var s=function(n,u,v){return SimVar.SetSimVarValue(n,u,v)};s("K:THROTTLE_SET","number",0);s("K:ELEVATOR_SET","number",0);s("K:RUDDER_SET","number",0);s("K:AILERON_SET","number",0);s("K:SLEW_ON","number",1);
var z=function(){["VELOCITY BODY X","VELOCITY BODY Y","VELOCITY BODY Z","ROTATION VELOCITY BODY X","ROTATION VELOCITY BODY Y","ROTATION VELOCITY BODY Z"].forEach(function(n){s(n,"feet per second",0)})};
setTimeout(function(){z();s("PLANE LATITUDE","degrees",41.403363);s("PLANE LONGITUDE","degrees",19.721986);s("PLANE ALTITUDE","feet",400);s("PLANE PITCH DEGREES","degrees",0);s("PLANE BANK DEGREES","degrees",0);s("PLANE HEADING DEGREES TRUE","degrees",352.28);s("K:GEAR_DOWN","number",1)},400);
setTimeout(function(){s("PLANE ALTITUDE","feet",136);s("PLANE HEADING DEGREES TRUE","degrees",352.28);s("K:SLEW_OFF","number",1);s("K:PARKING_BRAKE_SET","number",1);z();setTimeout(z,300)},9500);return 1})()
