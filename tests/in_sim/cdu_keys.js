// FOSS Wings 747-400: cdutaste
(function(){/* çdo tast i një CDU-je, me rreshtin e pastruar dhe pritje deri 1.5 s; ekzekutohet te paneli CDU_n */
var n=__N,ev=function(k){SimVar.SetSimVarValue("H:B747_8_FMC_"+n+"_BTN_"+k,"number",1)},tx=function(){return document.body.textContent};
window.__c=[];
function prit(a,ms,c){var t=Date.now();(function p(){if(tx()!==a)return c(1);if(Date.now()-t>ms)return c(0);setTimeout(p,60)})()}
function pastro(k,c){var a=tx();ev("CLR");prit(a,450,function(d){if(d&&k<30)pastro(k+1,c);else c()})}
var L="__L".split(" "),i=0;
(function f(){if(i>=L.length){__c.push("FUND");return}var k=L[i++],pa=k.split(">"),g=pa.pop();
pastro(0,function(){var j=0;(function para(){if(j<pa.length){var b=tx();ev(pa[j++]);prit(b,700,function(){setTimeout(para,150)});return}
var a=tx();ev(g);prit(a,1500,function(d){__c.push(k+(d?" PO ":" JO ")+tx().replace(/\s+/g,"").slice(0,16)+".."+tx().replace(/\s+/g,"").slice(-16));setTimeout(f,120)})})()})})();return 1})()
