// Shared helpers: find the repo, Playwright, ffmpeg, the NUM logo. Works on Windows, macOS and Linux.
import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import http from "node:http"; import { fileURLToPath } from "node:url"; import { createRequire } from "node:module"; import { spawnSync, execSync } from "node:child_process";
export const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const RAW = "https://raw.githubusercontent.com/camboversecenter/CamboVerse/main/";
export const CACHE = process.env.CAMBOVERSE_CACHE || path.join(os.tmpdir(), "camboverse-video-cache");
const isRepo = d => d && fs.existsSync(path.join(d, "camboverse-provinces"));
export function repo() {
  const c = [process.env.CAMBOVERSE_REPO]; for (let d = SKILL; d !== path.dirname(d); d = path.dirname(d)) c.push(d); for (let d = process.cwd(); d !== path.dirname(d); d = path.dirname(d)) c.push(d, path.join(d, "CamboVerse"));
  return c.find(isRepo) || null;
}
// A repo file: from the local copy, or downloaded once from the public GitHub repo.
export async function asset(rel) {
  if (path.isAbsolute(rel) && fs.existsSync(rel)) return rel;
  if (path.isAbsolute(rel) || rel.split(/[\\/]/).includes("..")) throw Error("Use a path inside the CamboVerse repo: " + rel);
  const r = repo(); if (r && fs.existsSync(path.join(r, rel))) return path.join(r, rel);
  const f = path.join(CACHE, "repo", rel); if (fs.existsSync(f)) return f;
  const q = await fetch(RAW + rel.split("/").map(encodeURIComponent).join("/")); if (!q.ok) throw Error(`Not in the CamboVerse repo (${q.status}): ${rel}`);
  fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.from(await q.arrayBuffer())); return f;
}
export function playwright() {
  const tries = [path.join(process.cwd(), "x.js"), path.join(SKILL, "x.js")]; try { tries.push(path.join(execSync("npm root -g", { stdio: ["ignore", "pipe", "ignore"] }).toString().trim(), "x.js")); } catch {}
  for (const t of tries) for (const n of ["playwright", "@playwright/test", "playwright-core"]) try { return createRequire(t)(n); } catch {}
  throw Error("Playwright is missing. Run: npm i playwright && npx playwright install chromium");
}
export function ffmpeg() {
  if (process.env.FFMPEG) return process.env.FFMPEG; if (spawnSync("ffmpeg", ["-version"]).status === 0) return "ffmpeg";
  for (const t of [path.join(process.cwd(), "x.js"), path.join(SKILL, "x.js")]) try { return createRequire(t)("ffmpeg-static"); } catch {}
  throw Error("ffmpeg is missing. Install ffmpeg, or run: npm i ffmpeg-static");
}
export const run = (args, opt = {}) => { const r = spawnSync(ffmpeg(), ["-hide_banner", "-nostdin", ...args], { maxBuffer: 1 << 29, ...opt }); if (r.status !== 0) throw Error("ffmpeg failed: " + String(r.stderr).slice(-900)); return r; };
export const numLogo = () => { for (const d of [path.join(process.cwd(), "logos"), path.join(SKILL, "assets/logos")]) for (const e of ["svg", "png", "webp", "jpg"]) { const f = path.join(d, "num-logo." + e); if (fs.existsSync(f)) return f; } return null; };
export const provinces = () => JSON.parse(fs.readFileSync(path.join(SKILL, "data/provinces.json"), "utf8")).map(p => ({ ...p, scene: fs.existsSync(path.join(SKILL, "assets/scene", p.id + ".webp")) })); // scene: a clean 9:16 background made by scripts/scene.py
export const catalog = () => JSON.parse(fs.readFileSync(path.join(SKILL, "data/catalog.json"), "utf8"));
export const findItem = id => { const c = catalog().items, x = c.find(i => i.id === id) || c.find(i => i.id.split("/")[1] === id); if (!x) throw Error(`Unknown item "${id}". See data/catalog.json`); return x; };
export async function launch() { const { chromium } = playwright(); const args = ["--disable-threaded-animation", "--allow-file-access-from-files", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]; try { return await chromium.launch({ args }); } catch (e) { if (fs.existsSync("/opt/pw-browsers/chromium")) return chromium.launch({ args, executablePath: "/opt/pw-browsers/chromium" }); throw e; } }
export function serve(map) { // tiny local server for the 3D page (modules cannot load from file://)
  const types = { ".js": "text/javascript", ".html": "text/html", ".glb": "model/gltf-binary" };
  return new Promise(ok => { const s = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split("?")[0]); let f = map[u]; if (!f && u.startsWith("/vendor/")) { f = path.join(SKILL, path.normalize(u)); if (!f.startsWith(path.join(SKILL, "vendor"))) f = null; } if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); }).listen(0, "127.0.0.1", () => ok({ url: `http://127.0.0.1:${s.address().port}`, close: () => s.close() })); });
}

// The log of videos: ./posted.json where the skill runs, else data/posted.json in the skill.
export const logFile = () => { const f = path.resolve("posted.json"); return fs.existsSync(f) ? f : path.join(SKILL, "data/posted.json"); };
export const history = () => fs.existsSync(logFile()) ? JSON.parse(fs.readFileSync(logFile(), "utf8")) : [];
// A random style. seed: any text gives the same style each time; no seed is real chance. avoid: looks of the last videos.
export const lookFor = (V, { seed, avoid = [], calm = false } = {}) => { let h = 2166136261; for (const c of String(seed)) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; const r = seed == null ? Math.random : () => { h = (h + 0x6d2b79f5) >>> 0; let t = Math.imul(h ^ (h >>> 15), 1 | h); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const q = calm ? { ...V, ...V.calm } : V, past = (k, n) => avoid.slice(-n).map(l => l?.[k]), pick = (L, k, n) => { let o = L; for (; n > 0; n--) { const u = past(k, n); o = L.filter(x => !u.includes(x)); if (o.length) break; o = L; } return o[Math.floor(r() * o.length)]; };
  const back = pick(q.backs, "back", 5), words = pick(q.words, "words", 4), people = pick(q.people, "people", 3), wood = ["studio", "paper", "blocks"].includes(back) ? ["#ff8f5e", "#ffc94a", "#ff6b5e"] : []; // a wooden thing disappears on a plain orange wall
  const ac = pick(q.colours.filter(c => calm || !wood.includes(c)), "ac", 3), a = pick(q.cuts, "cut", 0), b = pick(q.cuts.filter(x => x !== a), "cut", 0); return { back, words, people, ac, cuts: [a, b], move: calm ? "still" : V.moves[Math.floor(r() * V.moves.length)], text: Math.floor(r() * 9) }; };
// Files in the sound-effect folders that are too long to be an effect (that is, music).
export const longSounds = () => ["sfx", path.join(SKILL, "assets/sfx")].flatMap(d => fs.existsSync(d) ? fs.readdirSync(d).filter(f => /\.(mp3|wav)$/i.test(f)).map(f => path.join(d, f)) : []).filter(f => { const m = /Duration: (\d+):(\d+):([\d.]+)/.exec(String(run(["-i", f, "-f", "null", "-"]).stderr)); return !m || +m[1] * 3600 + +m[2] * 60 + +m[3] > 5; });
