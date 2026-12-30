// Roja: loja i nis ekranet vetëm kur ngarkohen të gjitha. Nëse skripti i një paneli tonë dështon, regjistrohet një ekran bosh që PFD, ND, FMC dhe ISFD të punojnë gjithsesi.
setTimeout(function () {
    ["EFB", "LCD", "EICAS"].forEach(function (k) {
        if (!document.getElementById("B744_" + k) || window.customElements.get("b744-" + k.toLowerCase())) return;
        class Bosh extends BaseInstrument { get templateID() { return "B744_" + k; } }
        console.error("B744_ROJE: ekrani " + k + " dështoi"); SimVar.SetSimVarValue("L:B744_ERR_" + k, "number", 2); registerInstrument("b744-" + k.toLowerCase(), Bosh);
    });
}, 4000);
