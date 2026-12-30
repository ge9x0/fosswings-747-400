// ISFD e 747-400: ekrani bazë vjen nga simulatori (vetëm me referencë). Këtu shtohen altimetri i vet (nr. 3), HP/IN, STD, APP (LOC dhe G/S) dhe ATT RST.
(function () {
    try {
        const get = SimVar.GetSimVarValue, lv = n => Number(get("L:B744_ISFD_" + n, "number")) || 0;
        // originali lexon altimetrin e F/O-së; ISFD-ja ka të vetin
        SimVar.GetSimVarValue = function (n, u, d) { return get.call(SimVar, n === "INDICATED ALTITUDE:2" ? "INDICATED ALTITUDE:3" : n === "KOHLSMAN SETTING HG:2" ? "KOHLSMAN SETTING HG:3" : n, u, d); };
        B747_8_SAI_BaroIndicator.prototype.update = function () {
            if (!this.line) return; const p = get.call(SimVar, "KOHLSMAN SETTING MB:3", "millibars");
            diffAndSetText(this.line, lv("STD") ? "STD" : lv("IN") ? (p / 33.8639).toFixed(2) + " IN" : Math.round(p) + " HPA");
        };
        const X = 233, Y = 215, H = 32, pika = (x, y) => `<circle cx="${x}" cy="${y}" r="4"/>`, rombi = (id, x, y) => `<path id="${id}" d="M${x - 8} ${y}L${x} ${y - 8}L${x + 8} ${y}L${x} ${y + 8}Z" fill="#e040e0" stroke="none"/>`;
        const D = [-2, -1, 1, 2], svg = `<svg viewBox="0 0 512 478" style="position:absolute;left:0;top:0;width:100%;height:100%;z-index:5" font-family="Roboto" font-size="22" text-anchor="middle">
<g id="b7App"><text x="125" y="56" fill="#40e060">APP</text><g fill="none" stroke="#fff" stroke-width="2">${D.map(i => pika(X + i * H, 388) + pika(352, Y + i * H)).join("")}<path d="M${X} 378V398M342 ${Y}H362"/></g>${rombi("b7Loc", X, 388)}${rombi("b7Gs", 352, Y)}<g fill="#ffb000"><text id="b7LocF" x="${X}" y="374">LOC</text><text id="b7GsF" x="334" y="${Y - 70}">G/S</text></g></g>
<g id="b7Att"><rect x="97" y="26" width="272" height="383" fill="#000"/><text id="b7AttT" x="${X}" y="${Y}" font-size="30" fill="#ffb000"></text></g></svg>`;
        const el = {}, sh = (k, v) => { const s = v ? "" : "none"; if (el[k].style.display !== s) el[k].style.display = s; }, up = B747_8_SAI.prototype.onUpdate; let rst = 0;
        const vizato = root => {
            if (!el.b7App) { const h = root.querySelector("#B744Isfd"); if (!h) return; h.innerHTML = svg; ["b7App", "b7Loc", "b7Gs", "b7LocF", "b7GsF", "b7Att", "b7AttT"].forEach(k => { el[k] = h.querySelector("#" + k); }); }
            const now = Date.now(), app = lv("APP") > 0; sh("b7App", app);
            if (app) {
                const v = n => Number(get.call(SimVar, n, "number")) || 0, i = [3, 4, 1, 2].find(n => get.call(SimVar, "NAV HAS LOCALIZER:" + n, "bool") && get.call(SimVar, "NAV HAS NAV:" + n, "bool")), gs = i && get.call(SimVar, "NAV HAS GLIDE SLOPE:" + i, "bool"), k = x => Math.max(-1, Math.min(1, x)) * 2 * H;
                sh("b7Loc", !!i); sh("b7LocF", !i); sh("b7Gs", !!gs); sh("b7GsF", !gs);
                if (i) el.b7Loc.setAttribute("transform", "translate(" + k(v("NAV CDI:" + i) / 127).toFixed(1) + " 0)"); if (gs) el.b7Gs.setAttribute("transform", "translate(0 " + k(v("NAV GSI:" + i) / 119).toFixed(1) + ")");
            }
            if (lv("RST") && !rst) rst = now + 10000; if (rst && now >= rst) { rst = 0; SimVar.SetSimVarValue("L:B744_ISFD_RST", "number", 0); }
            sh("b7Att", !!rst); if (rst) diffAndSetText(el.b7AttT, "ATT:" + Math.ceil((rst - now) / 1000) + "s");
        };
        B747_8_SAI.prototype.onUpdate = function (d) { up.call(this, d); try { vizato(this); } catch (e) { if (!this.b7e) { this.b7e = 1; console.error("B744_ISFD " + e.message); } } };
        window.B744_ISFD = { vizato };
    } catch (e) { console.error("B744_ISFD " + e.message); }
})();
