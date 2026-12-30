// FOSS Wings 747-400. Avionika e Working Title vjen nga simulatori i përdoruesit (vetëm me referencë, asgjë e kopjuar).
// Ky skript mban regjistrimin e instrumentit derisa B744_400.js t'i ketë vënë të dhënat e -400.
(function () {
    const reg = window.registerInstrument; if (typeof reg !== "function" || window.B744_PRIT) return;
    window.B744_PRIT = []; window.B744_REG = reg;
    window.registerInstrument = function (n, c) { if (/^wtb748/i.test(n) && window.B744_PRIT) { window.B744_PRIT.push([n, c]); setTimeout(() => window.B744_PRIT && window.B744_LESHO(), 15000); /* nëse skripti i dytë nuk arrin, avionika niset me të dhënat e veta */ } else reg.call(window, n, c); };
    window.B744_LESHO = function () { const L = window.B744_PRIT || []; window.B744_PRIT = null; window.registerInstrument = reg; L.forEach(([n, c]) => reg.call(window, n, c)); };
})();
