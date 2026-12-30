// FOSS Wings 747-400: kap
(function(){/* regjistron ngjarjet EFIS që pranon ky ekran */if(window.__kap)return "gati";window.__kap=[];var P=EfisEventPublisher.prototype,h=P.handleHEvent;P.handleHEvent=function(e){var r=h.apply(this,arguments);if(r)__kap.push(e);return r};return "set"})()
