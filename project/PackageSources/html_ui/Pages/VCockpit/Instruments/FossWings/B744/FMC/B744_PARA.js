// Holds instrument registration until the -400 data is applied. The Working Title avionics are used by reference only.
(function () {
    const reg = window.registerInstrument; if (typeof reg !== "function" || window.B744_PRIT) return;
    window.B744_PRIT = []; window.B744_REG = reg;
    window.registerInstrument = function (n, c) { if (/^wtb748/i.test(n) && window.B744_PRIT) { window.B744_PRIT.push([n, c]); setTimeout(() => window.B744_PRIT && window.B744_LESHO(), 15000); } else reg.call(window, n, c); };
    window.B744_LESHO = function () { const L = window.B744_PRIT || []; window.B744_PRIT = null; window.registerInstrument = reg; L.forEach(([n, c]) => reg.call(window, n, c)); };
})();
