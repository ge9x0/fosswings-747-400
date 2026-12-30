// FOSS Wings 747-400: truri i sistemeve. Pragjet janë fakte teknike nga manuale publike; kodi dhe tekstet janë tonat.
// b744Read = lexon simulatorin, b744Msgs = mesazhet EICAS, b744Ctl = veprimet automatike. Të tria provohen jashtë simulatorit.
const SY_LBGAL = 6.7, N4 = [1, 2, 3, 4], KG = 0.45359237;
const syv = (n, u) => { try { const v = SimVar.GetSimVarValue(n, u || "number"); return Number(v) || 0; } catch (e) { return 0; } };
const syb = n => syv(n, "Bool") !== 0, syl = n => syv("L:" + n);
const sys = (n, u, v) => { try { SimVar.SetSimVarValue(n, u, v); } catch (e) { /* simvar i panjohur */ } };
// Defektet e sistemeve (L:B744_FX_<kodi>), nga tableti. Kodet me numër janë për motorin ose sistemin 1-4.
const SYFX = ["APU", "CGF", "CGA", "WW", "LAV", "DLL", "DLR", "SSB", "FD", "ST", "RR1", "RR2", "SA", "AS", "TP", "GP", "PC", "PF", "AL", "AR", "TL", "TR", "WL", "WR", "OX"].concat(...["BO", "ED", "HO", "HL", "NV", "RV", "SV", "FF", "DT"].map(k => [1, 2, 3, 4].map(n => k + n)));
const SYPAGE = ["", "ENG", "STAT", "ELEC", "FUEL", "ECS", "HYD", "DRS", "GEAR"];
// pompat: 1-2 qendra, 3-4 M1, 5-6 M2, 7-8 O/J 2, 9-10 M3, 11-12 O/J 3, 13-14 M4, 15-16 bishti, 17 APU
const SYPUMP = { 1: "OVD CTR L", 2: "OVD CTR R", 3: "PUMP 1 FWD", 4: "PUMP 1 AFT", 5: "PUMP 2 FWD", 6: "PUMP 2 AFT", 7: "OVRD 2 FWD", 8: "OVRD 2 AFT", 9: "PUMP 3 FWD", 10: "PUMP 3 AFT", 11: "OVRD 3 FWD", 12: "OVRD 3 AFT", 13: "PUMP 4 FWD", 14: "PUMP 4 AFT" };

function b744Read() {
    const a = (f, l) => (l || N4).map(f), P17 = [...Array(17)].map((_, i) => i + 1), P12 = P17.slice(0, 12);
    const s = {
        t: syv("ABSOLUTE TIME", "seconds"), gnd: syb("SIM ON GROUND"), ra: syv("RADIO HEIGHT", "feet"), ias: syv("AIRSPEED INDICATED", "knots"), gs: syv("GROUND VELOCITY", "knots"), pitch: -syv("PLANE PITCH DEGREES", "degrees"),
        alt: syv("INDICATED ALTITUDE", "feet"), vs: syv("VERTICAL SPEED", "feet per minute"), tat: syv("TOTAL AIR TEMPERATURE", "celsius"), oat: syv("AMBIENT TEMPERATURE", "celsius"), gw: syv("TOTAL WEIGHT", "pounds"), cloud: syb("AMBIENT IN CLOUD"), ovs: syb("OVERSPEED WARNING"),
        n1: a(n => syv("TURB ENG N1:" + n, "percent")), n2: a(n => syv("TURB ENG N2:" + n, "percent")), egt: a(n => syv("ENG EXHAUST GAS TEMPERATURE:" + n, "celsius")), ff: a(n => syv("TURB ENG FUEL FLOW PPH:" + n, "pounds per hour")),
        ref: a(n => syl("WT_FADEC_REF_N1_" + n)), n1a: a(n => syl("WT_FADEC_N1_AMBER_" + n)), tm: syl("B744_TMODE"), tas: syl("B744_TASM"), vnv: syl("XMLVAR_VNAVButtonValue") !== 0,
        cmd: a(n => syv("TURB ENG THROTTLE COMMANDED N1:" + n, "percent")), tla: a(n => syv("GENERAL ENG THROTTLE LEVER POSITION:" + n, "percent")), rev: a(n => syv("TURB ENG REVERSE NOZZLE PERCENT:" + n, "percent")), comb: a(n => syb("GENERAL ENG COMBUSTION:" + n)),
        run: a(n => syb("FUELSYSTEM VALVE SWITCH:" + (n + 4))), start: a(n => syb("GENERAL ENG STARTER ACTIVE:" + n)), oilp: a(n => syv("GENERAL ENG OIL PRESSURE:" + n, "psi")), oilt: a(n => syv("GENERAL ENG OIL TEMPERATURE:" + n, "celsius")), oilq: a(n => syv("ENG OIL QUANTITY:" + n, "percent")), vib: a(n => syv("ENG VIBRATION:" + n)), fire: a(n => syb("ENG ON FIRE:" + n)),
        q: a(i => syv("FUELSYSTEM TANK QUANTITY:" + i, "gallons") * SY_LBGAL, [1, 2, 3, 4, 5, 6, 7, 8]), ps: a(i => syb("FUELSYSTEM PUMP SWITCH:" + i), P17), pa: a(i => syb("FUELSYSTEM PUMP ACTIVE:" + i), P17), vsw: a(i => syb("FUELSYSTEM VALVE SWITCH:" + i), P12), vo: a(i => syv("FUELSYSTEM VALVE OPEN:" + i, "percent over 100"), P12), fp: a(n => syv("FUELSYSTEM ENGINE PRESSURE:" + n, "psi")),
        hp: a(n => syv("HYDRAULIC PRESSURE:" + n, "psi")), hsw: a(n => syb("HYDRAULIC SWITCH:" + n)), dem: a(n => syl("XMLVAR_HYDRAULICS_DEMAND_" + n)), hq: a(n => Math.max(0, syv("HYDRAULIC RESERVOIR PERCENT:" + n, "percent over 100") - syl("B744_HLK_" + n))), hlk: a(n => syl("B744_HLK_" + n)), hc: a(n => syb("CIRCUIT SWITCH ON:" + (56 + n))),
        gen: a(n => syb("GENERAL ENG GENERATOR ACTIVE:" + n)), gsw: a(n => syb("GENERAL ENG MASTER ALTERNATOR:" + n)), load: a(n => syv("ELECTRICAL GENALT LOAD:" + n, "percent")), btb: a(n => syl("XMLVAR_Bus" + n + "ToMain_Connected") !== 0), apu: syv("APU PCT RPM", "percent"), ag: [1, 2].map(n => syb("APU GENERATOR ACTIVE:" + n)), ext: [1, 2].map(n => syb("EXTERNAL POWER ON:" + n)), exa: [1, 2].map(n => syb("EXTERNAL POWER AVAILABLE:" + n)),
        bat: syb("ELECTRICAL MASTER BATTERY:1"), bv: [1, 2].map(n => syv("ELECTRICAL BATTERY VOLTAGE:" + n, "volts")), bl: [1, 2].map(n => syv("ELECTRICAL BATTERY LOAD:" + n, "amperes")), stby: syl("XMLVAR_StandbyPower_Selector"), util: [11, 12].map(i => syl("B744_button_switch_position_" + i) !== 0),
        iso: [75, 76].map(i => syl("B744_button_switch_position_" + i) !== 0),
        ofv: [1, 2].map(n => syl("B744_OFV_" + n)),
        bleed: a(n => syb("BLEED AIR ENGINE:" + n)), apub: syb("BLEED AIR APU"), pack: a(n => syl("B744_air_pack_ctrl_sel_dial_pos_" + (n - 1)) !== 0, [1, 2, 3]), nai: a(n => syb("ENG ANTI ICE:" + n)), wai: syb("STRUCTURAL DEICE SWITCH"), wh: [1, 2].map(n => syl("XMLVAR_DeiceWindshield:" + n) !== 0),
        cab: syv("PRESSURIZATION CABIN ALTITUDE", "feet"), crate: syv("PRESSURIZATION CABIN ALTITUDE RATE", "feet per minute"), dp: syv("PRESSURIZATION PRESSURE DIFFERENTIAL", "psi"), ldgman: syl("B744_LDG_MAN") !== 0, ldg: syl("B744_LDG_MAN") ? syl("B744_LDG_FT") : syv("L:WT_PRESS_LDG_ALT", "feet"), ofm: [34, 35].map(i => syl("B744_button_switch_position_" + i) !== 0), ofs: syl("B744_toggle_switch_position_22"), dump: syb("PRESSURIZATION DUMP SWITCH"), hif: syl("B744_button_switch_position_41") !== 0,
        gh: syb("GEAR HANDLE POSITION"), gp: ["CENTER", "LEFT", "RIGHT"].map(x => syv("GEAR " + x + " POSITION", "percent over 100")), alg: syl("B744_ALTN_GEAR_1") + syl("B744_ALTN_GEAR_2") > 0, fi: syv("FLAPS HANDLE INDEX"), fl: syv("TRAILING EDGE FLAPS LEFT PERCENT", "percent over 100"), fr: syv("TRAILING EDGE FLAPS RIGHT PERCENT", "percent over 100"), sb: syv("SPOILERS HANDLE POSITION", "percent over 100"), sba: syb("SPOILERS ARMED"), pb: syb("BRAKE PARKING POSITION"), ab: syv("AUTO BRAKE SWITCH CB"), abd: syl("B744_AB_DIS") !== 0, ftest: syl("B744_fire_fire_ovht_button_pos") !== 0, stu: Math.max(0, Math.min(15, (syv("ELEVATOR TRIM POSITION", "degrees") + 9.5454) / 24.5454 * 15)), gb: [syl("B744_TRIM_LO"), syl("B744_TRIM_HI")],
        clk: syv("SIMULATION TIME", "seconds"), trim: syl("B744_button_switch_position_37") !== 0, cht: syl("B744_button_switch_position_40") !== 0, cgo: [84, 85].map(i => syl("B744_button_switch_position_" + i) !== 0), cgd: syl("B744_button_switch_position_86") !== 0, cgx: syl("B744_CGO_D") !== 0, ddb: a(n => syl("B744_button_switch_position_" + (25 + n)) !== 0), drv: a(n => syl("B744_DRV_" + n) !== 0), altf: syl("B744_ALTN_FLAPS") !== 0, afs: syl("B744_flt_ctrls_alt_flaps_sel_dial_pos"), tk: ["flt_deck", "pass", "cargo"].map(k => Math.max(0, Math.min(1, syl("B744_air_" + k + "_temp_ctrl_rheostat")))),
        igs: a(n => syv("TURB ENG IGNITION SWITCH EX1:" + n, "enum")),
        bt: ["LEFT", "RIGHT"].map(x => syv("BRAKE " + x + " POSITION", "percent over 100")), rud: syv("RUDDER POSITION", "position"), ail: syv("AILERON POSITION", "position"), elv: syv("ELEVATOR POSITION", "position"), sp: [syv("SPOILERS LEFT POSITION", "percent over 100"), syv("SPOILERS RIGHT POSITION", "percent over 100")],
        dr: a(i => syv("INTERACTIVE POINT OPEN:" + i, "percent over 100"), [0, 1, 2, 3, 4, 7, 8, 9, 10, 11, 12, 13, 14]), frt: syv("PAYLOAD STATION COUNT") === 11, ap: syb("AUTOPILOT MASTER"), at: syl("AS01B_AUTO_THROTTLE_ARM_STATE") !== 0, yd: [1, 2].map(n => syl("WT_748_Yaw_Damper:" + n) !== 0), v1: syl("AIRLINER_V1_SPEED"), belt: syb("CABIN SEATBELTS ALERT SWITCH"), smoke: syb("CABIN NO SMOKING ALERT SWITCH"),
        jsel: syl("B744_fuel_fuel_jettison_sel_dial_pos"), jn: [46, 47].map(i => syl("B744_button_switch_position_" + i) !== 0), jrem: syl("B744_fuel_fuel_to_remain_rheostat") * 1000 / KG, xoff: [2, 3].map(n => syl("B744_XF_OFF_" + n) !== 0), ign: syl("B744_button_switch_position_44") !== 0, farm: a(n => syl("B744_FIRE_ARM_" + n) !== 0), fdis: a(n => syl("B744_FIRE_DIS_" + n) !== 0), gearinh: syl("B744_button_switch_position_5") !== 0,
        fx: SYFX.reduce((o, k) => (syl("B744_FX_" + k) !== 0 && (o[k] = true), o), {}), xm: syl("XMLVAR_Transponder_Mode"), strb: syb("LIGHT STROBE"), eec: a(n => syl("B744_button_switch_position_" + (6 + n)) !== 0), aoa: [syv("INCIDENCE ALPHA", "degrees"), syv("STALL ALPHA", "degrees")],
        ias2: syv("AIRSPEED INDICATED:2", "knots"), alt2: syv("INDICATED ALTITUDE:2", "feet"), ias1: syv("AIRSPEED INDICATED:1", "knots"), alt1: syv("INDICATED ALTITUDE:1", "feet"), bar: [1, 2].map(n => syv("KOHLSMAN SETTING MB:" + n, "millibars")), mcp: syv("AUTOPILOT ALTITUDE LOCK VAR:3", "feet"), gsc: syb("AUTOPILOT GLIDESLOPE ACTIVE"), btm: ["L", "R"].map(x => syl("B744_BTMP_" + x)), fmsg: [1, 2, 3].some(n => syl("B744_FMC_MSG_" + n) !== 0), ira: [1, 2, 3].map(n => syl("B744_IRA_" + n) !== 0),
        // defektet nga tableti dhe zgjedhësit e burimeve (pozicionet sipas etiketave të panelit)
        f: { pk: [1, 2, 3].map(n => syl("B744_FPK_" + n) !== 0), zn: syl("B744_FZN") !== 0, ec: syl("B744_FEC") !== 0, fcc: [1, 2, 3].map(n => syl("B744_FFCC_" + n) !== 0), fmc: [1, 2].map(n => syl("B744_FFMC_" + n) !== 0), eiu: [1, 2, 3].map(n => syl("B744_FEIU_" + n) !== 0), xp: [1, 2].map(n => syl("B744_FXP_" + n) !== 0), ca: [1, 2].map(n => syl("B744_FCA_" + n) !== 0), adc: [1, 3].map(n => syl("B744_FADC_" + n) !== 0), irs: [1, 2, 3].map(n => syl("B744_FIRS_" + n) !== 0) },
        src: Object.assign(...["flt_dir", "nav", "irs", "air_data"].map(k => ({ [k]: ["capt", "fo"].map(p => syl(`B744_flt_inst_${k}_src_${p}_sel_dial_pos`)) })), { eiu: ["capt", "fo", "ctr_pnl"].map(p => syl(`B744_flt_inst_eiu_src_${p}_sel_dial_pos`)), xp: syl("B744_flt_mgmt_transponder_sel_dial_pos") }),
        sti: syl("B744_electrical_stby_ignit_sel_dial_pos"), aig: syl("B744_electrical_auto_ignit_sel_dial_pos"), eqc: syl("B744_air_equip_cooling_sel_dial_pos"), cas: syl("B744_air_cabin_alt_auto_sel_dial_pos"), auto: syl("B744_button_switch_position_45") !== 0, smh: syl("B744_fire_snoke_evac_handle"), smk: syl("B744_SMOKE"), rec: [syl("B744_button_switch_position_38") !== 0, syl("WT_748_RECIRC_LWR") !== 0], prst: syl("B744_button_switch_position_42") !== 0, zrst: syl("B744_button_switch_position_36") !== 0, ovrT: syl("B744_button_switch_position_6") !== 0
    };
    return b744Bus(s);
}
// EIU që ushqen ekranet: k = 0 kapiteni, 1 F/O, 2 EICAS. AUTO zgjedh të parin që punon (AOM f.283); -1 = asnjë, ekrani bosh.
// CABIN ALT AUTO: 0 NORM (ndërrohet në çdo fluturim), 1 A, 2 B; tjetri merr punën kur i pari ka defekt. -1: asnjë, valvulat ngrijnë derisa t'i lëvizë piloti me MAN.
let kabF = 0; function b744Kab(s) { const d = (s.f || SYFZ).ca || [], p = s.cas === 1 ? 0 : s.cas === 2 ? 1 : kabF; return !d[p] ? p : !d[1 - p] ? 1 - p : -1; }
const SYFZ = { pk: [], fcc: [], fmc: [], eiu: [], xp: [], adc: [], irs: [] };
function b744Eiu(f, pos, k) { const n = (k === 1 ? [0, 1, -1, 2] : [0, -1, 1, 2])[pos], l = n >= 0 ? [n] : k === 1 ? [2, 1, 0] : [0, 1, 2], r = l.find(i => !f[i]); return r === undefined ? -1 : r; }
// Zbarat: IDG -> AC bus -> BTB -> zbara sinkrone. Kapiteni AC3 pastaj AC1; F/O AC2 pastaj AC1; standby AC3, AC1, bateria.
function b744Bus(s) {
    // AOM: FWD/AFT CARGO FIRE në ARMED ndal dy pako dhe ngrohjen e mallrave
    s.cga = !!s.cgo && s.cgo.some(Boolean); if (s.cga) s.pack = [s.pack[0], false, false];
    s.psel = s.pack; const F = s.f || SYFZ; s.pack = s.pack.map((x, i) => x && !F.pk[i]); s.ovrd = s.eqc === 2 || s.cga;   // CARGO FIRE ARMED e çon ftohjen në OVRD (AOM f.246)
    const X = s.fx = s.fx || {}; s.naic = s.nai; s.nai = s.nai.map((x, i) => x && !X["NV" + (i + 1)]);
    // SSB i hapur ndan busin sinkron: majtas 1-2 (APU/EXT 1), djathtas 3-4 (APU/EXT 2)
    const ti = k => s.ag[k] || s.ext[k] || [2 * k, 2 * k + 1].some(i => s.gen[i] && s.btb[i]), tl = ti(0), tr = ti(1), T2 = X.SSB ? [tl, tr] : [tl || tr, tl || tr]; s.tie = tl || tr;
    s.ac = N4.map((_, i) => s.gen[i] || (s.btb[i] && T2[i >> 1])); s.acany = s.ac.some(Boolean); s.dc = s.ac.map((x, i) => x || (s.btb[i] && s.ac.some((y, k) => y && s.btb[k])));
    // Tre seksionet e kolektorit. Presionet mbeten përafrime për simulim.
    s.isolation = s.iso.map(x => x && s.acany);
    s.engineAir = s.bleed.map((x, i) => x && s.n2[i] > 50 && !s.farm[i] && !X["BO" + (i + 1)]);
    s.apuAir = s.apub && s.apu > 95;
    const psi = s.engineAir.map((x, i) => x ? 28 + (s.n2[i] - 60) * .12 : 0);
    const left = Math.max(psi[0], psi[1]), right = Math.max(psi[2], psi[3]);
    const center = Math.max(s.apuAir ? 38 : 0, s.isolation[0] ? left : 0, s.isolation[1] ? right : 0);
    s.duct = [s.isolation[0] ? center : left, center, s.isolation[1] ? center : right];
    if (X.DLL) s.duct[0] *= .4; if (X.DLR) s.duct[2] *= .4;   // rrjedhja: presioni bie derisa krahu të izolohet
    s.capt = s.ac[2] || s.ac[0]; s.fo = s.ac[1] || s.ac[0]; const hot = [0, 1].map(i => s.bat && s.bv[i] > 21.5);
    s.msb = s.stby !== 0 && (s.ac[2] || s.ac[0] || hot[0]); s.asb = s.stby !== 0 && (s.capt || hot[1]);
    s.disch = s.bat && !s.ac[2] && !s.ac[0]; s.tot = s.q.reduce((a, b) => a + b, 0); s.toeng = s.q[2] <= s.q[1] + 50 || s.q[3] <= s.q[4] + 50; return s;
}
// Temperaturat e zonave. Kufijtë nga AOM f. 113-114: kabina 18-29 °C, mallrat e pasme 4-27 °C; ALTN/pa rregullim 24 °C.
// Shpejtësia e ndryshimit (minutat) është vlerësim yni. FWD nuk ka selektor: ndjek ajrin e kabinës, pak më ftohtë.
const b744Zonat = (s, z) => {
    const [fd, pa, ca] = s.tk, ajer = s.pack.some((x, i) => x && s.duct[i] > 10), kab = 18 + 11 * pa, T = [18 + 11 * fd, kab, kab, kab, kab, kab, kab, kab - 6, 4 + 23 * ca], jashte = s.gnd ? s.oat : Math.max(s.oat, 0);
    if (s.trim === false || (s.f && s.f.zn)) T.fill(24, 0, 7), T[7] = 18;   // TRIM AIR OFF: pakot në regjim rezervë, mesatarja 24 °C (AOM f.113-114)
    if (s.cht === false || s.cga) T[8] = 8;   // pa ngrohje: vlerësim yni
    if (!z || !z.t || s.clk < z.clk || s.clk - z.clk > 600) return { clk: s.clk, t: ajer ? T.slice() : T.map(() => jashte), master: kab };
    const dt = s.clk - z.clk; if (dt <= 0) return Object.assign(z, { master: kab });
    const k = 1 - Math.exp(-dt / (ajer ? (s.hif ? 240 : 420) * (1 + .25 * (s.rec || []).filter(x => !x).length) : 3600)); return { clk: s.clk, t: z.t.map((v, i) => v + ((ajer ? T[i] : jashte) - v) * k), master: kab };
};
const b744Mem = () => ({ lat: {}, tm: {}, cd: {}, toa: false, inh: false, inhT: 0, cinh: false, cruT: 0, retT: 0, airT: 0 });

function b744Msgs(s, m, dt) {
    const W = [], C = [], A = [], M = [], w = (c, t) => c && W.push(t), c = (k, t) => k && C.push(t), a = (k, t) => k && A.push(t), o = (k, t) => k && M.push(t);
    const hyst = (k, on, off) => (m.lat[k] = m.lat[k] ? !off : on), hold = (k, on, sec) => { m.tm[k] = on ? (m.tm[k] || 0) + dt : 0; return on && m.tm[k] >= sec; };
    const shut = N4.map((_, i) => !s.run[i]), run = s.n2.map((x, i) => x > 50 && s.run[i]), each = f => N4.forEach((n, i) => f(n, i));
    m.airT = s.gnd ? 0 : m.airT + dt; m.cruT = !s.gnd && s.pitch < 5 ? m.cruT + dt : 0; const cru = m.cruT > 600;
    m.retT = !s.gnd && !s.gh ? m.retT + dt : 0;
    // frenimet e alarmeve gjatë ngritjes
    if (s.gnd && !m.inh) m.toa = true;
    if (m.toa && !m.inh && (s.v1 > 0 ? s.ias > s.v1 : s.pitch > 5 && !s.gnd)) { m.inh = true; m.inhT = 0; }
    if (m.inh) { m.inhT += dt; if (m.inhT > 25 || (!s.gnd && s.ra > 400)) { m.inh = false; m.toa = false; } }
    if (!m.cinh && m.pias < 80 && s.ias >= 80 && s.ra < 400) { m.cinh = true; m.rotT = 0; }
    if (m.cinh) { m.rotT = s.pitch > 5 || m.rotT > 0 ? (m.rotT || 0) + dt : 0; if (m.rotT > 20 || (!s.gnd && s.ra > 400) || s.ias < 75) m.cinh = false; } m.pias = s.ias;
    // --- paralajmërime (të kuqe)
    each((n, i) => w(s.fire[i], "FIRE ENG " + n)); w(s.cab > 10000 && s.alt > 10000, "CABIN ALTITUDE"); w(s.ovs, "OVERSPEED");
    const roll = m.toa && s.gnd && !m.inh && s.n1[1] > 70 && s.n1[2] > 70 && s.tla[1] > 50 && s.tla[2] > 50 && s.rev[1] < 1 && s.rev[2] < 1 && s.run.filter(Boolean).length > 2;
    w(roll && s.fi !== 3 && s.fi !== 4, "CONFIG FLAPS"); w(roll && s.pb, "CONFIG PARK BRK"); w(roll && s.sb > 0.03, "CONFIG SPOILERS"); w(roll && s.gb[1] > s.gb[0] && (s.stu < s.gb[0] || s.stu > s.gb[1]), ">CONFIG STAB");
    w(hold("ft", s.ftest && s.acany, 3), ">FIRE TEST PASS");
    const down = s.gp.every(x => x > 0.99); w(!s.gnd && !down && m.retT > 140 && !s.gearinh && ((s.tla.some(x => x < 3) && s.ra < 800) || s.fi >= 5), "CONFIG GEAR");
    // --- motorët
    each((n, i) => { c(shut[i] && !s.gnd, `ENG ${n} SHUTDOWN`); c(!shut[i] && s.n2[i] < 50 && !s.start[i] && (!s.gnd || m.lat["r" + n]), `ENG ${n} FAIL`); m.lat["r" + n] = run[i] || (m.lat["r" + n] && s.run[i]); c(run[i] && s.oilp[i] < 10, `ENG ${n} OIL PRES`); });
    // --- elektriku
    each((n, i) => { c(!s.ac[i], "ELEC AC BUS " + n); c(s.ac[i] && !s.gen[i] && run[i], "ELEC GEN OFF " + n); a(s.ac[i] && !s.btb[i], "ELEC BUS ISLN " + n); });
    a(s.disch && s.bat, ">BAT DISCH MAIN"); a(!s.capt && s.bat && s.stby !== 0 && s.apu < 5, ">BAT DISCH APU"); a(!s.bat, ">BATTERY OFF"); a(!s.util[0], "ELEC UTIL BUS L"); (s.drv || []).forEach((x, i) => a(x, ">DRIVE DISC " + (i + 1))); a(!s.util[1], "ELEC UTIL BUS R");
    if (s.stby === 0) a(true, ">STBY POWER OFF"); else { a(!s.asb, ">STBY BUS APU"); a(!s.msb, ">STBY BUS MAIN"); }
    // --- hidraulika
    each((n, i) => {
        const low = s.hp[i] < 1200; c(low && !(shut[i] && !s.gnd) && s.acany, "HYD PRESS SYS " + n); a(!low && !shut[i] && (!s.hsw[i] || !run[i]), "HYD PRESS ENG " + n);
        a(!low && (s.dem[i] === 0 || !s.ac[i]), "HYD PRESS DEM " + n); a(s.hq[i] > 0 && s.hq[i] <= 0.34, ">HYD QTY LOW " + n);
    });
    // --- karburanti (lb)
    const [ctr, m1, m2, m3, m4, , , stb] = s.q, main = [m1, m2, m3, m4], pp = { 1: [3, 4], 2: [5, 6], 3: [9, 10], 4: [13, 14] };
    c(main.some(x => x < 2000), "FUEL QTY LOW");
    each((n, i) => { const lp = pp[n].every(p => !s.pa[p - 1]); if (lp && s.vo[i] < 0.5) c(true, "FUEL PRESS ENG " + n); else pp[n].forEach(p => a(!s.pa[p - 1] && s.acany, "FUEL " + SYPUMP[p])); a(Math.abs(s.vo[i] - (s.vsw[i] ? 1 : 0)) > 0.5 && hold("xf" + n, true, 4), "FUEL X FEED " + n); if (Math.abs(s.vo[i] - (s.vsw[i] ? 1 : 0)) <= 0.5) m.tm["xf" + n] = 0; });
    [7, 8, 11, 12].forEach(p => a(s.acany && ((s.ps[p - 1] && !s.pa[p - 1]) || (!s.ps[p - 1] && !s.toeng)), "FUEL " + SYPUMP[p]));
    const cl_ = s.gnd ? 17000 : s.pitch > 5 ? 7000 : 3000;
    [1, 2].forEach(p => { const x = p === 1 ? "L" : "R"; a(s.pa[p - 1] && ctr <= cl_ && ctr > 0, `>FUEL LOW CTR ${x}`); a((s.ps[p - 1] && !s.pa[p - 1] && s.acany) || (!s.ps[p - 1] && (s.gnd ? ctr > 17000 : cru && ctr > 4000)), `FUEL OVD CTR ${x}`); });
    [[15, "L", 2600, 3600], [16, "R", 1300, 2300]].forEach(([p, x, lo, hi]) => {
        const crit = s.pitch > 5 && !s.gnd ? 8000 : lo, on = s.ps[p - 1]; c(hold("st" + p, on && stb <= crit, 30), "FUEL PRES STAB " + x); a(on && stb <= crit, ">FUEL LO STAB " + x); a((on && s.gnd) || (!on && cru && ctr <= 80000 && stb >= hi), ">FUEL PMP STB " + x);
    });
    a(hyst("i14", Math.abs(m1 - m4) > 3000, Math.abs(m1 - m4) < 1000), ">FUEL IMBAL 1-4"); a(hyst("i23", Math.abs(m2 - m3) > 6000, Math.abs(m2 - m3) < 1000), ">FUEL IMBAL 2-3"); a(s.toeng && hyst("iio", Math.abs(m2 + m3 - m1 - m4) > 6000, Math.abs(m2 + m3 - m1 - m4) < 2000), ">FUEL IMBALANCE");
    a(s.toeng && (s.vo[0] > 0.5 || s.vo[3] > 0.5) && main.every(x => x > 100), ">FUEL TANK/ENG"); c(s.jsel > 0 && s.jn.some(Boolean) && s.tot < s.jrem - 500, "FUEL JETT SYS"); a(!s.gnd && s.oat < -65 && s.tat < -37, ">FUEL TEMP LOW");
    // --- akulli
    const ice = s.cloud && s.tat < 10 && !s.gnd; m.iceT = ice ? (m.iceT || 0) + dt : Math.max(0, (m.iceT || 0) - dt / 6);
    each((n, i) => { c(ice && m.iceT > 60 && !s.nai[i] && run[i], ">ICING NAC " + n); }); a(ice && m.iceT > 300 && !s.wai, ">ICING WING"); a(!ice && s.tat > 12 && s.nai.some(Boolean), ">ANTI-ICE NAC"); a(!ice && s.tat > 12 && s.wai, ">ANTI-ICE WING"); [0, 1].forEach(i => a(!s.wh[i] || !s.acany, "HEAT WINDOW " + "LR"[i]));
    // --- ajri, dyert, komandat
    a(!s.yd[0], "YAW DAMPER UPR"); a(!s.yd[1], "YAW DAMPER LWR"); each((n, i) => a(run[i] && !s.bleed[i], `BLD ${n} OFF`)); s.dr.forEach((d, i) => a((!s.frt || i < 7) && d > 0.02, (s.frt ? ["DOOR ENTRY L1", "DOOR SIDE CARGO", "DOOR U/D CREW", "DOOR FWD CARGO", "DOOR AFT CARGO", "DOOR NOSE CARGO", "DOOR BULK CARGO"] : ["DOOR ENTRY L1", "DOOR ENTRY L2", "DOOR ENTRY R1", "DOOR FWD CARGO", "DOOR AFT CARGO", "DOOR ENTRY L3", "DOOR ENTRY L4", "DOOR ENTRY L5", "DOOR ENTRY R2", "DOOR ENTRY R3", "DOOR ENTRY R4", "DOOR ENTRY R5", "DOOR BULK CARGO"])[i]));
    // AOM f.269. Leva e modelit Cockpit_TQ përshkon 50° nga idle deri në fund.
    const aboveIdle = s.tla.filter(x => x >= 10).length;
    c(!s.gnd && !s.sba && s.sb > .05 && s.ra > 15 && (aboveIdle >= 2 || s.fi >= 5 || s.ra < 800), "SPEEDBRAKE EXT");
    c(s.altf || (!s.gnd && Math.abs(s.fl - s.fr) > 0.08), "FLAPS CONTROL");   // AOM: edhe kur ALTN FLAPS është ARM
    // MAN te një valvul = këshillë, te të dyja = kontrolli automatik i kabinës ka dalë
    c(s.ofm[0] && s.ofm[1] || b744Kab(s) < 0, "CABIN ALT AUTO"); s.ofm.forEach((x, i) => a(x && !s.ofm[1 - i], "OUTFLOW VLV " + "LR"[i])); a(s.abd || (s.ab > 1 && s.hp[3] < 1200), "AUTOBRAKES");
    // --- burimet dhe defektet; tekstet nga tabela e mesazheve CAS të paketës X-Plane, zgjedhësit nga AOM f.281-283
    const f = s.f || SYFZ, LCR = ["LEFT", "CENTER", "RIGHT"], nf = f.fcc.filter(Boolean).length;
    f.pk.forEach((x, i) => a(x, "PACK " + (i + 1))); a(f.zn, "TEMP ZONE"); c(f.ec && !s.ovrd, "EQUIP COOLING"); a(nf === 1, ">NO LAND 3"); a(nf > 1, ">NO AUTOLAND");
    f.fmc.forEach((x, i) => a(x, "FMC " + ["LEFT", "RIGHT"][i])); f.eiu.forEach((x, i) => a(x, ">EIU " + LCR[i])); f.adc.forEach((x, i) => a(x, ">ADC " + ["LEFT", "RIGHT"][i])); f.irs.forEach((x, i) => a(x, "IRS " + LCR[i]));
    if (s.src) { const q = s.src, same = x => x[0] === x[1], nv = [["FL", "FR", "CL", "CC"][q.nav[0]], ["CC", "CR", "FL", "FR"][q.nav[1]]];
        a(f.xp[q.xp], ">TRANSPONDER " + "LR"[q.xp]); a(f.xp[q.xp], ">TCAS SYSTEM"); a(same(q.flt_dir), ">SOURCE SEL F/D"); a(same(nv), ">SOURCE SEL NAV"); a(same(q.irs), ">SOURCE SEL IRS"); a(same(q.air_data), ">SOURCE SEL ADC");
        const e = [0, 1].map(k => b744Eiu(f.eiu, q.eiu[k], k)); a(e[0] >= 0 && same(e) && (q.eiu[0] !== 1 || q.eiu[1] !== 2), ">SOURCE SEL EIU"); }
    a(s.ovrT, ">TERR OVRD"); each((n, i) => c(hold("as" + n, !!s.auto && s.start[i] && s.run[i] && s.n2[i] < 50, 150), `ENG ${n} AUTOSTART`));
    // --- memo
    if (!s.abd && s.ab !== 1 && (s.ab > 1 || s.gnd)) o(true, "AUTOBRAKES " + (s.ab < 1 ? "RTO" : s.ab > 5 ? "MAX" : s.ab - 1)); o(s.hif && s.pack.some(Boolean), "PACKS HIGH FLOW");
    o(s.apu > 95, "APU RUNNING"); o(s.pb, "PARK BRAKE SET"); o(s.ign, "CON IGNITION ON"); o(s.sti === 0 || s.sti === 2, "STBY IGNITION ON"); const po = s.psel.map((x, i) => x ? 0 : i + 1).filter(Boolean); o(po.length === 3, "PACKS OFF"); if (po.length < 3) po.forEach(n => M.push(`PACK ${n} OFF`));
    o(s.jsel > 0, "FUEL JETT " + (s.jsel > 1 ? "B" : "A")); o(s.belt, "SEATBELTS ON"); o(s.smoke, "NO SMOKING ON");
    // --- defektet e sistemeve dhe mbikëqyrja; kushtet nga tabelat EICAS të manualit, tekstet që mungojnë aty nga tabela CAS e paketës X-Plane
    const X = s.fx, air = !s.gnd, st = m.S = [], z = (k, t) => k && st.push(t), lh = "LR", af = (k, t) => { a(k, t); z(k, t.replace(">", "")); };
    w(X.APU, "FIRE APU"); w(X.CGF, "FIRE CARGO FWD"); w(X.CGA, "FIRE CARGO AFT"); w(X.WW, "FIRE WHEEL WELL"); a(X.LAV, ">SMOKE LAVATORY");
    // shkëputja e autopilotit dhe e autothrottle-it: mbetet 10 s (kohë e vlerësuar)
    if (m.ap0 && !s.ap && air) m.apT = 10; if (s.ap || s.gnd) m.apT = 0; m.ap0 = s.ap; m.apT = Math.max(0, (m.apT || 0) - dt); w(m.apT > 0, ">AUTOPILOT DISC");
    if (m.at0 && !s.at && air) m.atT = 10; if (s.at || s.gnd) m.atT = 0; m.at0 = s.at; m.atT = Math.max(0, (m.atT || 0) - dt); c(m.atT > 0, ">AUTOTHROT DISC");
    c(air && s.aoa && s.aoa[1] > 4 && s.ias > 60 && hold("low", s.aoa[0] > .75 * s.aoa[1], 1), ">AIRSPEED LOW");
    if (air && s.mcp > 0) { const d = Math.abs(s.alt - s.mcp); if (m.mcp !== s.mcp) { m.mcp = s.mcp; m.kap = false; } if (d < 150) m.kap = true; if (d > 900) m.kap = false; c(m.kap && d > 300 && !s.gsc && !(s.gh && s.fi >= 5), ">ALTITUDE ALERT"); } else m.kap = false;
    if (s.f && s.ias1 > 60 && s.ias2 > 0 && s.alt2) { const ok = !s.f.adc.some(Boolean); c(hold("iasd", ok && Math.abs(s.ias1 - s.ias2) > 5, 5), "IAS DISAGREE"); c(hold("altd", ok && Math.abs(s.alt1 - s.alt2) > 200, 5), "ALT DISAGREE"); }
    a(s.bar && s.bar[0] > 800 && s.bar[1] > 800 && Math.abs(s.bar[0] - s.bar[1]) > .6, ">BARO DISAGREE");
    // ajri dhe rryma
    c(X.DLL && s.duct[0] > 5, "BLD DUCT LEAK L"); c(X.DLR && s.duct[2] > 5, "BLD DUCT LEAK R"); each((n, i) => { c(X["BO" + n] && s.bleed[i] && run[i], `BLD ${n} OVHT/PRV`); a(X["ED" + n] && run[i] && !(s.drv || [])[i], "ELEC DRIVE " + n); });
    a(X.SSB, ">ELEC SSB OPEN"); a(s.trim === false && s.pack.some(Boolean), ">TRIM AIR OFF"); c(s.f && s.f.fmc[0] && s.f.fmc[1] && !s.ldgman, "LANDING ALT"); a(s.dp > 9.25, "PRESS RELIEF"); a(X.OX, ">CREW OXY LOW"); a(s.cab > 14000 && air, "PASS OXYGEN ON");
    // hidraulika
    each((n, i) => { af(X["HO" + n] && s.hp[i] > 1200, "HYD OVHT SYS " + n); a(s.hq[i] > .34 && s.hq[i] <= .5, ">HYD QTY HALF " + n); z(s.hq[i] < .1, "HYD RSVR PRESS " + n); });
    // komandat
    c(X.FD && !s.altf, "FLAPS DRIVE"); c(!X.FD && !s.altf && air && s.fi > 0 && s.acany && (s.hp[0] < 1200 || s.hp[3] < 1200), "FLAPS PRIMARY"); c(X.ST, "STAB TRIM UNSCHD"); z(X.ST, "STAB TRIM UNSCHD");
    a(X.RR1 && X.RR2, "RUD RATIO DUAL"); a(!X.RR1 !== !X.RR2, "RUD RATIO SNGL"); z(X.RR1 || X.RR2, "RUDDER RATIO"); af(X.SA, "SPEEDBRAKE AUTO"); a(X.GP, "GND PROX SYS");
    [1, 2].forEach(i => { a(air && s.acany && s.hp[i] < 1200, ">STAB TRIM " + (i + 1)); z(air && s.acany && s.hp[i] < 1200, "STAB TRIM"); });
    // rrotat
    af(X.AS, "ANTISKID"); a(X.TP, "TIRE PRESSURE"); a(s.btm && s.btm.some(x => x >= 5), "BRAKE TEMP"); c(hold("gd", s.acany && s.gp.some(x => s.gh ? x < .99 : x > .01) && !(s.alg && !s.gh && down), 30), "GEAR DISAGREE");
    // akulli
    af(X.PC, "HEAT P/S CAPT"); af(X.PF, "HEAT P/S F/O"); af(X.AL, "HEAT L AOA"); af(X.AR, "HEAT R AOA"); af(X.TL, "HEAT L TAT"); af(X.TR, "HEAT R TAT");
    each((n, i) => { const k = X["NV" + n] && s.naic[i] && run[i]; a(k, "NAI VALVE " + n); z(k, "ANTI-ICE NAC " + n); }); [["WL", "LEFT", "L"], ["WR", "RIGHT", "R"]].forEach(([k, t, q]) => { a(X[k] && s.wai, "WAI VALVE " + t); z(X[k] && s.wai, "ANTI-ICE WING " + q); });
    // motorët
    each((n, i) => { a(run[i] && s.oilt[i] > 160, `ENG ${n} OIL TEMP`); a(X["RV" + n], `ENG ${n} REVERSER`); a(X["SV" + n] && s.start[i], `ENG ${n} START VLV`); c(hold("sc" + n, s.start[i] && s.n2[i] > 62, 3), "STARTER CUTOUT " + n); a(X["FF" + n] && run[i], `ENG ${n} FUEL FILT`); a(s.n1[i] > 117.5, `>ENG ${n} RPM LIM`); a(X["DT" + n], ">DET FIRE/OHT " + n); a(s.eec && !s.eec[i], `>ENG ${n} EEC MODE`); });
    // mallrat, hedhja e karburantit, TCAS, FMC
    a(s.cgx, ">CGO BTL DISCH"); if (s.jn && !(s.jsel > 0)) { const [l, r] = s.jn; a(l && r, ">JETT NOZ ON"); a(l && !r, ">JETT NOZ ON L"); a(r && !l, ">JETT NOZ ON R"); }
    a(air && s.xm !== undefined && s.xm < 2, ">TCAS OFF"); a(s.fmsg, ">FMC MESSAGE");
    // statusi: burimet, transferimet, bateritë
    if (s.f) { s.f.irs.forEach((x, i) => z(x, "IRS " + LCR[i])); s.f.xp.forEach((x, i) => z(x, "ATC " + ["LEFT", "RIGHT"][i])); } (s.drv || []).forEach((x, i) => z(x, "DRIVE DISC " + (i + 1)));
    [0, 1].forEach(i => z(!s.yd[i], "YAW DAMPER " + ["UPR", "LWR"][i])); z(!s.wh[0], "WINDOW HEAT L"); z(!s.wh[1], "WINDOW HEAT R"); z(s.stby !== 2 && s.bat && !s.acany, "BAT CHARGER MAIN"); z(s.stby !== 2 && s.bat && !s.acany, "BAT CHARGER APU");
    // memo
    (s.ira || []).forEach((x, i) => o(x, "IRS ALIGN MODE " + "LCR"[i])); o(s.sba, "SPEEDBRAKE ARMED"); o(air && s.strb === false, "STROBE LIGHT OFF");
    if (s.belt && s.smoke) { M.splice(M.indexOf("SEATBELTS ON"), 1); M.splice(M.indexOf("NO SMOKING ON"), 1, "PASS SIGNS ON"); }
    if (m.inh) W.splice(0, W.length, ...W.filter(x => m.shownW && m.shownW.includes(x))); m.shownW = W.slice();
    return { W, C, A, M, S: st, beep: !m.cinh };
}
// Veprimet automatike. Kthen [emri, njësia, vlera]; çdo komandë ka pushim 3 s që një gjendje e palexueshme të mos krijojë lëkundje.
function b744Ctl(s, m, dt) {
    const out = [], cmd = (k, n, v) => { if ((m.cd[k] || 0) <= 0) { out.push(["K:" + n, "number", v]); m.cd[k] = 3; } }; for (const k in m.cd) m.cd[k] -= dt;
    // crossfeed 2/3 mbyllen vetë me flapsat e ngritjes
    [2, 3].forEach((n, i) => { const want = !s.xoff[i] && !(s.fi === 3 || s.fi === 4); if (s.vsw[n - 1] !== want) cmd("xf" + n, "FUELSYSTEM_VALVE_TOGGLE", n); });
    // pompat demand: ON gjithmonë; AUTO kur pompa e motorit nuk jep; AUX (vetëm 4) në tokë
    N4.forEach((n, i) => { const edp = s.hsw[i] && s.n2[i] > 45, want = !((s.hlk || [])[i] > 0 && s.hq[i] < .02) && (s.dem[i] === 2 || (s.dem[i] === 3 && n === 4 && s.gnd) || (s.dem[i] === 1 && !edp && (s.acany || !s.gnd)) || (s.dem[i] === 1 && (n === 1 || n === 4) && !s.gnd && s.fi > 0)); if (s.hc[i] !== want) cmd("dem" + n, "ELECTRICAL_CIRCUIT_TOGGLE", 56 + n); });
    // doreza e zjarrit: shkëput gjeneratorin, ajrin dhe hidraulikën e motorit
    N4.forEach((n, i) => { const f = "fa" + n; if (s.farm[i] && !m.lat[f]) { if (s.gsw[i]) cmd("fg" + n, "TOGGLE_ALTERNATOR" + n, 0); if (s.bleed[i]) cmd("fb" + n, "ENGINE_BLEED_AIR_SOURCE_TOGGLE", n); if (s.hsw[i]) cmd("fh" + n, "HYDRAULIC_SWITCH_TOGGLE", n); if (s.vsw[n + 3]) cmd("fv" + n, "FUELSYSTEM_VALVE_CLOSE", n + 4); } m.lat[f] = s.farm[i]; });
    // DRIVE DISC: boshti shkëputet dhe gjeneratori nuk kthehet më; e rilidh vetëm mirëmbajtja (60 s në tokë me katër motorët fikur dhe frenën e parkimit)
    const mir = s.gnd && s.pb && s.n2.every(x => x < 5); m.mir = mir ? (m.mir || 0) + dt : 0;
    (s.drv || []).forEach((x, i) => { const n = i + 1; if (s.ddb[i] && !x && s.bat) out.push(["L:B744_DRV_" + n, "number", 1]); if (x && s.gsw[i]) cmd("dd" + n, "TOGGLE_ALTERNATOR" + n, 0); if (x && m.mir > 60) out.push(["L:B744_DRV_" + n, "number", 0]); });
    // CARGO FIRE: DISCH punon vetëm me FWD ose AFT në ARMED; bombolat i zëvendëson mirëmbajtja
    if (s.cgd && s.cga && !s.cgx) out.push(["L:B744_CGO_D", "number", 1]); if (s.cgx && m.mir > 60) out.push(["L:B744_CGO_D", "number", 0]);
    // --- pasojat e defekteve dhe zgjidhja e tyre (kohët janë vlerësim yni)
    const X = s.fx, heq = k => out.push(["L:B744_FX_" + k, "number", 0]), prit = (k, on, sec) => { const q = "p" + k; m.tm[q] = on ? (m.tm[q] || 0) + dt : 0; return m.tm[q] > sec; };
    const zj = !!(X.APU || X.CGF || X.CGA || X.WW); if (zj !== !!m.zj) { m.zj = zj; out.push(["L:B744_FIRE_X", "number", +zj]); }
    if (X.APU && s.apu > 5) { cmd("fxapu", "APU_OFF_SWITCH", 0); out.push(["L:XMLVAR_APU_StarterKnob_Pos", "number", 0]); } if (prit("APU", X.APU && s.apu < 5, 20)) heq("APU");   // APU fiket vetë dhe bombola shkarkohet
    if (prit("CGF", X.CGF && s.cgx && s.cgo[0], 60)) heq("CGF"); if (prit("CGA", X.CGA && s.cgx && s.cgo[1], 60)) heq("CGA"); if (prit("WW", X.WW && s.gp.every(x => x > .99), 60)) heq("WW");
    N4.forEach((n, i) => {
        if (prit("ED" + n, X["ED" + n] && s.gen[i] && !(s.drv || [])[i], 600) && s.gsw[i]) cmd("ed" + n, "TOGGLE_ALTERNATOR" + n, 0);
        if (prit("HO" + n, X["HO" + n] && !s.hsw[i] && !s.hc[i], 120)) heq("HO" + n);
        // rrjedhja: 4 min deri bosh, pastaj pompat ndalen; pa defekt rezervuari mbushet prapë në tokë me motorët fikur
        const l0 = (s.hlk || [])[i] || 0; let l = (m.hl = m.hl || [])[i]; if (l === undefined) l = l0; if (X["HL" + n]) l = Math.min(1, l + dt / 240); else if (l > 0 && m.mir > 30) l = 0; m.hl[i] = l; const lr = Math.round(l * 50) / 50; if (Math.abs(lr - l0) > .001) out.push(["L:B744_HLK_" + n, "number", lr]);
        if (l > 0 && s.hq[i] < .02) { if (s.hsw[i]) cmd("hl" + n, "HYDRAULIC_SWITCH_TOGGLE", n); }
        if (X["SV" + n] && s.start[i]) cmd("sv" + n, "TOGGLE_STARTER" + n, 0);
        if (X["RV" + n] && s.rev[i] > 5) cmd("rv" + n, "THROTTLE" + n + "_CUT", 0);
    });
    if (!!X.AS !== !!m.as) { m.as = !!X.AS; out.push(["K:ANTISKID_BRAKES_TOGGLE", "number", 0]); } if (X.AS && s.ab > 1) cmd("asab", "SET_AUTOBRAKE_CONTROL", 1);
    if (X.SA && !s.gnd && s.ra < 30 && s.sba) cmd("sa", "SPOILERS_ARM_OFF", 0);
    if (X.ST) { m.stT = (m.stT || 0) + dt; if (m.stT < 8) out.push(["K:ELEV_TRIM_DN", "number", 0]); } else m.stT = 0;   // trimi ikën 8 s, pastaj e mban piloti
    if (X.FD && !s.altf) { if (m.fdi === undefined) m.fdi = s.fi; if (s.fi > m.fdi) cmd("fdu", "FLAPS_DECR", 0); if (s.fi < m.fdi) cmd("fdd", "FLAPS_INCR", 0); } else m.fdi = undefined;   // flapsat ngecin; ALTN FLAPS i lëviz
    // flapsat alternative: ARM dhe RET/EXT, me motorë elektrikë (një hap çdo 20 s, vlerësim)
    m.aft = s.altf && s.afs && s.acany ? (m.aft === undefined ? 20 : m.aft + dt) : undefined; if (m.aft >= 20) { m.aft = 0; if (s.afs > 0 && s.fi < 6) out.push(["K:FLAPS_INCR", "number", 0]); if (s.afs < 0 && s.fi > 0) out.push(["K:FLAPS_DECR", "number", 0]); }
    // autobrake: RTO kthehet OFF në ajër; kur frenat e këmbës e nxjerrin gjatë rrëshqitjes, çelësi shkon te DISARM
    if (s.ab < 1 && !s.gnd) cmd("rto", "SET_AUTOBRAKE_CONTROL", 1);
    if (m.ab0 > 1 && s.ab === 1 && s.gnd && s.gs > 5 && s.gs < 200 && m.lnd) out.push(["L:B744_AB_DIS", "number", 1]); m.ab0 = s.ab; if (!s.gnd) { m.lnd = true; m.flu = 1; } else if (s.gs < 5) m.lnd = false; if (s.gnd && s.gs < 5 && m.flu) { m.flu = 0; kabF = 1 - kabF; }
    // ndezja e vazhdueshme
    // STBY IGNITION në 1 ose 2 ndez vazhdimisht. Pa AC 1, AC 3 dhe standby nuk ka shkëndijë (AOM f.507); fiket vetëm në tokë me motorët ndalur.
    // Ndezësi 1 merr AC 1, ndezësi 2 AC 3, të dy standby-n; STBY IGN 1/2 pa standby përdor ndezësin 2/1. AUTO IGNITION zgjedh 1, BOTH ose 2 (simulatori ka një ndezës, ndaj mbetet vetëm a ka shkëndijë).
    const i1 = s.ac[0] || s.msb, i2 = s.ac[2] || s.msb, spark = (s.sti === 0 ? i2 : s.sti === 2 ? i1 : s.aig === 0 ? i1 : s.aig === 2 ? i2 : i1 || i2) || !s.gnd || s.n2.some(x => x > 50), ig = !spark ? 0 : s.ign || s.sti === 0 || s.sti === 2 ? 2 : 1;
    if (m.ign0 !== undefined && m.ign0 !== ig) N4.forEach(n => out.push(["K:TURBINE_IGNITION_SWITCH_SET" + n, "number", ig])); m.ign0 = ig;
    // AUTOSTART ON e ndërpret ndezjen që ngec nën 50 % N2 për 150 s (koha është vlerësim yni); me OFF e bën piloti
    N4.forEach((n, i) => { if (s.auto && s.start[i] && s.run[i] && s.n2[i] < 50 && m.tm["as" + n] > 150) cmd("as" + n, "FUELSYSTEM_VALVE_CLOSE", n + 4); });
    // PACK RST / ZONE RST pastrojnë defektin pasi pajisja është ftohur 20 s (vlerësim); butoni kthehet vetë
    const f = s.f || SYFZ; f.pk.concat(!!f.zn).forEach((x, i) => { const k = "ft" + i; m.tm[k] = x ? (m.tm[k] || 0) + dt : 0; if (x && (i < 3 ? s.prst : s.zrst) && m.tm[k] > 20) out.push([i < 3 ? "L:B744_FPK_" + (i + 1) : "L:B744_FZN", "number", 0]); });
    if (s.prst) out.push(["L:B744_button_switch_position_42", "number", 0]); if (s.zrst) out.push(["L:B744_button_switch_position_36", "number", 0]);
    // tymi nga pajisjet: mbushet 2 min; del me EQUIP COOLING OVRD kur ka presion diferencial dhe me dorezën SMOKE EVAC (shpejtësitë janë vlerësim)
    const sm = Math.max(0, Math.min(1, (m.smk === undefined ? s.smk || 0 : m.smk) + dt * ((f.ec && !s.ovrd ? 1 / 120 : 0) - (s.ovrd && s.dp > .5 ? 1 / 90 : 0) - (s.smh > .5 && s.dp > .5 ? 1 / 60 : 0) - 1 / 1800))); m.smk = sm; if (m.smw === undefined) m.smw = Math.round((s.smk || 0) * 20); if (Math.round(sm * 20) !== m.smw) { m.smw = Math.round(sm * 20); out.push(["L:B744_SMOKE", "number", m.smw / 20]); }
    // valvulat outflow (-1 hapur, 1 mbyllur): auto sipas shpejtësisë së kabinës, MAN me çelësin OPEN/CLOSE; e hapur me dorë në ajër e nxjerr presionin
    const kk = b744Kab(s), au = s.gnd ? -1 : Math.max(-1, Math.min(1, 0.7 + (s.smh > .5 ? .15 : 0) - s.crate / 1500)); m.of = (m.of || [au, au]).map((p, i) => { const go = s.ofm[i] ? (Math.abs(s.ofs) > 0.5 ? Math.sign(s.ofs) : p) : kk < 0 ? p : au, st = 0.1 * dt; return Math.max(p - st, Math.min(p + st, go)); });
    m.of.forEach((p, i) => { const r = Math.round(p * 50) / 50; if ((m.ofw = m.ofw || [])[i] !== r) { m.ofw[i] = r; out.push(["L:B744_OFV_" + (i + 1), "number", r]); } });
    const open = !s.gnd && s.ofm.some((x, i) => x && m.of[i] < -0.4); if (open !== s.dump && (open || m.dmp)) cmd("dmp", "PRESSURIZATION_PRESSURE_DUMP_SWITCH", 0); m.dmp = open || (m.dmp && s.dump);
    // jettison: ~1670 kg/min me dy gryka, nga pompat O/J; ndalon te karburanti i zgjedhur dhe te niveli i hyrjes së pompave
    s.jet = 0; const noz = s.jn.filter(Boolean).length;
    if (s.jsel > 0 && noz && !s.gnd && s.acany && s.tot > s.jrem) {
        const src = [[0, 2000, s.ps[0] || s.ps[1]], [2, 7000, s.ps[6] || s.ps[7]], [3, 7000, s.ps[10] || s.ps[11]]].filter(([i, lo, on]) => on && s.q[i] > lo), d = Math.min(3680 / 60 * dt * noz / 2, s.tot - s.jrem);
        src.forEach(([i, lo]) => { const x = Math.min(d / src.length, s.q[i] - lo); out.push(["A:FUELSYSTEM TANK QUANTITY:" + (i + 1), "gallons", (s.q[i] - x) / SY_LBGAL]); }); s.jet = src.length ? 1840 * noz : 0;
    }
    return out;
}
if (typeof module !== "undefined") module.exports = { b744Kab, b744Bus, b744Mem, b744Msgs, b744Ctl, b744Eiu, b744Zonat, SYPAGE };
