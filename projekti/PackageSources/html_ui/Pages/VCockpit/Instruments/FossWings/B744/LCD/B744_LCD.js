// FOSS Wings 747-400: radiot, transponderi dhe orët. Një teksturë 1024x256, dritaret sipas lcd.json.
const B744_WIN = {"RTL_A": [0, 0, 240, 57], "RTL_S": [256, 0, 240, 57], "RTR_A": [512, 0, 240, 57], "RTR_S": [768, 0, 240, 57], "RTC_A": [0, 64, 240, 57], "RTC_S": [256, 64, 240, 57], "XPDR": [512, 64, 200, 100], "ORA1_U": [0, 176, 240, 76], "ORA1_D": [512, 176, 208, 76], "ORA2_U": [256, 176, 240, 76], "ORA2_D": [768, 176, 208, 76]};
class B744_LCD extends BaseInstrument {
    get templateID() { return "B744_LCD"; }
    get isInteractive() { return false; }
    connectedCallback() {
        super.connectedCallback();
        const root = this.getChildById("Mainframe");
        this.cells = {};
        for (const k in B744_WIN) {
            const [x, y, w, h] = B744_WIN[k];
            const e = document.createElement("div");
            e.style.left = x + "px"; e.style.top = y + "px"; e.style.width = w + "px"; e.style.height = h + "px";
            e.style.lineHeight = h + "px"; e.style.fontSize = Math.floor(Math.min(h * 0.86, w / 4.4)) + "px";
            if (k.startsWith("ORA")) e.className = "ora";
            root.appendChild(e); this.cells[k] = e;
        }
        this.last = {}; this.t = 0;
    }
    put(k, s) { if (this.cells[k] && this.last[k] !== s) { this.last[k] = s; this.cells[k].textContent = s; } }
    L(n) { return SimVar.GetSimVarValue("L:" + n, "number"); }
    static hms(t, sec) { const p = v => String(Math.floor(v)).padStart(2, "0"); return p(t / 3600 % 24) + ":" + p(t / 60 % 60) + (sec ? ":" + p(t % 60) : ""); }
    // Simulatori thërret Update() në çdo kuadër; onUpdate() nuk ekziston te BaseInstrument. Gabimi shkon te L:B744_ERR_LCD që ta lexojë kutia.py.
    Update() {
        super.Update();
        try { this.onUpdate(); } catch (e) { if (!this.gabim) { this.gabim = 1; SimVar.SetSimVarValue("L:B744_ERR_LCD", "number", 1); console.error("B744_LCD", e, e.stack); } }
    }
    // Selektorët e orës. ET: 0 HLD, 1 RUN, 2 RESET (kthehet vetë te HLD). SET: 0 RUN, 1 HLDY, 2 MSM, 3 HSD (pas 2 s, një hap në sekondë).
    ora(n) {
        const o = (this.oret = this.oret || {})[n] || (this.oret[n] = { et: 0, of: 0, t: 0, sp: 0, k: 0, rt: 0 }), s = n === 1 ? "capt" : "fo", t = SimVar.GetSimVarValue("SIMULATION TIME", "seconds") || 0, dt = Math.max(0, Math.min(1, t - o.t)); o.t = t;
        const e = this.L("B744_fltInst_" + s + "_clock_et_sel_pos"), p = this.L("B744_fltInst_" + s + "_clock_set_sel_pos");
        if (e === 1) o.et += dt; else if (e === 2) { o.et = 0; o.rt += dt; if (o.rt > .6) { o.rt = 0; SimVar.SetSimVarValue("L:B744_fltInst_" + s + "_clock_et_sel_pos", "number", 0); } }
        if (p !== o.sp) { o.sp = p; o.k = 0; if (p === 1) { const z = SimVar.GetGlobalVarValue("ZULU TIME", "seconds") + o.of; o.of -= ((z % 60) + 60) % 60; } }
        if (p === 1) o.of -= dt; else if (p > 1) { const a = Math.floor(Math.max(0, o.k - 1)); o.k += dt; o.of += (Math.floor(Math.max(0, o.k - 1)) - a) * (p === 2 ? 60 : 3600); }
        return o;
    }
    // Gjendja e radiove dhe e interfonit nga L-vars; logjika është te B744_COM.js
    com(pwr, now) {
        const L = n => this.L(n) || 0, dt = Math.min(1, (now - (this.ct || now)) / 1000), p = {}, r = {}; this.ct = now;
        for (const k of ["L", "C", "R"]) {
            const a = n => "B744_AUD_" + k + "_" + n, v = n => L("B744_ap_" + k + "_" + n + "_audio_vol");
            p[k] = { x: L("B744_XMT_" + k), n: L("B744_CABN_" + k), k: L("B744_PTT_" + k), a: COM_TX.map(n => L(a(n))), v: COM_TX.map(v), sp: L(a("spkr")), spv: v("spkr") };
            r[k] = { sel: L("B744_RTP_" + k), off: L("B744_RTP_" + k + "_OFF"), b: L("B744_RTP_" + k + "_OFB"), sens: L("B744_comm_rtp_" + k + "_hf_sens_ctrl_rheostat") / 1000 };
        }
        const g = b744Com({ pwr, obs: L("B744_toggle_switch_position_14"), call: COM_TX.map((_, i) => L("B744_CALL_" + i)), p, r, hs: [L("B744_HF_SENS_1"), L("B744_HF_SENS_2")] }, this.cm = this.cm || {}, dt);
        g.out.forEach(o => SimVar.SetSimVarValue(...o)); return g.sen;
    }
    onUpdate() {
        super.onUpdate && super.onUpdate();
        const now = Date.now(); if (now - this.t < 100) return; this.t = now;
        const on = this.L("B744_PWR") > 0, sen = this.com(on, now);
        for (const p of ["L", "C", "R"]) {
            const n = Math.min(5, Math.max(1, this.L("B744_RTP_" + p) || 1)), ok = on && !this.L("B744_RTP_" + p + "_OFF");   // 1-3 VHF L/R/C, 4-5 HF L/R (kHz)
            for (const [s, v] of [["A", "ACTIVE"], ["S", "STANDBY"]])
                this.put("RT" + p + "_" + s, !ok ? "" : n > 3 ? (s === "S" && p in sen ? "SEN " + sen[p] : (this.L("B744_HF_" + s + "_" + (n - 3)) / 1000).toFixed(3)) : SimVar.GetSimVarValue("COM " + v + " FREQUENCY:" + n, "MHz").toFixed(3));
        }
        this.put("XPDR", on ? String(Math.round(SimVar.GetSimVarValue("TRANSPONDER CODE:1", "number"))).padStart(4, "0") : "");
        const z = SimVar.GetGlobalVarValue("ZULU TIME", "seconds");
        for (const n of [1, 2]) {
            const c = this.L("B744_CHR_" + n), run = this.L("B744_CHR_RUN_" + n), o = this.ora(n);
            const d = String(SimVar.GetGlobalVarValue("ZULU DAY OF MONTH", "number")).padStart(2, "0") + "." + String(SimVar.GetGlobalVarValue("ZULU MONTH OF YEAR", "number")).padStart(2, "0");
            const viti = Math.floor(now / 2000) % 2 ? String(SimVar.GetGlobalVarValue("ZULU YEAR", "number")) : d;   // data dhe viti ndërrohen (AOM f.321)
            this.put("ORA" + n + "_U", on ? (this.L("B744_CLK_DATE_" + n) ? viti : B744_LCD.hms(((z + o.of) % 86400 + 86400) % 86400, false)) : "");
            this.put("ORA" + n + "_D", !on ? "" : run ? String(Math.floor(c / 60)).padStart(2, "0") : B744_LCD.hms(o.et, false));   // sekondat i tregon akrepi
        }
    }
}
registerInstrument("b744-lcd", B744_LCD);
