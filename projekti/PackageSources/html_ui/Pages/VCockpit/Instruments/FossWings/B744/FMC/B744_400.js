// Të dhënat e 747-400 me CF6-80C2B1F. VREF: Boeing, 153 kt në 630000 lb. Kufijtë N1: B744_MOTOR.js. V1/VR/V2 janë vlerësim yni (Boeing nuk i publikon); i njëjti funksion është te tableti.
function b744V(i) {
    const c = (v, a, b) => Math.max(a, Math.min(b, v)), t = i.w / 2204.62, v2 = 181 * Math.sqrt(i.w / 875000) * (i.flaps === 10 ? 1.038 : 1), x = c((i.pa + 190 * Math.max(0, i.oat - 30) - 500) / 7000 + .25 * (i.derate || 0), 0, 1);
    const vr = Math.max(116, v2 - 12 - .08 * Math.max(0, 400 - t) + x * (5 + .015 * Math.max(0, 400 - t))), v1 = vr - 14 - .03 * Math.max(0, t - 200) + 3.5 * x - (i.wet ? 8 : 0) + (i.slope || 0) + (i.wind > 0 ? .1 : .28) * (i.wind || 0);
    return { v1: Math.round(c(v1, 110, vr)), vr: Math.round(vr), v2: Math.round(Math.max(v2, vr)) };
}
(function () {
    const MT = window.B744_MOTOR, log = [], bej = (n, f) => { try { f(); log.push(n); } catch (e) { console.warn("B744_400 " + n + ": " + e.message); } }, get = (P, k, v) => Object.defineProperty(P, k, { configurable: true, get() { return v; } });
    const ref30 = w => 153 * Math.sqrt(w / 630000), MAN = [[0, 80], [1, 60], [5, 40], [10, 20], [20, 10], [25, 5], [30, 0]];
    const man = (f, w) => { let i = 0; while (i < MAN.length - 2 && f > MAN[i + 1][0]) i++; const [a, x] = MAN[i], [b, y] = MAN[i + 1]; return ref30(w) + x + (y - x) * Math.max(0, Math.min(1, (f - a) / (b - a))); };
    window.B744_400 = { ref30, man, log };
    // motori dhe aerodinamika janë ato të cfg-ve tona, që parashikimet VNAV të përputhen me avionin
    const m = MT.motor, tri = f => { const o = []; m.N.forEach((n, i) => m.M.forEach((k, j) => o.push(f(n, k, i, j)))); return new LerpLookupTable(o); };
    const model = { static_thrust: m.S, inlet_area: m.I, ThrustSpecificFuelConsumption: m.F, low_idle_n1: m.idle, mach_influence_on_n1: m.mi, cl_cd: MT.aero.clcd, oswald_efficiency_factor: MT.aero.e, n1_and_mach_on_thrust_table: tri((n, k, i, j) => [m.T[i][j], k, n]), thrust_and_mach_on_n1_table: tri((n, k, i, j) => [n, k, m.T[i][j]]), corrected_airflow_table: tri((n, k, i, j) => [m.A[i][j], n, k]) };
    const br = (X, x) => { let i = 0; while (i < X.length - 2 && x > X[i + 1]) i++; return [i, Math.max(0, Math.min(1, (x - X[i]) / (X[i + 1] - X[i])))]; }, l1 = (X, Y, x) => { const [i, f] = br(X, x); return Y[i] + (Y[i + 1] - Y[i]) * f; }, l2 = (X, Y, Z, x, y) => { const [i, f] = br(X, x), a = l1(Y, Z[i], y); return a + (l1(Y, Z[i + 1], y) - a) * f; };
    let iceT = 0, nai = false, wai = false; const ice = () => { const n = Date.now(); if (n - iceT > 1000) { iceT = n; nai = [1, 2, 3, 4].some(i => SimVar.GetSimVarValue("ENG ANTI ICE:" + i, "bool")); wai = !!SimVar.GetSimVarValue("STRUCTURAL DEICE SWITCH", "bool"); } };
    const adj = (T, h) => { ice(); return nai ? l1(T.h, wai && T.aw ? T.aw : T.ai, h) : 0; }, ga = (t, h) => l2(MT.ga.t, MT.ga.h, MT.ga.n, t, h) + adj(MT.ga, h), clb = (t, h) => l2(MT.clb.t, MT.clb.h, MT.clb.n, t, h) + adj(MT.clb, h);
    const con = (t, h, v) => { const B = MT.con.b, [i, f] = br(B.map(b => b.h), h), g = b => l2(b.v, b.t, b.n, v, t); return g(B[i]) + (g(B[i + 1]) - g(B[i])) * f + adj(MT.con, h); }, kias = (M, h) => { const d = h < 36089 ? Math.pow(1 - 6.8756e-6 * h, 5.2559) : .22336 * Math.exp((36089 - h) / 20806); return 1479.1 * Math.sqrt(Math.pow(d * (Math.pow(1 + .2 * M * M, 3.5) - 1) + 1, 1 / 3.5) - 1); };
    const der = (n, r) => n * Math.pow(r, 1 / 3.5), full = (t, h, d) => der(ga(t, h), 1 - .1 * d);          // d = 0, 1, 2 për TO, TO 1, TO 2
    // temperatura e supozuar: i njëjti N1 i korrigjuar si në atë temperaturë, deri në 25 % më pak shtytje
    const flex = (t, a, h, d) => { const n = full(t, h, d); return a > t ? Math.max(der(n, .75), Math.min(n, full(a, h, d) * Math.sqrt((t + 273.15) / (a + 273.15)))) : n; };
    bej("pesha", () => { const P = B748PerformanceMath.prototype; // 747-400F ka 11 stacione ngarkese (Boeing D6-58326-1, 2.1.7); lexohet në çdo thirrje sepse simvar-i vjen vonë
        const lloj = (f, p) => ({ get: () => { try { return SimVar.GetSimVarValue("PAYLOAD STATION COUNT", "number") === 11 ? f : p; } catch (e) { return p; } }, configurable: true });
        Object.defineProperty(P, "operatingEmptyWeight", lloj(363954, 407020)); Object.defineProperty(P, "maxZeroFuelWeight", lloj(635000, 542500)); get(P, "maxGrossWeight", 875000);
        const o = P.getAircraftFlightModel; P.getAircraftFlightModel = function () { return Object.assign(o.call(this), { wing_span: 211.4, wing_area: 5650 }, model); }; });
    bej("shpejtesi", () => { const S = B748SpeedData, P = S.prototype, oM = P.getFlapManeuverSpeed, oH = P.getHoldingSpeed; S.mmo = 0.92; S.vmo = 365; S.vle = 270;
        P.getFlapManeuverSpeed = function (f, w) { return man(f, w); }; P.getVrefSpeed = function (f, w) { if (f !== 25 && f !== 30) throw new Error("VREF: flaps 25 ose 30"); return man(f, w); };
        P.getHoldingSpeed = function (f, w, a) { return man(f, w) + Math.max(0, oH.call(this, f, w, a) - oM.call(this, f, w, a)); }; });
    bej("motor", () => { const o = B748EngineData.prototype, K = { IDLE_N1: 25, IDLE_N2: 63 /* 68 e -8 minus 5 e linte FADEC-un STOPPED me N2 62.999: levat nuk punonin */, RED_LINE_N1: 117.5, RED_LINE_N2: 112.5, START_LIMIT_EGT: 750, CONTINUOUS_LIMIT_EGT: 925, RED_LINE_EGT: 960 };
        Object.keys(K).forEach(k => Object.defineProperty(o, k, { configurable: true, get() { return K[k]; }, set() { /* vlera e -8 nuk pranohet */ } }));
        const cd = (h, k) => 1 - k * Math.max(0, Math.min(1, (15000 - h) / 5000));     // derati i ngjitjes shuhet nga 10000 në 15000 ft
        Object.assign(o, { getToMaxN1: (h, t) => full(t, h, 0), getTo1N1: (h, t) => full(t, h, 1), getTo2N1: (h, t) => full(t, h, 2), getGaMaxN1: (h, t) => ga(t, h), getClbMaxN1: (h, t) => clb(t, h), getClb1N1: (h, t) => der(clb(t, h), cd(h, .1)), getClb2N1: (h, t) => der(clb(t, h), cd(h, .2)), getCruiseMaxN1: (h, t) => clb(t, h), getMaxConN1(h, t) { return con(t, h, kias(this.mach.get(), h)); }, getTakeoffDeratePercentage: (n, x) => Math.max(0, (1 - Math.pow(n / x, 3.5)) * 100),
            getOptimumAltitude: w => Math.min(B748EngineData.alt_opt.get(w), 45100), getMaximumAltitude(w) { const h = this.pressureAlt.get(); return Math.min(B748EngineData.alt_max.get(w, this.sat.get() - (Math.max(216.65, 288.15 - .0019812 * h) - 273.15)), 45100); } });
        B744_400.n1 = { ga, clb, con, full, flex, kias };
        // krahu më i vogël: e njëjta lartësi arrihet me 1/1.055 të peshës
        ["alt_opt", "alt_max", "lrc_mach"].forEach(k => { const T = B748EngineData[k], g = T.get.bind(T); T.get = (w, ...r) => g(w * 1.055, ...r); }); });
    // në ngritje FMC-ja përdor temperaturën e jashtme, jo TAT; mënyra shkon te EICAS-i
    const TM = ["TO", "TO 1", "TO 2", "D-TO", "D-TO 1", "D-TO 2", "CLB", "CLB 1", "CLB 2", "CRZ", "CON", "GA"]; let lm = -1, la = null;
    const kap = (C, k, shkruaj) => { const P = C.prototype, f = P[k]; P[k] = function (mode) {
        const i = TM.indexOf(mode), a = i > 2 && i < 6 ? this.thrustManager.activePerfPlan.takeoffAssumedTemp.get() : null; if (shkruaj && (i !== lm || a !== la)) { lm = i; la = a; SimVar.SetSimVarValue("L:B744_TMODE", "number", i + 1); SimVar.SetSimVarValue("L:B744_TASM", "number", a === null || a === undefined ? 0 : a); }
        return i < 0 || i > 5 ? f.call(this, mode) : flex(this.engineData.sat.get(), a === null || a === undefined ? -99 : a, this.pressureAlt.get(), i % 3); }; };
    if (typeof BoeingFadec !== "undefined") bej("fuqia", () => { kap(BoeingFadec, "getN1FromThrustReferenceMode", true); kap(BoeingAutothrottle, "getMaxN1FromThrustReferenceMode"); });
    // LRC përputhet me ECON në cost index 230 (manuali), jo 180
    if (typeof AbstractBoeingSpeedProvider !== "undefined") bej("econ", () => Object.defineProperty(AbstractBoeingSpeedProvider.prototype, "lrcAequivalentCi", { configurable: true, get() { return 230; }, set() { /* -8 */ } }));
    // Q-CLB është vetëm te -8 (manuali NG FMC f. 21)
    if (typeof B748ThrustLimPage !== "undefined") bej("faqet", () => { const T = B748ThrustLimPage.prototype, r = T.render; T.render = function () { this.thrustLimitPageProps.header5R = this.thrustLimitPageProps.field5R = ""; return r.call(this); };
        const K = B748TakeoffRefPage.prototype, q = K.pageTwoRenderTemplate; K.pageTwoRenderTemplate = function (u) { const p = q.call(this, u); p[p.length - 2] = ["-".repeat(24)]; p[p.length - 1] = [this.IndexLink]; return p; }; });
    if (typeof B748VSpeedData !== "undefined") bej("ngritja", () => { B748VSpeedData.prototype.getVSpeed = function (w, alt, oat, flaps, slope, head, mode, wet) {
        const M = TakeoffThrustMode, r = b744V({ w, pa: alt || 0, oat, flaps, slope, wind: head, derate: mode === M.TO1 || mode === M.DTO1 ? 1 : mode === M.TO2 || mode === M.DTO2 ? 2 : 0, wet });
        return { [VSpeedType.V1]: r.v1, [VSpeedType.Vr]: r.vr, [VSpeedType.V2]: r.v2 }; }; });
    if (typeof B748IdentPage !== "undefined") bej("ident", () => { const P = B748IdentPage.prototype; P.getAircraftModel = () => "747-400"; P.getEngineDisplayContent = () => "CF6-80C2B1F"; P.getOpProgramDisplayContent = () => "FOSS B744"; P.getR6PlaceholderContent = () => "+0.0/+0.0"; });
    // stabilizatori: tabela e WT-së është ajo e 747-400; shiriti i gjelbër 4.5 njësi rreth vlerës, sa treguesi i kabinës
    if (typeof B748StabTrimCalculator !== "undefined") bej("trimi", () => { let l0 = -1; B748StabTrimCalculator.prototype.calculateGreenZone = function (t) {
        const c = t === null ? 6 : Math.max(3.75, Math.min(8.25, t)), z = { min: c - 2.25, max: c + 2.25 }; if (z.min !== l0) { l0 = z.min; SimVar.SetSimVarValue("L:B744_TRIM_LO", "number", z.min); SimVar.SetSimVarValue("L:B744_TRIM_HI", "number", z.max); } return z; }; });
    // Ndryshimi i peshës nuk e nxit vetë rillogaritjen në CDU. Tableti pyet për
    // peshën e planifikuar pa ndryshuar planin aktiv. Çelësi përmban lb dhe të dhjetat e % MAC.
    if (typeof WTB748CduInstrument !== "undefined") bej("trimEfb", () => {
        const proto = WTB748CduInstrument.prototype, update = proto.Update;
        proto.Update = function (...args) {
            const result = update.apply(this, args), calc = this.stabTrimCalculator;
            if (!calc || Date.now() < this.b744TrimNext) return result;
            this.b744TrimNext = Date.now() + 250;
            const kg = calc.grossWeightKg.get();
            if (kg !== this.b744LastKg && typeof calc.calculatedStabTrim.updateValue === "function") {
                this.b744LastKg = kg;
                calc.calculatedStabTrim.updateValue();
            }
            if (this.iauIndex !== 1) return result;
            const key = SimVar.GetSimVarValue("L:B744_EFB_TRIM_REQ", "number");
            if (key > 0 && key !== this.b744TrimKey) {
                const w = UnitType.POUND.convertTo(Math.floor(key / 1000), UnitType.KILOGRAM);
                const trim = calc.stabTrimData.getStabTrimSetting(null, null, w, key % 1000 / 10);
                if (Number.isFinite(trim)) {
                    SimVar.SetSimVarValue("L:B744_EFB_TRIM_RES", "number", key * 1000 + Math.round(calc.roundCalcStabTrim(trim) * 10));
                    this.b744TrimKey = key;
                }
            }
            return result;
        };
    });
    // Tableti -> FMC (L:B744_UPL): 1 rruga nga SimBrief, 2 të dhënat e ngritjes, 3 PERF INIT. Përdor uplink-et e vetë FMC-së; përgjigjja te L:B744_UPL_R (-1 gabim).
    if (typeof WTB748CduInstrument !== "undefined") bej("dergoTablet", () => {
        const proto = WTB748CduInstrument.prototype, update = proto.Update, L = n => SimVar.GetSimVarValue("L:B744_" + n, "number") || 0, R = v => SimVar.SetSimVarValue("L:B744_UPL_R", "number", v);
        const nis = async (fms, bus, k) => {
            if (k === 1) {
                const id = Math.round(L("SB_ID")); if (id <= 0) return R(-1); BoeingMsfsUserSettings.getManager(bus).getSetting("boeingMsfsSimbriefUserID").set(id);
                const gati = await fms.requestRouteUplink(1); if (!gati) return R(-1); const t0 = Date.now(), pr = () => { if (fms.pendingRouteUplinks.get()[1]) R(1); else if (Date.now() - t0 > 20000) R(-1); else setTimeout(pr, 500); }; pr();
            } else if (k === 2) {
                const v1 = L("UPL_V1"), vr = L("UPL_VR"), v2 = L("UPL_V2"), gw = L("UPL_GW"); if (!(v1 >= 90 && v1 <= vr && vr <= v2 && gw > 380000 && gw <= 875000)) return R(-1);
                bus.getPublisher().pub("efb_send_takeoff_data", { v1, vr, v2, togw: gw, flapSetting: L("UPL_FL") === 10 ? 10 : 20, thrustRating: ["TO", "TO 1", "TO 2"][L("UPL_DR")] || "TO", assumedTemperature: 0 }, true); R(2);
            } else if (k === 3) {
                const z = L("UPL_ZFW"), r = L("UPL_RES"), ci = L("UPL_CI"), c = L("UPL_CRZ"), g = L("UPL_CG"), P = fms.performancePlanProxy; if (!(z > 350000 && z <= 640000)) return R(-1);
                P.manualZfw.set(z); if (r > 0) P.reserveFuel.set(r); P.costIndex.set(ci); if (c >= 1000 && c <= 45100) P.cruiseAltitude.set(c); if (g > 5 && g < 40) P.takeoffCg.set(g); R(3);
            }
        };
        B744_400.nis = nis;
        proto.Update = function (...args) {
            const x = update.apply(this, args); if (this.iauIndex !== 1 || !this.fms || Date.now() < (this.b744UplNext || 0)) return x; this.b744UplNext = Date.now() + 250;
            const k = L("UPL"); if (k > 0) { SimVar.SetSimVarValue("L:B744_UPL", "number", 0); nis(this.fms, this.bus, k).catch(e => { console.error("B744 uplink", e); R(-1); }); } return x;
        };
    });
    // hapi i ngjitjes: RVSM si vlerë fillestare dhe pas fshirjes (NG FMC f. 57)
    if (typeof definitions !== "undefined" && definitions.stepSize) definitions.stepSize.defaultValue = "RVSM";
    if (typeof B748VnavPage !== "undefined") bej("rvsm", () => { [[B748VnavPage, "CruiseStepSizeField"], [B748PerfInitPage, "StepSizeField"]].forEach(([C, k]) => { const P = C.prototype, r = P.render; P.render = function () { const f = this[k]; if (f && !f.b744) { f.b744 = true; f.options.onDelete = async () => { this.perfPlan.stepSize.set("RVSM"); return true; }; } return r.call(this); }; }); });
    // PROGRESS 2: era, TAS/SAT, karburanti i harxhuar dhe sasitë (manuali f. 339)
    if (typeof B748ProgPage !== "undefined") bej("progres", () => { const P = B748ProgPage.prototype, r = P.render, oi = P.onInit, v = (n, u) => Number(SimVar.GetSimVarValue(n, u)) || 0, d = "[d-text]", s = "[s-text]";
        P.onInit = function () { oi.call(this); this.addBinding(this.bus.getSubscriber().on("simTime").atFrequency(0.5).handle(() => this.invalidate())); };
        P.render = function () { const g = r.call(this), p = g[1], tas = v("AIRSPEED TRUE", "knots"), w = v("AMBIENT WIND VELOCITY", "knots"), dir = v("AMBIENT WIND DIRECTION", "degrees"), a = (dir - v("PLANE HEADING DEGREES TRUE", "degrees")) * Math.PI / 180, h = Math.round(w * Math.cos(a)), x = Math.round(w * Math.sin(a)), sat = Math.round(v("AMBIENT TEMPERATURE", "celsius")), K = this.gameUnitSub.get() === UnitType.KILOGRAM ? .45359237 : 1, q = z => (z * K / 1000).toFixed(1).padStart(5), U = [1, 2, 3, 4].map(i => v("L:B744_FU_" + i, "number")), T = U.reduce((m, n) => m + n, 0);
            if (tas >= 100) { p[1] = [" H/WIND", "X/WIND", "WIND"]; p[2] = [(h < 0 ? "T " : "H ") + Math.abs(h) + d + "KT" + s, (x < 0 ? "L " : "R ") + Math.abs(x) + d + "KT" + s, String(Math.round(dir) % 360 || 360).padStart(3, "0") + "°/" + String(Math.round(w)).padStart(3)]; if (h < 0) p[1][0] = " T/WIND"; } else { p[1] = [""]; p[2] = [""]; }
            p[5] = [" TAS", "SAT", "FUEL USED"]; p[6] = [Math.round(Math.max(100, tas)) + d + "KT" + s, (sat > 0 ? "+" : "") + sat + d + "°C" + s, "TOT" + s + " " + q(T) + d];
            p[7] = ["   1     2     3     4"]; p[8] = [U.map(q).join(" ")]; p[9] = [""]; p[10] = ["", "", "FUEL QTY"]; p[11] = [" TOTALIZER", "CALCULATED"]; p[12] = [q(v("FUEL TOTAL QUANTITY WEIGHT", "pounds")), q(v("L:B744_FCAL", "number"))]; return g; }; });
    // AOM f.397. Ruajmë zgjedhjen në plan, veçmas në ACT dhe MOD.
    // VNAV përdor SEL për shpejtësinë dhe për rindërtimin e profilit vertikal.
    if (typeof definitions !== "undefined" && definitions.speedCruiseMode) {
        definitions.b744Lrc = { defaultValue: false, differentiateInModPlan: true };
    }
    if (typeof B748VnavPage !== "undefined") bej("lrc", () => {
        const P = B748VnavPage.prototype, render = P.render, edit = P.onCruiseSpeedModified;
        const mach = (engine, weight, altitude) => {
            if (!(weight > 0 && altitude > 0)) return null;
            const m = engine.getLongRangeCruiseMach(weight, altitude);
            return Number.isFinite(m) && m > 0 ? Math.round(m * 1000) / 1000 : null;
        };
        const selected = plan => plan.b744Lrc.get() && plan.speedCruiseMode.get() === SpeedMode.SEL;
        const refresh = (plan, engine, weight) => {
            if (!selected(plan)) return;
            const m = mach(engine, weight, plan.cruiseAltitude.get());
            if (m && m !== plan.speedCruiseSelectMach.get()) plan.speedCruiseSelectMach.set(m);
        };
        const manager = FmsSpeedManager.prototype, update = manager.updateData;
        manager.updateData = function (...args) {
            refresh(this.performancePlan, this.engineData, this.grossWeight.get());
            return update.apply(this, args);
        };
        P.onCruiseSpeedModified = function (...args) {
            if (this.perfPlan.b744Lrc.get()) this.perfPlan.b744Lrc.set(false);
            return edit.apply(this, args);
        };
        P.render = function () {
            const pages = render.call(this), c = pages[1], row = c.find(x => x[1] === "LRC>[disabled]");
            if (!row) return pages;
            const plan = this.perfPlan;
            if (row[0] === "<RTA PROGRESS[disabled]") {
                if (!this.b744Rta) this.b744Rta = PageLinkField.createLink(this, "<RTA PROGRESS", "/prog#3");
                row[0] = this.b744Rta;
            }
            if (selected(plan)) {
                c[3][0] = " LRC SPD";
                row[1] = "";
            } else {
                if (!this.b744L) this.b744L = new PageLinkField(this, { label: "LRC>", onSelected: async () => {
                    const m = mach(this.vnavPageProps.engineData, Number(SimVar.GetSimVarValue("TOTAL WEIGHT", "pounds")), plan.cruiseAltitude.get());
                    if (!m) return false;
                    edit.call(this, null, m);
                    plan.speedCruiseMode.set(SpeedMode.SEL);
                    plan.b744Lrc.set(true);
                    this.invalidate();
                    return true;
                } });
                row[1] = this.b744L;
            }
            return pages;
        };
    });
    // POS REPORT: renditja nga XP12 Ultimate/Sparky. ATA ruhet vetëm kur
    // LNAV kalon te pika pasuese. Nuk e zëvendësojmë me një ETA të parashikuar.
    if (typeof B748Cdu !== "undefined") bej("posReport", () => {
        const last = new WeakMap();
        const utc = seconds => Number.isFinite(seconds) && seconds >= 0
            ? new Date(seconds * 1000).toISOString().slice(11, 16).replace(":", "") + "Z" : "----Z";
        const ident = leg => leg && !BoeingFmsUtils.isDiscontinuityLeg(leg.leg.type) ? leg.name : null;
        class PositionReport extends BoeingFmcPage {
            // Simulatori nuk ka rrjet ACARS: raporti ruhet te tableti (Plani), nuk niset në internet.
            dergo(r) {
                if (!r) return "";
                const k = r[0] + r[4];
                if (this.derguar === k) return "SENT";
                if (!this.fSend) this.fSend = new PageLinkField(this, { label: "SEND>", onSelected: async () => {
                    let L = []; try { L = JSON.parse(GetStoredData("FOSSWINGS_B744_POSREP") || "[]"); } catch (e) { L = []; }
                    const z = SimVar.GetGlobalVarValue("ZULU TIME", "seconds");
                    SetStoredData("FOSSWINGS_B744_POSREP", JSON.stringify([{ z, r: this.fSend.r }].concat(Array.isArray(L) ? L : []).slice(0, 8)));
                    this.derguar = this.fSend.k; this.invalidate(); return true;
                } });
                this.fSend.r = r; this.fSend.k = k;
                return this.fSend;
            }
            onInit() {
                super.onInit();
                this.metric = ConsumerSubject.create(this.bus.getSubscriber().on("game_units_metric"), false);
                this.addBinding(this.metric);
                this.addBinding(this.bus.getSubscriber().on("simTime").atFrequency(1).handle(() => this.invalidate()));
            }
            render() {
                const f = this.fms, plan = f.hasPrimaryFlightPlan() && f.getPrimaryFlightPlan();
                const state = last.get(f), i = plan && plan.activeLateralLeg;
                const prev = plan && i > 0 && plan.tryGetLeg(i - 1);
                const to = index => {
                    const leg = plan && plan.tryGetLeg(index), name = ident(leg);
                    const pred = name && f.activeRoutePredictor.getPredictionsForLeg(index);
                    return [name || "-----", utc(pred && pred.valid ? pred.estimatedTimeOfArrival : NaN)];
                };
                const read = (n, u) => Number(SimVar.GetSimVarValue(n, u));
                const alt = Math.round(read("INDICATED ALTITUDE", "feet"));
                const ta = f.activePerformancePlan.transitionAltitude.get();
                const altitude = ta && alt >= ta ? "FL" + String(Math.round(alt / 100)).padStart(3, "0") : String(alt);
                const speed = read("AIRSPEED MACH", "mach").toFixed(2).replace(/^0/, "");
                const temp = Math.round(read("AMBIENT TEMPERATURE", "celsius")) + "°C";
                const wind = String(Math.round(read("AMBIENT WIND DIRECTION", "degrees")) % 360 || 360).padStart(3, "0")
                    + "°/" + Math.round(read("AMBIENT WIND VELOCITY", "knots"));
                const fuel = read("FUEL TOTAL QUANTITY WEIGHT", "pounds") * (this.metric.get() ? .45359237 : 1);
                return [[["", "", "POS REPORT"], [" LAST", "ATA"],
                    [ident(prev) || "-----", state && state.leg === prev ? utc(state.time) : "----Z"],
                    [" ALT", "SPD"], [altitude, speed], [" TO", "ETA"], to(i),
                    [" NEXT", "EST ETA"], to(i + 1), [" TEMP", "FUEL", "WIND"],
                    [temp, (fuel / 1000).toFixed(1), wind], ["", "------------ ATC"], ["", this.dergo(ident(prev) ? [ident(prev), state && state.leg === prev ? utc(state.time) : "----Z", altitude, speed, ...to(i), ...to(i + 1), temp, (fuel / 1000).toFixed(1), wind] : null)]]];
            }
        }
        const proto = B748Cdu.prototype, init = proto.initialiseFmcScreen;
        proto.initialiseFmcScreen = function () {
            init.call(this);
            if (!this.fmcScreen || this.b744PosSub) return;
            this.fmcScreen.addPageRoute("/pos-report", PositionReport);
            const f = this.props.fms;
            let previous;
            this.b744PosSub = this.props.bus.getSubscriber().on("lnavdata_nominal_leg_index").whenChanged().handle(index => {
                if (!f.hasPrimaryFlightPlan()) return;
                const plan = f.getPrimaryFlightPlan();
                const leg = index > 0 && plan.tryGetLeg(index - 1);
                if (leg && previous === leg && ident(leg)) {
                    last.set(f, { leg, time: SimVar.GetGlobalVarValue("ZULU TIME", "seconds") });
                } else last.delete(f);
                previous = index >= 0 && plan.tryGetLeg(index);
            });
        };
        const prog = B748ProgPage.prototype, render = prog.render;
        prog.render = function () {
            const pages = render.call(this);
            if (!this.b744Report) this.b744Report = PageLinkField.createLink(this, "<POS REPORT", "/pos-report");
            pages[0][12][0] = this.b744Report;
            return pages;
        };
    });
    // AOM f.394. Një kufi minimal nuk pengon ngjitjen. Ruajmë shpejtësitë
    // dhe nuk prekim segmentet e kaluara, zbritjen ose afrimin e ndërprerë.
    if (typeof B748VnavPage !== "undefined") bej("clbDir", () => {
        const P = B748VnavPage.prototype, render = P.render, A = AltitudeRestrictionType;
        const targets = page => {
            const fms = page.fms, limit = page.mcpAlt.get() * .3048;
            if (!fms.isRouteActivated(1) || !(limit > 0)) return [];
            const plan = fms.getPlanForFmcRender(), result = [];
            for (let i = Math.max(0, plan.activeLateralLeg); i < plan.length; i++) {
                const leg = plan.tryGetLeg(i);
                if (!leg || (leg.flags & LegDefinitionFlags.MissedApproach)) continue;
                const v = leg.verticalData;
                if (v.phase !== VerticalFlightPhase.Climb || ![A.At, A.AtOrBelow, A.Between].includes(v.altDesc)) continue;
                const top = v.altDesc === A.Between ? Math.max(v.altitude1, v.altitude2) : v.altitude1;
                if (top < limit - .01) result.push(i);
            }
            return result;
        };
        P.render = function () {
            const pages = render.call(this), row = pages[0].find(x => x[1] === "CLB DIR>[disabled]");
            if (!row) return pages;
            if (!this.b744ClbDir) this.b744ClbDir = new PageLinkField(this, { label: "CLB DIR>", onSelected: async () => {
                const indices = targets(this);
                if (!indices.length) return false;
                for (const i of indices) {
                    if (!this.fms.setUserConstraint(i, {
                        phase: VerticalFlightPhase.Climb, altDesc: A.Unused, altitude1: 0, altitude2: 0,
                        displayAltitude1AsFlightLevel: false, displayAltitude2AsFlightLevel: false,
                        isAltitude1TempCompensated: false, isAltitude2TempCompensated: false
                    })) throw BoeingFmcErrorKeys.GenericInvalidEntry;
                }
                this.invalidate();
                return true;
            } });
            row[1] = targets(this).length ? this.b744ClbDir : "";
            return pages;
        };
    });
    // ENG OUT dhe RTA (AOM f. 340, 393-397). Zgjedhjet ruhen në plan që MOD, EXEC dhe ERASE të punojnë si te fushat e tjera.
    // Vlera e fundit automatike ruhet pranë tyre: nëse shpejtësia nuk është më ajo, e ka ndryshuar ekuipazhi.
    if (typeof definitions !== "undefined" && definitions.speedCruiseMode) Object.assign(definitions, {
        b744Eo: { defaultValue: false, differentiateInModPlan: true }, b744EoV: { defaultValue: 0, differentiateInModPlan: true },
        b744Rta: { defaultValue: "", differentiateInModPlan: true }, b744RtaM: { defaultValue: 0, differentiateInModPlan: true }, b744RtaMax: { defaultValue: .88, differentiateInModPlan: true }, b744RtaPrev: { defaultValue: "" }, b744To: { defaultValue: "" } });
    // Tavani me motor të fikur: LLOGARITJE jona, jo tabelë e Boeing-ut. Shtytja CON kundrejt rezistencës sipas cfg-ve tona,
    // +4 % rezistencë për çdo motor të fikur (rrotullim i lirë dhe timon) dhe 100 ft/min rezervë.
    const isa = (h, d) => { const T = Math.max(216.65, 288.15 - .0019812 * h), p = h < 36089 ? Math.pow(T / 288.15, 5.2559) : .22336 * Math.exp((36089 - h) / 20806); return { p, T: T + d }; };
    const kMach = (c, h) => { const p = isa(h, 0).p; return Math.sqrt(5 * (Math.pow((Math.pow(1 + .2 * Math.pow(c / 661.47, 2), 3.5) - 1) / p + 1, 1 / 3.5) - 1)); };
    const eoCas = w => Math.round(ref30(w) + 100);          // NG FMC f. 56: FMC-ja klasike përdor VREF+100
    const tepria = (w, h, d, nr) => { const { p, T } = isa(h, d), M = kMach(eoCas(w), h), r = 1 + .2 * M * M, dt = p * Math.pow(r, 3.5), th = Math.sqrt(T * r / 288.15), a = Math.sqrt(1.4 * 287.05 * T) * 3.28084;
        const cn = con(T * r - 273.15, h, eoCas(w)) / th, F1 = l2(m.N, m.M, m.T, cn, M) * m.S * dt - a * M * l2(m.N, m.M, m.A, cn, M) * m.I * dt / th / 32.174;
        const q = 1481.35 * p * M * M * 5650, cl = w / q, D = (MT.aero.clcd[0][1] + cl * cl / (Math.PI * 211.4 * 211.4 / 5650 * MT.aero.e)) * q * (1 + .04 * (4 - nr)); return (F1 * nr - D) * a * M * 60 / w - 100; };
    const eoAlt = (w, d = 0, nr = 3) => { let lo = 0, hi = 45100; if (tepria(w, hi, d, nr) >= 0) return hi; for (let i = 0; i < 16; i++) { const h = (lo + hi) / 2; if (tepria(w, h, d, nr) >= 0) lo = h; else hi = h; } return Math.floor(lo / 100) * 100; };
    const sv = (n, u) => Number(SimVar.GetSimVarValue(n, u)) || 0, peshaTani = () => sv("TOTAL WEIGHT", "pounds");
    const eoTani = w => { const h = sv("PRESSURE ALTITUDE", "feet"), nr = [1, 2, 3, 4].filter(i => sv("ENG COMBUSTION:" + i, "bool")).length; return eoAlt(w, sv("SIM ON GROUND", "bool") ? 0 : Math.max(-30, Math.min(35, sv("AMBIENT TEMPERATURE", "celsius") + 273.15 - isa(h, 0).T)), Math.max(1, Math.min(3, nr || 3))); };
    // RTA: shpejtësia mesatare mbi tokë që duhet, minus erën mesatare që parashikon vetë FMC-ja për atë rrugë.
    const rtaMach = i => { const era = i.dtg / (i.eta / 3600) - i.mach * i.a, lim = x => Math.max(i.min, Math.min(Math.max(i.max, i.min), x)), nga = M => i.dtg / Math.max(50, M * i.a + era) * 3600;
        let M = i.koha > 0 ? lim((i.dtg / (i.koha / 3600) - era) / i.a) : lim(9); if (i.lloji === "A" && nga(i.econ) >= i.koha) M = lim(i.econ); if (i.lloji === "B" && nga(i.econ) <= i.koha) M = lim(i.econ); return { mach: Math.round(M * 1000) / 1000, eta: nga(M) }; };
    const rtaLexo = s => { try { return s ? JSON.parse(s) : null; } catch (e) { return null; } };
    const deriNe = (t, tani) => { let d = (t - tani) % 86400; if (d < -43200) d += 86400; if (d > 43200) d -= 86400; return d; };
    const mbyllRta = p => { if (p.b744Rta.get()) { p.b744RtaPrev.set(p.b744Rta.get()); p.b744Rta.set(""); } p.b744RtaM.set(0); };
    const econKthe = (p, clb) => { if (clb) { p.speedClimbSelectCas.set(null); p.speedClimbSelectMach.set(null); p.speedClimbMode.set(SpeedMode.ECON); } p.speedCruiseSelectCas.set(null); p.speedCruiseSelectMach.set(null); p.speedCruiseMode.set(SpeedMode.ECON); };
    const eoClb = p => p.b744Eo.get() && p.speedClimbMode.get() === SpeedMode.SEL && p.speedClimbSelectCas.get() === p.b744EoV.get() && !p.speedClimbSelectMach.get();
    const eoCrz = p => p.b744Eo.get() && !p.b744Lrc.get() && p.speedCruiseMode.get() === SpeedMode.SEL && p.speedCruiseSelectCas.get() === p.b744EoV.get() && !p.speedCruiseSelectMach.get();
    const rtaCrz = p => !!p.b744RtaM.get() && p.speedCruiseMode.get() === SpeedMode.SEL && p.speedCruiseSelectMach.get() === p.b744RtaM.get();
    const eoVe = (p, V, clb, crz) => { if (clb) { p.speedClimbMode.set(SpeedMode.SEL); p.speedClimbSelectMach.set(null); p.speedClimbSelectCas.set(V); } if (crz) { p.b744Lrc.set(false); p.speedCruiseMode.set(SpeedMode.SEL); p.speedCruiseSelectMach.set(null); p.speedCruiseSelectCas.set(V); } };
    window.B744_400.eo = { eoCas, eoAlt, tepria, kMach, rtaMach, deriNe };
    // T/O i planifikuar (AOM f. 340): në tokë, orët e mbërritjes numërohen nga kjo orë dhe jo nga tani. Vlen edhe për ND-në.
    const toVonesa = (to, ms, ne_toke) => { if (to === "" || to === null || to === undefined || !ne_toke) return 0; const d = deriNe(Number(to), ms / 1000 % 86400); return d > 0 ? d * 1000 : 0; };
    window.B744_400.eo.toVonesa = toVonesa;
    if (typeof BoeingFlightPlanPredictionsProvider !== "undefined") bej("ngritjaPlan", () => { const P = BoeingFlightPlanPredictionsProvider.prototype, u = P.updatePredictionsInternal; P.updatePredictionsInternal = function (...a) {
        const o = this.simTimeValue, t = o.get(), v = toVonesa(this.performancePlanRepository.getActivePlan().b744To.get(), t, sv("SIM ON GROUND", "bool")); if (!v) return u.apply(this, a);
        this.simTimeValue = { get: () => t + v }; try { return u.apply(this, a); } finally { this.simTimeValue = o; } }; });
    const rtaPika = (fms, emri) => { if (!fms.hasPrimaryFlightPlan()) return -1; const plan = fms.getPrimaryFlightPlan(); for (let i = Math.max(0, plan.activeLateralLeg); i < plan.length; i++) { const g = plan.tryGetLeg(i); if (g && !(g.flags & LegDefinitionFlags.MissedApproach) && g.name === emri) return i; } return -1; };
    if (typeof FmsSpeedManager !== "undefined" && typeof WTB748CduInstrument !== "undefined") bej("engOut", () => {
        const P = FmsSpeedManager.prototype, u = P.updateData;
        P.updateData = function (...args) {
            const p = this.performancePlan, w = this.grossWeight.get();
            if (p.b744To.get() !== "" && !sv("SIM ON GROUND", "bool")) p.b744To.set("");          // ora e planit vlen vetëm deri në ngritje
            if (p.b744Eo.get()) { const V = eoCas(w); if (w > 0 && V !== p.b744EoV.get()) { const c = eoClb(p), k = eoCrz(p); p.b744EoV.set(V); eoVe(p, V, c, k); } }
            else if (this.b744Fms) this.b744RtaLlog(p);
            return u.apply(this, args);
        };
        P.b744RtaLlog = function (p) {
            const r = rtaLexo(p.b744Rta.get()), fms = this.b744Fms; if (!r || r.t === null || r.t === undefined) return;
            if (p.b744RtaM.get() && !rtaCrz(p) || p.b744Lrc.get()) return mbyllRta(p);          // ekuipazhi zgjodhi shpejtësi tjetër
            const i = rtaPika(fms, r.f); if (i < 0) { if (fms.hasPrimaryFlightPlan()) { const kishte = rtaCrz(p); mbyllRta(p); if (kishte) econKthe(p); } return; }
            if (this.fmsPhase.get() !== FmsOperatingPhase.CRUISE) return;
            const q = fms.activeRoutePredictor.getPredictionsForLeg(i), tani = SimVar.GetGlobalVarValue("ZULU TIME", "seconds"), abs = Date.now(); if (this.b744RtaT && abs - this.b744RtaT < 10000) return;
            if (!q || !q.valid || !(q.distance > 0)) return; const dtg = q.distance / 1852, eta = deriNe(q.estimatedTimeOfArrival % 86400, tani); if (!(eta > 60)) return;
            this.b744RtaT = abs; const h = p.cruiseAltitude.get() || 35000, a = 38.967854 * Math.sqrt(sv("AMBIENT TEMPERATURE", "celsius") + 273.15), now = p.speedCruiseMode.get() === SpeedMode.SEL ? p.speedCruiseSelectMach.get() : p.speedCruiseEconMach.get();
            const z = rtaMach({ dtg, eta, koha: deriNe(r.t, tani), a, mach: now || .85, econ: p.speedCruiseEconMach.get() || .85, max: p.b744RtaMax.get(), min: kMach(this.speedData.getHoldingSpeed(0, this.grossWeight.get(), h), h), lloji: r.k });
            if (!Number.isFinite(z.mach) || z.mach === p.b744RtaM.get()) return; p.b744RtaM.set(z.mach); p.speedCruiseSelectCas.set(null); p.speedCruiseSelectMach.set(z.mach); p.speedCruiseMode.set(SpeedMode.SEL);
        };
        const C = WTB748CduInstrument.prototype, up = C.Update; C.Update = function (...a) { if (this.speedManager && !this.speedManager.b744Fms) this.speedManager.b744Fms = this.fms; return up.apply(this, a); };
        const V = B748VnavPage.prototype, r = V.render, t = V.calculateSpeedString;
        V.calculateSpeedString = function (mode, cas, mach) { const s = t.call(this, mode, cas, mach), p = this.perfPlan, f = this.screen.currentSubpageIndex.get(); if (mode !== FmsSpeedMode.CAS && mode !== FmsSpeedMode.MACH) return s;
            const eo = p.b744Eo.get() ? "E/O" : ""; if (f === 1) return eoClb(p) ? eo : eo ? eo + " " + s : s; if (f !== 2) return s;
            return p.b744Lrc.get() ? (eo ? eo + " LRC" : "LRC") : eoCrz(p) ? eo : rtaCrz(p) ? "RTA" : eo ? eo + " " + s : s; };
        const fl = (self, h) => BoeingFmcFormatters.Altitude("display", self.perfPlan.transitionAltitude)(h);
        V.render = function () {
            const nj = this.perfPlan.speedCruiseSelectMach.get() ? "mach" : this.perfPlan.speedCruiseSelectCas.get() ? "cas" : null; if (nj && this.cruiseSelSpeedUnit.get() !== nj) this.cruiseSelSpeedUnit.set(nj);          // faqja e di njësinë vetëm kur shkruan ekuipazhi
            const g = r.call(this), p = this.perfPlan, eo = p.b744Eo.get(), w = peshaTani() || 600000;
            if (!this.b744Eo) {
                const link = (label, f) => new PageLinkField(this, { label, onSelected: async () => { f(); this.invalidate(); return true; } });
                this.b744Eo = link("ENG OUT>", () => { const W = peshaTani() || 600000, k = eoCas(W), tav = eoTani(W), c = p.cruiseAltitude.get(); mbyllRta(p); p.b744Eo.set(true); p.b744EoV.set(k); eoVe(p, k, true, true); if (c !== null && c > tav) p.cruiseAltitude.set(tav); });
                this.b744All = link("ALL ENG>", () => { p.b744Eo.set(false); p.b744EoV.set(0); p.b744Lrc.set(false); econKthe(p, true); });
                this.b744EoClb = link("<E/O SPD", () => eoVe(p, p.b744EoV.get(), true, false)); this.b744EoCrz = link("<E/O SPD", () => eoVe(p, p.b744EoV.get(), false, true));
                const T = this.TitleField.options.formatter, of = T.format; T.format = v => { const s = of(v); return p.b744Eo.get() ? s.replace("CRZ DES", "D/D") : s; };
            }
            for (const c of [g[0], g[1]]) { const x = c.find(y => y[1] === "ENG OUT>[disabled]"); if (x) x[1] = eo ? this.b744All : p.cruiseAltitude.get() === null ? "" : this.b744Eo; }
            if (eo) { const tav = fl(this, eoTani(w)), c = g[0], k = g[1];
                if (c[7][1] === "MAX ANGLE") { c[7][1] = "MAX ALT"; c[8][1] = tav; } if (c[4][0]) { if (eoClb(p)) { c[3][0] = " E/O SPD"; c[10][0] = ""; } else c[10][0] = this.b744EoClb; }
                if (k[4][0]) { if (eoCrz(p)) { k[3][0] = " E/O SPD"; k[10][0] = ""; } else k[10][0] = this.b744EoCrz; k[7][1] = "MAX"; k[8][1] = tav; }
                const h = sv("INDICATED ALTITUDE", "feet"), z = p.cruiseAltitude.get(), vs = sv("VERTICAL SPEED", "feet per minute");
                if (z && h > z + 300 && this.flightPhase.get() === FmsOperatingPhase.CRUISE) { k[3][1] = "TO " + fl(this, z); const m = vs < -100 ? (h - z) / -vs : 0, o = (SimVar.GetGlobalVarValue("ZULU TIME", "seconds") + m * 60) % 86400;
                    k[4][1] = m ? String(Math.floor(o / 3600)).padStart(2, "0") + String(Math.floor(o / 60) % 60).padStart(2, "0") + "z/" + String(Math.round(m / 60 * sv("GROUND VELOCITY", "knots"))).padStart(4) + "[d-text]NM[s-text]" : "----z/----NM"; } }
            else if (rtaCrz(p) && g[1][4][0]) g[1][3][0] = " RTA SPD";
            return g;
        };
    });
    if (typeof B748ProgPage !== "undefined") bej("rta", () => {
        const P = B748ProgPage.prototype, r = P.render, gab = () => Promise.reject(BoeingFmcErrorKeys.GenericInvalidEntry);
        const ora = t => { const x = Math.round((((t % 86400) + 86400) % 86400) / 6) % 14400; return String(Math.floor(x / 600)).padStart(2, "0") + String(Math.floor(x % 600 / 10)).padStart(2, "0") + "." + x % 10; };
        P.render = function () {
            const g = r.call(this), fms = this.fms; if (!fms) return g; const p = fms.activePerformancePlan, c = g[2], z = rtaLexo(p.b744Rta.get()), i = z ? rtaPika(fms, z.f) : -1;
            if (!this.b744R) {
                const ve = o => { p.b744Rta.set(JSON.stringify(o)); this.invalidate(); return true; }, hiq = async () => { const k = rtaCrz(p); mbyllRta(p); if (k) econKthe(p); this.screen.clearScratchpad(); this.invalidate(); return true; };
                const fushe = (parse, f, onDelete) => { const x = new TextInputField(this, { formatter: { parse, format: s => s, nullValueString: "" }, onModified: async v => { f(v); this.invalidate(); return true; }, onDelete }); return x; };
                this.b744R = {
                    fix: fushe(s => { if (!fms.hasPrimaryFlightPlan() || !/^[A-Z0-9]{1,7}$/.test(s)) return null; const k = rtaPika(fms, s), tod = fms.vnavData.todLegIndex.get(), toc = fms.vnavData.tocLegIndex.get(); return k < 0 || tod > 0 && k > tod || toc > 0 && k < toc ? null : s; }, s => { p.b744RtaM.set(0); ve({ f: s, t: null, k: "" }); }, hiq),
                    koha: fushe(s => { const o = rtaLexo(p.b744Rta.get()), q = /^(\d{2})(\d{2})(?:\.(\d)?)?([AB])?$/.exec(s); return !o || !q || +q[1] > 23 || +q[2] > 59 ? null : Object.assign({}, o, { t: q[1] * 3600 + q[2] * 60 + (q[3] || 0) * 6, k: q[4] || "" }); }, o => { p.b744Eo.get() && (p.b744Eo.set(false), p.b744EoV.set(0), econKthe(p, true)); p.b744Lrc.set(false); p.b744RtaM.set(0); p.speedCruiseMode.get() === SpeedMode.SEL && econKthe(p); ve(o); }, hiq),
                    to: fushe(s => { const q = /^(\d{2})(\d{2})(?:\.(\d)?)?$/.exec(s); return !q || +q[1] > 23 || +q[2] > 59 ? null : q[1] * 3600 + q[2] * 60 + (q[3] || 0) * 6; }, v => p.b744To.set(String(v)), async () => { p.b744To.set(""); this.screen.clearScratchpad(); this.invalidate(); return true; }),
                    max: fushe(s => { const M = /^\.\d{1,3}$/.test(s) ? +s : 0; return M >= .1 && M <= .99 ? M : null; }, M => p.b744RtaMax.set(M), async () => { p.b744RtaMax.set(.88); this.screen.clearScratchpad(); this.invalidate(); return true; }),
                    para: new PageLinkField(this, { label: "PRIOR RTA>", onSelected: async () => { const s = p.b744RtaPrev.get(), o = rtaLexo(s); if (!o || rtaPika(fms, o.f) < 0) return gab(); p.b744RtaM.set(0); return ve(o); } }),
                    fshi: new PageLinkField(this, { label: "<ERASE", onSelected: async () => { await fms.cancelMod(); this.invalidate(); return true; } })
                };
            }
            const R = this.b744R, q = i >= 0 && fms.activeRoutePredictor.getPredictionsForLeg(i), mod = fms.planInMod.get();
            R.fix.takeValue(z ? z.f : "-----"); R.koha.takeValue(z ? (z.t === null || z.t === undefined ? "----.-" : ora(z.t)) + "z" + z.k : null); R.max.takeValue(p.b744RtaMax.get().toFixed(3).slice(1));
            c[0][2] = (mod ? "MOD" : "ACT") + " RTA PROGRESS"; c[1] = [" FIX", "RTA"]; c[2] = [R.fix, R.koha]; c[3] = [" RTA SPD", "ALT ETA"];
            c[4] = [rtaCrz(p) ? p.b744RtaM.get().toFixed(3).slice(1) : "", q && q.valid ? BoeingFmcFormatters.Altitude("display", p.transitionAltitude)(Math.round(q.altitude * 3.28084)) + "/" + ora(q.estimatedTimeOfArrival) + "z" : ""];
            const toke = !!sv("SIM ON GROUND", "bool"), T0 = p.b744To.get(); R.to.takeValue(T0 === "" ? "----.-z" : ora(Number(T0)) + "z"); c[5] = ["", toke ? "T/O" : ""]; c[6] = ["", toke ? R.to : ""]; c[7] = [""]; c[8] = [""]; c[9] = [" MAX SPD"]; c[10] = [R.max]; c[11] = ["-".repeat(24)]; c[12] = [mod ? R.fshi : "", p.b744RtaPrev.get() ? R.para : ""];
            return g;
        };
    });
    // AOM f.196: HDG lart si parazgjedhje. Zgjedhja TRK mbetet funksionale.
    if (typeof boeingMsfsUserSettings !== "undefined") {
        const mode = boeingMsfsUserSettings.find(x => x.name === "boeingMsfsNdHdgTrkUpMode");
        if (mode) mode.defaultValue = BoeingNdHdgTrkUpMode.HDG;
    }
    // AOM f.196: harku tregon pjesën e 1000 ft. Teksti dhe alarmet vijnë nga RA e instrumentit.
    if (typeof RadioAltimeter !== "undefined") bej("ra400", () => {
        const proto = RadioAltimeter.prototype, render = proto.render;
        proto.render = function () {
            const node = render.call(this);
            const arc = this.quantisedRadioAltitude.map(h => Math.min(1, Math.max(0, h / 1000)) * 2 * Math.PI * 43 + " 271");
            const settings = CockpitUserSettings.getManager(this.props.bus);
            const marker = MappedSubject.create(([mode, dh]) => mode === MinimumsMode.RA && dh > 0 && dh <= 1000
                ? "rotate(" + dh * .36 + " 46 46)" : "translate(-100 0)",
                settings.getSetting("minimumsMode"), settings.getSetting("decisionHeightFeet"));
            const ticks = Array.from({ length: 10 }, (_, i) => FSComponent.buildComponent("path",
                { d: "M46 3v5", transform: "rotate(" + i * 36 + " 46 46)" }));
            const scale = FSComponent.buildComponent("svg", { class: "b744-ra-scale", width: 92, height: 92, viewBox: "0 0 92 92" },
                FSComponent.buildComponent("circle", { cx: 46, cy: 46, r: 43, transform: "rotate(-90 46 46)", "stroke-dasharray": arc }),
                ...ticks, FSComponent.buildComponent("path", { d: "M46 4l-4 9h8z", stroke: BoeingColors.green, transform: marker }));
            node.children.push(scale);
            return node;
        };
    });
    // Në figurën e manualit shigjeta duket edhe me erë 4 kt. Ruajmë vlefshmërinë e ND dhe GS.
    if (typeof WindVector !== "undefined") bej("era400", () => {
        const proto = WindVector.prototype, render = proto.render;
        proto.render = function () {
            this.isArrowVisible.destroy();
            this.isArrowVisible = MappedSubject.create(([hide, speed, moving]) => !hide && moving && speed >= 4,
                this.props.ndDataProvider.hideWindVector, this.windSpeedKnots, this.groundSpeedValid);
            return render.call(this);
        };
    });
    // HDG REF TRUE: PFD dhe ND e marrin drejtimin e vërtetë (variacioni 0) dhe shkruajnë TRU. CDU-ja dhe autopiloti nuk preken.
    if (typeof WTB748_PFD !== "undefined" || typeof WTB748_MFD !== "undefined") bej("hdgTrue", () => {
        const g = SimVar.GetSimVarValue; let T = false;
        SimVar.GetSimVarValue = function (n, u, d) {
            if (T) {
                if (n === "MAGVAR") return 0;
                if (n === "PLANE HEADING DEGREES MAGNETIC" || /^HEADING INDICATOR(:|$)/.test(n)) return g("PLANE HEADING DEGREES TRUE", u, d);
                if (/^AUTOPILOT HEADING LOCK DIR/.test(n) && /deg/i.test(u)) return ((g(n, u, d) + g("MAGVAR", "degree")) % 360 + 360) % 360;
            }
            return g(n, u, d);
        };
        setInterval(() => {
            const v = g("L:B744_toggle_switch_position_30", "number") > 0; if (v === T) return; T = v; const a = v ? "MAG" : "TRU", b = v ? "TRU" : "MAG";
            document.querySelectorAll("span, div").forEach(e => { if (!e.children.length && e.textContent === a) e.textContent = b; });
        }, 300);
    });
    const eshte = n => [...document.querySelectorAll("*")].some(e => new RegExp("Index=" + n + "\\b", "i").test((e.getAttribute && (e.getAttribute("Url") || e.getAttribute("url"))) || "")), lv = (n, d) => { const v = Number(SimVar.GetSimVarValue("L:" + n, "number")); return isFinite(v) ? v : d; };
    // Zërat e TCAS (vetëm nga ND-ja e kapitenit) dhe minimumet (vetëm nga PFD-ja e kapitenit): kodi te L:, zëri te sound.xml.
    const thirr = (() => { let t = 0; return (v, k) => { SimVar.SetSimVarValue("L:" + v, "number", 0); clearTimeout(t); setTimeout(() => SimVar.SetSimVarValue("L:" + v, "number", k), 120); t = setTimeout(() => SimVar.SetSimVarValue("L:" + v, "number", 0), 1500); }; })();
    if (typeof WTB748_MFD !== "undefined" && typeof TcasResolutionAdvisoryHostClass !== "undefined") bej("tcasZe", () => {
        const H = TcasResolutionAdvisoryHostClass.prototype, st = H.setState, ca = H.cancel, T = Tcas.prototype, up = T.updateFilteredIntruderAlertLevels; let ta = 0;
        const kodi = (t, fillim) => t === "Climb" ? 2 : t === "Descend" ? 3 : t === "CrossingClimb" ? 12 : t === "CrossingDescend" ? 13 : /Maintain/.test(t) ? 4 : t === "IncreaseClimb" ? 8 : t === "IncreaseDescend" ? 9 : t === "ReversalClimb" ? 10 : t === "ReversalDescend" ? 11 : /^DoNot/.test(t) && fillim ? 5 : 7;
        H.setState = function (tm, p, s, fillim) { const a = this._primaryType, r = st.apply(this, arguments); if (this._primaryType !== a && eshte(1)) thirr("B744_TCAS", kodi(String(this._primaryType), !!fillim)); return r; };
        H.cancel = function () { const a = this._primaryType, r = ca.apply(this, arguments); if (a !== this._primaryType && eshte(1)) thirr("B744_TCAS", 6); return r; };
        T.updateFilteredIntruderAlertLevels = function () { const r = up.apply(this, arguments); let n = 0, ra = 0; this.intrudersFiltered.forEach(i => { const l = i.alertLevel.get(); n += l === TcasAlertLevel.TrafficAdvisory; ra += l === TcasAlertLevel.ResolutionAdvisory; }); if (n > ta && !ra && eshte(1)) thirr("B744_TCAS", 1); ta = n; return r; };
    });
    if (typeof WTB748_PFD !== "undefined" && typeof MinimumsAlertController !== "undefined") bej("minimumet", () => {
        const P = MinimumsAlertController.prototype, on = P.onAlerterStateChanged, up = P.updateAlerterState; let afer = false;
        P.onAlerterStateChanged = function (s) { const r = on.apply(this, arguments); if (s === MinimumsAlerterState.ALERTING && eshte(1)) thirr("B744_MINS", 2); return r; };
        P.updateAlerterState = function () { const r = up.apply(this, arguments), m = this.alertValue.get(); if (m !== null && !this.isOnGround.get()) { const d = this.planeAltitude.get() - m; if (d > 150) afer = false; else if (d <= 80 && d > 20 && !afer) { afer = true; if (eshte(1)) thirr("B744_MINS", 1); } } return r; };
    });
    // FPV, MTRS dhe minimumet: ngjarjet e kabinës kanë numrin e pilotit, PFD-ja origjinale i pret pa numër. Përgjigjet vetëm PFD-ja e atij piloti (cilësimi ndahet vetë me tjetrën).
    if (typeof WTB748_PFD !== "undefined" && typeof EfisEventPublisher !== "undefined") bej("efisPfd", () => {
        const P = EfisEventPublisher.prototype, h = P.handleHEvent;
        P.handleHEvent = function (e) { const m = !this.isMfd && /^B747_8_PFD_(\d)_(FPV|MTRS|Mins_INC|Mins_DEC|Mins_Press)$/.exec(e); if (!m) return h.apply(this, arguments); if (!eshte(+m[1])) return false; this.publish(efisEventMap[m[2]], undefined, false, false); return true; };
    });
    // Baro e F/O: altimetri 2 me STD dhe paravendosje, si ai i kapitenit; PFD-ja 2 lexon altimetrin 2 (747-400: çdo pilot ka baron e vet). Altimetri 3 është ISFD.
    if (typeof AltimeterBaroKeyEventHandler !== "undefined") bej("baroFo", () => {
        const P = AltimeterBaroKeyEventHandler.prototype, i0 = P.init;
        P.init = function () { this.managedAltimeterInfos.forEach(i => { if (i.index === 2) { i.supportStd = true; i.supportBaroPreselect = true; } }); return i0.apply(this, arguments); };
    });
    if (typeof WTB748_PFD !== "undefined" && typeof AdcSystem !== "undefined") bej("baroPfd2", () => {
        const P = AdcSystem.prototype, d0 = P.startDataPublish;
        P.startDataPublish = function () { if (this.altimeterIndex === 1 && eshte(2)) { this.altimeterIndex = 2; const m = this.dataSourceTopicMap; Object.keys(m).forEach(k => { if (/^(indicated_alt|altimeter_baro_\w+)_1$/.test(m[k])) m[k] = m[k].replace(/_1$/, "_2"); }); } return d0.apply(this, arguments); };
    });
    // POS te ND: radialet e VOR-eve të akorduara (nga stacioni deri te avioni) dhe ylli i pozicionit IRS. Avionika 747-8 e ruan butonin, por nuk vizaton asgjë.
    let ndSet = null;
    if (typeof WTB748_MFD !== "undefined" && typeof EfisNdController !== "undefined" && typeof MapPositionTrendVectorLayer !== "undefined") bej("ndPos", () => {
        const C = EfisNdController.prototype; ["initLVarsFromSettings", "handlePosEvent", "handleMapFormatChange"].forEach(k => { const o = C[k]; C[k] = function () { ndSet = this.settings; return o.apply(this, arguments); }; });
        const L = MapPositionTrendVectorLayer.prototype, u0 = L.onUpdated, v = new Float64Array(2), g = new GeoPoint(0, 0), sv = (n, u) => SimVar.GetSimVarValue(n, u);
        L.onUpdated = function (t) {
            const r = u0.apply(this, arguments); if (!ndSet || t - (this.b744t || 0) < 200) return r; this.b744t = t;
            const on = ndSet.getSetting("mapPosShow").get() && /^MAP/.test(ndSet.getSetting("mapFormat").get()); let c = this.b744c;
            if (!on) { if (c) c.style.display = "none"; return r; }
            const d = this.canvasLayerRef.instance.display, pr = this.props.mapProjection, z = pr.getProjectedSize(); if (!d) return r;
            if (!c) { c = this.b744c = document.createElement("canvas"); c.className = "b744-pos"; c.style.cssText = "position:absolute;left:0;top:0"; d.canvas.parentElement.appendChild(c); }
            c.style.display = "block"; if (c.width !== z[0] || c.height !== z[1]) { c.width = z[0]; c.height = z[1]; }
            const x = c.getContext("2d"), p = this.ownAirplanePropsModule.position.get(); x.clearRect(0, 0, z[0], z[1]); x.lineWidth = 2; x.strokeStyle = "#3ed43a";
            [1, 2].forEach(i => {
                if (!sv("NAV HAS NAV:" + i, "bool") || sv("NAV HAS LOCALIZER:" + i, "bool")) return; const a = sv("NAV VOR LATLONALT:" + i, "latlonalt"); if (!a || (!a.lat && !a.long)) return;
                const s = new GeoPoint(a.lat, a.long), b = sv("NAV RADIAL:" + i, "degrees") - sv("NAV MAGVAR:" + i, "degrees"); s.offset(b, s.distance(p), g);
                pr.project(s, v); const X = v[0], Y = v[1]; pr.project(g, v); x.beginPath(); x.moveTo(X, Y); x.lineTo(v[0], v[1]); x.stroke();
            });
            pr.project(p, v); x.strokeStyle = "#f4f2fa"; x.beginPath(); for (let k = 0; k < 3; k++) { const a = Math.PI * k / 3 + Math.PI / 2, dx = 8 * Math.cos(a), dy = 8 * Math.sin(a); x.moveTo(v[0] - dx, v[1] - dy); x.lineTo(v[0] + dx, v[1] + dy); } x.stroke();
            return r;
        };
    });
    // Radio-altimetri: WT e merr rrymën nga <Sensors> i panel.xml; pa të rri "i dështuar" (flamuri RA, pa minimume RA, pa GPWS). E lidhim me qarkun e ADC 1.
    if (typeof RASystem !== "undefined") bej("raRryma", () => {
        const P = RASystem.prototype, u = P.onUpdate;
        P.onUpdate = function () { if (this.powerSource === undefined) { this.powerSource = "elec_circuit_on_133"; this.connectToPower(this.powerSource); } return u.apply(this, arguments); };
    });
    // Qëndrimi vjen nga IRS-ja lazer. Treguesi ATTITUDE INDICATOR i lojës sillet si xhiroskop me ajër dhe rrëzohet me motorët fikur.
    if (typeof AhrsPublisher !== "undefined") bej("qendrimi", () => {
        const P = AhrsPublisher.prototype, g0 = P.getValueFromEntry;
        P.getValueFromEntry = function (e) { if (e.name.startsWith("ATTITUDE INDICATOR ")) e.name = e.name.startsWith("ATTITUDE INDICATOR PITCH") ? "PLANE PITCH DEGREES" : "PLANE BANK DEGREES"; return g0.call(this, e); };
    });
    // IRS: kur avioni niset me motorët ndezur (pistë, ajër), pozicioni jepet vetë, si te 747-8 e lojës; me avion të fikur e vendos piloti te POS INIT.
    if (typeof WTB748_MFD !== "undefined") bej("irsNisja", () => {
        let n = 0, nd = 0; const id = setInterval(() => {
            const g = (v, u) => SimVar.GetSimVarValue(v, u); if (++n > 120) return clearInterval(id); if (!eshte(1) || !(g("E:SIMULATION TIME", "seconds") > 3)) return;
            if (!nd) { nd = 1; [1, 2].forEach(i => SimVar.SetSimVarValue("L:B747_8_MFD_" + i + "_NAV_MODE", "number", 2)); }   // ND nis në MAP; WT ruante modalitetin e fluturimit të kaluar
            if (!g("GENERAL ENG COMBUSTION:1", "bool") || !g("GENERAL ENG COMBUSTION:4", "bool")) return clearInterval(id);
            if ([1, 2, 3].every(i => g("L:WT_IRS_POS_SET_" + i, "bool"))) { if (n > 20) clearInterval(id); return; } SimVar.SetSimVarValue("H:WT_AUTO_SET_IRS_POS", "number", 1);
        }, 1000);
    });
    // Prova e kabinës: gjurma e ekranit (klasat dhe teksti) që tableti të shohë nëse butoni ndryshoi diçka
    setInterval(() => {
        if (!SimVar.GetSimVarValue("L:B744_TSTON", "number")) return; const u = [...document.querySelectorAll("*")].map(e => (e.getAttribute && (e.getAttribute("Url") || e.getAttribute("url"))) || "").find(x => /B744_(CDU|PFD|MFD)\.html/.test(x)), m = u && /B744_(CDU|PFD|MFD)\.html.*Index=(\d)/i.exec(u); if (!m) return;
        let h = 7; const nd = m[1] === "MFD", root = document.getElementById("Mainframe") || document.body; root.querySelectorAll("*").forEach(e => { let s = String((e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className) || "") + ((e.style && (e.style.display + e.style.visibility)) || ""); if (!e.children.length) s += e.textContent || ""; if (nd) s = s.replace(/[\d.:]/g, ""); for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 1000003; });
        if (nd && ndSet) h = (h * 31 + Number(ndSet.getSetting("mapWaypointsDisplay").get()) * 2 + (ndSet.getSetting("mapPosShow").get() ? 1 : 0)) % 1000003;   // vizatimet në canvas nuk kanë tekst
        SimVar.SetSimVarValue("L:B744_SH_" + m[1].toUpperCase() + m[2], "number", h);
    }, 300);
    // Mesazhet e FMC-së te EICAS (FMC MESSAGE); gabimet e shtypjes nuk quhen mesazhe
    if (typeof FmcScratchpad !== "undefined") bej("fmcMsg", () => {
        const P = FmcScratchpad.prototype, r0 = P.renderText, JO = /INVALID|NOT IN DATA|KEY\/FUNCTION|INHIBITED/; let nr = 0, v0 = null;
        P.renderText = function () { const r = r0.apply(this, arguments), e = this.errorContents.get(), v = e && !JO.test(e) ? 1 : 0; nr = nr || [1, 2, 3].find(eshte) || 0; if (nr && v !== v0) { v0 = v; SimVar.SetSimVarValue("L:B744_FMC_MSG_" + nr, "number", v); } return r; };
    });
    if (typeof IrsSystem !== "undefined" && typeof WTB748_MFD !== "undefined") bej("irsMemo", () => {
        const I = IrsSystem.prototype, p0 = I.publishFullAlignTimeRemaining; I.publishFullAlignTimeRemaining = function () { const r = p0.apply(this, arguments), t = this.publishedFullAlignTimeRemaining, v = t > 0 ? 1 : 0; if (this.b744ira !== v && eshte(1)) { this.b744ira = v; SimVar.SetSimVarValue("L:B744_IRA_" + this.index, "number", v); } return r; };
    });
    // Ekrani i poshtëm: rrotulla e vogël "WX RADAR" jep kontrastin e motit/terrenit të atij ekrani
    if (typeof WTB748_MFD !== "undefined" && typeof MapUserSettings !== "undefined") bej("kontrastiLwr", () => {
        const g0 = MapUserSettings.getMfdManager, MG = new Set(); MapUserSettings.getMfdManager = function () { const m = g0.apply(this, arguments); MG.add(m); return m; };
        let l = false; setInterval(() => { l = l || eshte(4); if (l) MG.forEach(m => m.getSetting("terrWxContrast").set(Math.max(.1, Math.min(1, lv("B744_switches_instrument_brightness_ratio_11", 1))))); }, 500);
        window.B744_KONTR = () => [...MG].map(m => m.getSetting("terrWxContrast").value);
    });
    // Radari i motit: modaliteti, këndi dhe gain-i vijnë nga paneli WXR. TFR merr cilësimet e anës tjetër, të dy TFR = TEST.
    if (typeof WTB748_MFD !== "undefined" && typeof WeatherRadarBlock !== "undefined") bej("wxr", () => {
        const M = new Set(), R = [], baza = Array.from(BingComponent.DEFAULT_WEATHER_COLORS), bosh = [[0, .5], [0, 1000]]; let para = "";
        Object.defineProperty(MapWxrModule.prototype, "wxrMode", { configurable: true, get() { M.add(this); return this._wxrMode; } });
        const lexo = () => { const b = eshte(2) ? 1 : 0, m = [lv("B744_WXR_0", 1), lv("B744_WXR_1", 1)], test = lv("B744_WXB_12", 0) > 0 || (m[0] === 0 && m[1] === 0), i = m[b] === 0 ? 1 - b : b;
            const tr = lv("B744_WXT", 0) ? 2 : 1;   // L R/T ose R R/T: transmetuesi i zgjedhur
            return { mode: lv("B744_FWX_" + tr, 0) ? "FAIL" : test ? "TEST" : ["", "WXR", "WX+T", "MAP", "WXR"][m[i]] || "WXR", tilt: lv("B744_wxr_tilt_knob_" + i, 0), gain: Math.round((lv("B744_wxr_gain_knob_" + i, .5) - .5) * 10) }; };
        WeatherRadarBlock.prototype.render = function () {
            const n = [Subject.create("WXR"), Subject.create(""), Subject.create("")]; R.push(n); para = "";
            return FSComponent.buildComponent("div", { class: { "wxr-block-container": true, hidden: this.props.ndDataProvider.showWxr.map(x => !x) } },
                FSComponent.buildComponent("div", { class: "wxr-mode" }, n[0]), FSComponent.buildComponent("div", { class: "wxr-mode radar-tilt" }, n[1]), FSComponent.buildComponent("div", { class: "wxr-mode radar-gain" }, n[2]));
        };
        const hap = () => { const s = lexo(), k = JSON.stringify(s) + M.size + R.length; if (k === para) return; para = k;
            R.forEach(n => { n[0].set(s.mode); n[1].set((s.tilt < 0 ? "-" : "+") + Math.abs(s.tilt).toFixed(1) + "M"); n[2].set(s.gain <= -5 ? "MIN" : s.gain >= 5 ? "MAX" : s.gain ? (s.gain > 0 ? "+G" : "-G") + Math.abs(s.gain) : "\u00A0"); });
            // gain-i zhvendos pragjet e reshjeve; MAP dhe TEST nuk tregojnë mot
            const c = s.mode === "MAP" || s.mode === "TEST" || s.mode === "FAIL" ? bosh : baza.map(([a, r]) => [a, r * Math.pow(2, -s.gain / 2.5)]); M.forEach(m => m.weatherRadarColors.set(c)); };
        setInterval(hap, 300); window.B744_WXR_TEST = () => ({ s: lexo(), c: [...M].map(m => Array.from(m.weatherRadarColors.getArray())) });
    });
    // Burimet e avionikës: defektet e tabletit dhe zgjedhësit FLT DIR, NAV, EIU (pozicionet sipas etiketave të panelit).
    if (typeof WTB748_PFD !== "undefined" || typeof WTB748_MFD !== "undefined") bej("burimet", () => {
        const njesi = { ADC: new Set(), IRS: new Set() }, hartat = new Set(), tcas = new Set(), prish = new Set(), PFD = typeof WTB748_PFD !== "undefined", df = (k, n) => lv("B744_F" + k + "_" + n, 0) !== 0; let bus = null, fma = null, gjendje = "";
        const A = AdcSystem.prototype, as = A.startDataPublish; A.startDataPublish = function () { njesi.ADC.add(this); bus = this.bus; return as.apply(this, arguments); };
        const I = IrsSystem.prototype, ip = I.publishFullAlignTimeRemaining; I.publishFullAlignTimeRemaining = function () { njesi.IRS.add(this); return ip.apply(this, arguments); };
        const IK = ["Heading", "Attitude", "Inertial", "Position"], pub = (u, t, v) => u.publisher.pub(t, v, false, true);
        if (!PFD) {
            const P = BoeingMapFlightPlanLayerController.prototype, uv = P.updateFlightPlanVisibility; P.updateFlightPlanVisibility = function (c) { hartat.add(this); return uv.call(this, gjendje.includes("M") ? Object.assign({}, c, { features: 0 }) : c); };
            const T = Tcas.prototype, sm = T.setOperatingMode; T.setOperatingMode = function (m) { tcas.add(this); this.b744m = m; return sm.call(this, this.b744f ? TcasOperatingMode.Failed : m); };
            tcas.vendos = (t, x) => { if (!!t.b744f !== x) { t.b744f = x; sm.call(t, x ? TcasOperatingMode.Failed : t.b744m); } };
        }
        const st = document.createElement("style"); st.textContent = ".b744-pafd .pfd-fd-container{display:none!important}.b744-paeiu wtb748-pfd,.b744-paeiu wtb748-mfd{visibility:hidden!important}.b744-paeiu wtb748-pfd *,.b744-paeiu wtb748-mfd *{visibility:hidden!important}.b744-pamap .navigation-display:not(.plan-mode) .map-failure-flag.hidden{display:block!important}"; document.head.appendChild(st);
        const hap = () => {
            const b = eshte(2) ? 1 : 0, ana = eshte(1) || eshte(2), p = ["capt", "fo"][b], s = k => lv(`B744_flt_inst_${k}_src_${p}_sel_dial_pos`, k === "flt_dir" ? 2 * b : k === "nav" ? 3 * b : 1 + b), R = document.documentElement.classList;
            const e = (b ? [1, 2, 0, 3] : [1, 0, 2, 3])[s("eiu")], paE = e ? df("EIU", e) : [1, 2, 3].every(n => df("EIU", n)), nav = (b ? [0, 0, 1, 2] : [1, 2, 0, 0])[s("nav")], paM = nav > 0 && df("FMC", nav);
            R.toggle("b744-pafd", df("FCC", s("flt_dir") + 1)); R.toggle("b744-paeiu", ana && paE); R.toggle("b744-pamap", ana && paM);
            const g = ana && paM ? "M" : ""; if (g !== gjendje) { gjendje = g; hartat.forEach(h => h.updateFlightPlanVisibility(h.currentMapFormatConfig.get())); }
            njesi.ADC.forEach(u => { const x = df("ADC", u.index); if (x) { prish.add(u); [u.speedDataValidTopic, u.altitudeDataValidTopic].forEach(t => pub(u, t, false)); } else if (prish.delete(u) && u.state !== AvionicsSystemState.Off && u.state !== AvionicsSystemState.Failed) [u.speedDataValidTopic, u.altitudeDataValidTopic].forEach(t => pub(u, t, true)); });
            njesi.IRS.forEach(u => { const x = df("IRS", u.index); if (x) { prish.add(u); IK.forEach(k => pub(u, u[k.toLowerCase() + "DataValidTopic"], false)); } else if (prish.delete(u)) IK.forEach(k => pub(u, u[k.toLowerCase() + "DataValidTopic"], u["is" + k + "DataValid"])); });
            tcas.forEach(t => tcas.vendos(t, df("XP", lv("B744_flt_mgmt_transponder_sel_dial_pos", 0) + 1)));
            // FMC kryesor i prishur: LNAV dhe VNAV kalojnë te HDG HOLD dhe V/S (AFDS i mban modalitetet bazë)
            if (PFD && bus && eshte(1)) { if (!fma) fma = ConsumerSubject.create(bus.getSubscriber().on("fma_data"), null); const d = fma.get(); if (df("FMC", lv("B744_flt_inst_fmc_master_src_ctr_pnl_sel_dial_pos", 0) + 1) && d) { const H = n => SimVar.SetSimVarValue("H:B747_8_FMC_1_" + n, "number", 1); if (d.lateralActive === APLateralModes.GPSS || d.lateralActive === APLateralModes.NAV) H("AP_HEADING_HOLD"); if (lv("XMLVAR_VNAVButtonValue", 0)) H("AP_VSPEED"); } }
        };
        setInterval(hap, 400); window.B744_BURIMET = () => { hap(); return { klasa: document.documentElement.className, tcas: [...tcas].map(t => t.b744f), adc: njesi.ADC.size, irs: njesi.IRS.size, harta: hartat.size }; };
    });
    // EGPWS: TERR OVRD zbraz hartën e terrenit; kufiri i pistës (AOM f.541): 0 te pista, 400 ft RA nga 4 deri 12 nm.
    if (typeof WTB748_MFD !== "undefined" && typeof Gpws !== "undefined") bej("terreni", () => {
        const T = MapTerrainColorsController.prototype, af = T.onAfterUpdated, blloqe = [], ovr = () => lv("B744_button_switch_position_6", 0) !== 0; let para = null, pTcf = -1;
        T.onAfterUpdated = function (t) { if (ovr()) { if (!this.b744o) { this.b744o = true; this.terrainColorsModule.colors.set(MapTerrainColorsController.BLANK_TERRAIN_COLORS); } return; } if (this.b744o) { this.b744o = false; this.resetUpdateHistory(); } return af.apply(this, arguments); };
        TerrainBlock.prototype.render = function () { const m = Subject.create("TERR"), o = Subject.create(""); blloqe.push([m, o]); para = null; return FSComponent.buildComponent("div", { class: { "terr-block-container": true, hidden: this.props.ndDataProvider.showTerr.map(x => !x) } }, FSComponent.buildComponent("div", { class: "terr-mode", style: { color: o.map(x => x ? "var(--boeing-colors-amber)" : "") } }, FSComponent.buildComponent("span", null, m)), FSComponent.buildComponent("div", { class: "terr-mode no-width", style: "color:var(--boeing-colors-amber)" }, FSComponent.buildComponent("span", null, o)), FSComponent.buildComponent("div", { class: "terr-mode no-width" }, FSComponent.buildComponent("span", null, "\u00A0"))); };
        setInterval(() => { const x = ovr(); if (x === para) return; para = x; blloqe.forEach(([m, o]) => o.set(x ? "OVRD" : "")); }, 300);
        const G = Gpws.prototype, up = G.update;
        G.update = function () {
            const r = up.apply(this, arguments), d = this.data; let f = 0;
            if (d.isPosValid && d.isRadarAltitudeValid && !d.isOnGround) { let nm = Infinity; (this.nearestAirportRunways || []).forEach(w => { nm = Math.min(nm, UnitType.GA_RADIAN.convertTo(d.gpsPos.distance(w.latitude, w.longitude), UnitType.NMILE)); }); f = 400 * Math.max(0, Math.min(1, (nm - 1) / 3)); }
            const k = f > 0 && d.radarAltitude < f ? 1 : 0; if (k !== pTcf) { pTcf = k; SimVar.SetSimVarValue("L:B744_TCF", "number", k); } this.b744tcf = f; return r;
        };
    });
    if (typeof BoeingColors !== "undefined") bej("ngjyrat", () => { Object.assign(BoeingColors, { white: "#f4f2fa", red: "#f03028", amber: "#ffc81e", green: "#3ed43a", magenta: "#dc50dc", cyan: "#42bcf8" }); if (typeof B748PfdHorizonDisplay !== "undefined") Object.assign(B748PfdHorizonDisplay.ARTIFICIAL_HORIZON_OPTIONS, { skyColor: "#3f93dc", groundColor: "#985a1d" }); });
    if (window.B744_LESHO) window.B744_LESHO();
})();
