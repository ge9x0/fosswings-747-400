// Prova e kabinës në lojë: ekzekuton kodin e vërtetë të çdo klikimi (L:B744_TST) dhe shikon nëse simulatori ndryshoi. Rezultati: L:B744_TR_<nr> 1 punon, 2 nuk u përgjigj.
class B744Prova {
    constructor() { this.on = false; this.r = {}; }
    lexo(k) { return k[5].map(x => { const [n, u] = x.split("|"); return n.startsWith("L:") ? LV(n.slice(2)) : gv(n, u); }); }
    nis(ku) { this.l = KLIK.filter(k => k[4] === ku); this.i = 0; this.h = 0; this.on = true; this.ku = ku; this.at = LV("AS01B_AUTO_THROTTLE_ARM_STATE"); this.trim = gv("ELEVATOR TRIM POSITION", "degrees"); this.prit = Date.now() + 2500; SL("B744_TSTON", 1); }
    ndal() { this.on = false; if (this.at !== undefined) SL("AS01B_AUTO_THROTTLE_ARM_STATE", this.at); if (this.trim !== undefined && gv("SIM ON GROUND", "bool")) sv("ELEVATOR TRIM POSITION", "degrees", this.trim); SL("B744_TSTON", 0); SL("B744_TST", 0); }
    hap(x) { const m = /^([HLK]):([^=]+)=?(.*)$/.exec(x), v = m[3] === "" ? 1 : Number(m[3]); if (m[1] === "L") { (this.kt = this.kt || []).push([m[2], LV(m[2])]); SL(m[2], v); } else sv(m[1] + ":" + m[2], "number", v); }
    ndryshoi(a, b) { return a.some((x, i) => Math.abs(x - b[i]) > 1e-5); }
    fund(k, ok) {
        this.r[k[0]] = ok ? 1 : 2; SL("B744_TR_" + k[0], ok ? 1 : 2); if (k[6]) SL(k[6], 0); (this.kt || []).forEach(x => SL(x[0], x[1])); this.kt = []; this.h = 0; this.p = 0; this.i++; this.prit = Date.now() + 250; if (this.i >= this.l.length) this.ndal(); }
    tick() {
        if (!this.on) return; const now = Date.now(); if (now < this.prit) return; const k = this.l[this.i], n = k[0];
        if (this.h === 0) { if (k[8] && (this.p || 0) < k[8].length) { this.hap(k[8][this.p || 0]); this.p = (this.p || 0) + 1; this.prit = now + (k[8][0][0] === "H" ? 650 : 400); return; }   // gjurma e ekranit rifreskohet çdo 300 ms
            if (k[6] && !LV(k[6])) { SL(k[6], 1); this.prit = now + 300; return; } this.a = this.lexo(k); SL("B744_TST", n); this.t = now; this.h = 1; this.prit = now + 250; return; }
        const v = this.lexo(k), d = this.ndryshoi(this.a, v), koha = now - this.t;
        if (this.h === 1) {   // pas klikimit të parë
            if (d) { if (k[3] === "W" || k[3] === "H") { SL("B744_TST", -n); this.ok = 1; this.h = 3; this.prit = now + 350; } else if (k[7]) { SL("B744_TST", n); this.h = 3; this.prit = now + 350; } else this.fund(k, true); return; }
            if (koha < (k[3] === "W" ? 900 : 1800)) return;
            if (k[3] !== "S") { SL("B744_TST", -n); this.t = now; this.h = 2; this.prit = now + 250; return; }   // rrotulla mund të jetë në fund: provohet mbrapsht
            return this.fund(k, false);
        }
        if (this.h === 2) { if (d) { if (k[3] === "W") SL("B744_TST", n); this.fund(k, true); } else if (koha > 900) this.fund(k, false); return; }
        this.fund(k, true);
    }
}
