// FOSS Wings 747-400: panelet audio (ACP), panelet e radiove (RTP), interfoni i kabinës dhe thirrjet.
// Rregullat vijnë nga përshkrimi i paneleve në manual; koha e përgjigjes së kabinës është vlerësimi ynë.
// Renditja e transmetuesve: 0 VHF L, 1 VHF C, 2 VHF R, 3 FLT, 4 CAB, 5 PA, 6 HF L, 7 HF R, 8 SAT L, 9 SAT R.
const COM_TX = ["vhf_L", "vhf_C", "vhf_R", "flt", "cab", "pa", "hf_L", "hf_R", "sat_L", "sat_R"], COM_PJ = 8, COM_P = ["L", "C", "R"];
// s: pwr, obs (-1 CAPT, 0 NORM, 1 F/O), call[10], p{L,C,R}: { x mic, n numri i shtypjeve CAB, k PTT, a[10] marrësit, v[10] volumet, sp, spv }, r{L,C,R}: { sel, off, b, sens }, hs[2]
function b744Com(s, m, dt) {
    const out = [], set = (n, v) => { m.w = m.w || {}; if (m.w[n] !== v) { m.w[n] = v; out.push(["L:" + n, "number", v]); } };
    m.t = (m.t || 0) + dt; m.p = m.p || {}; m.r = m.r || {};
    // OBS AUDIO: CAPT ose F/O e zëvendëson panelin e atij piloti me atë të vëzhguesit
    const act = COM_P.filter(p => !(p === "L" && s.obs < 0) && !(p === "R" && s.obs > 0)), ptt = act.some(p => s.p[p].k !== 0);
    if (m.obs !== undefined && m.obs !== s.obs) { const p = s.obs ? "C" : m.obs < 0 ? "L" : "R", x = s.p[p].x; if (x < 3) out.push(["K:PILOT_TRANSMITTER_SET", "number", [0, 2, 1][x]]); } m.obs = s.obs;
    // thirrjet: gongu kur vijnë, shuhen me zgjedhjen e transmetuesit ose me PTT
    const call = s.call.slice(); m.c0 = m.c0 || Array(10).fill(0);
    if (s.pwr && call.some((c, i) => c && !m.c0[i])) { m.gong = ((m.gong || 0) + 1) % 1000; out.push(["L:B744_GONG", "number", m.gong]); }
    const ul = i => { if (call[i]) { call[i] = 0; out.push(["L:B744_CALL_" + i, "number", 0]); return true; } return false; };
    for (const p of COM_P) {
        const q = s.p[p], o = m.p[p] = m.p[p] || { x: q.x, n: q.n, k: 0, tn: -9 };
        if (q.x !== o.x && ul(q.x) && q.x === 4) m.cab = 3;
        if (q.k && !o.k && ul(q.k < 0 ? 3 : q.x) && q.k > 0 && q.x === 4) m.cab = 3;
        if (q.n !== o.n) { if (m.t - o.tn < 1.5 && !call[4]) { m.cab = 2; m.ct = 0; } o.tn = m.t; }   // CAB dy herë shpejt thërret stacionin me përparësi
        o.x = q.x; o.n = q.n;
        // PTT është me sustë; te simulatori kthehet vetë pas 1.5 s
        if (q.k !== o.k) o.kt = 0; else if (q.k) { o.kt += dt; if (o.kt > 1.5) out.push(["L:B744_PTT_" + p, "number", 0]); } o.k = q.k;
    }
    m.c0 = call;
    // interfoni i kabinës: 0 i lirë, 1 sinjali i thirrjes, 2 bie, 3 i lidhur
    const cab = act.some(p => s.p[p].x === 4); m.ct = (m.ct || 0) + dt;
    if (!cab || !s.pwr) m.cab = 0; else if (!m.cab) m.cab = 1; if (m.cab === 2 && m.ct > COM_PJ) m.cab = 3;
    set("B744_CAB_ST", m.cab); set("B744_TON", !s.pwr || !cab || call[4] ? 0 : m.cab === 1 ? 1 : m.cab === 2 && m.ct % 6 < 2 ? 2 : 0);
    // vëllimi: marrësi dëgjohet me dritën e gjelbër ose kur është zgjedhur mikrofoni; altoparlanti shuhet kur transmetohet
    const vol = i => Math.max(0, ...act.map(p => { const q = s.p[p]; return (q.a[i] || q.x === i ? q.v[i] : 0) * (.6 + (q.sp && !ptt && p !== "C" ? .4 * q.spv : 0)); }));
    set("B744_TONV", Math.round(vol(4) * 100));
    const tx = i => act.some(p => s.p[p].k > 0 && s.p[p].x === i);
    set("B744_HFV", s.pwr ? Math.round(Math.max(...[0, 1].map(h => tx(6 + h) ? 0 : vol(6 + h) * s.hs[h] / 100)) * 100) : 0);
    set("B744_PA_USE", s.pwr && tx(5) ? 1 : 0);
    const T = act.find(p => s.p[p].k !== 0); set("B744_TX", !s.pwr || !T ? -1 : s.p[T].k < 0 ? 3 : s.p[T].x);
    // RTP: OFF duhet mbajtur 2 s; ndezja është e menjëhershme. HF SENS vlen për HF-në e zgjedhur, edhe me panelin fikur.
    const sen = {};
    for (const p of COM_P) {
        const q = s.r[p], o = m.r[p] = m.r[p] || { b: 0, sens: q.sens, ts: 0 };
        if (q.b && !o.b) { o.bt = 0; o.mb = !q.off; if (q.off) out.push(["L:B744_RTP_" + p + "_OFF", "number", 0]); }
        else if (q.b && o.mb) { o.bt += dt; if (o.bt >= 2) { o.mb = false; out.push(["L:B744_RTP_" + p + "_OFF", "number", 1]); } } o.b = q.b;
        o.ts = Math.max(0, o.ts - dt); if (Math.abs(q.sens - o.sens) > .001) { o.sens = q.sens; if (q.sel > 3) { o.ts = 2; out.push(["L:B744_HF_SENS_" + (q.sel - 3), "number", Math.round(q.sens * 100)]); } }
        if (o.ts > 0 && q.sel > 3) sen[p] = Math.round(q.sens * 100);
    }
    return { out, sen };
}
if (typeof module !== "undefined") module.exports = { b744Com };
