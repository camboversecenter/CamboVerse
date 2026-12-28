// node spin.mjs <item id> [spin|parts|anim|still|hold]  Turns a 3D model of the repo into transparent frames (cached). No GPU needed.
import fs from "node:fs"; import path from "node:path"; import { asset, CACHE, SKILL, findItem, launch, serve } from "./lib.mjs"; import { pathToFileURL } from "node:url";
// Vegetables for "hold": how many, when the first falls and the time between two (seconds). The engine places the sounds with the same numbers.
export const HOLD = { hold: 13, first: .3, every: .26 };
export async function spin(id, mode = "spin", browser) {
  const it = findItem(id); if (!it.glb) throw Error(`${id} has no 3D model; use the "show" scene with its image`);
  const frames = mode === "still" ? 1 : mode === "parts" ? 60 : mode === "hold" ? 210 : 72, size = 900, dir = path.join(CACHE, "spin", `${it.id.replace("/", "_")}-${mode}-${path.basename(it.glb, ".glb")}`), done = path.join(dir, "ok");
  if (fs.existsSync(done)) return { dir, frames }; if (mode === "still") { const sp = path.join(path.dirname(dir), path.basename(dir).replace("-still-", "-spin-")); if (fs.existsSync(path.join(sp, "ok"))) return { dir: sp, frames: 1 }; } fs.mkdirSync(dir, { recursive: true });
  const glb = await asset(it.glb), s = await serve({ "/": path.join(SKILL, "engine/spin.html"), "/model.glb": glb }), b = browser || await launch();
  let pg; try { pg = await b.newPage(); const errs = []; pg.on("pageerror", e => errs.push(e)); await pg.goto(s.url + "/"); await pg.waitForFunction(() => window.go, null, { timeout: 20000 });
    await pg.evaluate(o => window.go(o), { mode, frames, size, ...HOLD, ...(it.view || {}) }); if (errs.length) throw errs[0];
    for (let i = 0; i < frames; i++) fs.writeFileSync(path.join(dir, `${i}.webp`), Buffer.from((await pg.evaluate(i => window.frame(i), i)).split(",")[1], "base64")); fs.writeFileSync(done, ""); 
  } finally { await pg?.close().catch(() => {}); s.close(); if (!browser) await b.close(); } return { dir, frames };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) { const r = await spin(process.argv[2], process.argv[3]); console.log(r.frames, "frames:", r.dir); }
