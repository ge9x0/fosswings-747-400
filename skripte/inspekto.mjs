// Lidhet me inspektorin e ekraneve të MSFS (Coherent, 127.0.0.1:19999): node skripte/inspekto.mjs <titull|*> '<js>' [--log sekonda]
const [, , sel, js, , sek] = process.argv; const L = (await (await fetch("http://127.0.0.1:19999/pagelist.json")).json()).filter(p => /VCockpit\.html/.test(p.url) && (sel === "*" || p.title.includes(sel)));
await Promise.all(L.map(p => new Promise(ok => {
    const w = new WebSocket(`ws://127.0.0.1:19999/devtools/page/${p.id}`), log = [], t = setTimeout(() => { console.log("##", p.title, "PA PËRGJIGJE"); w.close(); ok(); }, 9000);
    w.onerror = e => { clearTimeout(t); console.log("##", p.title, "gabim lidhjeje", e.message || ""); ok(); };
    w.onopen = () => { if (sek) { w.send(JSON.stringify({ id: 1, method: "Console.enable" })); } w.send(JSON.stringify({ id: 2, method: "Runtime.evaluate", params: { expression: js, returnByValue: true } })); };
    w.onmessage = m => { const d = JSON.parse(m.data); if (d.method === "Console.messageAdded") { const q = d.params.message; if (q.level !== "log" || /error|fail/i.test(q.text)) log.push(`${q.level} ${String(q.text).slice(0, 400)} ${q.url || ""}:${q.line || ""}`); }
        if (d.id === 2) { clearTimeout(t); setTimeout(() => { const r = d.result && d.result.result; console.log("##", p.title, "\n", r ? (typeof r.value === "string" ? r.value : JSON.stringify(r.value ?? r.description)) : JSON.stringify(d.error)); [...new Set(log)].slice(0, 25).forEach(x => console.log("   ", x)); w.close(); ok(); }, (sek || 0) * 1000); } };
})));
process.exit(0);
