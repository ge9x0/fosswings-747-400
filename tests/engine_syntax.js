// Checks that all JS runs on the sim engine (ES2017).
const fs = require("fs"), P = require("path"), A = require("internal/deps/acorn/acorn/dist/acorn"), D = P.join(__dirname, "../project/PackageSources/html_ui"); let bad = 0, n = 0;
const PA = new Set("flat flatMap at findLast findLastIndex matchAll replaceAll trimStart trimEnd replaceChildren roundRect toSorted toReversed".split(" ")), PO = { Object: ["fromEntries", "hasOwn", "groupBy"], Promise: ["allSettled", "any"] }, PG = new Set("globalThis structuredClone AbortController queueMicrotask".split(" "));
const g = (f, x, t) => { bad++; const s = fs.readFileSync(f, "utf8").slice(0, x).split("\n"); console.log("GABIM", P.basename(f) + ":" + s.length, t); };
const ec = (f, x) => { if (!x || typeof x !== "object") return; if (Array.isArray(x)) return x.forEach(y => ec(f, y));
    if (x.type === "ObjectExpression") x.properties.forEach(p => p.type === "SpreadElement" && g(f, p.start, "{...x} is not supported"));
    if (x.type === "CallExpression") x.callee.thirr = 1;
    if (x.type === "MemberExpression" && !x.computed) { if (PA.has(x.property.name) && x.thirr) g(f, x.property.start, "." + x.property.name + " does not exist"); if ((PO[x.object.name] || []).includes(x.property.name)) g(f, x.start, x.object.name + "." + x.property.name + " does not exist"); }
    if (x.type === "MemberExpression" && x.property.name === "finally") g(f, x.property.start, "Promise.finally does not exist");
    if (x.type === "Identifier" && PG.has(x.name)) g(f, x.start, x.name + " does not exist"); if (x.type === "ForOfStatement" && x.await) g(f, x.start, "for await");
    if (x.type === "UnaryExpression" && x.argument.type === "AwaitExpression" && fs.readFileSync(f, "utf8")[x.argument.start - 1] !== "(") g(f, x.start, "unary operator before await: not supported by the sim");
    if (x.regex && /\(\?<[=!a-z]/i.test(x.regex.pattern)) g(f, x.start, "regex lookbehind/named"); for (const k in x) if (k !== "loc") ec(f, x[k]); };
const w = d => fs.readdirSync(d, { withFileTypes: true }).forEach(e => { const f = P.join(d, e.name); if (e.isDirectory()) return w(f); if (!/\.js$/.test(f)) return; n++; let t; try { t = A.parse(fs.readFileSync(f, "utf8"), { ecmaVersion: 2018 }); } catch (e2) { return g(f, e2.pos || 0, e2.message); } ec(f, t); });
w(D); console.log(bad ? "FAILED " + bad : "PASSED " + n + " files"); process.exitCode = bad ? 1 : 0;
