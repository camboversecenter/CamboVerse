// node check.mjs : is this computer ready? What must staff supply?
import fs from "node:fs"; import path from "node:path"; import { SKILL, numLogo, ffmpeg, launch, repo, longSounds } from "./lib.mjs";
const ok = (n, v, h) => console.log(`${v ? "OK     " : "MISSING"} ${n}${v ? "" : " -> " + h}`);
let ff; try { ff = ffmpeg(); } catch {} ok("ffmpeg", ff, "install ffmpeg"); let b; try { b = await launch(); await b.close(); } catch (e) { b = null; } ok("Chromium (Playwright)", b, "npm i playwright && npx playwright install chromium");
let r; try { r = repo(); } catch {} ok("CamboVerse repo on disk", r, "optional: files are fetched from GitHub when needed");
ok("NUM logo", numLogo(), "ASK STAFF for the official file; save as logos/num-logo.svg or .png where you run the skill");
console.log("\nSound effects (optional; videos work without them). The skill has its own effects in assets/sound for videos without a song. To use others, ask staff to download them from pixabay.com/sound-effects (the site blocks scripts) and save them in ./sfx/ with these names:");
const S = { whoosh: ["whoosh short soft", "scene change, under 1 s"], tick: ["clock tick single", "quiz countdown, one tick"], ding: ["correct answer ding", "quiz answer, 1-2 s"], pop: ["pop bubble", "vote appears, under 1 s"], snap: ["wood click", "parts come together, under 1 s"], drumroll: ["drum roll short", "fast card reel, 2-3 s"], sparkle: ["magic chime soft", "end logos, 1-3 s"] };
for (const [k, [q, w]] of Object.entries(S)) { const f = ["sfx", path.join(SKILL, "assets/sfx")].some(d => ["mp3", "wav"].some(e => fs.existsSync(path.join(d, `${k}.${e}`)))); console.log(`${f ? "have  " : "need  "} ${k}.mp3  search "${q}"  (${w})`); }

if (ff) for (const f of longSounds()) console.log(`REMOVE ${f}: longer than 5 s, so it is music, not an effect`);
console.log("\nMusic: only the 25 songs of the CamboVerse repo (references/music.md).");
