// node ideas.mjs --pick [topic or province id] : 6 fresh, different starting points for the three proposals
// node ideas.mjs [topic or province id]  : list subjects and video ideas nobody has made yet (looks in ./out)
import fs from "node:fs"; import { provinces, catalog } from "./lib.mjs"; const pick = process.argv.includes("--pick"), q = process.argv.slice(2).find(a => !a.startsWith("--")), done = fs.existsSync("out") ? fs.readdirSync("out") : [];
const F = { province: ["guess: which province?", "meet: say hello", "song: play the song", "lyrics: change or translate one line", "lyrics: finish the line", "versus: another province", "app chat: tour guide", "app player: karaoke/radio", "app game: characters", "app lesson: school quiz"], glb: ["guess: name the silhouette", "spin: 3 facts", "versus: vote", "app ar", "app build", "app lesson"], parts: ["parts: take it apart"], yant: ["draw: line by line", "reel: 22 yantras"] };
const P = provinces(), C = catalog().items, out = []; for (const p of P) out.push([p.id, `${p.provinceKm} ${p.province}${p.sensitive ? " (Center must approve: song speaks of the border conflict)" : ""}`, F.province]);
for (const i of C) out.push([i.id, `${i.km} ${i.en}`, [...(i.topic === "sak-yant" ? F.yant : F.glb), ...(["instruments", "houses", "boats", "carts", "farm-tools"].includes(i.topic) ? F.parts : [])]]);
const L = out.filter(o => !q || o[0].startsWith(q) || o[0].includes(q)); if (!L.length) { console.log(`Nothing matches "${q}". Topics: provinces, ${[...new Set(C.map(i => i.topic))].join(", ")}`); process.exit(1); }
if (pick) { // different subjects, topics and formats; skips subjects already in ./out
  const made = done.join(" "), sh = a => a.map(x => [Math.random(), x]).sort((a, b) => a[0] - b[0]).map(x => x[1]), feel = sh(["funny", "curious", "proud", "surprised", "competitive", "nostalgic"]), topics = new Set(), forms = new Set(), res = [];
  const few = L.length < 6, key = g => (few ? g : g.split(":")[0]);
  for (const pass of [0, 1, 2, 3]) for (const [id, n, f] of sh(L)) { // later passes relax: topic, then repeats of a subject when staff named only one or two
    if (res.length === 6) break; const t = id.includes("/") ? id.split("/")[0] : "province", short = id.split("/").pop().replace(/^\d+-/, ""), strict = pass === 0;
    if ((strict && (topics.has(t) || made.includes(short))) || (!few && res.some(r => r.id === id))) continue;
    for (const g of sh(f).filter(x => !forms.has(key(x)) || (pass === 3 && !few)).slice(0, few ? 6 : 1)) { if (res.length === 6) break; topics.add(t); forms.add(key(g)); res.push({ id, n, g }); if (!few) break; } }
  res.forEach((r, i) => console.log(`${i + 1}. ${r.id}  ${r.n}\n   play: ${r.g}   feeling: ${r.id.startsWith("sak-yant") ? "calm and respectful" : feel[i]}`)); console.log("\nTurn these into 3 proposals with reasons (references/coach.md). Read each subject's repo page first."); process.exit(0); }
for (const [id, n, f] of L) console.log(`${id}  ${n}\n    ${f.join(" | ")}`); console.log(`\n${L.length} subjects, ${L.reduce((a, l) => a + l[2].length, 0)} ideas. Made already: ${done.join(", ") || "none"}`);
