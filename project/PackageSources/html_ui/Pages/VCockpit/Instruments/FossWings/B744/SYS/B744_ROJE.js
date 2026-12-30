// Keeps the other displays alive if one of our panels fails to load.
setTimeout(function () {
    ["EFB", "LCD", "EICAS"].forEach(function (k) {
        if (!document.getElementById("B744_" + k) || window.customElements.get("b744-" + k.toLowerCase())) return;
        class Bosh extends BaseInstrument { get templateID() { return "B744_" + k; } }
        console.error("B744_ROJE: display " + k + " failed"); SimVar.SetSimVarValue("L:B744_ERR_" + k, "number", 2); registerInstrument("b744-" + k.toLowerCase(), Bosh);
    });
}, 4000);
