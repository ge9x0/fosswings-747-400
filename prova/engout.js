// ENG OUT dhe RTA në CDU-në e vërtetë: EO=1 node prova/ekrani.js CDU Index=1 3500
module.exports = async function testEngOut() {
    const S = window.SCR, cdu = document.querySelector("wtb748-cdu").fsInstrument, ok = (v, m) => { if (!v) throw Error(m); }, X = B744_400.eo, o = {};
    // fizika
    o.tavani = [500000, 600000, 700000, 800000, 875000].map(w => [w, X.eoCas(w), X.eoAlt(w), X.eoAlt(w, 15), X.eoAlt(w, 0, 2)]);
    ok(o.tavani.every((r, i) => r[2] >= r[3] && r[2] > r[4] && (!i || r[2] < o.tavani[i - 1][2])), "tavani jo monoton " + JSON.stringify(o.tavani));
    ok(Math.abs(X.kMach(280, 35000) - .82) < .01, "KIAS->Mach " + X.kMach(280, 35000));
    const b = { dtg: 500, a: 576, mach: .85, econ: .85, min: .72, max: .88, lloji: "" }; b.eta = 500 / (.85 * 576 + 20) * 3600;
    const z = (k, l, x) => X.rtaMach({ ...b, koha: b.eta * k, lloji: l || "", ...x });
    o.rta = [z(1).mach, z(1.05).mach, z(.98).mach, z(1.4).mach, z(.8).mach, z(.9, "A").mach, z(1.1, "B").mach];
    ok(z(1).mach === .85 && Math.abs(z(1.05).eta - b.eta * 1.05) < 5 && z(1.4).mach === .72 && z(.8).mach === .88 && z(.9, "B").mach === .88 && z(1.1, "B").mach === .85 && z(.98, "A").mach === .85 && z(1.05, "A").mach < .85, "RTA " + JSON.stringify(o.rta));
    ok(z(.8, "", { max: .6 }).mach === .72 && X.deriNe(300, 86100) === 600 && X.deriNe(86100, 300) === -600, "kufijtë RTA");
    // faqet
    await S.navigateTo("/vnav"); S.router.setSubpage(2);
    const g = S.currentlyDisplayedPage, p = g.perfPlan, fr = (r, c) => { const x = g.render()[1][r][c]; return x && x.options && x.options.label || (x && x.render ? String(x.render()) : x); }, shtyp = (r, c, i = 1) => g.render()[i][r][c].options.onSelected("");
    const pi = g.fms.perfIsInitialized.get; g.fms.perfIsInitialized.get = () => true;
    p.cruiseAltitude.set(39000); V["TOTAL WEIGHT"] = 700000;
    ok(g.render()[1][10][1] === g.b744Eo, "ENG OUT> mungon"); await shtyp(10, 1);
    const V0 = X.eoCas(700000); o.eo = [p.speedCruiseSelectCas.get(), p.cruiseAltitude.get(), g.render()[1][3][0], g.render()[0][7][1], g.render()[0][8][1], g.calculateSpeedString("CAS", V0, .7)];
    ok(p.b744Eo.get() && o.eo[0] === V0 && p.speedClimbSelectCas.get() === V0 && o.eo[1] < 39000 && o.eo[1] > 15000, "ENG OUT " + JSON.stringify(o.eo));
    ok(o.eo[2] === " E/O SPD" && o.eo[3] === "MAX ALT" && g.render()[1][10][1] === g.b744All && g.render()[1][10][0] === "", "etiketat E/O " + JSON.stringify(o.eo));
    S.router.setSubpage(2); ok(g.calculateSpeedString("CAS", V0, .7) === "E/O", "titulli " + g.calculateSpeedString("CAS", V0, .7));
    const vl = () => g.render()[1][4][0].render().replace(/\[[^\]]*\]/g, ""); o.vlera = [vl()]; ok(o.vlera[0].includes(String(V0)), "vlera E/O " + o.vlera); p.speedCruiseSelectCas.set(null); p.speedCruiseSelectMach.set(.812); o.vlera.push(vl()); ok(o.vlera[1].includes(".812"), "vlera Mach " + o.vlera); p.speedCruiseSelectMach.set(null); p.speedCruiseSelectCas.set(V0);
    // ekuipazhi vendos 274 KT, pastaj kthehet te E/O SPD
    g.onCruiseSpeedModified(274, null); ok(g.calculateSpeedString("CAS", 274, .7) === "E/O 274KT" && g.render()[1][10][0] === g.b744EoCrz, "E/O 274KT"); await shtyp(10, 0); ok(p.speedCruiseSelectCas.get() === V0, "<E/O SPD");
    // pesha bie: vlera automatike e ndjek, ajo e ekuipazhit jo
    const M = cdu.speedManager; ok(M && M.b744Fms === cdu.fms, "lidhja me FMS"); const mk = () => { const c = PerformancePlanUtils.createPlanFromDefinitions(); PerformancePlanUtils.deserializeInto(PerformancePlanUtils.serialize(p.speedCruiseMode.targetPlan), c); const t = Object.create(M); t.performancePlan = c; t.grossWeight = { get: () => 600000 }; return [t, c]; };
    let [t, c] = mk(); c.speedClimbSelectCas.set(299); t.updateData(); ok(c.speedCruiseSelectCas.get() === X.eoCas(600000) && c.speedClimbSelectCas.get() === 299, "ndjekja e peshës " + c.speedCruiseSelectCas.get());
    // zbritja D/D: 2R tregon lartësinë, orën dhe distancën
    { const a = g.flightPhase.get, zb = p.cruiseAltitude.get(); g.flightPhase.get = () => FmsOperatingPhase.CRUISE; V["INDICATED ALTITUDE"] = zb + 5000; V["VERTICAL SPEED"] = -500; V["GROUND VELOCITY"] = 420; const r = g.render()[1]; o.dd = [r[3][1], r[4][1]]; ok(/^TO FL/.test(o.dd[0]) && /z\/  70\[/.test(o.dd[1]), "D/D " + o.dd); g.flightPhase.get = a; V["INDICATED ALTITUDE"] = 580; }
    // LRC me motor të fikur, pastaj ALL ENG
    await shtyp(12, 1); ok(p.b744Lrc.get() && g.calculateSpeedString("MACH", 250, .8) === "E/O LRC", "E/O LRC"); await shtyp(10, 1); ok(!p.b744Eo.get() && p.speedCruiseMode.get() === SpeedMode.ECON && p.speedClimbMode.get() === SpeedMode.ECON && p.speedCruiseSelectCas.get() === null, "ALL ENG " + JSON.stringify([p.b744Eo.get(), p.speedCruiseMode.get(), p.speedClimbMode.get(), p.speedCruiseSelectCas.get()])); ok(g.render()[0][7][1] !== "MAX ALT", "MAX ALT mbeti");
    g.fms.perfIsInitialized.get = pi;
    // RTA me një plan prove: pika TEST2 500 nm larg
    [t, c] = mk(); const zulu = SimVar.GetGlobalVarValue, tani = 43200; SimVar.GetGlobalVarValue = () => tani; V["AMBIENT TEMPERATURE"] = -54;
    const legs = ["ABC", "DEF", "TEST2"].map(name => ({ name, flags: 0 })), pred = { valid: true, distance: 500 * 1852, altitude: 10668, estimatedTimeOfArrival: 1.8e9 - 1.8e9 % 86400 + tani + 3600 }, plan = { activeLateralLeg: 0, length: 3, tryGetLeg: i => legs[i] };
    t.b744Fms = { hasPrimaryFlightPlan: () => true, getPrimaryFlightPlan: () => plan, activeRoutePredictor: { getPredictionsForLeg: () => pred } }; t.fmsPhase = { get: () => FmsOperatingPhase.CRUISE };
    c.speedCruiseMode.set(SpeedMode.ECON); c.b744Lrc.set(false); c.b744RtaM.set(0); c.speedCruiseEconMach.set(.85); c.b744Rta.set(JSON.stringify({ f: "TEST2", t: tani + 3700, k: "" })); t.b744RtaT = 0; t.updateData();
    o.rtaM = c.b744RtaM.get(); ok(c.speedCruiseMode.get() === SpeedMode.SEL && c.speedCruiseSelectMach.get() === o.rtaM && o.rtaM < .85 && o.rtaM > .8, "RTA nuk e vuri shpejtësinë " + o.rtaM);
    c.speedCruiseSelectMach.set(.8); t.b744RtaT = 0; t.updateData(); ok(c.b744Rta.get() === "" && c.speedCruiseSelectMach.get() === .8 && c.b744RtaPrev.get(), "ekuipazhi nuk e anuloi RTA");
    c.b744Rta.set(c.b744RtaPrev.get()); c.speedCruiseMode.set(SpeedMode.ECON); t.b744RtaT = 0; t.updateData(); plan.activeLateralLeg = 3; t.b744RtaT = 0; t.updateData(); ok(c.speedCruiseMode.get() === SpeedMode.ECON && c.b744Rta.get() === "", "pas pikës nuk u kthye ECON"); SimVar.GetGlobalVarValue = zulu;
    // faqja RTA
    const fms = cdu.fms, ofs = { h: fms.hasPrimaryFlightPlan, q: fms.getPrimaryFlightPlan }; plan.activeLateralLeg = 0; fms.hasPrimaryFlightPlan = () => true;
    await S.navigateTo("/prog"); S.router.setSubpage(3); const P = S.currentlyDisplayedPage, real = fms.getPrimaryFlightPlan; fms.getPrimaryFlightPlan = () => plan;
    const L = fms.vnavData, tl = [L.tocLegIndex.get, L.todLegIndex.get]; o.tocTod = [L.tocLegIndex.get(), L.todLegIndex.get()]; let tod = 1; L.tocLegIndex.get = () => -1; L.todLegIndex.get = () => tod;
    const R = () => P.render()[2], ap = fms.activePerformancePlan; R(); const f = P.b744R, dg = async (x, s) => { try { await x.takeTextInput(s); return true; } catch (e) { return false; } };
    ok(!await dg(f.koha, "1300"), "RTA pa pikë"); ok(!await dg(f.fix, "XXXXX"), "pikë jashtë planit"); ok(!await dg(f.fix, "TEST2"), "pikë pas T/D"); tod = 0; ok(await dg(f.fix, "TEST2"), "pa profil"); tod = 2; ok(await dg(f.fix, "TEST2"), "FIX"); ok(!await dg(f.koha, "2560") && await dg(f.koha, "0505.0"), "ora");
    o.faqe = R().map(r => r.map(x => x && x.render ? x.render() : x).join("|")); ok(JSON.parse(ap.b744Rta.get()).t === 18300 && f.koha.render() === "0505.0z", "ora e ruajtur " + f.koha.render()); ok(await dg(f.koha, "0505.5B") && f.koha.render() === "" + "0505.0z" || R() && f.koha.render() === "0505.5zB", "prapashtesa B " + f.koha.render());
    V["SIM ON GROUND"] = 1; R(); ok(await dg(f.to, "1530") && ap.b744To.get() === "55800" && R()[6][1] === f.to && f.to.render() === "1530.0z" && !await dg(f.to, "2460"), "T/O " + ap.b744To.get()); V["SIM ON GROUND"] = 0; ok(R()[6][1] === "" && R()[5][1] === "", "T/O bosh në ajër"); ap.b744To.set("");
    ok(X.toVonesa("55800", 43200e3, 1) === 12600e3 && X.toVonesa("300", 86100e3, 1) === 600e3 && X.toVonesa("55800", 43200e3, 0) === 0 && X.toVonesa("", 1, 1) === 0 && X.toVonesa("43000", 43200e3, 1) === 0, "vonesa T/O");
    { const Q = fms.activeRoutePredictor, act = Q.performancePlanRepository.getActivePlan(); let pa = Q.simTimeValue, seen; const U = Q.updatePposPrediction; act.b744To.set("55800"); V["SIM ON GROUND"] = 1; Q.simTimeValue = { get: () => 43200e3 }; const fp = Q.flightPlanner; Q.flightPlanner = { hasFlightPlan: () => { seen = Q.simTimeValue.get(); return false; } }; Q.updatePredictionsInternal(); Q.flightPlanner = fp; o.nisja = seen; const mbeti = Q.simTimeValue.get(); Q.simTimeValue = pa; act.b744To.set(""); V["SIM ON GROUND"] = 0; ok(seen === 55800e3 && mbeti === 43200e3, "parashikimi nga T/O " + seen); }
    ok(await dg(f.max, ".86") && ap.b744RtaMax.get() === .86 && !await dg(f.max, "860"), "MAX SPD"); await f.fix.options.onDelete(); ok(ap.b744Rta.get() === "", "fshirja"); R(); await f.para.options.onSelected(""); ok(JSON.parse(ap.b744Rta.get()).k === "B", "PRIOR RTA"); await f.fix.options.onDelete();
    { let ruaj = ""; const g0 = window.GetStoredData, s0 = window.SetStoredData; window.GetStoredData = () => ruaj; window.SetStoredData = (k, v) => { ruaj = v; }; plan.activeLateralLeg = 1; plan.tryGetLeg = i => legs[i] && { ...legs[i], leg: { type: LegType.TF } };
        await S.navigateTo("/pos-report"); const pr = S.currentlyDisplayedPage, x = pr.render()[0][12][1]; ok(x && x.options && /SEND>/.test(String(x.render ? x.render() : x)), "SEND>"); await x.options.onSelected(""); o.rep = JSON.parse(ruaj)[0].r; ok(o.rep[0] === "ABC" && o.rep[4] === "DEF" && o.rep[6] === "TEST2" && pr.render()[0][12][1] === "SENT", "raporti " + ruaj); window.GetStoredData = g0; window.SetStoredData = s0; }
    fms.hasPrimaryFlightPlan = ofs.h; fms.getPrimaryFlightPlan = ofs.q; [L.tocLegIndex.get, L.todLegIndex.get] = tl; delete fms.hasPrimaryFlightPlan; delete fms.getPrimaryFlightPlan; ap.b744RtaMax.set(.88); return o;
};
