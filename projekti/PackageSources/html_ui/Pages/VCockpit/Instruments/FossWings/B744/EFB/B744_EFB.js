// FOSS Wings 747-400: tableti i kapitenit. Tekstet "shqip|English". Pa varësi nga avionikë të tjera.
let FRT = false;   // 747-400F
const LBKG = 0.45359237, PAXLB = 195, LIM = { ramp: 877000, zfw: 542500, tow: 875000, lw: 630000 };
let OEW0 = 404600 + 190 + 190 + 170 + 1870;
let ZONES = [["First", 5, 14], ["Business", 6, 64], ["Economy A", 7, 110], ["Economy B", 8, 120], ["Economy C", 9, 92]];   // stacioni SimVar (nga 1), vende
let HOLDS = [["Para|Forward", 10, 58000], ["Pas|Aft", 11, 50000], ["Bulk|Bulk", 12, 14800]];
const TANKS = [["Center", 1, 17084], ["Main 1", 2, 4442], ["Main 2", 3, 12529], ["Main 3", 4, 12529], ["Main 4", 5, 4442], ["Reserve 2", 6, 1310], ["Reserve 3", 7, 1310], ["Stab", 8, 3303]];
// 747-400F: Boeing D6-58326-1 Rev F, 2.1.7 (GE, 875 000 lb), kuverta 2.4.5 (29 paleta), holdet 2.6.3 (8 kontejnerë LD2 nga 7 000 lb). 15 000 lb për paletë është maksimumi i zakonshëm i një PMC.
// Kolona 4 = pjesa e ngarkesës kur ndahet vetë (zgjedhja jonë, qendra e rëndesës del rreth 24 % MAC).
function efbCargo() {
    FRT = true; Object.assign(LIM, { ramp: 877000, zfw: 635000, tow: 875000, lw: 666000, pay: 271046 }); OEW0 = 363954; ZONES = [];
    HOLDS = [["Kuverta 1-7|Main deck 1-7", 4, 105000, .14], ["Kuverta 8-13|Main deck 8-13", 5, 90000, .15], ["Kuverta 14-19|Main deck 14-19", 6, 90000, .19], ["Kuverta 20-27|Main deck 20-27", 7, 120000, .25], ["Kuverta 28-29|Main deck 28-29", 8, 30000, .06], ["Holdi para|Forward hold", 9, 56000, .09], ["Holdi pas|Aft hold", 10, 56000, .11], ["Bulk|Bulk", 11, 14800, .01]];
}
const efbNda = pay => { const L = HOLDS.map(h => Math.min(h[2], Math.round(pay * h[3]))); let r = Math.round(pay) - L.reduce((a, b) => a + b, 0); for (let i = 3; r > 0 && i >= 0; i--) { const x = Math.min(r, HOLDS[i][2] - L[i]); L[i] += x; r -= x; } return L; };
const DYER = () => FRT ? [["L1|L1", 0], ["Hunda|Nose", 7], ["Anësore|Side cargo", 1], ["Holdi para|Forward hold", 3], ["Holdi pas|Aft hold", 4], ["Bulk|Bulk", 8], ["Kuverta e sipërme|Upper deck", 2]] : [["L1|L1", 0], ["L2|L2", 1], ["L3|L3", 7], ["L4|L4", 8], ["L5|L5", 9], ["R1|R1", 2], ["R2|R2", 10], ["R3|R3", 11], ["R4|R4", 12], ["R5|R5", 13], ["Bagazhi para|Forward cargo", 3], ["Bagazhi pas|Aft cargo", 4], ["Bulk|Bulk", 14]];
const FUELCAP = TANKS.reduce((a, t) => a + t[2], 0);
const gv = (n, u) => { try { const v = SimVar.GetSimVarValue(n, u || "number"); return typeof v === "string" ? v : Number(v) || 0; } catch (e) { return 0; } };
const gb = n => gv(n, "Bool") !== 0;
const sv = (n, u, v) => { try { return SimVar.SetSimVarValue(n, u, v); } catch (e) { return null; } };
const K = (n, v) => sv("K:" + n, "number", v === undefined ? 0 : v);
const LV = n => gv("L:" + n), SL = (n, v) => sv("L:" + n, "number", v);
const cl = (v, a, b) => Math.min(b, Math.max(a, v));
const esc = s => String(s === undefined || s === null || typeof s === "object" ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const p2 = v => String(Math.floor(v)).padStart(2, "0");

// Karburanti: katër kryesorët njësoj, rezervat, pastaj 2/3, qendrori dhe bishti.
function efbFuelSplit(gal) {
    const q = [0, 0, 0, 0, 0, 0, 0, 0]; let r = cl(gal, 0, FUELCAP);
    const put = (ids, cap) => { const a = Math.min(cap, r / ids.length); ids.forEach(i => q[i] += a); r -= a * ids.length; };
    put([1, 2, 3, 4], 4442); put([5, 6], 1310); put([2, 3], 12529 - 4442); put([0], 17084); put([7], 3303); return q;
}
// VREF nga Boeing (153 kt në 630000 lb); shpejtësitë V dhe distancat janë vlerësim fizik. b744V është i njëjtë te B744_400.js.
function b744V(i) {
    const c = (v, a, b) => Math.max(a, Math.min(b, v)), t = i.w / 2204.62, v2 = 181 * Math.sqrt(i.w / 875000) * (i.flaps === 10 ? 1.038 : 1), x = c((i.pa + 190 * Math.max(0, i.oat - 30) - 500) / 7000 + .25 * (i.derate || 0), 0, 1);
    const vr = Math.max(116, v2 - 12 - .08 * Math.max(0, 400 - t) + x * (5 + .015 * Math.max(0, 400 - t))), v1 = vr - 14 - .03 * Math.max(0, t - 200) + 3.5 * x - (i.wet ? 8 : 0) + (i.slope || 0) + (i.wind > 0 ? .1 : .28) * (i.wind || 0);
    return { v1: Math.round(c(v1, 110, vr)), vr: Math.round(vr), v2: Math.round(Math.max(v2, vr)) };
}
// Tabela e 747-400 lexohet nga CDU. Mos shfaq një përgjigje për peshën ose CG e mëparshme.
function efbTrim(i) {
    if (!(i.tow > 0 && i.tow <= LIM.tow && i.cg > 0 && i.cg < 100)) return null;
    const key = Math.round(i.tow) * 1000 + Math.round(i.cg * 10);
    if (gv("L:B744_EFB_TRIM_REQ") !== key) sv("L:B744_EFB_TRIM_REQ", "number", key);
    const answer = gv("L:B744_EFB_TRIM_RES");
    return Math.floor(answer / 1000) === key ? answer % 1000 / 10 : null;
}
function efbTakeoff(i) {
    const da = i.elev + 120 * (i.oat - (15 - i.elev * 0.0019812)), sg = Math.pow(1 - 6.8756e-6 * cl(da, -3000, 14000), 4.2561);
    const V = b744V({ w: i.tow, pa: i.elev, oat: i.oat, flaps: i.flaps, slope: i.slope, wind: i.wind, derate: i.derate, wet: i.wet }), vr = V.vr, hot = Math.max(0, i.oat - (30 - i.elev * 0.0019812));
    const thr = 4 * 56700 * [1, 0.9, 0.8][i.derate] * Math.pow(sg, 0.8) * (1 - 0.01 * hot) * 0.8;
    const vg = Math.max(40, (vr + 5) / Math.sqrt(sg) - (i.wind > 0 ? i.wind * 0.5 : i.wind * 1.5)) * 1.68781;
    const acc = 32.174 * (thr / i.tow - 0.045 - (i.wet ? 0.003 : 0) - i.slope / 100), ok = acc > 1.2;
    const dist = ok ? (vg * vg / (2 * acc) + 1400) * 1.07 * (i.wet ? 1.05 : 1) : 99999;
    const v1 = V.v1 - (i.rwy && i.rwy / dist < 1.1 ? 4 : 0);
    return { v1: Math.round(Math.min(v1, vr)), vr: Math.round(vr), v2: V.v2, dist: Math.round(dist / 10) * 10, trim: efbTrim(i), ok: ok && (!i.rwy || dist <= i.rwy) && i.tow <= LIM.tow };
}
function efbLanding(i) {
    const vref = 153 * Math.sqrt(i.lw / 630000) + (i.flaps === 30 ? 0 : 5), sg = Math.pow(1 - 6.8756e-6 * cl(i.elev + 120 * (i.oat - (15 - i.elev * 0.0019812)), -3000, 14000), 4.2561);
    const dec = [4, 5, 6, 7.5, 11][i.ab] * (i.wet ? [1, 1, 0.97, 0.9, 0.72][i.ab] : 1), add = cl(i.wind > 0 ? i.wind / 2 : 0, 5, 20);
    const vg = Math.max(50, vref * 0.98 / Math.sqrt(sg) - (i.wind > 0 ? i.wind * 0.5 : i.wind * 1.5)) * 1.68781, d = vg * vg / (2 * (dec - 32.174 * -i.slope / 100)) + 1200;
    return { vref: Math.round(vref), vapp: Math.round(vref + add), dist: Math.round(d / 10) * 10, fact: Math.round(d * 1.67 * (i.wet ? 1.15 : 1) / 10) * 10, ok: i.lw <= LIM.lw && (!i.rwy || d * 1.15 <= i.rwy) };
}
const allE = f => [1, 2, 3, 4].every(f), running = () => allE(n => gb("GENERAL ENG COMBUSTION:" + n)), stopped = () => allE(n => !gb("GENERAL ENG COMBUSTION:" + n));
const flap = () => gv("FLAPS HANDLE INDEX");
const CHECKS = [
    ["Para nisjes|Preflight", [["Bateria|Battery", "ON", () => gb("ELECTRICAL MASTER BATTERY:1")], ["IRS (3)|IRS (3)", "NAV", () => [1, 2, 3].every(n => LV("B748_IRS_Knob_State:" + n) === 2)], ["Freni i parkimit|Parking brake", "SET", () => gb("BRAKE PARKING POSITION")], ["Leva e karrelave|Gear lever", "DOWN", () => gb("GEAR HANDLE POSITION")], ["Kontrolli i karburantit|Fuel control", "CUTOFF", () => allE(n => !gb("FUELSYSTEM VALVE SWITCH:" + (n + 4)))], ["Altimetrat|Altimeters", "SET", null], ["FMC dhe rruga|FMC and route", "CHECK", null]]],
    ["Para ndezjes|Before start", [["Dyert|Doors", "CLOSED", () => DYER().map(d => d[1]).every(n => gv("INTERACTIVE POINT OPEN:" + n, "percent") < 2)], ["Shenjat e rripave|Seat belt signs", "ON", () => gb("CABIN SEATBELTS ALERT SWITCH") || LV("WT_SEAT_BELTS_MODE") > 0], ["Pompat e karburantit|Fuel pumps", "ON", () => [3, 4, 5, 6, 9, 10, 13, 14].every(n => gb("FUELSYSTEM PUMP SWITCH:" + n))], ["Pompat hidraulike|Hydraulic demand pumps", "AUTO", () => allE(n => LV("XMLVAR_HYDRAULICS_DEMAND_" + n) > 0)], ["Beacon|Beacon", "ON", () => gb("LIGHT BEACON")], ["Shpejtësitë dhe trimi|Speeds and trim", "SET", null]]],
    ["Pas ndezjes|After start", [["Motorët (4)|Engines (4)", "RUNNING", running], ["Gjeneratorët|Generators", "ON", () => allE(n => gb("GENERAL ENG MASTER ALTERNATOR:" + n))], ["APU|APU", "OFF", () => gv("APU PCT RPM", "percent") < 5], ["Anti-ice|Anti-ice", "AS REQ", null], ["Pajisjet në tokë|Ground equipment", "CLEAR", null]]],
    ["Para ngritjes|Before takeoff", [["Flapsat|Flaps", "10 / 20", () => flap() === 3 || flap() === 4], ["Komandat e fluturimit|Flight controls", "CHECK", null], ["Autobrake|Autobrake", "RTO", null], ["Dritat e uljes|Landing lights", "ON", () => gb("LIGHT LANDING:2") && gb("LIGHT LANDING:3")], ["Strobe|Strobes", "ON", () => gb("LIGHT STROBE")], ["Transponderi|Transponder", "TA/RA", () => LV("XMLVAR_Transponder_Mode") === 3]]],
    ["Pas ngritjes|After takeoff", [["Karrelat|Landing gear", "UP", () => gv("GEAR TOTAL PCT EXTENDED", "percent") < 1], ["Flapsat|Flaps", "UP", () => flap() === 0], ["Altimetrat|Altimeters", "STD", null]]],
    ["Zbritja|Descent", [["Presurizimi|Pressurisation", "SET", null], ["Autobrake|Autobrake", "SET", null], ["VREF dhe minimat|VREF and minimums", "SET", null], ["Afrimi|Approach", "BRIEFED", null]]],
    ["Ulja|Landing", [["Speedbrake|Speedbrake", "ARMED", () => gb("SPOILERS ARMED")], ["Karrelat|Landing gear", "DOWN", () => gv("GEAR TOTAL PCT EXTENDED", "percent") > 99], ["Flapsat|Flaps", "25 / 30", () => flap() >= 5]]],
    ["Parkimi|Shutdown", [["Freni i parkimit|Parking brake", "SET", () => gb("BRAKE PARKING POSITION")], ["Motorët|Engines", "OFF", stopped], ["Beacon|Beacon", "OFF", () => !gb("LIGHT BEACON")], ["Pompat e karburantit|Fuel pumps", "OFF", () => [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16].every(n => !gb("FUELSYSTEM PUMP SWITCH:" + n))], ["Shenjat e rripave|Seat belt signs", "OFF", () => LV("WT_SEAT_BELTS_MODE") === 0]]]
];
// Çelësat: [emri, gjendja, veprimi]
const tk = (n, v) => () => K(n, v), lt = v => () => gb(v);
const SW = {
    disp: [["EICAS -400", () => LV("B744_EICAS_ORG") === 0, () => SL("B744_EICAS_ORG", LV("B744_EICAS_ORG") ? 0 : 1)]],
    light: [["Beacon", lt("LIGHT BEACON"), tk("TOGGLE_BEACON_LIGHTS")], ["Nav", lt("LIGHT NAV"), tk("TOGGLE_NAV_LIGHTS")], ["Strobe", lt("LIGHT STROBE"), tk("STROBES_TOGGLE")], ["Wing", lt("LIGHT WING"), tk("TOGGLE_WING_LIGHTS")], ["Logo", lt("LIGHT LOGO"), tk("TOGGLE_LOGO_LIGHTS")], ["Taxi", lt("LIGHT TAXI:1"), tk("TOGGLE_TAXI_LIGHTS", 1)], ["Turnoff L", lt("LIGHT TAXI:2"), tk("TOGGLE_TAXI_LIGHTS", 2)], ["Turnoff R", lt("LIGHT TAXI:3"), tk("TOGGLE_TAXI_LIGHTS", 3)]].concat([1, 2, 3, 4].map(n => ["Landing " + n, lt("LIGHT LANDING:" + n), tk("LANDING_LIGHTS_TOGGLE", n)])),
    elec: [["Battery", lt("ELECTRICAL MASTER BATTERY:1"), () => { K("TOGGLE_MASTER_BATTERY", 1); K("TOGGLE_MASTER_BATTERY", 2); }]].concat([1, 2].map(n => ["Ext pwr " + n, lt("EXTERNAL POWER ON:" + n), () => { K("TOGGLE_EXTERNAL_POWER", n); SL("EXT_PWR_COMMANDED:" + n, LV("EXT_PWR_COMMANDED:" + n) ? 0 : 1); }]), [1, 2].map(n => ["APU gen " + n, lt("APU GENERATOR SWITCH:" + n), tk("APU_GENERATOR_SWITCH_TOGGLE", n)]), [1, 2, 3, 4].map(n => ["Gen " + n, lt("GENERAL ENG MASTER ALTERNATOR:" + n), tk("TOGGLE_ALTERNATOR" + n)])),
    fuel: [[1, "CTR L"], [2, "CTR R"], [3, "M1 fwd"], [4, "M1 aft"], [5, "M2 fwd"], [6, "M2 aft"], [7, "OVRD 2F"], [8, "OVRD 2A"], [9, "M3 fwd"], [10, "M3 aft"], [11, "OVRD 3F"], [12, "OVRD 3A"], [13, "M4 fwd"], [14, "M4 aft"], [15, "STAB L"], [16, "STAB R"]].map(a => [a[1], lt("FUELSYSTEM PUMP SWITCH:" + a[0]), () => pump(a[0], !gb("FUELSYSTEM PUMP SWITCH:" + a[0]))]).concat([1, 2, 3, 4].map(n => ["X-feed " + n, lt("FUELSYSTEM VALVE SWITCH:" + n), () => valve(n, !gb("FUELSYSTEM VALVE SWITCH:" + n))])),
    air: [["APU bleed", lt("BLEED AIR APU"), () => bleedApu(!gb("BLEED AIR APU"))]].concat([1, 2, 3, 4].map(n => ["Bleed " + n, lt("BLEED AIR ENGINE:" + n), () => { K("ENGINE_BLEED_AIR_SOURCE_TOGGLE", n); SL("WT_748_BLEED_ON:" + n, LV("WT_748_BLEED_ON:" + n) ? 0 : 1); }]), [1, 2, 3, 4].map(n => ["Eng A/I " + n, lt("ENG ANTI ICE:" + n), () => { K("ANTI_ICE_TOGGLE_ENG" + n); SL("B748_Engine_AntiIce_Switch_State:" + n, gb("ENG ANTI ICE:" + n) ? 0 : 2); }]), [["Wing A/I", lt("STRUCTURAL DEICE SWITCH"), () => { const o = gb("STRUCTURAL DEICE SWITCH"); K("TOGGLE_STRUCTURAL_DEICE"); SL("B748_Wing_AntiIce_Switch_State", o ? 0 : 2); }], ["Pitot heat", lt("PITOT HEAT"), tk("PITOT_HEAT_TOGGLE")]]),
    hyd: [1, 2, 3, 4].map(n => ["Eng pump " + n, lt("HYDRAULIC SWITCH:" + n), tk("HYDRAULIC_SWITCH_TOGGLE", n)]).concat([1, 2, 3, 4].map(n => ["Demand " + n, () => LV("XMLVAR_HYDRAULICS_DEMAND_" + n) > 0, () => SL("XMLVAR_HYDRAULICS_DEMAND_" + n, LV("XMLVAR_HYDRAULICS_DEMAND_" + n) > 0 ? 0 : 1)]))
};
function pump(n, on) { if (gb("FUELSYSTEM PUMP SWITCH:" + n) !== on) K("FUELSYSTEM_PUMP_TOGGLE", n); if (n === 6 || n === 10) SL("WT_748_FUEL_PUMP_" + (n === 6 ? 2 : 3) + "_AFT_ON", on ? 1 : 0); }
function valve(n, on) { if (n === 2 || n === 3) { SL("B744_XF_OFF_" + n, on ? 0 : 1); return; } if (gb("FUELSYSTEM VALVE SWITCH:" + n) !== on) K("FUELSYSTEM_VALVE_TOGGLE", n); }
function bleedApu(on) { if (gb("BLEED AIR APU") !== on) K("APU_BLEED_AIR_SOURCE_TOGGLE"); SL("ELECTRICAL_APU_Bleed", on ? 1 : 0); }
function want(list, name, on) { const s = SW[list].find(x => x[0] === name); if (s && s[1]() !== on) s[2](); }
const lights = o => ["Beacon", "Nav", "Strobe", "Wing", "Logo", "Taxi", "Turnoff L", "Turnoff R", "Landing 1", "Landing 2", "Landing 3", "Landing 4"].forEach(n => want("light", n, o.indexOf(n) >= 0));
const gens = on => [1, 2, 3, 4].forEach(n => want("elec", "Gen " + n, on));
const apuGen = on => [1, 2].forEach(n => want("elec", "APU gen " + n, on));
const apuStart = () => { pump(17, true); if (gv("APU PCT RPM", "percent") < 5) { SL("XMLVAR_APU_StarterKnob_Pos", 2); K("APU_STARTER"); } };
const apuStop = () => { apuGen(false); bleedApu(false); SL("XMLVAR_APU_StarterKnob_Pos", 0); K("APU_OFF_SWITCH"); pump(17, false); };
// Hap: [veprimi, kushti për të vazhduar, sekonda maksimale]
const wait = s => [() => { }, () => false, s];
const POWER = [[() => { want("elec", "Battery", true); SL("XMLVAR_StandbyPower_Selector", 1); if (!gb("BRAKE PARKING POSITION")) K("PARKING_BRAKES"); }, null, 2], [apuStart, () => gv("APU PCT RPM", "percent") > 95, 120], [() => { apuGen(true); gens(true); [1, 2, 3].forEach(n => SL("B748_IRS_Knob_State:" + n, 2)); lights(["Nav", "Logo"]); }, null, 2]];
const READY = POWER.concat([[() => { [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14].forEach(n => pump(n, true)); if (gv("FUELSYSTEM TANK QUANTITY:1", "gallons") > 1000) [1, 2].forEach(n => pump(n, true)); SL("WT_SEAT_BELTS_MODE", 1); }, null, 2], [() => { [1, 2, 3, 4].forEach(n => { SL("XMLVAR_HYDRAULICS_DEMAND_" + n, 1); if (!gb("HYDRAULIC SWITCH:" + n)) K("HYDRAULIC_SWITCH_TOGGLE", n); }); bleedApu(true); lights(["Nav", "Logo", "Beacon"]); }, null, 3]]);
const START = n => [[() => { if (!gb("GENERAL ENG COMBUSTION:" + n) && !gb("GENERAL ENG STARTER:" + n)) K("TOGGLE_STARTER" + n); }, () => gv("TURB ENG N2:" + n, "percent") > 22 || gb("GENERAL ENG COMBUSTION:" + n), 60], [() => valve(n + 4, true), () => gb("GENERAL ENG COMBUSTION:" + n) && gv("TURB ENG N2:" + n, "percent") > 52, 90]];
const cab = n => SL("B744_CAB", n), abrk = n => K("SET_AUTOBRAKE_CONTROL", n), flapSet = n => { if (Math.round(gv("FLAPS HANDLE INDEX", "number")) !== n) sv("FLAPS HANDLE INDEX", "number", n); };   // autobrake: 0 RTO, 1 OFF
const spl0 = () => { K("SPOILERS_ARM_OFF"); K("SPOILERS_OFF"); };
const gpu = () => { if (!LV("B744_GPU")) { SL("B744_GPU", 1); K("REQUEST_POWER_SUPPLY"); } };   // karroca e lojës
const extPwr = on => [1, 2].forEach(n => want("elec", "Ext pwr " + n, on));
const clean = () => { flapSet(0); spl0(); abrk(1); SL("AS01B_AUTO_THROTTLE_ARM_STATE", 0); [1, 2].forEach(n => { if (gb("AUTOPILOT FLIGHT DIRECTOR ACTIVE:" + n)) K("TOGGLE_FLIGHT_DIRECTOR", n); }); [1, 2, 3, 4].forEach(n => { if (gb("ENG ANTI ICE:" + n)) want("air", "Eng A/I " + n, false); }); want("air", "Wing A/I", false); };
const fds = () => [1, 2].forEach(n => { if (!gb("AUTOPILOT FLIGHT DIRECTOR ACTIVE:" + n)) K("TOGGLE_FLIGHT_DIRECTOR", n); });
const RUN = READY.concat(START(4), START(3), START(2), START(1), [[() => { gens(true); apuStop(); extPwr(false); SL("XMLVAR_Transponder_Mode", 1); lights(["Nav", "Logo", "Beacon"]); }, null, 1]]);
const TAXI = RUN.concat([[() => { flapSet(3); spl0(); abrk(0); fds(); SL("AS01B_AUTO_THROTTLE_ARM_STATE", 1); lights(["Nav", "Logo", "Beacon", "Taxi", "Turnoff L", "Turnoff R"]); }, null, 2]]);
const STATES = {
    cold: [[() => { [5, 6, 7, 8].forEach(n => valve(n, false)); if (!gb("BRAKE PARKING POSITION")) K("PARKING_BRAKES"); }, stopped, 15], [() => { clean(); apuStop(); extPwr(false); for (let n = 1; n < 17; n++) pump(n, false); [1, 2, 3, 4].forEach(n => { SL("XMLVAR_HYDRAULICS_DEMAND_" + n, 0); if (gb("HYDRAULIC SWITCH:" + n)) K("HYDRAULIC_SWITCH_TOGGLE", n); }); [1, 2, 3].forEach(n => SL("B748_IRS_Knob_State:" + n, 0)); SL("WT_SEAT_BELTS_MODE", 0); SL("XMLVAR_Transponder_Mode", 0); lights([]); cab(0); }, null, 3], [() => { SL("XMLVAR_StandbyPower_Selector", 0); want("elec", "Battery", false); }, null, 1]],
    gpu: [[() => { want("elec", "Battery", true); SL("XMLVAR_StandbyPower_Selector", 1); if (!gb("BRAKE PARKING POSITION")) K("PARKING_BRAKES"); gpu(); }, () => gb("EXTERNAL POWER AVAILABLE:1"), 90], [() => { extPwr(true); }, null, 2], [() => { clean(); [1, 2, 3].forEach(n => SL("B748_IRS_Knob_State:" + n, 2)); lights(["Nav", "Logo"]); }, null, 2]],
    power: POWER, ready: READY, run: RUN, taxi: TAXI,
    to: TAXI.concat([[() => { SL("XMLVAR_Transponder_Mode", 3); SL("WT_SEAT_BELTS_MODE", 2); lights(["Nav", "Logo", "Beacon", "Strobe", "Turnoff L", "Turnoff R", "Landing 1", "Landing 2", "Landing 3", "Landing 4"]); }, null, 1]]),
    shut: [[() => { if (!gb("BRAKE PARKING POSITION")) K("PARKING_BRAKES"); want("elec", "Battery", true); gpu(); clean(); lights(["Nav", "Logo", "Beacon"]); }, null, 3], [() => { if (!gb("EXTERNAL POWER AVAILABLE:1")) apuStart(); }, () => gb("EXTERNAL POWER AVAILABLE:1") || gv("APU PCT RPM", "percent") > 95, 120], [() => { if (gb("EXTERNAL POWER AVAILABLE:1")) extPwr(true); else apuGen(true); }, null, 3], [() => { [5, 6, 7, 8].forEach(n => valve(n, false)); }, stopped, 20], [() => { for (let n = 1; n < 17; n++) pump(n, false); [1, 2, 3, 4].forEach(n => SL("XMLVAR_HYDRAULICS_DEMAND_" + n, 0)); SL("WT_SEAT_BELTS_MODE", 0); SL("XMLVAR_Transponder_Mode", 1); lights(["Nav", "Logo"]); }, null, 2]]
};
const FAILS = [["Motori 1|Engine 1", "TOGGLE_ENGINE1_FAILURE"], ["Motori 2|Engine 2", "TOGGLE_ENGINE2_FAILURE"], ["Motori 3|Engine 3", "TOGGLE_ENGINE3_FAILURE"], ["Motori 4|Engine 4", "TOGGLE_ENGINE4_FAILURE"], ["Zjarr motori 1|Engine 1 fire", "F1"], ["Zjarr motori 2|Engine 2 fire", "F2"], ["Zjarr motori 3|Engine 3 fire", "F3"], ["Zjarr motori 4|Engine 4 fire", "F4"], ["Rryma|Electrical", "TOGGLE_ELECTRICAL_FAILURE"], ["Hidraulika|Hydraulics", "TOGGLE_HYDRAULIC_FAILURE"], ["Pitot i bllokuar|Pitot blocked", "TOGGLE_PITOT_BLOCKAGE"], ["Static i bllokuar|Static blocked", "TOGGLE_STATIC_PORT_BLOCKAGE"], ["Freni majtas|Left brake", "TOGGLE_LEFT_BRAKE_FAILURE"], ["Freni djathtas|Right brake", "TOGGLE_RIGHT_BRAKE_FAILURE"], ["Të gjitha frenat|All brakes", "TOGGLE_TOTAL_BRAKE_FAILURE"],
    ["Pako 1|Pack 1", "L:B744_FPK_1"], ["Pako 2|Pack 2", "L:B744_FPK_2"], ["Pako 3|Pack 3", "L:B744_FPK_3"], ["Temp. e zonave|Zone temp", "L:B744_FZN"], ["Ftohja e pajisjeve|Equip cooling", "L:B744_FEC"],
    ["FCC L", "L:B744_FFCC_1"], ["FCC C", "L:B744_FFCC_2"], ["FCC R", "L:B744_FFCC_3"], ["FMC L", "L:B744_FFMC_1"], ["FMC R", "L:B744_FFMC_2"], ["EIU L", "L:B744_FEIU_1"], ["EIU C", "L:B744_FEIU_2"], ["EIU R", "L:B744_FEIU_3"],
    ["ADC L", "L:B744_FADC_1"], ["ADC R", "L:B744_FADC_3"], ["IRS L", "L:B744_FIRS_1"], ["IRS C", "L:B744_FIRS_2"], ["IRS R", "L:B744_FIRS_3"], ["Transponder L", "L:B744_FXP_1"], ["Transponder R", "L:B744_FXP_2"], ["Radari L|Radar L", "L:B744_FWX_1"], ["Radari R|Radar R", "L:B744_FWX_2"], ["Kabina A|Cabin ctrl A", "L:B744_FCA_1"], ["Kabina B|Cabin ctrl B", "L:B744_FCA_2"]].concat([["Zjarr APU|APU fire", "APU"], ["Zjarr mallra para|Fwd cargo fire", "CGF"], ["Zjarr mallra pas|Aft cargo fire", "CGA"], ["Zjarr te rrotat|Wheel well fire", "WW"], ["Tym në tualet|Lavatory smoke", "LAV"], ["Rrjedhje ajri L|Duct leak L", "DLL"], ["Rrjedhje ajri R|Duct leak R", "DLR"], ["SSB i hapur|SSB open", "SSB"], ["Oksigjeni i ulët|Crew oxygen low", "OX"], ...[1, 2, 3, 4].map(n => [`Ajri i motorit ${n}|Bleed ${n}`, "BO" + n]), ...[1, 2, 3, 4].map(n => [`IDG ${n}|IDG ${n}`, "ED" + n])].map(x => [x[0], "L:B744_FX_" + x[1], 2]),
    [...[1, 2, 3, 4].map(n => [`Rrjedhje HYD ${n}|HYD leak ${n}`, "HL" + n]), ...[1, 2, 3, 4].map(n => [`Nxehje HYD ${n}|HYD overheat ${n}`, "HO" + n]), ["Flapsat ngecin|Flaps jammed", "FD"], ["Trimi ikën|Stab runaway", "ST"], ["Timoni 1|Rudder ratio 1", "RR1"], ["Timoni 2|Rudder ratio 2", "RR2"], ["Speedbrake auto|Speedbrake auto", "SA"], ["Antiskid|Antiskid", "AS"], ["Presioni i gomave|Tire pressure", "TP"], ["GPWS|GPWS", "GP"]].map(x => [x[0], "L:B744_FX_" + x[1], 3]),
    [...[["Reverse", "Reverser", "RV"], ["Valvula e nisjes", "Start valve", "SV"], ["Filtri", "Fuel filter", "FF"], ["Detektori", "Fire detector", "DT"], ["Akulli i motorit", "Nacelle A/I", "NV"]].reduce((h, [a, b, k]) => h.concat([1, 2, 3, 4].map(n => [`${a} ${n}|${b} ${n}`, k + n])), []), ["Akulli krahu L|Wing A/I L", "WL"], ["Akulli krahu R|Wing A/I R", "WR"], ["Pitot kapiteni|Pitot heat CAPT", "PC"], ["Pitot F/O|Pitot heat F/O", "PF"], ["AOA L|AOA heat L", "AL"], ["AOA R|AOA heat R", "AR"], ["TAT L|TAT heat L", "TL"], ["TAT R|TAT heat R", "TR"]].map(x => [x[0], "L:B744_FX_" + x[1], /^(RV|SV|FF|DT)/.test(x[1]) ? 4 : 5]));
const DEF = { gsx: 1, nose: 0, nv: "log", rng: 80, nup: 1, wxa: "", pz: 0, tl: { alt: 35000, tgt: 3000, gs: 460, rwh: 240, wd: 240, ws: 10, cv: 100 }, kg: 1, dim: 0, sb: "", pax: [10, 48, 85, 95, 70], cargo: [28000, 24000, 4000], fuel: 160000, taxi: 0, page: "home", chk: 0, ticks: {}, sys: "eng", fdelay: 0, fp: 0, fast: 1, to: { elev: 0, oat: 15, wind: 0, rwy: 11000, slope: 0, flaps: 20, derate: 0, wet: 0, tow: 0, cg: 0 }, ld: { elev: 0, oat: 15, wind: 0, rwy: 9000, slope: 0, flaps: 30, ab: 2, wet: 0, lw: 0 }, pf: "to" };

class B744_EFB extends BaseInstrument {
    get templateID() { return "B744_EFB"; }
    get isInteractive() { return true; }
    connectedCallback() {
        super.connectedCallback();
        this.root = this.getChildById("EfbRoot"); this.s = JSON.parse(JSON.stringify(DEF)); this.ofp = null; this.q = []; this.job = null; this.pend = []; this.active = {}; this.t = 0; this.pad = null; this.msg = ""; this.busy = false; this.sleep = false; this.lloji();
        this.ngarko();
        this.root.addEventListener("mousedown", e => { this.tMi = Date.now(); this.click(e); }); this.draw();
    }
    // Varianti njihet nga numri i stacioneve të ngarkesës; simulatori mund ta japë pak pas ngarkimit.
    lloji() { if (this.njohur) return false; const n = gv("PAYLOAD STATION COUNT"); if (!n) return false; this.njohur = true; if (n !== 11) return false; efbCargo(); return true; }
    ngarko() {
        this.key = FRT ? "FOSSWINGS_B744F_EFB" : "FOSSWINGS_B744_EFB"; if (FRT) { this.s.pax = []; this.s.cargo = efbNda(203284); }
        try { const d = JSON.parse(GetStoredData(this.key) || "{}"); for (const k in d) if (k in DEF) this.s[k] = d[k] !== null && typeof d[k] === "object" && !Array.isArray(d[k]) ? Object.assign({}, DEF[k], d[k]) : d[k]; } catch (e) { }
        if (this.s.cargo.length !== HOLDS.length) this.s.cargo = HOLDS.map(() => 0); if (this.s.pax.length !== ZONES.length) this.s.pax = ZONES.map(() => 0);
    }
    save() { try { SetStoredData(this.key, JSON.stringify(this.s)); } catch (e) { } }
    T(s) { const a = String(s).split("|"); return a[1] || a[0]; }   // tableti është vetëm anglisht
    W(lb) { return Math.round(this.s.kg ? lb * LBKG : lb).toLocaleString("en-US") + (this.s.kg ? " kg" : " lb"); }
    toast(s) { this.msg = this.T(s); this.msgT = Date.now() + 3500; this.draw(); }
    ground() { return gb("SIM ON GROUND"); }
    ppg() { return gv("FUEL WEIGHT PER GALLON", "pounds") || 6.7; }
    calc() { const pax = this.s.pax.reduce((a, b) => a + b, 0), cargo = this.s.cargo.reduce((a, b) => a + b, 0), zfw = OEW0 + pax * PAXLB + cargo; // Boeing D6-58326-1 Rev F, 2.1.1. Pesha para lëvizjes përfshin karburantin e taksimit.
        const ramp = zfw + this.s.fuel, taxi = cl(this.s.taxi, 0, this.s.fuel);
        return { pax, cargo, zfw, ramp, taxi, tow: ramp - taxi }; }

    // Loja s'ia çon miun ekranit: 24x18 zona të padukshme mbi tablet japin qelizën (L:B744_EFB_XY) dhe numrin rendor (L:B744_EFB_N); klikimi kapet te butoni më i afërt.
    prekje(now) {
        const n = LV("B744_EFB_N"); if (this.nPrek === undefined) this.nPrek = n; if (n === this.nPrek) return; this.nPrek = n; if (now - (this.tMi || 0) < 400) return;
        const q = LV("B744_EFB_XY"), x = (q % 24 + .5) * 50, y = (Math.floor(q / 24) + .5) * 50; let best = null, d0 = 45;
        [].forEach.call(this.root.querySelectorAll("[data-a]"), b => { const r = b.getBoundingClientRect(); if (!r.width) return; const d = Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(r.top - y, 0, y - r.bottom)); if (d < d0 || (d === d0 && best && best.contains(b))) { d0 = d; best = b; } });
        this.click({ target: best || this.root, clientX: x, clientY: y });
    }
    click(e) {
        let n = e.target; while (n && n !== this.root && !(n.getAttribute && n.getAttribute("data-a"))) n = n.parentNode;
        if (this.sleep) { this.sleep = false; return this.draw(); }
        if (!n || n === this.root) return;
        const a = n.getAttribute("data-a").split(":"), f = this["a_" + a[0]]; let x = null;
        if (n.className.indexOf("bar") >= 0) { const r = n.getBoundingClientRect(); x = cl((e.clientX - r.left) / Math.max(1, r.width), 0, 1); }
        if (f) f.call(this, a[1], a[2], x); this.save(); this.draw();
    }
    a_go(p) { this.s.page = p; }
    a_set(k, v) { this.s[k] = isNaN(v) ? v : Number(v); }
    a_sub(k, v) { const p = k.split("."); this.s[p[0]][p[1]] = Number(v); }
    a_sleep() { this.sleep = true; }
    a_num(k, label) { this.pad = { k, label, v: "" }; }
    a_key(c) { const p = this.pad; if (!p) return; if (c === "x") this.pad = null; else if (c === "del") p.v = p.v.slice(0, -1); else if (c === "neg") p.v = p.v[0] === "-" ? p.v.slice(1) : "-" + p.v; else if (c === "ok") { this.pad = null; if (p.abc) { if (p.v.length === 4) { this.s[p.k] = p.v; this.a_wxget(); } else if (p.v) this.toast("An ICAO code has 4 characters"); } else if (p.v !== "" && !isNaN(p.v)) this.numset(p.k, Number(p.v), p.v); } else if (p.v.length < (p.abc ? 4 : 8)) p.v += c; }
    numset(k, v, raw) {
        const lb = x => Math.max(0, this.s.kg ? x / LBKG : x), p = k.split(".");
        if (k === "sb") this.s.sb = raw.replace(/\D/g, ""); else if (k === "taxi") this.s.taxi = Math.min(lb(v), this.s.fuel); else if (k === "fuel") this.s.fuel = Math.min(lb(v), FUELCAP * this.ppg()); else if (p[0] === "pax") this.s.pax[p[1]] = cl(Math.round(v), 0, ZONES[p[1]][2]); else if (p[0] === "cargo") this.s.cargo[p[1]] = Math.min(lb(v), HOLDS[p[1]][2]);
        else if (p[1] === "tow" || p[1] === "lw") this.s[p[0]][p[1]] = lb(v); else this.s[p[0]][p[1]] = p[1] === "slope" ? cl(v, -3, 3) : p[1] === "oat" ? cl(v, -60, 55) : p[1] === "rwy" ? Math.max(0, v) : v;
    }
    a_pax(i, d, x) { const m = ZONES[i][2]; this.s.pax[i] = x !== null ? Math.round(x * m) : cl(this.s.pax[i] + Number(d), 0, m); }
    a_cargo(i, d, x) { const m = HOLDS[i][2]; this.s.cargo[i] = x !== null ? Math.round(x * m / 500) * 500 : cl(this.s.cargo[i] + Number(d), 0, m); }
    a_fuel(_, d, x) { const m = FUELCAP * this.ppg(); this.s.fuel = x !== null ? Math.round(x * m / 1000) * 1000 : cl(this.s.fuel + Number(d), 0, m); }
    a_preset(v) { v = Number(v); this.s.pax = ZONES.map(z => Math.round(z[2] * v)); this.s.cargo = FRT ? efbNda(LIM.pay * v) : HOLDS.map(h => Math.round(h[2] * v * 0.5)); }
    a_read() { this.s.pax = ZONES.map(z => cl(Math.round(gv("PAYLOAD STATION WEIGHT:" + z[1], "pounds") / PAXLB), 0, z[2])); this.s.cargo = HOLDS.map(h => cl(Math.round(gv("PAYLOAD STATION WEIGHT:" + h[1], "pounds")), 0, h[2])); this.s.fuel = Math.round(gv("FUEL TOTAL QUANTITY WEIGHT", "pounds")); }
    a_apply(what) {
        if (!this.ground()) return this.toast("Ngarkimi bëhet vetëm në tokë|Loading works only on the ground");
        const g = {}; if (what !== "fuel") { ZONES.forEach((z, i) => g["PAYLOAD STATION WEIGHT:" + z[1]] = [this.s.pax[i] * PAXLB, "pounds"]); HOLDS.forEach((h, i) => g["PAYLOAD STATION WEIGHT:" + h[1]] = [this.s.cargo[i], "pounds"]); }
        if (what !== "pay") efbFuelSplit(this.s.fuel / this.ppg()).forEach((v, i) => g["FUELSYSTEM TANK QUANTITY:" + TANKS[i][1]] = [v, "gallons"]);
        this.job = { g: Object.keys(g).map(k => [k, g[k][0], g[k][1], gv(k, g[k][1])]), t0: Date.now(), dur: this.s.fast ? 0 : 300000 }; this.toast(this.s.fast ? "Ngarkesa u vendos|Load applied" : "Ngarkimi filloi, 5 minuta|Loading started, 5 minutes");
    }
    a_stopjob() { this.job = null; }
    a_door(n) { n = Number(n); if (!this.ground()) return this.toast("Dyert hapen vetëm në tokë|Doors open only on the ground"); const G = "INTERACTIVE POINT GOAL:" + n, O = "INTERACTIVE POINT OPEN:" + n, g = gv(G, "percent over 100"), o = gv(O, "percent over 100"); K("TOGGLE_AIRCRAFT_EXIT", n + 1);
        if (n > 4) setTimeout(() => { if (gv(G, "percent over 100") === g && gv(O, "percent over 100") === o) sv(G, "percent over 100", Math.max(g, o) > .5 ? 0 : 1); }, 1500); }   // për dyert e hundës dhe bulk, nëse eventi nuk i njeh
    a_k(n, v) { if (!this.ground()) return this.toast("Vetëm në tokë|Only on the ground"); K(n, Number(v) || 0); this.toast("Kërkesa u dërgua|Request sent"); }
    a_push(d) {
        if (!this.ground()) return this.toast("Vetëm në tokë|Only on the ground");
        if (d === "stop") { K("TOGGLE_PUSHBACK"); this.pushing = 0; return; }
        if (gb("BRAKE PARKING POSITION")) return this.toast("Liro frenin e parkimit|Release the parking brake");
        if (!this.pushing) { K("TOGGLE_PUSHBACK"); this.pushing = 1; }
        const h = (gv("PLANE HEADING DEGREES TRUE", "degrees") + Number(d) + 360) % 360; K("KEY_TUG_HEADING", Math.floor(h * 11930464)); K("KEY_TUG_SPEED", 6);
    }
    a_brake() { K("PARKING_BRAKES"); }
    a_sw(g, i) { SW[g][i][2](); }
    a_apu(x) { if (x === "1") apuStart(); else apuStop(); }
    a_state(k) { if (!this.ground()) return this.toast("Gjendjet vihen vetëm në tokë|States work only on the ground"); this.q = STATES[k].slice(); this.qn = this.q.length; this.cur = null; this.qk = k; }
    a_qstop() { this.q = []; this.cur = null; }
    a_tick(c, i) { const k = c + "." + i; if (this.s.ticks[k]) delete this.s.ticks[k]; else this.s.ticks[k] = 1; }
    a_reset() { Object.keys(this.s.ticks).forEach(k => { if (k.split(".")[0] === String(this.s.chk)) delete this.s.ticks[k]; }); }
    a_fail(i) { const d = this.s.fdelay, w = d === 0 ? 0 : d < 0 ? 60 + Math.random() * 1740 : d * 60; if (this.act(i)) return this.fire(i); const j = this.pend.findIndex(p => p.i === i); if (j >= 0) this.pend.splice(j, 1); else if (w) this.pend.push({ i, t: Date.now() + w * 1000 }); else this.fire(i); }
    act(i) { const c = FAILS[i][1]; return c[0] === "L" ? LV(c.slice(2)) !== 0 : !!this.active[i]; }
    fire(i) { const c = FAILS[i][1]; if (c[0] === "L") return SL(c.slice(2), this.act(i) ? 0 : 1); if (c[0] === "F") sv("ENG ON FIRE:" + c[1], "Bool", this.active[i] ? 0 : 1); else K(c); if (this.active[i]) delete this.active[i]; else this.active[i] = 1; }
    a_wx(k) { const o = this.s[k], h = gv("PLANE HEADING DEGREES TRUE", "degrees"); o.elev = Math.round(gv("GROUND ALTITUDE", "feet")); o.oat = Math.round(gv("AMBIENT TEMPERATURE", "celsius")); o.wind = Math.round(gv("AMBIENT WIND VELOCITY", "knots") * Math.cos((gv("AMBIENT WIND DIRECTION", "degrees") - h) * Math.PI / 180)); if (k === "to") { o.tow = Math.round(gv("TOTAL WEIGHT", "pounds")); o.cg = Math.round(gv("CG PERCENT", "percent") * 10) / 10; } else o.lw = Math.round(gv("TOTAL WEIGHT", "pounds")); this.toast("U morën vlerat e avionit|Aircraft values read"); }
    a_sb() {
        if (!this.s.sb) return this.a_num("sb", "SimBrief Pilot ID"); if (this.busy) return; this.busy = true;
        fetch("https://www.simbrief.com/api/xml.fetcher.php?userid=" + encodeURIComponent(this.s.sb) + "&json=1").then(r => r.json()).then(j => { if (!j || !j.origin) throw new Error((j && j.fetch && j.fetch.status) || "?"); this.ofp = j; this.busy = false; this.toast("Plani u importua|Flight plan imported"); }).catch(() => { this.busy = false; this.toast("SimBrief nuk u përgjigj, kontrollo ID-në|No SimBrief data, check the ID"); });
    }
    lbs(v) { const n = Number(v) || 0; return this.ofp && this.ofp.params && String(this.ofp.params.units).toLowerCase().indexOf("kg") === 0 ? n / LBKG : n; }
    a_ofpload() {
        const o = this.ofp; if (!o) return; const w = o.weights || {}; let p = FRT ? 0 : cl(Number(w.pax_count) || 0, 0, 400); const f = p / 400; this.s.pax = ZONES.map(z => Math.floor(z[2] * f)); let r = p - this.s.pax.reduce((a, b) => a + b, 0); for (let i = 4; r > 0; i = (i + 4) % 5) if (this.s.pax[i] < ZONES[i][2]) { this.s.pax[i]++; r--; }
        const pay = this.lbs(w.payload), c = cl((pay || this.lbs(w.cargo) + p * PAXLB) - p * PAXLB, 0, FRT ? 999999 : 122800); this.s.cargo = FRT ? efbNda(Math.min(c, HOLDS.reduce((a, h) => a + h[2], 0))) : HOLDS.map(h => Math.round(c * h[2] / 122800)); this.s.fuel = cl(this.lbs((o.fuel || {}).plan_ramp), 0, FUELCAP * this.ppg()); this.s.taxi = cl(this.lbs((o.fuel || {}).taxi), 0, this.s.fuel); this.s.to.tow = this.lbs(w.est_tow); this.s.ld.lw = this.lbs(w.est_ldw); this.s.to.elev = Number(o.origin.elevation) || 0; this.s.ld.elev = Number(o.destination.elevation) || 0; this.s.page = "load"; this.toast("Kontrollo dhe shtyp Vendos|Review, then press Apply");
    }

    kv(a, b, c) { return `<div class="kv"><span>${this.T(a)}</span><i class="${c || ""}">${b}</i></div>`; }
    btn(a, t, c) { return `<div class="b ${c || ""}" data-a="${a}">${this.T(t)}</div>`; }
    fld(k, t, v) { return `<div class="line"><div class="n">${this.T(t)}</div><div class="f" data-a="num:${k}:${esc(this.T(t))}">${v}</div></div>`; }
    seg(k, opts, cur) { return `<div class="btns">${opts.map(o => this.btn(k + ":" + o[0], o[1], "sm" + (String(cur) === String(o[0]) ? " on" : ""))).join("")}</div>`; }
    p_dash() {
        const w = this.calc(), o = this.ofp, g = o ? o.general || {} : {}, fuel = gv("FUEL TOTAL QUANTITY WEIGHT", "pounds"), tw = gv("TOTAL WEIGHT", "pounds");
        return `<h1>Aircraft status <span class="sub">${esc(gv("ATC ID", "string") || "")}</span></h1><div class="row"><div class="box"><h2>${this.T("Fluturimi|Flight")}</h2>${o ? `<div class="big">${esc(o.origin.icao_code)} → ${esc(o.destination.icao_code)}</div><div class="sub">${esc(g.icao_airline)}${esc(g.flight_number)}, FL${Math.round((Number(g.initial_altitude) || 0) / 100)}</div>` : `<div class="sub" style="margin-bottom:16px">${this.T("Asnjë plan i importuar|No flight plan imported")}</div>${this.btn("go:ofp", "Importo nga SimBrief|Import from SimBrief", "main")}`}</div>
<div class="box"><h2>${this.T("Avioni tani|Aircraft now")}</h2>${this.kv("Pesha totale|Gross weight", this.W(tw), tw > (this.ground() ? LIM.ramp : LIM.tow) ? "bad" : "")}${this.kv("Karburanti|Fuel", this.W(fuel))}${this.kv("Qendra e rëndesës|Centre of gravity", gv("CG PERCENT", "percent").toFixed(1) + " % MAC")}</div></div>
<div class="row"><div class="box"><h2>${this.T("Rryma|Power")}</h2>${this.kv("Bateria|Battery", gb("ELECTRICAL MASTER BATTERY:1") ? "ON" : "OFF", gb("ELECTRICAL MASTER BATTERY:1") ? "ok" : "")}${this.kv("GPU|External power", gb("EXTERNAL POWER ON:1") || gb("EXTERNAL POWER ON:2") ? "ON" : gb("EXTERNAL POWER AVAILABLE:1") ? this.T("Gati|Available") : "OFF")}${this.kv("APU|APU", Math.round(gv("APU PCT RPM", "percent")) + " %")}</div><div class="box"><h2>${this.T("Motorët N1|Engines N1")}</h2>${[1, 2, 3, 4].map(n => this.kv("Motori " + n + "|Engine " + n, gv("TURB ENG N1:" + n, "percent").toFixed(1) + " %", gb("ENG ON FIRE:" + n) ? "bad" : "")).join("")}</div>
<div class="box"><h2>${this.T("Moti jashtë|Outside")}</h2>${this.kv("Temperatura|Temperature", Math.round(gv("AMBIENT TEMPERATURE", "celsius")) + " °C")}${this.kv("Era|Wind", p2(gv("AMBIENT WIND DIRECTION", "degrees") / 10) + "0° / " + Math.round(gv("AMBIENT WIND VELOCITY", "knots")) + " kt")}${this.kv("QNH|QNH", Math.round(gv("SEA LEVEL PRESSURE", "millibars")) + " hPa")}</div></div>`;
    }
    posrep() {
        let L = []; try { L = JSON.parse(GetStoredData("FOSSWINGS_B744_POSREP") || "[]"); } catch (e) { } if (!Array.isArray(L) || !L.length) return "";
        return `<div class="row"><div class="box"><h2>${this.T("Raportet e pozicionit nga FMC|FMC position reports")}</h2><div class="mono">${L.slice(0, 2).map(x => { const r = x.r || []; return esc(`${r[0]} ${r[1]} ${r[2]} M${r[3]} / ${r[4]} ${r[5]} / ${r[6]} ${r[7]} / ${r[8]} FOB ${r[9]} ${r[10]}`); }).join("<br>")}</div></div></div>`;
    }
    ln(a, i, n, v, m, step, txt) { return `<div class="line tight"><div class="n">${this.T(n)}</div>${this.btn(`${a}:${i}:-${step}`, "−", "sm")}<div class="bar" data-a="${a}:${i}:0"><div style="width:${v / m * 100}%"></div></div>${this.btn(`${a}:${i}:${step}`, "+", "sm")}<div class="f" data-a="num:${a === "fuel" ? "fuel" : a + "." + i}:${esc(this.T(n))}" style="min-width:150px">${txt}</div></div>`; }
    p_load() {
        const c = this.calc(), pr = this.job ? cl((Date.now() - this.job.t0) / Math.max(1, this.job.dur), 0, 1) : 0, L = (n, v, m) => this.kv(n, `${this.W(v)} / ${this.W(m)}`, v > m ? "bad" : "ok");
        return `<h1>${this.T("Ngarkesa dhe karburanti|Payload and fuel")}</h1><div class="box ngj" style="margin:0 0 12px;padding:6px 20px">${ZONES.map((z, i) => this.ln("pax", i, z[0], this.s.pax[i], z[2], 5, this.s.pax[i] + " / " + z[2])).join("")}${HOLDS.map((z, i) => this.ln("cargo", i, FRT ? z[0] : z[0].split("|").map((x, k) => (k ? "Cargo, " : "Bagazhi, ") + x.toLowerCase()).join("|"), this.s.cargo[i], z[2], 1000, this.W(this.s.cargo[i]))).join("")}${this.ln("fuel", 0, "Karburanti|Fuel", this.s.fuel, FUELCAP * this.ppg(), 2000, this.W(this.s.fuel))}</div>
<div class="row" style="margin-bottom:12px"><div class="box" style="padding:8px 20px">${FRT ? L("Ngarkesa|Payload", c.cargo, LIM.pay) : this.kv("Pasagjerë|Passengers", c.pax)}${L("ZFW", c.zfw, LIM.zfw)}${L("RAMP", c.ramp, LIM.ramp)}</div><div class="box" style="padding:8px 20px">${this.fld("taxi", "Karburanti i taksimit|Taxi fuel", this.W(c.taxi))}${L("TOW", c.tow, LIM.tow)}</div></div><div class="btns">${this.btn("apply:all", "Vendos|Apply", "main")}${this.btn("apply:fuel", "Vetëm karburantin|Fuel only")}${this.btn("read", "Lexo avionin|Read aircraft")}${this.btn("preset:0", "Bosh|Empty")}${this.btn("preset:0.75", "75 %")}${this.btn("set:fast:" + (this.s.fast ? 0 : 1), this.s.fast ? "Menjëherë|Instant" : "5 minuta|5 minutes")}${FRT ? this.btn("set:nose:" + (this.s.nose ? 0 : 1), this.s.nose ? "Outsize load: nose door" : "Normal load: side door", this.s.nose ? "on" : "") : ""}${this.job && this.job.dur ? this.btn("stopjob", `Ndalo ${Math.round(pr * 100)} %|Stop ${Math.round(pr * 100)} %`, "warn") : ""}</div>`;
    }
    p_gnd() {
        const D = DYER(), pb = gb("BRAKE PARKING POSITION");
        return `<h1>${this.T("Shërbimet në tokë|Ground services")}</h1><div class="row"><div class="box"><h2>${this.T("Dyert|Doors")}</h2><div class="btns">${D.map(d => { const v = gv("INTERACTIVE POINT OPEN:" + d[1], "percent"); return this.btn("door:" + d[1], d[0], v > 50 ? "on" : ""); }).join("")}</div><div class="sub">${this.T(FRT ? "Të gjitha dyert lëvizin te modeli. Dera e hundës hapet për rreth një minutë.|All doors move on the model. The nose door takes about a minute." : "Të gjitha dyert lëvizin te modeli.|All doors move on the model. With GSX, the doors it needs open and close by themselves.")}</div></div></div>
<div class="row"><div class="box"><h2>${this.T("Kërko|Request")}</h2><div class="btns">${this.btn("k:TOGGLE_JETWAY", "Ura|Jetway")}${this.btn("k:TOGGLE_RAMPTRUCK", "Shkallët|Stairs")}${this.btn("k:REQUEST_FUEL_KEY", "Bots karburanti|Fuel truck")}${this.btn("k:REQUEST_POWER_SUPPLY", "GPU", gb("EXTERNAL POWER AVAILABLE:1") ? "on" : "")}${this.btn("k:REQUEST_LUGGAGE", "Bagazhet|Baggage")}${this.btn("k:REQUEST_CATERING", "Catering|Catering")}</div></div></div>
<div class="row"><div class="box"><h2>${this.T("Shtytja prapa|Pushback")}</h2><div class="btns">${this.btn("push:0", "Drejt|Straight", "main")}${this.btn("push:-60", "Bishti majtas|Tail left")}${this.btn("push:60", "Bishti djathtas|Tail right")}${this.btn("push:stop", "Ndalo|Stop", "warn")}${this.btn("brake", pb ? "Freni: vënë|Brake: set" : "Freni: liruar|Brake: released", pb ? "on" : "")}</div></div></div>` + this.gsxBox();
    }
    p_call() {
        const TX = ["VHF L", "VHF C", "VHF R", "FLT", "CAB", "PA", "HF L", "HF R", "SAT L", "SAT R"], b = (i, t) => this.btn("ring:" + i, t, LV("B744_CALL_" + i) ? "on" : ""), tx = Math.round(LV("B744_TX")), ob = LV("B744_toggle_switch_position_14");
        return `<h1>${this.T("Thirrjet drejt kabinës së pilotëve|Calls to the flight deck")}</h1><div class="row"><div class="box"><h2>${this.T("Interfoni|Interphone")}</h2><div class="btns">${FRT ? "" : b(4, "Ekuipazhi i kabinës|Cabin crew")}${b(3, "Ekipi në tokë|Ground crew")}${this.btn("ring:s", "Teknik te motori|Engineer at the engine")}</div></div><div class="box"><h2>SELCAL / SATCOM</h2><div class="btns">${[0, 1, 2, 6, 7, 8, 9].map(i => b(i, TX[i])).join("")}</div></div></div>
<div class="box" style="margin:0 0 16px">${this.kv("Interfoni i kabinës|Cabin interphone", this.T(["I lirë|Idle", "Sinjal i lirë, shtyp CAB dy herë për të thirrur|Dial tone, push CAB twice to call", "Po bie|Ringing", "I lidhur|Connected"][LV("B744_CAB_ST")] || "-"))}${this.kv("Po transmetohet në|Transmitting on", tx < 0 || LV("B744_TX") === 0 && !["L", "C", "R"].some(p => LV("B744_PTT_" + p)) ? "-" : TX[tx])}${this.kv("Njoftim për pasagjerët|Passenger address", LV("B744_PA_USE") ? "PA IN USE" : "-")}${this.kv("Interfoni i shërbimit|Service interphone", LV("B744_toggle_switch_position_15") ? "ON" : "OFF")}${this.kv("OBS AUDIO", ob < 0 ? "CAPT" : ob > 0 ? "F/O" : "NORM")}</div><div class="sub">${this.T("Drita CALL shuhet kur zgjedh atë transmetues ose shtyp PTT. Tekniku dëgjohet vetëm me SERVICE INTERPHONE ON.|The CALL light resets when you select that transmitter or push PTT. The engineer is heard only with SERVICE INTERPHONE ON.")}</div>`;
    }
    a_ring(i) { if (i === "s") { if (!LV("B744_toggle_switch_position_15")) return this.toast("SERVICE INTERPHONE është OFF, askush nuk dëgjon|SERVICE INTERPHONE is OFF, nobody hears"); i = 3; } if (!this.ground() && Number(i) === 3) return this.toast("Vetëm në tokë|On ground only"); SL("B744_CALL_" + i, 1); }
    p_perf() {
        const to = this.s.pf === "to", o = to ? this.s.to : this.s.ld, k = to ? "to" : "ld", i = Object.assign({}, o); if (to) { i.tow = o.tow || this.calc().tow; i.cg = o.cg || 22; } else i.lw = o.lw || Math.min(LIM.lw, this.calc().zfw + 25000);
        const r = to ? efbTakeoff(i) : efbLanding(i), ft = v => v >= 90000 ? "-" : `${v.toLocaleString("en-US")} ft / ${Math.round(v * .3048)} m`, C = (n, v, c) => `<div style="flex:1 1 0"><div class="sub">${this.T(n)}</div><div class="big ${c || ""}">${v}</div></div>`;
        return `<div class="hd"><h1>${this.T("Performanca|Performance")}</h1>${this.seg("set:pf", [["to", "Ngritja|Takeoff"], ["ld", "Ulja|Landing"]], this.s.pf)}</div><div class="row"><div class="box">${this.fld(k + "." + (to ? "tow" : "lw"), to ? "Pesha e ngritjes|Takeoff weight" : "Pesha e uljes|Landing weight", this.W(to ? i.tow : i.lw))}${to ? this.fld("to.cg", "CG % MAC", i.cg) : ""}${this.fld(k + ".elev", "Lartësia e pistës, ft|Runway elevation, ft", o.elev)}${this.fld(k + ".rwy", "Gjatësia, ft|Length, ft", o.rwy)}${this.fld(k + ".slope", "Pjerrësia, %|Slope, %", o.slope)}</div><div class="box">${this.fld(k + ".oat", "Temperatura, °C|Temperature, °C", o.oat)}${this.fld(k + ".wind", "Era ballore, kt|Headwind, kt", o.wind)}<div class="line">${this.seg("sub:" + k + ".flaps", to ? [[10, "Flaps 10"], [20, "Flaps 20"]] : [[25, "Flaps 25"], [30, "Flaps 30"]], o.flaps)}</div><div class="line">${to ? this.seg("sub:to.derate", [[0, "TO"], [1, "TO 1"], [2, "TO 2"]], o.derate) : this.seg("sub:ld.ab", [[0, "1"], [1, "2"], [2, "3"], [3, "4"], [4, "MAX"]], o.ab)}</div><div class="line">${this.seg("sub:" + k + ".wet", [[0, "E thatë|Dry"], [1, "E lagur|Wet"]], o.wet)}</div></div></div>
<div class="box" style="margin:0 0 16px"><div style="display:flex">${to ? C("V1", r.v1) + C("VR", r.vr) + C("V2", r.v2) + C("Trimi|Trim", r.trim === null ? "---" : r.trim.toFixed(1)) : C("VREF", r.vref) + C("VAPP", r.vapp)}</div>${this.kv(to ? "Distanca e nevojshme|Distance required" : "Distanca e uljes|Landing distance", ft(r.dist), r.ok ? "ok" : "bad")}${to ? "" : this.kv("Me faktor sigurie|Factored", ft(r.fact), o.rwy && r.fact > o.rwy ? "amb" : "")}</div><div class="btns">${this.btn("wx:" + k, "Read from aircraft")}${this.btn("perfofp:" + k, "Read from flight plan")}${to ? this.btn("fmc:2", "Send to FMC", "main") : ""}</div><div class="sub">${this.T("Vlerësim për simulator, jo tabela Boeing.|Simulator estimate, not Boeing data.")}</div>`;
    }
    p_chk() {
        const c = CHECKS[this.s.chk] || CHECKS[0], it = c[1].map((x, i) => { const d = x[2] ? x[2]() : !!this.s.ticks[this.s.chk + "." + i]; return [d, `<div class="chk ${d ? "done" : ""}" ${x[2] ? "" : `data-a="tick:${this.s.chk}:${i}"`}><div class="t">${d ? "✓" : ""}</div><div class="q">${this.T(x[0])}</div><div class="r">${x[1]}</div></div>`]; }), all = it.every(x => x[0]);
        return `<h1>${this.T("Listat e kontrollit|Checklists")}</h1>${`<div class="btns">${CHECKS.map((x, i) => this.btn("set:chk:" + i, x[0], "sm" + (i === this.s.chk ? " on" : ""))).join("")}</div>`}<div class="box" style="margin:16px 0">${it.map(x => x[1]).join("")}<div class="line"><div class="${all ? "ok" : "sub"}">${this.T(all ? "Lista u përfundua|Checklist complete" : "Pikat me sensor plotësohen vetë; të tjerat preki.|Sensed items complete themselves; tap the others.")}</div>${this.btn("reset", "Fillo nga e para|Reset", "sm")}</div></div>`;
    }
    p_sys() {
        const s = this.s.sys, g = (k, cols) => `<div class="box" style="margin:0 0 16px"><div class="btns">${SW[k].map((x, i) => this.btn(`sw:${k}:${i}`, x[0], x[1]() ? "on" : "")).join("")}</div></div>`; let b = "";
        if (s === "eng") b = `<div class="row">${[1, 2, 3, 4].map(n => `<div class="box"><h2>${this.T("Motori|Engine")} ${n}</h2><div class="big">${gv("TURB ENG N1:" + n, "percent").toFixed(1)}</div><div class="sub">N1 %</div>${this.kv("N2", gv("TURB ENG N2:" + n, "percent").toFixed(1))}${this.kv("EGT", Math.round(gv("ENG EXHAUST GAS TEMPERATURE:" + n, "celsius")) + " °C")}${this.kv("FF", this.W(gv("TURB ENG FUEL FLOW PPH:" + n, "pounds per hour")))}${this.kv("Vaji|Oil", Math.round(gv("ENG OIL PRESSURE:" + n, "psi")) + " psi")}</div>`).join("")}</div>`;
        else if (s === "elec") b = `<div class="row"><div class="box"><h2>APU</h2>${this.kv("RPM", Math.round(gv("APU PCT RPM", "percent")) + " %")}${this.kv("Tensioni|Voltage", gv("ELECTRICAL MAIN BUS VOLTAGE:6", "volts").toFixed(1) + " V")}</div><div class="box"><div class="btns">${this.btn("apu:1", "Ndiz APU|Start APU", "main")}${this.btn("apu:0", "Fik APU|Stop APU")}</div></div></div>` + g("elec");
        else if (s === "fuel") b = `<div class="box" style="margin:0 0 16px">${TANKS.map(t => { const q = gv("FUELSYSTEM TANK QUANTITY:" + t[1], "gallons"); return `<div class="line" style="height:42px"><div class="n" style="width:130px">${t[0]}</div><div class="bar" style="height:22px"><div style="width:${cl(q / t[2] * 100, 0, 100)}%"></div></div><div style="width:140px;text-align:right">${this.W(q * this.ppg())}</div></div>`; }).join("")}</div>` + g("fuel");
        else if (s === "hyd") b = `<div class="row">${[1, 2, 3, 4].map(n => `<div class="box"><h2>${this.T("Sistemi|System")} ${n}</h2>${this.kv("Presioni|Pressure", Math.round(gv("HYDRAULIC PRESSURE:" + n, "psi")) + " psi", gv("HYDRAULIC PRESSURE:" + n, "psi") > 2000 ? "ok" : "amb")}</div>`).join("")}</div>` + g("hyd");
        else b = g(s);
        return `<h1>${this.T("Sistemet|Systems")}</h1>${this.seg("set:sys", [["eng", "Motorët|Engines"], ["elec", "Rryma|Electrical"], ["fuel", "Karburanti|Fuel"], ["hyd", "Hidraulika|Hydraulics"], ["air", "Ajri dhe akulli|Air and ice"], ["light", "Dritat|Lights"]], s)}<div style="height:16px"></div>${b}`;
    }
    p_state() {
        const N = { cold: ["I ftohtë dhe i errët|Cold and dark", "Gjithçka e fikur, freni i vënë.|Everything off, brake set."], gpu: ["Turnaround me GPU|Turnaround, ground power", "Karroca GPU, rryma nga jashtë, IRS, dritat e kabinës.|Calls the GPU, external power, IRS, cabin lights."], power: ["Me rrymë nga APU|APU power", "Bateria, APU, IRS dhe dritat Nav.|Battery, APU, IRS and nav lights."], ready: ["Gati për ndezje|Ready to start", "Edhe pompat, hidraulika, ajri dhe Beacon.|Adds pumps, hydraulics, bleed air and beacon."], run: ["Motorët ndezur|Engines running", "Ndez 4, 3, 2, 1 me radhë, pastaj fik APU-në.|Starts 4, 3, 2, 1 in turn, then stops the APU."], taxi: ["Gati për taksim|Before taxi", "Flaps 10, RTO, FD, A/T dhe dritat e taksimit.|Flaps 10, RTO, flight directors, A/T and taxi lights."], to: ["Gati për ngritje|Before takeoff", "Edhe strobe, landing, TA/RA dhe rripat.|Adds strobes, landing lights, TA/RA and seat belts."], shut: ["Pas mbërritjes|After arrival", "GPU ose APU, motorët fik, gjithçka e pastër.|GPU or APU power, engines off, aircraft cleaned up."] }, act = this.q.length || this.cur;
        return `<h1>${this.T("Gjendjet e avionit|Aircraft states")}</h1>${Object.keys(N).map(k => `<div class="box" style="margin:0 0 8px;padding:6px 20px"><div class="line" style="height:60px"><div><div>${this.T(N[k][0])}</div><div class="sub">${this.T(N[k][1])}</div></div>${this.btn("state:" + k, act && this.qk === k ? "Po punon…|Working…" : "Vendos|Set", act && this.qk === k ? "on" : "main")}</div></div>`).join("")}${act ? `<div class="box" style="margin:0"><div class="line"><div>${this.T("Hapi|Step")} ${this.qn - this.q.length} / ${this.qn}</div>${this.btn("qstop", "Ndalo|Stop", "warn sm")}</div></div>` : `<div class="sub">${this.T("Përdor çelësat e vërtetë, ndaj ndezja e motorëve zgjat disa minuta.|Uses the real switches, so starting the engines takes a few minutes.")}</div>`}`;
    }
    p_fail() {
        return `<h1>${this.T("Defektet|Failures")}</h1><div class="row"><div class="box"><h2>${this.T("Kur ndodh|When")}</h2>${this.seg("set:fdelay", [[0, "Menjëherë|Now"], [1, "1 min"], [5, "5 min"], [15, "15 min"], [-1, "Rastësisht, deri 30 min|Random, within 30 min"]], this.s.fdelay)}</div><div class="box"><h2>${this.T("Sistemi|System")}</h2>${this.seg("set:fp", [[0, "Avioni|Aircraft"], [1, "Avionika|Avionics"], [2, "Zjarr, ajër|Fire, air"], [3, "Hidraulikë|Hydraulics"], [4, "Motorë|Engines"], [5, "Akull|Ice"]], this.s.fp)}</div></div><div class="box" style="margin:0 0 16px"><div class="btns dend">${FAILS.map((f, i) => { if ((f[2] || +(i >= 20)) !== this.s.fp) return ""; const p = this.pend.find(x => x.i === String(i)); return this.btn("fail:" + i, this.T(f[0]) + (p && this.s.fdelay >= 0 ? " " + Math.max(0, Math.ceil((p.t - Date.now()) / 60000)) + "′" : p ? " …" : ""), (this.act(i) ? "warn" : p ? "on" : "") + '" style="width:290px'); }).join("")}</div></div><div class="sub">${this.T("Preke përsëri një defekt aktiv për ta hequr.|Tap an active failure again to clear it.")}${LV("B744_SMOKE") > 0 ? " " + this.T("Tymi në kabinë|Cockpit smoke") + ": " + Math.round(LV("B744_SMOKE") * 100) + " %" : ""}</div>`;
    }
    // Prova e kabinës (B744_PROVA.js)
    a_prova(x) { const p = this.pv = this.pv || new B744Prova(); if (x === "stop") return p.ndal(); if (p.on) return; if (x === "T" && (!this.ground() || !gb("BRAKE PARKING POSITION"))) return this.toast("Vetëm në tokë, me frenin e parkimit|On the ground with the parking brake set"); if (x === "A" && (this.ground() || !gb("AUTOPILOT MASTER"))) return this.toast("Vetëm në lundrim, me autopilotin ndezur|In cruise with the autopilot on"); p.nis(x); }
    a_pvf(d) { this.pvi = Math.max(0, (this.pvi || 0) + Number(d)); }
    p_test() {
        const p = this.pv = this.pv || new B744Prova(), T = KLIK.filter(k => p.r[k[0]]), bad = T.filter(k => p.r[k[0]] === 2), nf = Math.max(1, Math.ceil(bad.length / 12)); this.pvi = Math.min(this.pvi || 0, nf - 1);
        return `<h1>${this.T("Prova e kabinës|Cockpit self-test")}</h1><div class="box" style="margin:0 0 16px"><div class="sub">${this.T("Lëviz vetë çdo buton e çelës dhe shikon nëse simulatori përgjigjet. Bëje para se të fusësh planin.|Works every button and switch and checks that the simulator responds. Run it before entering a route.")}</div><div class="btns" style="margin-top:12px">${p.on ? this.btn("prova:stop", "Ndalo|Stop", "warn") : this.btn("prova:T", "Nis në tokë|Start on ground", "main") + this.btn("prova:A", "Nis autopilotin në ajër|Start autopilot in flight")}</div></div><div class="row"><div class="box">${this.kv("Të provuar|Tested", T.length + " / " + KLIK.filter(k => k[4] !== "D").length)}${this.kv("Punojnë|Working", T.length - bad.length)}${this.kv("Nuk u përgjigjën|No response", bad.length, bad.length ? "bad" : "")}</div><div class="box">${this.kv("Tani|Now", p.on ? esc(p.l[p.i][2]).slice(0, 26) : "-")}${this.kv("Me dorë|By hand", KLIK.filter(k => k[4] === "D").length)}</div></div>` + (bad.length ? `<div class="box" style="margin:0">${bad.slice(this.pvi * 12, this.pvi * 12 + 12).reduce((h, k, i, L) => i % 2 ? h : h + `<div class="sub" style="display:flex;height:30px"><div style="flex:1">${k[0]} ${esc(k[2]).slice(0, 36)}</div><div style="flex:1">${L[i + 1] ? L[i + 1][0] + " " + esc(L[i + 1][2]).slice(0, 36) : ""}</div></div>`, "")}${nf > 1 ? `<div class="btns">${this.btn("pvf:-1", "‹", "sm")}${this.btn("pvf:1", (this.pvi + 1) + " / " + nf + " ›", "sm")}</div>` : ""}</div>` : "");
    }
    a_cab(v) { SL("B744_CAB", Number(v)); }
    a_yoke() { SL("B744_YOKE_HIDE", LV("B744_YOKE_HIDE") ? 0 : 1); }
    draw() {
        const z = (() => { try { return SimVar.GetGlobalVarValue("ZULU TIME", "seconds"); } catch (e) { return 0; } })(), n = this.pad; let h;
        if (this.sleep) h = `<div class="off"></div>`;
        else h = `<div class="top"><div><b>${p2(z / 3600 % 24)}:${p2(z / 60 % 60)}</b> UTC</div><div>${this.ofp ? esc((this.ofp.general || {}).icao_airline) + esc((this.ofp.general || {}).flight_number) + "&nbsp; " + esc(this.ofp.origin.icao_code) + " → " + esc(this.ofp.destination.icao_code) : "747-400" + (FRT ? "F" : "")}</div><div>${this.ground() ? "On ground" : Math.round(gv("PLANE ALTITUDE", "feet")).toLocaleString("en-US") + " ft, " + Math.round(gv("GROUND VELOCITY", "knots")) + " kt"}</div></div><div class="dock">${EFB_DOCK.map(p => `<div class="nav ${p[0] === this.s.page ? "on" : ""}" data-a="go:${p[0]}">${efbIco(p[0], 30)}<span>${p[1]}</span></div>`).join("")}<div class="nav" data-a="sleep">${efbIco("sleep", 30)}<span>Screen off</span></div></div><div class="page">${(this["p_" + this.s.page] || this.p_home).call(this)}</div>` + (n ? `<div class="modal"><div class="pad"><div>${esc(n.label)}</div><div class="f">${esc(n.v) || "&nbsp;"}</div><div class="btns ${n.abc ? "abc" : ""}">${(n.abc ? "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789".split("") : ["1", "2", "3", "4", "5", "6", "7", "8", "9", "neg", "0", "."]).map(c => this.btn("key:" + c, c === "neg" ? "±" : c)).join("")}${this.btn("key:x", "Mbyll|Cancel")}${this.btn("key:del", "Fshi|Delete")}${this.btn("key:ok", "OK", "main")}</div></div></div>` : "") + (this.msg ? `<div class="toast">${esc(this.msg)}</div>` : "") + (this.s.dim ? `<div class="dim" style="opacity:${this.s.dim}"></div>` : "");
        if (h !== this.last) { this.last = h; this.root.innerHTML = h; }
    }
    // Simulatori thërret Update() në çdo kuadër; onUpdate() nuk ekziston te BaseInstrument. Gabimi shkon te L:B744_ERR_EFB që ta lexojë kutia.py.
    Update() {
        super.Update();
        try { this.onUpdate(); } catch (e) { if (!this.gabim) { this.gabim = 1; SimVar.SetSimVarValue("L:B744_ERR_EFB", "number", 1); console.error("B744_EFB", e, e.stack); } }
    }
    onUpdate() {
        if (super.onUpdate) super.onUpdate();
        const now = Date.now(); if (!this.root) return; this.prekje(now); if (now - this.t < 250) return; this.t = now;
        if (this.lloji()) { this.ngarko(); this.draw(); }
        if (this.msg && now > this.msgT) this.msg = "";
        if (this.job && !this.ground()) {
            this.job = null;
            this.toast("Ngarkimi u ndal pas shkëputjes nga toka|Loading stopped after liftoff");
        }
        if (this.job) { const j = this.job, p = j.dur ? cl((now - j.t0) / j.dur, 0, 1) : 1; j.g.forEach(g => sv(g[0], g[2], g[3] + (g[1] - g[3]) * p)); if (p >= 1) this.job = null; }
        if (this.cur) { const c = this.cur, el = (now - c.t) / 1000, ok = c.s[1] ? c.s[1]() && el > 1 : el >= c.s[2]; if (ok) this.cur = null; else if (c.s[1] && el > c.s[2]) { this.q = []; this.cur = null; this.toast("U ndal: një hap nuk u krye në kohë|Stopped: a step did not complete in time"); } }
        if (!this.cur && this.q.length) { const s = this.q.shift(); s[0](); this.cur = { s, t: now }; if (!this.q.length && !s[1]) this.toast("Gati|Sequence complete"); }
        if (this.pv) this.pv.tick(); this.tikApps(now);
        this.pend = this.pend.filter(p => { if (now < p.t) return true; this.fire(p.i); return false; });
        this.draw();
    }
}
Object.assign(B744_EFB.prototype, EFB_APPS);
registerInstrument("b744-efb", B744_EFB);
