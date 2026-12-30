// Provon provën: simulator i rremë që zbaton kodin; disa çelësa janë prishur me qëllim dhe duhet të kapen. node prova/kabina.js
const fs = require("fs"), D = require("os").homedir() + "/Projects/b744-msfs24/projekti/PackageSources/html_ui/Pages/VCockpit/Instruments/FossWings/B744/EFB/";
let now = 0; const V = {}, P = {}; const Date_ = { now: () => now }; const LV = n => V["L:" + n] || 0, gv = n => V[n] || 0; let byN;
const PRISH = new Set([5, 40, 200]), log = [];
const SL = (n, v) => { V["L:" + n] = v; if (n === "B744_TST" && v) { const k = byN[Math.abs(v)]; log.push(v); if (PRISH.has(k[0])) return; const x = k[5][0].split("|")[0]; V[x] = k[3] === "W" ? (V[x] || 0) + Math.sign(v) : k[3] === "H" ? (v > 0 ? 1 : 0) : k[7] ? 1 - (V[x] || 0) : (V[x] || 0) + 1; } };
const { KLIK, B744Prova } = new Function("Date", "LV", "gv", "SL", "sv", fs.readFileSync(D + "B744_KLIK.js", "utf8").replace(/if \(typeof module.*/, "") + fs.readFileSync(D + "B744_PROVA.js", "utf8") + ";return { KLIK, B744Prova };")(Date_, LV, gv, SL, () => {});
byN = Object.fromEntries(KLIK.map(k => [k[0], k])); const p = new B744Prova(); let bad = 0; const ok = (n, c, x) => { console.log((c ? "OK    " : "GABIM ") + n + (c ? "" : " " + JSON.stringify(x))); if (!c) bad++; };
p.nis("T"); while (p.on && now < 3e6) { now += 250; p.tick(); }
const T = KLIK.filter(k => k[4] === "T"), kap = T.filter(k => p.r[k[0]] === 2).map(k => k[0]), prit = [...PRISH].filter(n => byN[n][4] === "T"); ok("mbaron, " + T.length + " kontrolle në " + Math.round(now / 60000) + " min", !p.on && Object.keys(p.r).length === T.length); ok("kap vetëm çelësat e prishur", kap.join() === prit.join(), [kap, prit]);
const mb = T.filter(k => (k[3] !== "S" || k[7]) && !PRISH.has(k[0]) && k[5][0] && !/SH_/.test(k[5][0])).filter(k => T.filter(q => q[5][0] === k[5][0]).every(q => q[3] !== "S" || q[7]) && (V[k[5][0].split("|")[0]] || 0) !== 0); ok("çelësat kthehen ku ishin", !mb.length, mb.slice(0, 5));
ok("asnjë kontroll 'me dorë' nuk preket", !log.some(v => byN[Math.abs(v)][4] === "D")); ok("asnjë kontroll pa variabël", KLIK.every(k => k[4] === "D" || k[5].length), KLIK.filter(k => k[4] !== "D" && !k[5].length).map(k => k[2]));
console.log(bad ? "DËSHTUAN" : "KALUAN"); process.exitCode = bad ? 1 : 0;
