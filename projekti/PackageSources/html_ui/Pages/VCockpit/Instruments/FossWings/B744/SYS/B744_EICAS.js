// FOSS Wings 747-400: EICAS kryesor (Index=1, mban edhe trurin e sistemeve) dhe dytësor (Index=2, tetë faqet).
// Renditja ndjek ekranet CRT të -400; vizatimi dhe shkronjat vektoriale janë tonat.
const EC = { w: "#f0eef8", g: "#30d030", a: "#ffb818", r: "#ff2c2c", c: "#30b8ff", m: "#e048e0", d: "#8a9098", k: "#000" };
// shkronjat: vija në rrjetën 4x6, çdo çift shifrash = x,y
const GL = { A: "0602204246 0444", B: "06003041423303 3344453606", C: "4130100105163645", D: "06003041453606", E: "40000646 0333", F: "400006 0333", G: "41301001051636454323", H: "0006 4046 0343", I: "1030 2026 1636", J: "4045361605", K: "0006 400346", L: "000646", M: "0600234046", N: "06004640", O: "103041453616050110", P: "06003041423303", Q: "103041453616050110 2446", R: "06003041423303 2346", S: "413010010213334445361605", T: "0040 2026", U: "000516364540", V: "002640", W: "0016233640", X: "0046 4006", Y: "002340 2326", Z: "00400646",
    0: "103041453616050110", 1: "112026 1636", 2: "01103041420646", 3: "01103041423313 334445361605", 4: "36300444", 5: "400002324345361605", 6: "413010010516364544331304", 7: "004026", 8: "103041423313020110 133344453616050413", 9: "051636454130100102133342", "-": "0343", "+": "0343 2125", "/": "0640", ">": "014305", ":": "2122 2425", ",": "2517", "Δ": "06204606", c: "4333130405163646" };
class B744Draw {
    constructor(cv) { this.x = cv.getContext("2d"); this.x.lineJoin = this.x.lineCap = "round"; }
    clr() { this.x.fillStyle = "#000"; this.x.fillRect(0, 0, 784, 784); }
    // pika dhjetore nuk zë vend, si në ekranet e vërteta
    t(s, x, y, c, z, al) {
        s = String(s); z = z || 24; const g = this.x, u = z * .125, h = u * .84, top = y - 3 * u, ad = 4.95 * u, w = (s.length - (s.split(".").length - 1)) * ad - 1.59 * u; let X = al === "right" ? x - w : al === "center" ? x - w / 2 : x;
        g.beginPath(); for (const ch of s) { if (ch === ".") { g.moveTo(X - .8 * u, top + 5.7 * u); g.lineTo(X - .8 * u, top + 6.4 * u); continue; } const G = GL[ch]; if (G) for (const p of G.split(" ")) for (let i = 0; i < p.length; i += 2) g[i ? "lineTo" : "moveTo"](X + p[i] * h, top + p[i + 1] * u); X += ad; }
        g.strokeStyle = EC[c] || c || EC.w; g.lineWidth = Math.max(1.9, z * .105); g.stroke();
    }
    l(p, c, w) { const g = this.x; g.beginPath(); g.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]); g.strokeStyle = EC[c] || c || EC.w; g.lineWidth = w || 2.5; g.stroke(); }
    // tubacione: vizato të gjitha konturet, pastaj brendësinë, që kryqëzimet të hapen
    pipes(L) { L.forEach(p => this.l(p[0], "w", 11)); L.forEach(p => this.l(p[0], "k", 7)); L.forEach(p => p[1] && this.l(p[0], p[1], 5)); }
    poly(p, c, f) { const g = this.x; g.beginPath(); g.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]); g.closePath(); if (f) { g.fillStyle = EC[f] || f; g.fill(); } g.strokeStyle = EC[c] || EC.w; g.lineWidth = 2.5; g.stroke(); }
    box(x, y, w, h, c, lw) { const g = this.x; g.strokeStyle = EC[c] || EC.w; g.lineWidth = lw || 2.5; g.strokeRect(x, y, w, h); }
    fill(x, y, w, h, c) { this.x.fillStyle = EC[c] || c; this.x.fillRect(x, y, w, h); }
    ring(x, y, r, c, w, f) { const g = this.x; g.beginPath(); g.arc(x, y, r, 0, 6.2832); if (f) { g.fillStyle = EC[f] || f; g.fill(); } g.strokeStyle = EC[c] || EC.w; g.lineWidth = w || 2.5; g.stroke(); }
    pill(x, y, w, h, c) { const g = this.x, r = h / 2; g.beginPath(); g.arc(x - w / 2 + r, y, r, 1.5708, 4.7124); g.arc(x + w / 2 - r, y, r, 4.7124, 7.854); g.closePath(); g.fillStyle = "#000"; g.fill(); g.strokeStyle = EC[c]; g.lineWidth = 3; g.stroke(); }
    // rezervuar: kuti e plotë, ose pa vijën e sipërme për rezervuarët ndihmës
    tank(t, v, x, y, w, c, open) { if (open) this.l([x - w / 2, y - 14, x - w / 2, y + 15, x + w / 2, y + 15, x + w / 2, y - 14], c); else this.box(x - w / 2, y - 16, w, 32, c); this.t(v, x + w / 2 - 8, y, c, 23, "right"); this.t(t, x, y - 29, "c", 17, "center"); }
    hatch(x, y, w, h) { this.box(x, y, w, h); for (let i = 1; i < 6; i++) this.l([x + i * w / 6 - 5, y + h - 2, x + i * w / 6 + 5, y + 2], "w", 2); }
    // shirit vertikal me kontur, qendra x
    tape(x, y, h, v, max, o) {
        const p = q => y + h - Math.max(0, Math.min(1, q / max)) * h, col = o.red && v >= o.red ? "r" : o.amb && v >= o.amb ? "a" : "w";
        this.l([x - 8, y, x - 8, y + h, x + 8, y + h, x + 8, y], "w", 2); this.fill(x - 8, p(v), 16, y + h - p(v), col);
        if (o.lim) this.l([x - 14, p(o.lim), x + 14, p(o.lim)], "a", 3); if (o.ref) this.l([x - 20, p(o.ref), x + 20, p(o.ref)], o.rc, 3.5);
        if (o.amb) this.l([x - 14, p(o.amb), x + 14, p(o.amb)], "a", 3); if (o.red) this.l([x - 18, p(o.red), x + 18, p(o.red)], "r", 3.5); if (o.cmd) this.l([x - 12, p(o.cmd), x + 12, p(o.cmd)], "w", 2); if (o.st) this.l([x - 18, p(o.st), x + 18, p(o.st)], "r", 3.5); if (o.fuel) this.l([x - 20, p(o.fuel), x + 20, p(o.fuel)], "m", 3.5);
        if (o.txt !== undefined) { this.box(x - 42, y - 50, 84, 35, col); this.t(o.txt, x + 36, y - 32, col, 28, "right"); }
    }
    // tregues trekëndësh mbi një shkallë: sd -1 majtas saj, +1 djathtas
    ptr(x, y, sd, c) { this.poly([x + sd * 4, y, x + sd * 17, y - 6, x + sd * 17, y + 6], c); }
}
const f1 = v => v.toFixed(1), kgk = lb => (lb * KG / 1000).toFixed(1), sgn = v => (v < 0 ? "-" : "+") + Math.abs(Math.round(v)), rn = (v, k) => String(Math.round(v / (k || 1)) * (k || 1));

const TMODE = ["", "TO", "TO 1", "TO 2", "D-TO", "D-TO 1", "D-TO 2", "CLB", "CLB 1", "CLB 2", "CRZ", "CON", "GA"];
function b744Upper(d, s, g, st) {
    const X = [66, 176, 286, 396]; d.clr(); d.t("TAT", 58, 24, "c", 22); d.t(sgn(s.tat) + "c", 118, 24, "w", 25);
    // mënyra e fuqisë, temperatura e supozuar dhe N1 i referencës nga FMC-ja; hiqen kur një motor është në reversë
    const rv = s.rev.some(v => v > 5), rc = s.vnv ? "m" : "g"; if (s.tm > 0) { d.t(TMODE[s.tm], 222, 24, "g", 25); if (s.tm > 3 && s.tm < 7 && s.tas) d.t(sgn(s.tas) + "c", 430, 24, "g", 25, "right"); }
    N4.forEach((n, i) => {
        const tr = s.rev[i] > 5; d.tape(X[i], 122, 192, s.n1[i], 120, { txt: f1(s.n1[i]), red: 117.5, lim: s.n1a[i], ref: rv ? 0 : s.ref[i], rc, cmd: tr ? 0 : s.cmd[i] }); if (!rv && s.ref[i] > 0) d.t(f1(s.ref[i]), X[i] + 36, 56, "g", 23, "right"); if (tr) d.t("REV", X[i], 56, s.rev[i] > 95 ? "g" : "a", 24, "center"); if (s.nai[i]) d.t("NAI", X[i] - 34, 238, "g", 22, "center");
        const st0 = s.n2[i] < 50 && s.run[i]; d.tape(X[i], 456, 110, s.egt[i], 1050, { txt: rn(s.egt[i]), amb: 925, red: 960, st: st0 ? 750 : 0 });
    });
    if (s.wai) [1, 3].forEach(i => d.t("WAI", X[i] - 52, 302, "g", 22, "center")); d.t("N", 224, 172, "c", 24); d.t("1", 242, 178, "c", 17); d.t("EGT", 231, 498, "c", 22, "center");
    // mesazhet: të kuqet gjithmonë sipër; CANC heq kautelat dhe këshillimoret, RCL i kthen
    const all = g.W.map(x => [x, "r"]).concat(g.C.filter(x => !st.canc.has(x)).map(x => [x, "a"]), g.A.filter(x => !st.canc.has(x)).map(x => [" " + x, "a"]), g.M.map(x => [x, "w"])), per = 11, pages = Math.max(1, Math.ceil((all.length - g.W.length) / Math.max(1, per - g.W.length)));
    st.pages = pages; const pg = st.page % pages, rest = all.slice(g.W.length), n = per - g.W.length, list = all.slice(0, g.W.length).concat(rest.slice(pg * n, pg * n + n));
    list.forEach(([x, c], i) => d.t(x, 478, 24 + i * 30, c, 23)); if (pages > 1) d.t("PG " + (pg + 1), 764, 24 + per * 30, "w", 20, "right"); if (st.rcl > 0) d.t("RECALL", 478, 24 + per * 30, "w", 20);
    // karrelat: UP zhduket pas 10 s
    const dn = s.gp.every(x => x > .99), up = s.gp.every(x => x < .01); st.upT = up ? st.upT + st.dt : 0;
    if (dn) { d.box(664, 410, 82, 34, "g"); d.t("DOWN", 705, 427, "g", 25, "center"); } else if (!up) d.hatch(670, 410, 70, 34); else if (st.upT < 10) { d.box(676, 410, 58, 34); d.t("UP", 705, 427, "w", 25, "center"); } if (st.upT < 10) d.t("GEAR", 705, 464, "c", 21, "center");
    // flapsat
    const T = [0, .03, .19, .4, .63, .74, 1], ix = Math.round(s.fi), F = [0, 1, 5, 10, 20, 25, 30][ix] || 0, pos = (s.fl + s.fr) / 2;
    if (F > 0 || pos > .005) { const y = 494, h = 118, q = y + h * (T[ix] || 0), c = Math.abs(pos - (T[ix] || 0)) > .03 ? "m" : "g"; d.box(697, y, 16, h); d.fill(697, y, 16, h * Math.min(1, pos), "w"); d.l([689, q, 721, q], c, 3.5); d.t(F ? F : "UP", 728, q, c, 28); [..."FLAPS"].forEach((k, i) => d.t(k, 674, 512 + i * 21, "c", 21, "center")); }
    // ajri: del vetë jashtë normës ose me faqet ENG/ECS
    if (st.syn === 1 || st.syn === 5 || s.cab > 8500 || s.dp > 9.4 || s.ldgman || s.ofm[0] || s.ofm[1]) {
        const dp = [s.duct[0], s.duct[2]]; [[222, 0], [384, 1]].forEach(([x, i]) => d.t(rn(dp[i]), x, 656, dp[i] < 11 ? "a" : "w", 25, "right")); d.t("DUCT PRESS", 290, 656, "c", 17, "center");
        d.t("CAB ALT", 100, 690, "c", 17); d.t(rn(s.cab, 50), 252, 690, s.cab > 10000 ? "r" : s.cab > 8500 ? "a" : "w", 25, "right"); d.t("RATE", 272, 690, "c", 17); d.t(sgn(+rn(s.crate, 50)), 396, 690, "w", 25, "right");
        d.t("LDG ALT", 100, 718, "c", 17); d.t(rn(s.ldg, 50), 252, 718, "w", 25, "right"); d.t(s.ldgman ? "MAN" : "AUTO", 260, 718, "w", 17); d.t("ΔP", 318, 718, "c", 17); d.t(f1(Math.max(0, s.dp)), 396, 718, s.dp > 9.4 ? "a" : "w", 25, "right");
    }
    d.t("GROSS", 420, 676, "c", 15); d.t("WT", 420, 692, "c", 15); d.t(kgk(s.gw || 0), 552, 684, "w", 29, "right"); d.t("TOTAL", 420, 710, "c", 15); d.t("FUEL", 420, 726, "c", 15); d.t(kgk(s.tot), 552, 718, s.q.slice(1, 5).some(x => x < 2000) ? "a" : "w", 29, "right"); d.t("KGS X", 562, 688, "w", 15); d.t("1000", 562, 704, "w", 15);
    d.t("SAT", 640, 684, "c", 17); d.t(sgn(s.oat) + "c", 744, 684, "w", 23, "right"); if (s.jsel > 0) { d.t("TO REMAIN", 562, 726, "c", 15); d.t(kgk(s.jrem), 744, 718, "m", 27, "right"); }
}
const PG = {
    ENG(d, s) {
        const X = [215, 333, 451, 569], sc = (x, y, h) => d.l([x, y, x, y + h], "w", 3);
        N4.forEach((n, i) => { d.tape(X[i], 80, 112, s.n2[i], 120, { txt: f1(s.n2[i]), red: 112.5, fuel: !s.run[i] && s.n2[i] < 50 ? 15 : 0 }); d.box(X[i] - 36, 229, 72, 35); d.t(kgk(s.ff[i]), X[i] + 30, 247, "w", 27, "right"); });
        d.t("N", 383, 116, "c", 24); d.t("2", 401, 122, "c", 17); d.t("FF", 392, 247, "c", 22, "center"); [["OIL P", 380], ["OIL T", 530], ["OIL Q", 608], ["VIB", 690]].forEach(([t, y]) => d.t(t, 392, y, "c", 21, "center"));
        [276, 508].forEach((x, k) => { sc(x, 350, 98); sc(x, 482, 98); d.l([x - 8, 442, x + 8, 442], "a", 3); d.l([x - 12, 449, x + 12, 449], "r", 3); d.l([x - 12, 481, x + 12, 481], "r", 3); d.l([x - 8, 489, x + 8, 489], "a", 3);
            [0, 1].forEach(j => { const i = k * 2 + j, sd = j ? 1 : -1, p = s.oilp[i], T = s.oilt[i], cp = p < 10 && s.run[i] ? "r" : "w", ct = T > 175 ? "r" : T > 160 ? "a" : "w", vx = x + sd * 26, al = j ? "left" : "right"; d.ptr(x, 455 - Math.min(100, p), sd, cp); d.t(rn(p), vx, 400, cp, 25, al); d.ptr(x, 482 + Math.max(0, Math.min(98, (175 - T) * .56)), sd, ct); d.t(rn(T), vx, 530, ct, 25, al); d.t(rn(s.oilq[i] / 5), vx, 608, s.oilq[i] < 20 ? "m" : "w", 25, al);
                const lx = [247, 306, 478, 537][i], v = s.vib[i]; sc(lx, 646, 96); d.l([lx, 672, lx + (j ? -7 : 7), 672], "w", 2); d.ptr(lx, 742 - Math.min(5, v) * 19, j ? -1 : 1, "w"); d.t("BB", lx + (j ? 10 : -10), 666, "w", 18, al); d.t(f1(v), lx + (j ? 10 : -10), 692, "w", 23, al); }); });
    },
    STAT(d, s) {
        const X = [300, 410, 520, 630], R = (t, y) => d.t(t, 120, y, "c", 20), h = d.ht = (d.ht || N4.map((_, i) => s.hp[i] > 1200 ? 50 + i : s.oat)).map((v, i) => v + ((s.hp[i] > 1200 ? 50 + i : s.oat) - v) * .002); N4.forEach((n, i) => { d.t(n, X[i] - 8, 60, "c", 20, "right"); d.t((s.hq[i] || 0).toFixed(2), X[i], 90, s.hq[i] <= .34 ? "a" : "w", 25, "right"); d.t(rn(s.hp[i], 10), X[i], 120, s.hp[i] < 1200 ? "a" : "w", 25, "right"); d.t(rn(h[i]), X[i], 150, "w", 25, "right"); }); R("HYD QTY", 90); R("HYD PR", 120); R("HYD TEMP", 150);
        const a = s.apu; R("APU:", 188); d.t("EGT", 140, 216, "c", 20); d.t(rn(a > 5 ? 180 + a * 3.1 + (a < 90 ? 170 : 0) : s.oat), 252, 216, "w", 25, "right"); d.t("N1", 276, 216, "c", 20); d.t(f1(a * .98), 378, 216, "w", 25, "right"); d.t("N2", 402, 216, "c", 20); d.t(f1(a), 504, 216, "w", 25, "right"); d.t("OIL QTY", 526, 216, "c", 20); d.t(a > 50 ? "0.88" : "0.96", 690, 216, "w", 25, "right");
        R("OXY PR:", 254); d.t("CREW", 140, 282, "c", 20); d.t("1850", 300, 282, "w", 25, "right"); d.t("PASS", 340, 282, "c", 20); d.t("1850", 500, 282, "w", 25, "right"); [["MAIN BATT:", 320], ["APU BATT:", 386]].forEach(([t, y], i) => { R(t, y); d.t("V-DC", 140, y + 28, "c", 20); d.t(rn(s.bv[i]), 300, y + 28, s.bv[i] < 22 ? "a" : "w", 25, "right"); d.t("A-DC", 340, y + 28, "c", 20); d.t(rn(Math.abs(s.bl[i])), 500, y + 28, "w", 25, "right"); });
        b744Surf(d, s, 120, 470); const L = (s.stat || []).concat(N4.filter((n, i) => s.hp[i] < 1200 && s.run[i]).map(n => "HYD PRESS SYS " + n).concat(!s.msb ? ["STBY BUS MAIN"] : [], !s.asb ? ["STBY BUS APU"] : [], !s.ac[2] && s.ac[0] ? ["CAPT XFR BUS"] : [], !s.ac[1] && s.ac[0] ? ["F/O XFR BUS"] : [])); L.slice(0, 8).forEach((x, i) => d.t(x, 500, 490 + i * 28, "w", 20));
    },
    ELEC(d, s) {
        const X = [81, 262, 533, 714], G = b => b ? "g" : "", y0 = 190, L = [], src = [["EXT 1", s.ext[0], 125], ["APU 1", s.ag[0], 200], ["APU 2", s.ag[1], 595], ["EXT 2", s.ext[1], 669]];
        L.push([[X[0], y0, 355, y0], G(s.tie)], [[430, y0, X[3], y0], G(s.tie)]); src.forEach(([, o, x]) => L.push([[x, 122, x, y0], G(o)]));
        N4.forEach((n, i) => { const x = X[i], b = s.btb[i]; L.push([[x, y0, x, b ? 420 : 226], G(b && s.tie)]); if (!b) L.push([[x, 296, x, 420], ""]); L.push([[x, 450, x, s.gsw[i] ? 588 : 520], G(s.gen[i])]); });
        N4.forEach((n, i) => { [[227, s.btb[i]], [521, s.gsw[i]]].forEach(([y, o]) => d.box(X[i] - 35, y, 70, 69, o ? "w" : "a")); }); d.pipes(L);
        src.forEach(([t, , x]) => d.t(t, x, 102, "c", 20, "center")); [[360, 1], [425, 1]].forEach(([x]) => d.ring(x, y0, 8, "w", 2, s.tie ? "g" : "k")); d.box(374, y0 - 38, 37, 16); if (s.tie) d.fill(376, y0 - 36, 33, 12, "g"); if (s.tie) d.l([367, y0, 418, y0], "g", 5); d.t("SSB", 392, 216, "c", 20, "center"); d.t("BUS TIE", 398, 262, "c", 21, "center"); d.t("GEN CONT", 398, 556, "c", 21, "center"); d.t("DRIVE", 398, 652, "c", 21, "center");
        N4.forEach((n, i) => { const x = X[i], u = s.ac[i] && s.util[i < 2 ? 0 : 1], c = u ? "g" : "a", dv = !s.gen[i] && s.n2[i] < 50; if (!s.btb[i]) d.t("ISLN", x, 262, "a", 21, "center"); if (!s.gsw[i]) d.t("OFF", x, 556, "a", 21, "center");
            d.pill(x, 435, 96, 32, s.ac[i] ? "g" : "a"); d.t("BUS " + n, x, 435, s.ac[i] ? "g" : "a", 21, "center"); const e = i > 1 ? -1 : 1; d.l([x + e * 18, 416, x + e * 18, 364, x + e * 30, 364], c, 2.5); d.l([x + e * 18, 392, x + e * 30, 392], c, 2.5); d.t("UTILITY", x + e * 36, 364, c, 18, e < 0 ? "right" : "left"); d.t("GALLEY", x + e * 36, 392, c, 18, e < 0 ? "right" : "left");
            d.box(x - 39, 612, 78, 76, dv ? "a" : "w"); if (dv) ["DRIVE", "TEMP/", "PRESS"].forEach((t, k) => d.t(t, x, 628 + k * 22, "a", 17, "center")); d.t(n, x, 710, "c", 21, "center"); });
    },
    FUEL(d, s) {
        const pa = p => s.pa[p - 1], pc = p => pa(p) ? "g" : s.ps[p - 1] ? "a" : "w", any = a => a.some(pa), v = s.vo.map(x => x > .5), J = s.jsel > 0 && !!s.jet, OL = any([7, 8]), OR = any([11, 12]), CL = pa(1), CR = pa(2), man = any([1, 2, 7, 8, 11, 12]) && !J, M = [[3, 4], [5, 6], [9, 10], [13, 14]], EX = [109, 286, 499, 674], EY = [268, 194, 194, 268];
        const xm = man || M.some((m, i) => v[i] && any(m)), own = M.map(any), fd = EX.map((_, i) => own[i] || (v[i] && xm)), burn = i => s.run[i] && s.n2[i] > 15, fc = i => !burn(i) ? "" : fd[i] ? "g" : "a", mc = xm ? "g" : "", oj = b => b ? J ? "m" : "g" : "";
        const L = [[[212, 320, 212, 156, 571, 156, 571, 320], mc], [[327, 278, 327, 156], man && CL ? "g" : ""], [[457, 278, 457, 156], man && CR ? "g" : ""], ...(s.jsel > 0 ? [[[212, 390, 212, 406, 327, 406], J && OL ? "m" : ""], [[571, 390, 571, 406, 457, 406], J && OR ? "m" : ""], [[327, 300, 327, 604, 92, 632], J && s.jn[0] ? "m" : ""], [[457, 300, 457, 604, 692, 632], J && s.jn[1] ? "m" : ""], [[327, 533, 457, 533], J ? "m" : ""], [[392, 533, 392, 588], J && any([15, 16]) ? "m" : ""]] : any([15, 16]) ? [[[392, 588, 392, 386], "g"]] : []),
            [[109, 331, 145, 316], v[0] && xm ? "g" : ""], [[145, 316, 247, 275], mc], [[247, 275, 286, 256], v[1] && xm ? "g" : ""], [[499, 256, 538, 275], v[2] && xm ? "g" : ""], [[538, 275, 640, 316], mc], [[640, 316, 674, 331], v[3] && xm ? "g" : ""]]; EX.forEach((x, i) => L.push([[x, EY[i] + 26, x, i % 3 ? 320 : 394], fc(i)])); d.pipes(L);
        [[145, 316], [247, 275], [538, 275], [640, 316]].forEach(([x, y], i) => { const c = v[i] === s.vsw[i] ? "w" : "a", a = i < 2 ? -.38 : .38; d.ring(x, y, 15, c, 2.5, "k"); const q = v[i] ? a : a + 1.5708, X = Math.cos(q) * 15, Y = Math.sin(q) * 15; d.l([x - X, y - Y, x + X, y + Y], v[i] ? mc || c : c, v[i] ? 6 : 3); });
        EX.forEach((x, i) => { const y = EY[i], c = burn(i) && !fd[i] ? "a" : "w"; d.poly([x - 25, y - 22, x + 25, y - 22, x + 25, y - 6, x + 15, y + 4, x + 12, y + 26, x - 12, y + 26, x - 15, y + 4, x - 25, y - 6], c, "k"); d.t(i + 1, x, y - 6, "c", 19, "center"); });
        const pump = (p, x, y) => { let c = pc(p); if (J && pa(p) && [1, 2, 7, 8, 11, 12, 15, 16].includes(p)) c = "m"; d.fill(x - 18, y - 17, 36, 34, "k"); d.box(x - 18, y - 17, 36, 34, c); if (pa(p)) { d.fill(x - 14, y - 13, 8, 26, c); d.fill(x + 6, y - 13, 8, 26, c); d.fill(x - 3, y - 17, 6, 34, c); } };
        [[3, 109, 407], [4, 109, 443], [5, 286, 335], [6, 286, 371], [7, 212, 335], [8, 212, 371], [1, 327, 290], [2, 457, 290], [9, 499, 335], [10, 499, 371], [11, 571, 335], [12, 571, 371], [13, 674, 407], [14, 674, 443], [15, 371, 606], [16, 413, 606]].forEach(p => pump(...p));
        const lo = i => i > 0 && i < 5 && (s.q[i] < 2000 || Math.abs(s.q[i] - s.q[5 - i]) > (i % 3 === 1 ? 3000 : 6000)) ? "a" : "w"; [["CENTER", 0, 392, 350, 78], ["MAIN 1", 1, 109, 508, 74], ["MAIN 2", 2, 249, 458, 100], ["MAIN 3", 3, 536, 458, 100], ["MAIN 4", 4, 674, 508, 74]].forEach(([t, i, x, y, w]) => d.tank(t, kgk(s.q[i]), x, y, w, lo(i))); [["RES 2", 5, 250, 566], ["RES 3", 6, 536, 566], ["STAB", 7, 392, 690]].forEach(([t, i, x, y]) => d.tank(t, kgk(s.q[i]), x, y, 62, "w", true));
        [92, 692].forEach((x, i) => { if (s.jsel > 0) { d.poly([x, 638, x - 13, 672, x + 13, 672], "w", J && s.jn[i] ? "m" : "k"); d.t("JETT", x, 692, "c", 17, "center"); } });
        d.t("TOTAL FUEL", 270, 92, "c", 18); d.t("KGS X 1000", 270, 112, "w", 16); d.t(kgk(s.tot), 480, 92, "w", 28, "right"); if (J) { d.t("JETTISON TIME", 500, 92, "c", 18); d.t(Math.ceil((s.tot - s.jrem) / s.jet), 692, 92, "w", 25, "right"); d.t("MIN", 698, 94, "w", 16); }
    },
    // Sipas faqeve CRT të XP12 Ultimate dhe Sparky. Vizatimi është vektorial.
    ECS(d, s) {
        const txt = (t, x, y, z = 20) => d.t(t, x, y, "c", z, "center");
        const zt = s.zt || b744Zonat(s, null); let zi = 0;
        const zone = (t, x, y, w) => {
            d.box(x - w / 2, y, w, 44); d.t(rn(zt.t[zi++]), x, y + 26, "w", 22, "center");
            d.fill(x - 21, y - 3, 42, 7, "k");
            txt(t, x, y);
        };
        // Renditja e thirrjeve = renditja te b744Zonat.
        zone("F/D", 105, 106, 74); zone("U/D", 179, 106, 74);
        ["A", "B", "C", "D", "E"].forEach((t, i) => zone(t, 105 + i * 74, 164, 74));
        zone("FWD", 124, 234, 74); zone("AFT", 365, 234, 74);
        txt("TEMP", 304, 88); d.l([277, 101, 363, 101], "c");
        txt("MASTER", 288, 130); d.box(338, 108, 43, 36); d.t(rn(zt.master), 359, 127, "w", 21, "center");
        txt("OUTFLOW VALVES", 621, 184); txt("OP", 621, 225); txt("CL", 621, 279);
        [579, 663].forEach((x, i) => {
            txt("LR"[i], x, 207);
            const g = d.x;
            g.beginPath(); g.arc(x, 256, 28, Math.PI / 2, Math.PI * 1.5);
            g.lineTo(x + 13, 228); g.lineTo(x + 13, 284); g.lineTo(x, 284); g.stroke();
            d.l([x - 28, 256, x - 21, 256]);
            const angle = Math.PI * (1 - s.ofv[i] / 2);
            d.l([x, 256, x + Math.cos(angle) * 26, 256 + Math.sin(angle) * 26], "w", 4);
        });
        const [left, center, right] = s.duct, flow = v => v ? "g" : "";
        const pipes = [[[130, 490, 260, 490], flow(left)], [[260, 490, 522, 490], flow(center)],
            [[522, 490, 652, 490], flow(right)], [[391, 490, 391, 556], flow(s.apuAir)]];
        [130, 391, 652].forEach((x, i) => pipes.push([[x, 490, x, 418], flow(s.pack[i] && s.duct[i])]));
        const engines = [130, 290, 492, 652];
        engines.forEach((x, i) => {
            const outer = i === 0 || i === 3;
            pipes.push([[x, 713, x, 638], flow(s.n2[i] > 50)]);
            pipes.push([[x, 638, x, 578, i < 2 ? 130 : 652, 578], flow(s.engineAir[i])]);
            if (outer) pipes.push([[x, 578, x, 490], flow(s.engineAir[i] || s.engineAir[i === 0 ? 1 : 2])]);
        });
        d.pipes(pipes);
        const valve = (x, y, open, horizontal = false) => {
            d.ring(x, y, 31, "w", 3, "k");
            d.l(open !== horizontal ? [x, y - 27, x, y + 27] : [x - 27, y, x + 27, y], open ? "g" : "w", 4);
        };
        [130, 391, 652].forEach((x, i) => {
            txt(i + 1, x, 372); valve(x, 418, !!(s.pack[i] && s.duct[i]));
        });
        [260, 522].forEach((x, i) => {
            txt("PACK CONTROL", x, 418, 18); valve(x, 490, s.isolation[i], true);
        });
        valve(391, 556, s.apuAir); txt("APU", 391, 603);
        if (s.hif && s.pack.some(Boolean)) d.t("HI FLOW", 391, 321, "w", 20, "center");
        const branch = (x, y, dir, on) => d.poly([x, y - 5, x + dir * 16, y - 5, x + dir * 22, y, x + dir * 16, y + 5, x, y + 5], "w", on ? "g" : "k");
        engines.forEach((x, i) => {
            valve(x, 638, s.engineAir[i]); txt(i + 1, x, 750);
            d.poly([x - 5, 712, x + 5, 712, x + 14, 729, x - 14, 729], "w", "k");
            const dir = i % 2 ? -1 : 1;
            branch(x + dir * 6, 681, dir, s.nai[i] && s.n2[i] > 50);
        });
        [210, 572].forEach((x, i) => {
            txt("ENG", x, 750); txt("NAC", x, 671, 18); txt("TAI", x, 692, 18);
            const side = i ? 1 : -1, p = s.duct[i * 2], dx = 391 + side * 319;
            txt("DUCT", dx, 441, 17); txt("PSI", dx, 461, 17);
            d.box(dx - 22, 472, 44, 36); d.l([dx - side * 22, 490, dx - side * 53, 490]);
            d.t(rn(p), dx, 490, "w", 22, "center");
            txt("WING", dx + side * -4, 551, 17); txt("TAI", dx + side * -4, 571, 17);
            branch(391 + side * 267, 561, side, s.wai && p > 0);
        });
    },
    HYD(d, s) {
        const C = [[108, 73, 143, 215], [315, 279, 349], [461, 425, 497], [608, 572, 644, 716]], LOST = [["INBD TE FLAPS", "BODY GEAR", "AUTOPILOT C", "L OUTBD ELEV", "NOSE GEAR", "STEERING"], ["AUTOPILOT R", "SPLR 2,3,10,11", "YAW DMPR LWR"], ["AUTOPILOT L", "SPLR 1,4,9,12", "YAW DMPR UPR"], ["OUTBD TE FLAPS", "R OUTBD ELEV", "SPLR 5,6,7,8", "WING GEAR"]], h = d.ht = (d.ht || N4.map((_, i) => s.hp[i] > 1200 ? 50 + i : s.oat)).map((v, i) => v + ((s.hp[i] > 1200 ? 50 + i : s.oat) - v) * .002);
        N4.forEach((n, i) => { const [x, dx, ex, ax] = C[i], ok = s.hp[i] >= 1200, sov = !s.farm[i], edp = s.hsw[i] && s.n2[i] > 45 && sov, dm = s.hc[i] && s.dem[i] > 0 && s.ac[i], e = ok && edp ? "g" : "", m = ok && dm ? "g" : "", aux = s.dem[i] === 3, L = [[[ex, 540, ex, 310, x, 310], e], [[dx, 310, dx, 520, x - 12, 520, x - 12, 566], m], [[dx, 310, x, 310], m], [[ex, 520, x + 12, 520, x + 12, 566], e], [[x, 310, x, 282], ok ? "g" : ""]]; L[0][0][1] = 520; if (ax) L.push([[ex, 310, ax, 310, ax, 520, ex, 520], ""]); d.pipes(L); if (ok) d.poly([x, 262, x - 11, 280, x + 11, 280], "w", "g"); else d.fill(x - 9, 274, 18, 10, "k");
            d.fill(ex - 20, 332, 40, 40, "k"); const ec = !s.hsw[i] || !ok && s.run[i] ? "a" : "w"; d.box(ex - 20, 332, 40, 40, ec); if (!s.hsw[i]) d.t("OFF", ex, 352, "a", 17, "center"); else if (edp) d.l([ex, 336, ex, 368], ok ? "g" : "a", 6); d.t("EDP", ex - 25, 340, "c", 14, "right");
            const cir = (X, o, t, c, on) => { d.ring(X, 414, 25, c, 2.5, "k"); if (on) d.l([X, 392, X, 436], ok ? "g" : "a", 6); else d.t(t, X, 414, c, 16, "center"); }; cir(dx, 0, s.dem[i] === 0 ? "OFF" : "AUTO", s.dem[i] === 0 ? "a" : dm ? "w" : "c", dm); d.t("DEM", dx + 29, 432, "c", 14); if (ax) { cir(ax, 0, aux ? "AUX" : "OFF", aux ? "c" : "w", false); d.t("AUX", ax - 28, 432, "c", 14, "right"); }
            d.ring(ex, 477, 14, "w", 2.5, "k"); d.l(sov ? [ex, 464, ex, 490] : [ex - 13, 477, ex + 13, 477], sov ? e || "w" : "w", sov ? 5 : 3); d.t("SOV", ex - 18, 477, "c", 14, "right"); const q = Math.min(1.1, s.hq[i] || 0), y = 596 - q * 44; d.box(x - 27, 542, 54, 56); d.l([x - 25, y, x - 19, y], "g", 3); d.l([x + 19, y, x + 25, y], "g", 3); d.l([x - 5, y, x + 5, y], "g", 3);
            d.t(q.toFixed(2), x + 26, 624, q <= .34 ? "a" : "w", 23, "right"); if (q <= .34) d.t("LO", x + 32, 624, "m", 17); d.t(rn(s.hp[i], 10), x + 26, 656, ok ? "w" : "a", 23, "right"); d.t(rn(h[i]), x + 26, 688, "w", 23, "right"); d.t(n, x, 720, "c", 20, "center"); if (!ok) { const l = LOST[i], b = 246 - l.length * 19; d.l([x - 64, b, x + 66, b], "c", 3); l.forEach((t, k) => d.t(t, x - 64, b + 15 + k * 19, "a", 14.5)); } });
        [["QTY", 624], ["PRESS", 656], ["TEMP", 688]].forEach(([t, y]) => d.t(t, 392, y, "c", 17, "center")); if (s.hp[1] < 1200 && s.hp[2] < 1200) { d.l([326, 110, 326, 150], "c", 3); d.l([452, 110, 452, 150], "c", 3); d.t("ELEV FEEL", 389, 120, "a", 16, "center"); d.t("STAB TRIM", 389, 141, "a", 16, "center"); }
    },
    DRS(d, s) {
        const g = d.x;
        g.beginPath(); g.moveTo(392, 48); g.bezierCurveTo(366, 48, 337, 147, 337, 170);
        g.lineTo(337, 624); g.bezierCurveTo(337, 736, 447, 736, 447, 624);
        g.lineTo(447, 170); g.bezierCurveTo(447, 147, 418, 48, 392, 48); g.strokeStyle = EC.w; g.lineWidth = 3; g.stroke();
        for (const dir of [-1, 1]) {
            const line = (x, y, a, b) => d.l([392 + dir * x, y, 392 + dir * a, b]);
            line(79, 284, 312, 454); line(57, 423, 176, 470);
            line(55, 625, 36, 746); line(46, 697, 100, 746);
            const label = (name, y, point) => {
                const x = dir < 0 ? 118 : 537, open = point !== undefined && s.dr[point] > .02;
                const end = dir < 0 ? x + name.length * 12 + 6 : x - 7;
                d.fill(x - 4, y - 13, name.length * 12 + 7, 26, "k");
                d.l([392 + dir * 61, y, end, y], "c", 2);
                d.t(name, x, y, "c", 19);
                if (open) d.box(392 + dir * 55 - 13, y - 7, 26, 14, "a", 4);
            };
            const left = dir < 0;
            if (s.frt) {   // 747-400F: dera e hundës, dera anësore majtas, dyert 1 dhe 5
                if (left) { label("NOSE CARGO", 140, 5); label("ENTRY 1", 203, 0); label("SIDE CARGO", 521, 1); label("ENTRY 5", 622); }
                else label("UPPER DECK", 203, 2);
            } else { [203, 308, 392, 521, 622].forEach((y, i) => label("ENTRY " + (i + 1), y, (left ? [0, 1, 5, 6, 7] : [2, 8, 9, 10, 11])[i])); label("UPPER DECK", 276); }
            if (left) label("MAIN ELEC", 175);
            else { label("FWD CARGO", 240, 3); label("CTR ELEC", 339); label("AFT CARGO", 559, 4); label("BULK CARGO", 588, s.frt ? 6 : 12); }
        }
    },
    GEAR(d, s) {
        const b = s.btemp || [0, 0], tire = (x, y, v) => { const g = d.x; g.beginPath(); g.arc(x, y - 14, 13, 3.1416, 6.2832); g.arc(x, y + 14, 13, 0, 3.1416); g.closePath(); g.strokeStyle = EC.w; g.lineWidth = 2.5; g.stroke(); if (v !== undefined) d.t(Math.min(9, Math.floor(v)), x, y, v >= 5 ? "a" : "w", 23, "center"); }, door = (x, y, p) => { if (p > .01 && p < .99) d.hatch(x - 40, y - 12, 80, 24); else { d.box(x - 42, y - 12, 84, 24, "w", 2); d.t("CLOSED", x, y, "w", 17, "center"); } };
        tire(372, 128); tire(412, 128); d.ring(392, 128, 5); door(392, 180, s.gp[0]);
        [[194, 1], [587, 2], [251, 1], [533, 2]].forEach(([x, k], j) => { const y = j < 2 ? 352 : 570, v = b[k - 1] || 0; [0, 62].forEach(o => { tire(x - 23, y + o, v); tire(x + 23, y + o, v); d.l([x - 9, y + o, x + 9, y + o], "w", 2.5); }); d.l([x, y, x, y + 62], "w", 2.5); d.ring(x, y + 31, 6, "w", 2.5, "k"); door(x, y + 116, s.gp[k]); });
        d.l([217, 312, 217, 248, 316, 248], "c", 2.5); d.l([564, 312, 564, 248, 468, 248], "c", 2.5); d.t("BRAKE TEMP", 392, 248, "c", 18, "center"); d.l([244, 468, 312, 468], "c", 2.5); d.l([537, 468, 472, 468], "c", 2.5); d.t("GEAR DOORS", 392, 468, "c", 18, "center");
    }
};
// pozicionet e sipërfaqeve: timoni sipër, eleronët anash, spoilerët, lartësia në mes
function b744Surf(d, s, x, y) {
    const tri = (X, Y, sd) => d.poly([X + sd * 3, Y, X + sd * 15, Y - 6, X + sd * 15, Y + 6], "w", "k"), ax = X => { d.l([X, y + 50, X, y + 190], "w", 2.5); [50, 120, 190].forEach(k => d.l([X - 5, y + k, X + 5, y + k], "w", 2)); }, r = x + 170 + s.rud * 100;
    d.t("RUD", x, y + 12, "c", 18); d.l([x + 60, y + 12, x + 280, y + 12], "w", 2.5); [60, 170, 280].forEach(k => d.l([x + k, y + 7, x + k, y + 17], "w", 2)); d.poly([r, y + 10, r - 6, y - 2, r + 6, y - 2], "w", "k"); d.poly([r, y + 14, r - 6, y + 26, r + 6, y + 26], "w", "k");
    [[40, s.ail], [300, -s.ail]].forEach(([k, v]) => { ax(x + k); tri(x + k, y + 120 - v * 66, -1); tri(x + k, y + 120 - v * 66, 1); d.t("AIL", x + k, y + 212, "c", 18, "center"); }); ax(x + 170); [-1, 1].forEach(q => tri(x + 170, y + 120 - s.elv * 66, q)); d.t("ELEV", x + 170, y + 212, "c", 18, "center");
    [[105, 0, -1], [235, 1, 1]].forEach(([k, i, sd]) => { d.l([x + k, y + 50, x + k, y + 120], "w", 2.5); tri(x + k, y + 120 - s.sp[i] * 68, sd); d.t("SPL", x + k, y + 142, "c", 18, "center"); });
}
function b744Lower(d, s, page) { d.clr(); const k = SYPAGE[page]; if (k && PG[k]) PG[k](d, s); }

class B744_EICAS extends BaseInstrument {
    get templateID() { return "B744_EICAS"; }
    get isInteractive() { return false; }
    connectedCallback() {
        super.connectedCallback(); const m = /Index=(\d)/i.exec(this.getAttribute("Url") || this.getAttribute("url") || ""); this.ix = m ? +m[1] : 1;
        this.d = new B744Draw(this.getChildById("Pamja")); this.m = b744Mem(); this.t = 0; this.st = { canc: new Set(), page: 0, pages: 1, rcl: 0, upT: 99, dt: 0, syn: 1 }; this.n = { c: syl("B744_CANC"), r: syl("B744_RCL"), k: syl("B744_MRST") }; this.old = { W: [], C: [] }; this.mw = this.mc = 0; this.bt = [0, 0]; if (this.ix === 1) sys("L:B744_SYN", "number", 1);
    }
    // Simulatori thërret Update() në çdo kuadër; onUpdate() nuk ekziston te BaseInstrument. Gabimi shkon te L:B744_ERR_EICAS që ta lexojë kutia.py.
    Update() {
        super.Update();
        try { this.onUpdate(); } catch (e) { if (!this.gabim) { this.gabim = 1; SimVar.SetSimVarValue("L:B744_ERR_EICAS", "number", 1); console.error("B744_EICAS", e, e.stack); } }
    }
    onUpdate() {
        super.onUpdate && super.onUpdate(); const now = Date.now(), dt = Math.min(1, (now - this.t) / 1000); if (dt < 0.12) return; this.t = now;
        const s = b744Read(); if (!syl("B744_TINIT") && this.ix === 1) { ["flt_deck", "pass", "cargo"].forEach(k => { if (!syl("B744_air_" + k + "_temp_ctrl_rheostat")) SimVar.SetSimVarValue("L:B744_air_" + k + "_temp_ctrl_rheostat", "number", .5); }); SimVar.SetSimVarValue("L:B744_TINIT", "number", 1); } if (!this.mcp0 && this.ix === 1 && syv("E:SIMULATION TIME", "seconds") > 5) { this.mcp0 = 1; if (syv("AUTOPILOT AIRSPEED HOLD VAR:1", "knots") < 100 && syb("SIM ON GROUND")) SimVar.SetSimVarValue("K:AP_SPD_VAR_SET", "number", 200); if (syb("SIM ON GROUND") && !Math.round(syv("AUTOPILOT HEADING LOCK DIR", "degrees"))) SimVar.SetSimVarValue("K:HEADING_BUG_SET", "number", Math.round(syv("PLANE HEADING DEGREES MAGNETIC", "degrees")) || 360); }   // MCP: loja e fshin vlerën e vënë para nisjes
        s.zt = this.zt = b744Zonat(s, this.zt); const st = this.st, org = syl("B744_EICAS_ORG") !== 0; if (org !== this.org) { this.org = org; this.style.display = org ? "none" : ""; } st.dt = dt; st.syn = syl("B744_SYN"); if (this.ix === 1) this.truri(s, dt); if (org) return; s.btemp = [syl("B744_BTMP_L"), syl("B744_BTMP_R")]; if (this.ix !== 1) s.jet = syl("B744_JET");
        const on = syb("CIRCUIT ON:" + (84 + this.ix)) && b744Eiu(s.f.eiu, s.src.eiu[2], 2) >= 0; if (!on) { if (!this.off) this.d.clr(); this.off = true; return; } this.off = false;
        if (this.ix === 1) b744Upper(this.d, s, this.g, st); else { s.stat = b744Msgs(s, this.m2 = this.m2 || b744Mem(), dt).S; b744Lower(this.d, s, st.syn); }
    }
    truri(s, dt) {
        const g = this.g = b744Msgs(s, this.m, dt), st = this.st, on = s.msb || s.acany; b744Ctl(s, this.m, dt).forEach(c => sys(c[0], c[1], c[2]));
        const c = syl("B744_CANC"), r = syl("B744_RCL"), k = syl("B744_MRST"); st.rcl = Math.max(0, st.rcl - dt);
        if (c !== this.n.c) { if (st.page + 1 < st.pages) st.page++; else { st.page = 0; g.C.concat(g.A).forEach(x => st.canc.add(x)); } } if (r !== this.n.r) { st.canc.clear(); st.page = 0; st.rcl = 2; }
        st.canc.forEach(x => { if (!g.C.includes(x) && !g.A.includes(x)) st.canc.delete(x); });
        if (g.W.some(x => !this.old.W.includes(x))) this.mw = 1; if (g.beep && g.C.some(x => !this.old.C.includes(x))) this.mc = 1; if (!g.W.length) this.mw = 0; if (!g.C.length) this.mc = 0; if (k !== this.n.k) this.mw = this.mc = 0; this.n = { c, r, k }; this.old.W = g.W; if (g.beep) this.old.C = g.C;
        const put = (n, v) => { if (this["p" + n] !== v) { this["p" + n] = v; sys("L:" + n, "number", v); } }; const org = syl("B744_EICAS_ORG") !== 0, G = (n, v) => org ? +(syl("Generic_Master_" + n + "_Active") !== 0) : v; /* me EICAS-in origjinal dritat ndjekin mesazhet e tij */ put("B744_MW", on ? (s.ftest ? 1 : G("Warning", this.mw)) : 0); put("B744_MC", on ? G("Caution", this.mc) : 0); put("B744_DCISO", s.acany ? 0 : 1); put("B744_JET", Math.round(s.jet || 0));
        put("B744_PACK_FLOW", +(s.acany && s.pack.some((x, i) => x && s.duct[i] > 0)));
        // Mos integro pauzat ose kërcimet gjatë ngarkimit të një fluturimi.
        const clock = syv("SIMULATION TIME", "seconds"), delta = clock - this.fuelClock;
        this.fuelClock = clock;
        const elapsed = delta > 0 && delta <= 60 ? delta : 0;
        // karburanti i harxhuar për motor dhe sasia e llogaritur, për PROGRESS 2; nisin nga zero me ndezjen e parë në tokë
        const nd = s.run.some((x, i) => x && s.n2[i] > 15); if (!this.fu || (nd && !this.nd && s.gnd)) { this.fu = [0, 0, 0, 0]; this.fk = s.tot; } else this.fu = this.fu.map((x, i) => x + (s.run[i] ? Math.max(0, s.ff[i]) : 0) * elapsed / 3600);
        this.nd = nd;
        this.fu.forEach((x, i) => put("B744_FU_" + (i + 1), Math.round(x / 10) * 10)); put("B744_FCAL", Math.round((this.fk - this.fu.reduce((a, b) => a + b, 0)) / 10) * 10);
        // frenat: 0-4 e bardhë, 5-9 ambër; energjia ~ shpejtësi x frenim, ftohja me konstante ~20 min
        this.bt = this.bt.map((v, i) => { const e = s.gnd ? s.bt[i] * Math.pow(s.gs / 160, 2) * dt * 0.35 : 0; return Math.max(0, Math.min(9.9, v + e - v * dt / 1200 * (s.gp[0] > .9 && !s.gnd ? 3 : 1))); }); put("B744_BTMP_L", Math.round(this.bt[0] * 10) / 10); put("B744_BTMP_R", Math.round(this.bt[1] * 10) / 10);
    }
}
if (typeof registerInstrument === "function") registerInstrument("b744-eicas", B744_EICAS);
