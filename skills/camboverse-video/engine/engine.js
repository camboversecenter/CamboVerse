// CamboVerse video engine. Every frame is a pure function of time: seek(t) draws the same picture each run.
(() => {
const { SPEC, PROV, ITEMS, SPINS, AUDIO, BASE, NUM_LOGO } = window.__V;
const P = Object.fromEntries(PROV.map(p => [p.id, p]));
const prov = id => { const p = P[id] || PROV.find(q => q.id.slice(3) === id); if (!p) throw Error("Unknown province: " + id); return p; };
const isItem = ref => String(ref).includes("/");
const TOPIC_AC = { instruments: "#ffb84d", houses: "#ff8f5e", attire: "#ffcf6b", "sak-yant": "#ffc94a", games: "#7fe08a", objects: "#e9b06a", boats: "#5fc9ff", carts: "#e6a257", kites: "#ff7f6b", "farm-tools": "#a5d86a", dance: "#ff9ec4", "kun-khmer": "#ff6b5e" };
// Label and colour of anything: a province avatar ("08-kampot") or a repo item ("houses/keng-v1").
const info = ref => { if (isItem(ref)) { const i = ITEMS[ref]; if (!i) throw Error("Unknown item: " + ref); return { km: i.km, en: i.en, ac: TOPIC_AC[i.topic] || "#ffc94a" }; } const p = prov(ref); return { km: p.provinceKm, en: `${p.province} · ${p.name}`, ac: p.accent, name: p.nameKm }; };
const $ = (h) => { const d = document.createElement("div"); d.innerHTML = h.trim(); return d.firstElementChild; };
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), pr = (t, a, d) => cl((t - a) / d);
const out = x => 1 - (1 - x) ** 3, io = x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2;
const back = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2;
const rnd = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
const seg = new Intl.Segmenter("km", { granularity: "word" });
// *word* = gold. A zero-width space (U+200B) in a line sets the word breaks by hand; without it Intl.Segmenter finds them.
// Each Khmer word becomes a span, so lines break between words and words can move one by one.
const words = s => String(s).split("*").map((part, i) => part.split("\n").map(line =>
  (line.includes("\u200b") ? line.split(/\u200b|(?<= )/).filter(Boolean).map(x => ({ segment: x })) : [...seg.segment(line)]).reduce((a, { segment: w }) => { (a.length && /^[\s!?។៖,.៕»)]+$/.test(w)) ? a[a.length - 1] += w : a.push(w); return a; }, [])
    .map(w => `<span class="w${i % 2 ? " hl" : ""}">${esc(w).replace(/ /g, "&nbsp;")}</span>`).join("<wbr>")).join("<br>")).join("");
const img = f => `${BASE}/assets/${f}`;
const file = f => /^(https?|file|data):/.test(f) ? f : "file://" + encodeURI(f.replace(/\\/g, "/").replace(/^(?!\/)/, "/"));
const kin = (el, t, at = 0, gap = .07) => { el.querySelectorAll(".w").forEach((w, i) => { const x = pr(t, at + i * gap, .38);
  w.style.opacity = cl(x * 3); w.style.transform = `translateY(${(1 - back(x)) * 70}px) scale(${.6 + .4 * back(x)}) rotate(${(1 - out(x)) * (i % 2 ? 9 : -9)}deg)`; }); };
const pop = (el, t, at, tr = "") => { const x = pr(t, at, .4); el.style.opacity = cl(x * 4); el.style.transform = `${tr} scale(${.3 + .7 * back(x)})`; };
const show = (el, o) => { el.style.opacity = o; };
const fit = (el, maxH) => { let s = parseFloat(getComputedStyle(el).fontSize), n = 0; while (n++ < 24 && (el.scrollHeight > maxH || el.scrollWidth > el.clientWidth + 2)) { s *= .96; el.style.fontSize = s + "px"; } return el; };
const title = (km, fun, top = 285, maxH = 300) => { const e = $(`<div class="title${fun ? " fun" : ""}" data-safe data-text style="top:${top}px">${words(km)}</div>`); e._max = maxH; return e; };
const en = (s, top) => $(`<div class="en" data-safe data-text style="top:${top}px">${esc(s || "")}</div>`);

// Avatar in depth: sharp person in front of a separate background. headY = top of hair on screen, H = body height in px.
function avatar(root, id, { headY = 640, H = 1900, x = 540, blur = 5 } = {}) {
  const p = prov(id), b = p.body, s = H / (b.box[3] - b.box[1]);
  const pl = $(`<img class="plate" src="${img(`plate/${p.id}.webp`)}" style="filter:blur(${blur}px)">`), c = $(`<img class="cut" src="${img(`cut/${p.id}.webp`)}">`);
  root.append(pl, c); const bs = 1920 / b.h * 1.12;
  const face = { x: x - H * .062, y: headY, w: H * .124, h: H * .15 };
  return { p, pl, c, face, set(t, { dx = 0, dy = 0, z = 0, rot = 0 } = {}) {
    const sw = Math.sin(t * .8) * 14; const B = bs * (1 + t * .006), S = s * (1 + t * .008 + z);
    pl.style.transform = `translate(${540 - b.w * B / 2 - sw + dx * .3}px,${-110 - t * 3}px) scale(${B})`;
    c.style.transform = `translate(${x - b.headX * S + sw + dx}px,${headY - b.headTop * S + dy}px) rotate(${rot}deg) scale(${S})`; } };
}
const bg = (root, id) => { const a = avatar(root, id, { blur: 16 }); a.c.remove(); const f = $(`<div class="fill" style="background:#0f1a13a6"></div>`); root.append(f); return a; };
// Stage for items: turning sun rays and a floor.
function rays(root, ac) { const f = $(`<div class="fill" style="background:radial-gradient(circle at 50% 50%,color-mix(in srgb,${ac} 60%,#1d3a2a),#0f1a13 78%)"></div>`), y = $(`<div class="abs" style="left:-760px;top:-300px;width:2600px;height:2600px;border-radius:50%;background:repeating-conic-gradient(#fff2 0 9deg,#0000 9deg 18deg);-webkit-mask:radial-gradient(#000,#0000 62%)"></div>`); root.append(f, y); return t => y.style.transform = `rotate(${t * 7}deg)`; }
// A 3D item (frames from spin.mjs), a yantra (gold ink) or a flat picture. cx, cy = centre on screen.
function object(root, ref, mode, { cx = 540, cy = 950, size = 980, floor = mode !== "parts", swing = ITEMS[ref].topic === "attire" } = {}) {
  const box = $(`<div class="abs" style="left:${cx - size / 2}px;top:${cy - size / 2}px;width:${size}px;height:${size}px"></div>`); root.append(box); const i = ITEMS[ref], fr = SPINS[`${ref}:${mode}`];
  if (!fr) { const u = file(i.file); box.append(i.topic === "sak-yant" ? $(`<div class="fill" style="background:linear-gradient(135deg,#fff0b8,#ffc94a 45%,#e59a2b);-webkit-mask:url('${u}') center/contain no-repeat"></div>`) : $(`<img src="${u}" class="card" style="left:4%;top:16%;width:92%;height:68%;object-fit:cover">`)); return { box, set() {} }; }
  if (floor) box.append($(`<div class="abs" style="left:14%;top:${mode === "parts" ? 84 : 76}%;width:72%;height:13%;border-radius:50%;background:#0008;filter:blur(26px)"></div>`)); const c = $(`<canvas class="fill" width="900" height="900" style="width:100%;height:100%"></canvas>`), g = c.getContext("2d"), im = fr.map(f => { const x = new Image(); x.src = file(f); LOAD.push(x); return x; }); box.append(c); let last = -1;
  return { box, c, set(u) { if (swing && mode === "spin") u = .12 * Math.sin(u * 9); const k = mode === "spin" || mode === "anim" ? ((Math.floor(u * im.length) % im.length) + im.length) % im.length : Math.min(im.length - 1, Math.max(0, Math.round(u * (im.length - 1)))); if (k !== last) { g.clearRect(0, 0, 900, 900); g.drawImage(im[k], 0, 0); last = k; } } };
}
const LOAD = [];
const confetti = root => { const c = $(`<canvas class="fill" width="1080" height="1920" style="pointer-events:none"></canvas>`); root.append(c); const g = c.getContext("2d");
  return t => { g.clearRect(0, 0, 1080, 1920); if (t < 0 || t > 4) return; for (let i = 0; i < 130; i++) { const a = rnd(i) * 6.28, v = 500 + rnd(i + 9) * 1100, x = 540 + Math.cos(a) * v * t * .75, y = 800 + Math.sin(a) * v * t * .6 - 500 * t + 900 * t * t;
    g.save(); g.translate(x, y); g.rotate(t * (4 + rnd(i) * 8)); g.scale(1, Math.cos(t * 9 + i)); g.fillStyle = ["#ffc94a", "#fff6e4", "#e2473f", "#57c46b", "#4aa8ff"][i % 5]; g.fillRect(-13, -9, 26, 18); g.restore(); } }; };
const roundImg = (id, s) => `<img src="${img(`face/${prov(id).id}.webp`)}" style="width:${s}px;height:${s}px;border-radius:50%;object-fit:cover;object-position:50% 15%;display:block">`;

// ---------------------------------------------------------------- scenes: make(root, scene) -> update(t, duration, audio)
const S = {
  // Big question over the avatar.
  hook(r, s) {
    const it = isItem(s.subject), ry = it && rays(r, info(s.subject).ac), a = it ? object(r, s.subject, s.mode || "spin", { cy: 1130, size: 900 }) : avatar(r, s.subject, { headY: s.en ? 700 : 640 });
    r.append($(`<div class="shade"></div>`)); if (it) r.lastElementChild.style.background = "linear-gradient(#0f1a13b3 10%,#0f1a1300 40%)"; const T = title(s.km, true), N = en(s.en, 610); r.append(T, N); r._face = a.face;
    return (t, d, A) => { const i = out(pr(t, 0, .5)); if (it) { ry(t); a.set(t * .16 + (1 - i) * .5); a.box.style.transform = `translateY(${(1 - i) * 900}px) scale(${1 + A.bass * .04})`; if (s.mystery && a.c) a.c.style.filter = "brightness(0)"; } else a.set(t, { dy: (1 - i) * 700, z: A.bass * .012 }); kin(T, t, .05); show(N, pr(t, .8, .3)); };
  },
  // Silhouette, clues, options, countdown, reveal.
  guess(r, s) {
    const it = isItem(s.answer), L0 = info(s.answer), ry = it && rays(r, L0.ac), a = it ? object(r, s.answer, "spin", { cy: 860, size: 900 }) : avatar(r, s.answer, { headY: 520, H: 1820, blur: 0 }); const tiles = [];
    for (let i = 0; i < (it ? 0 : 40); i++) { const e = $(`<div class="abs" style="left:${(i % 5) * 216}px;top:${Math.floor(i / 5) * 240}px;width:217px;height:241px;background:${(i + Math.floor(i / 5)) % 2 ? "#1d3426" : "#16281d"}"></div>`); tiles.push(e); a.pl.after(e); }
    r.append($(`<div class="shade"></div>`));
    const Q = title(s.km || (it ? "ទាយ​មើល! *អ្វី​ហ្នឹង?*" : "ទាយ​ខេត្ត!"), true, 275, 180), A1 = title(L0.km, false, 280, 190), A2 = en(L0.en, 445);
    const clues = s.clues.map((c, i) => $(`<div class="pill" data-safe data-text style="${i % 2 ? "right:150px" : "left:70px"};top:${(it ? 1010 : 800) + i * (it ? 84 : 112)}px;${it ? "font-size:40px;" : ""}transform-origin:${i % 2 ? 100 : 0}% 50%">${words(c)}</div>`));
    const L = ["ក", "ខ", "គ"], opts = s.options.map((o, i) => { const q = info(o); return $(`<div class="card" data-safe data-text style="left:70px;top:${800 + i * 146}px;width:860px;height:128px;font-size:58px;line-height:128px;padding-left:150px"><span class="abs" style="left:0;width:120px;height:128px;text-align:center;background:var(--ac);border-radius:36px 0 0 36px">${L[i]}</span>${q.km} <span style="font-size:32px;opacity:.65">${esc(q.en.split(" · ")[0].replace(/ \(.*/, ""))}</span></div>`); });
    const n = $(`<div class="abs" style="left:440px;top:560px;width:200px;height:200px;font-size:140px;line-height:200px;text-align:center;color:var(--gold)"></div>`), ring = $(`<svg class="abs" style="left:410px;top:530px" width="260" height="260"><circle cx="130" cy="130" r="115" fill="#0f1a13cc" stroke="#fff3" stroke-width="16"/><circle class="k" cx="130" cy="130" r="115" fill="none" stroke="#ffc94a" stroke-width="16" stroke-linecap="round" pathLength="1" transform="rotate(-90 130 130)"/></svg>`);
    const Z = $(`<div class="pill" data-safe data-text style="left:50%;top:1135px;background:var(--gold)">${words(s.after || "ទាយ​ត្រូវ​ទេ? Comment!")}</div>`); r.append(Q, A1, A2, ...clues, ...opts, ring, n, Z); const conf = confetti(r);
    return (t, d, A) => { const R = d - (s.reveal || 4), C = R - 3, O = C - 3, cs = (O - 1.2) / clues.length; const rv = t >= R;
      r._face = rv ? a.face : null; if (it) { ry(t); a.set(t * .13); a.box.style.transform = `translateY(${rv ? -30 : t > O - .2 ? -60 * out(pr(t, O - .2, .3)) : (1 - out(pr(t, 0, .5))) * 800}px) scale(${rv ? 1 + .12 * back(pr(t, R, .4)) : .86 + A.bass * .04})`; } else a.set(t, { z: rv ? .05 * back(pr(t, R, .4)) : A.bass * .01, dy: rv ? 0 : (1 - out(pr(t, 0, .5))) * 400 });
      if (a.c) a.c.style.filter = rv ? "none" : "brightness(0) drop-shadow(0 0 22px #ffc94acc)";
      tiles.forEach((e, i) => { const x = pr(t, 1 + rnd(i + 3) * (R - 2) * 1.6, .35); show(e, rv ? 0 : 1 - x); e.style.transform = `rotateY(${x * 90}deg)`; });
      kin(Q, t, .05); show(Q, rv ? 0 : 1); kin(A1, t, R + .1); show(A1, rv ? 1 : 0); show(A2, pr(t, R + .5, .3)); pop(Z, t, R + 1, "translateX(-50%)");
      clues.forEach((e, i) => { pop(e, t, 1 + i * cs); if (t > O - .2) show(e, 1 - pr(t, O - .2, .2)); });
      opts.forEach((e, i) => { if (rv) { show(e, 0); return; } const x = back(pr(t, O + i * .15, .4)), ok = info(s.options[i]).km === L0.km && s.options[i] === s.answer; e.style.transform = `translateX(${(1 - x) * 1100}px) scale(${rv && ok ? 1.04 : 1})`; show(e, t < O ? 0 : rv && !ok ? .28 : 1); e.style.background = rv && ok ? "#8fe39a" : ""; });
      const k = t >= C && !rv; show(ring, k ? 1 : 0); show(n, k ? 1 : 0); if (k) { const u = (t - C) % 1; n.textContent = "៣២១"[Math.floor(t - C)]; n.style.transform = `scale(${1.35 - .35 * out(cl(u * 3))})`; ring.querySelector(".k").style.strokeDasharray = `${1 - (t - C) / 3} 1`; }
      conf(t - R); };
  },
  // Reel of all provinces: the viewer pauses the video to get one.
  reel(r, s) {
    const refs = s.items || PROV.map(p => p.id), it = isItem(refs[0]), ry = it && rays(r, info(refs[0]).ac), b = it ? { set: ry } : bg(r, s.avatar || "08-kampot"), T = title(s.km || "ចុច *ផ្អាក!*", true, 275, 180), N = en(s.en || "Tap to pause. Which one did you get?", 440); const W = 640, G = 700;
    const order = refs.map((p, i) => [rnd(i + (s.seed || 1)), p]).sort((x, y) => x[0] - y[0]).map(x => x[1]), n = order.length;
    const cards = order.map(ref => { const q = info(ref), pic = it ? file(SPINS[`${ref}:still`]?.[0] || ITEMS[ref].file) : img(`facecut/${prov(ref).id}.webp`); return $(`<div class="card" style="left:${540 - W / 2 - 40}px;top:530px;width:${W}px;height:710px;background:${it ? `radial-gradient(circle at 50% 40%,#fff6e4,${q.ac})` : q.ac};overflow:hidden"><img src="${pic}" style="position:absolute;left:${it ? 60 : 35}px;top:${it ? 25 : 0}px;width:${it ? 520 : 570}px;height:${it ? "520px;object-fit:contain" : "auto"}"><div class="abs" data-text style="left:0;right:0;bottom:0;padding:4px 10px 12px;text-align:center;background:var(--cream);font:400 ${q.km.length > 16 ? 42 : 60}px/1.6 Moul">${q.km}<div style="font:700 34px/1.2 KP">${esc(q.en)}</div></div></div>`); });
    r.append(...cards, T, N);
    return (t, d, A) => { b.set(t); kin(T, t, .05); show(N, pr(t, .5, .3)); // steps on the beat; each card holds long enough to land a pause on it
      const step = s.step || .42, k = Math.floor(t / step), u = io(cl((t / step - k) * 2.2)), pos = k + u;
      cards.forEach((c, i) => { let q = ((i - pos) % n + n * 1.5) % n - n / 2; const a = Math.abs(q); show(c, a < 1.6 ? 1 : 0); c.style.zIndex = 9 - Math.round(a); c.style.display = a < 1.6 ? "block" : "none"; c.classList.toggle("side", a > .06); c.style.transform = `perspective(1500px) translateX(${q * G}px) rotateY(${cl(q, -1, 1) * -38}deg) scale(${1 - .16 * cl(a)})`; }); };
  },
  // Character card with roles orbiting behind and in front of the avatar.
  meet(r, s) {
    const a = avatar(r, s.subject, { headY: 600 }), p = a.p; r.append($(`<div class="shade"></div>`)); r._face = a.face; const T = title(s.km || `ខ្ញុំ​ឈ្មោះ *${p.nameKm}*`, false, 275, 170), N = en(s.en || `${p.name} · AI character of ${p.province}`, 430);
    const roles = (s.roles || ["អ្នកចម្រៀង", "មគ្គុទ្ទេសក៍", "ជំនួយការ", "ពិធីករ"]).map(x => $(`<div class="pill" style="left:540px;top:1080px">${words(x)}</div>`)); r.append(...roles, T, N);
    return (t, d, A) => { a.set(t, { dy: (1 - out(pr(t, 0, .5))) * 500, z: A.bass * .01 }); kin(T, t, .1); show(N, pr(t, .6, .3));
      roles.forEach((e, i) => { const x = back(pr(t, .7 + i * .25, .5)), th = t * 1.05 + i * 6.283 / roles.length, z = Math.sin(th); e.style.zIndex = z > 0 ? 5 : 0; a.c.style.zIndex = 2; a.c.style.position = "absolute"; show(e, x * (z > 0 ? 1 : .75));
        e.style.transform = `translate(-50%,-50%) translate(${Math.cos(th) * 300 - 30}px,${z * 95}px) scale(${x * (.82 + .22 * z)})`; }); T.style.zIndex = N.style.zIndex = 6; };
  },
  // The province song on a roneat whose wooden bars jump with the music.
  song(r, s) {
    const a = avatar(r, s.subject, { headY: 640 }), p = a.p; r.append($(`<div class="shade"></div>`)); r._face = a.face; const T = title(s.km || p.songKm, false, 275, 300), N = en(s.en || "Made with Suno AI · free to reuse with credit", 575);
    const bars = Array.from({ length: 16 }, (_, i) => { const u = (i - 7.5) / 7.5; return [$(`<div class="rn" style="left:${70 + i * 54}px;top:${1050 + (1 - u * u) * 60}px;width:46px;height:${190 - i * 4}px"></div>`), u]; }); r.append(...bars.map(b => b[0]), T, N);
    return (t, d, A) => { a.set(t, { dy: (1 - out(pr(t, 0, .5))) * 500, z: A.bass * .015 }); kin(T, t, .1); show(N, pr(t, .8, .3));
      bars.forEach(([e, u], i) => { const x = back(pr(t, .3 + i * .03, .4)), v = A.bands[i]; show(e, x); e.style.transform = `translateY(${(1 - x) * 300 - v * 95}px) rotate(${u * 7}deg)`; e.style.filter = `brightness(${.8 + v * .9})`; }); };
  },
  // A vs B: viewers vote in the comments.
  versus(r, s) {
    const [L, R] = [s.a, s.b].map((o, k) => { const q = info(o.ref), it = isItem(o.ref), w = $(`<div class="abs" style="left:${k * 540}px;top:0;width:540px;height:1920px;overflow:hidden;background:${it ? `radial-gradient(circle at 50% 42%,${q.ac},color-mix(in srgb,${q.ac} 30%,${k ? "#3a1420" : "#12304a"}) 70%)` : q.ac}">${it ? "" : `<img class="abs" src="${img(`plate/${prov(o.ref).id}.webp`)}" style="height:1920px;left:-450px;filter:blur(4px)"><div class="shade"></div><img class="abs mv" src="${img(`facecut/${prov(o.ref).id}.webp`)}" style="left:-60px;top:540px;width:660px">`}</div>`); const ob = it && object(w, o.ref, "spin", { cx: 270, cy: 800, size: 560 }); if (ob) ob.box.classList.add("mv");
      const t = $(`<div class="pill" data-safe data-text style="left:${k ? 545 : 70}px;width:${385}px;top:1075px;padding:8px 6px;font-size:46px;white-space:normal;background:${q.ac}">${words(o.km || q.km)}<div style="font-size:30px;line-height:1.2;padding-bottom:8px">${esc(o.en || q.en)}</div></div>`); return { w, t, ob, m: w.querySelector(".mv") }; });
    const T = title(s.km, true, 275, 180), N = en(s.en || "Vote in the comments", 440), v = $(`<div class="abs" style="left:450px;top:880px;width:180px;height:180px;border-radius:50%;background:#e2473f;font-size:84px;line-height:180px;text-align:center;box-shadow:0 0 0 12px var(--cream)">VS</div>`); r.append(L.w, R.w, L.t, R.t, v, T, N);
    return (t, d, A) => { const i = back(pr(t, .1, .5)); L.w.style.transform = `translateX(${(i - 1) * 560}px)`; R.w.style.transform = `translateX(${(1 - i) * 560}px)`; pop(v, t, .5, `rotate(${Math.sin(t * 5) * 6}deg)`); kin(T, t, .6); show(N, pr(t, 1.1, .3)); pop(L.t, t, .9, `translateY(${-A.bass * 16}px)`); pop(R.t, t, 1.1, `translateY(${-A.bass * 16}px)`);
      const g = Math.sin(t * 1.7); L.m.style.transform = `scale(${1 + .05 * g})`; R.m.style.transform = `scale(${1 - .05 * g})`; L.ob && L.ob.set(t * .14); R.ob && R.ob.set(-t * .14); };
  },
  // One product idea on a phone. app: chat | player | game | lesson
  app(r, s) {
    const it = isItem(s.subject), p = it ? { ...info(s.subject), accent: info(s.subject).ac } : prov(s.subject), b = it ? { set: rays(r, p.ac) } : bg(r, p.id), T = title(s.km, false, 270, 160), N = en(s.en, 425); const ph = $(`<div class="phone"><div class="screen"><div class="mock">គំរូ · mock-up</div></div></div>`), sc = ph.firstElementChild; r.append(ph, T, N); let up = () => {};
    const head = (a, c) => `<div class="abs" style="left:0;right:0;top:0;height:170px;background:${p.accent}"><div class="abs" style="left:28px;top:34px">${a}</div><div class="abs" data-text style="left:158px;top:44px;font-size:42px;line-height:1.35">${c}</div></div>`;
    if (s.app === "chat") { sc.insertAdjacentHTML("beforeend", head(roundImg(p.id, 110), `${p.nameKm} <span style="font-size:26px;background:#0f1a13;color:#fff;border-radius:8px;padding:2px 10px">AI</span><div style="font-size:26px;opacity:.7">${p.province}</div>`));
      let y = 192; const L = s.lines.map(l => { const e = $(`<div class="bub" data-text style="top:${y}px;${l.me ? "right:24px;background:#0f1a13;color:#fff;transform-origin:100% 100%" : `left:24px;background:${p.accent}66;transform-origin:0 100%`}">${words(l.km)}</div>`); sc.append(e); y += e.offsetHeight + 18; e._y = y; return e; }); s._layout = () => { let y = 192; L.forEach(e => { e.style.top = y + "px"; y += e.offsetHeight + 18; }); };
      up = (t, d) => L.forEach((e, i) => pop(e, t, 1 + i * (d - 2.4) / L.length)); }
    if (s.app === "player") { sc.style.background = "#14231a"; sc.style.color = "#fff6e4"; const c = $(`<div class="abs" style="left:110px;top:80px;width:400px;height:400px;border-radius:36px;overflow:hidden;background:${p.accent}"><img src="${img(`plate/${p.id}.webp`)}" class="abs" style="width:560px;left:-80px;top:-150px"><img src="${img(`facecut/${p.id}.webp`)}" class="abs" style="width:400px;left:0;top:10px"></div>`), tx = $(`<div class="abs" data-text style="left:20px;right:20px;top:495px;text-align:center;font-size:40px;line-height:1.6">${words(p.songKm)}</div>`), eq = Array.from({ length: 16 }, (_, i) => $(`<div class="abs" style="left:${70 + i * 31}px;top:660px;width:20px;height:80px;border-radius:9px;background:${p.accent};transform-origin:50% 100%"></div>`)), bar = $(`<div class="abs" style="left:70px;top:765px;width:480px;height:10px;border-radius:5px;background:var(--gold);transform-origin:0 0"></div>`); sc.append(c, tx, ...eq, bar);
      up = (t, d, A) => { c.style.transform = `scale(${1 + A.bass * .06}) rotate(${Math.sin(t * 2) * 1.5}deg)`; eq.forEach((e, i) => e.style.transform = `scaleY(${.08 + A.bands[i] * .95})`); bar.style.transform = `scaleX(${.12 + .3 * t / d})`; }; }
    if (s.app === "game") { sc.style.background = "linear-gradient(#24406b,#7a4a8f 50%,#f0935a)"; const ids = s.items || [p.id, "10-kep", "13-mondulkiri"]; const cs = ids.map(id => { const q = prov(id), h = 640, k = h / (q.body.box[3] - q.body.box[1]); return $(`<div class="abs" style="left:310px;top:300px;width:0;height:640px"><div class="abs" style="left:-150px;top:575px;width:300px;height:70px;border-radius:50%;background:${q.accent};box-shadow:0 0 50px ${q.accent}"></div><img class="abs" src="${img(`cut/${q.id}.webp`)}" style="width:${q.body.w * k}px;left:${-q.body.headX * k}px;top:${-q.body.headTop * k - 30}px"></div>`); }), nm = $(`<div class="pill" data-text style="left:50%;top:118px;font-size:42px;background:var(--gold)"></div>`), hd = $(`<div class="abs" data-text style="left:0;right:0;top:56px;text-align:center;color:#fff;font-size:44px">${words("ជ្រើសរើស​តួអង្គ")}</div>`); sc.append(...cs, nm, hd);
      up = (t, d) => { const pos = Math.min(ids.length, Math.floor(t / (d / (ids.length + 1))) + io(pr(t % (d / (ids.length + 1)), d / (ids.length + 1) - .45, .45))), n = ids.length; cs.forEach((c, i) => { const q = ((i - pos) % n + n * 1.5) % n - n / 2; c.style.zIndex = 5 - Math.round(Math.abs(q)); c.style.transform = `translateX(${q * 260}px) scale(${1 - .4 * Math.min(1, Math.abs(q))})`; c.style.filter = `brightness(${1 - .5 * Math.min(1, Math.abs(q))})`; });
        const q = prov(ids[Math.round(pos) % n]); nm.textContent = `${q.nameKm} · ${q.provinceKm}`; nm.style.transform = `translateX(-50%)`; nm.style.zIndex = 9; }; }
    if (s.app === "ar") { const pl = prov(s.place || "24-takeo"); sc.append($(`<img src="${img(`plate/${pl.id}.webp`)}" class="abs" style="height:2000px;left:0;top:-560px;filter:blur(2px)">`)); const o = object(sc, s.subject, "spin", { cx: 310, cy: 470, size: 640 }), rg = $(`<div class="abs" style="left:80px;top:610px;width:460px;height:120px;border:6px dashed #fff;border-radius:50%"></div>`), tg = $(`<div class="pill" data-text style="left:50%;top:60px;font-size:38px">${words(p.km)}</div>`); sc.append(rg, tg);
      up = (t, d) => { const x = back(pr(t, 1.1, .5)); show(o.box, cl(x * 3)); o.box.style.transform = `translateY(${(1 - x) * -500}px) scale(${.5 + .5 * x})`; o.set(Math.max(0, t - 1.6) * .16); rg.style.transform = `scale(${1 + .06 * Math.sin(t * 5)})`; show(rg, t < 1.6 ? 1 : .35); pop(tg, t, 1.9, "translateX(-50%)"); }; }
    if (s.app === "build") { sc.style.background = "linear-gradient(#8fd3ff,#e6f5d8 17%,#8fd07a 18%,#4f9648)"; const ob = (s.items || [s.subject]).map((ref, i) => { const o = object(sc, ref, "spin", { cx: [310, 150, 480][i % 3], cy: [330, 560, 590][i % 3], size: [420, 330, 330][i % 3] }); return o; }), hd = $(`<div class="pill" data-text style="left:28px;top:70px;font-size:36px">${words(s.hud || "ភូមិ​ខ្ញុំ")}</div>`); sc.append(hd);
      up = (t, d) => ob.forEach((o, i) => { const x = back(pr(t, .9 + i * .8, .45)); show(o.box, cl(x * 4)); o.box.style.transform = `translateY(${(1 - x) * -400}px)`; o.set(.09 + i * .07 + (t > 3.4 ? (t - 3.4) * .1 : 0)); }); }
    if (s.app === "lesson") { sc.insertAdjacentHTML("beforeend", head(it ? "" : roundImg(p.id, 110), `${s.headKm || "រៀន​ភាសា​ខ្មែរ"}<div style="font-size:26px;opacity:.7">${esc(s.headEn || "Learn Khmer with songs")}</div>`)); const l = $(`<div class="abs" data-text style="left:24px;right:24px;top:196px;text-align:center;font-size:52px;line-height:1.7">${words(s.lyric)}</div>`); sc.append(l); const os = s.choices.map((c, i) => $(`<div class="abs" data-text style="left:50px;right:50px;top:${400 + i * 112}px;height:94px;border-radius:26px;background:#fff;box-shadow:0 0 0 4px #0f1a1322;font-size:40px;line-height:94px;text-align:center">${esc(c)}</div>`)); sc.append(...os);
      up = (t, d) => { kin(l, t, .8); os.forEach((e, i) => { pop(e, t, 1.6 + i * .2); e.style.background = t > d - 2 && i === s.answer ? "#8fe39a" : "#fff"; }); }; }
    return (t, d, A) => { b.set(t); const x = back(pr(t, .1, .6)); ph.style.transform = `perspective(1800px) translateY(${(1 - x) * 1200}px) rotateY(${-16 * (1 - io(pr(t, .2, 1.4))) + Math.sin(t * .9) * 3}deg)`; kin(T, t, .1); show(N, pr(t, .6, .3)); up(t, d, A); };
  },
  // "Not finished: you continue." Solid blocks = what exists, dashed = what developers add.
  open(r, s) {
    const sj = s.subject || SPEC.subject || "08-kampot", b = isItem(sj) ? { set: rays(r, info(sj).ac) } : bg(r, sj), T = title(s.km || "មិន​ទាន់​ចប់​ទេ\n*អ្នក*​ជា​អ្នក​បន្ត", true, 270, 340), N = en(s.en || "An open resource. Continue the work.", 610); r.append(T, N);
    const have = s.have || (isItem(sj) ? ["គំរូ 3D", "រូបភាព", "ឯកសារ"] : ["ចម្រៀង", "តួអង្គ AI", "ទំនុកច្រៀង"]), add = s.add || ["App", "ហ្គេម", "គំនិត​អ្នក"]; const mk = (x, i, solid) => $(`<div class="abs" data-safe data-text style="left:${70 + (i % 3) * 292}px;top:${solid ? 760 : 1000}px;width:276px;height:200px;border-radius:30px;font-size:44px;line-height:200px;text-align:center;white-space:nowrap;${solid ? "background:var(--cream);color:var(--ink);box-shadow:0 14px 0 #0006" : "border:6px dashed var(--gold);color:var(--gold)"}">${words(x)}</div>`);
    const H = have.map((x, i) => mk(x, i, 1)), D = add.map((x, i) => mk(x, i, 0)); r.append(...H, ...D);
    return (t, d, A) => { b.set(t); kin(T, t, .05); show(N, pr(t, .8, .3)); H.forEach((e, i) => { const x = back(pr(t, .7 + i * .18, .4)); show(e, cl(x * 3)); e.style.transform = `translateY(${(x - 1) * 260}px)`; }); D.forEach((e, i) => pop(e, t, 1.5 + i * .25, `translateY(${Math.sin(t * 5 + i) * 7 - A.bass * 12}px)`)); };
  },
  // Where to get it, licence, credit.
  get(r, s) {
    const sj = s.subject || SPEC.subject || "08-kampot", b = isItem(sj) ? { set: rays(r, info(sj).ac) } : bg(r, sj), T = title(s.km || "មិន​ទាន់​ចប់! យក​ទៅ​*បន្ត*", true, 275, 180), N = en(s.en || "Not finished. Take it, build on it.", 440); const c = $(`<div class="card" data-safe style="left:70px;top:540px;width:860px;height:690px;background:#0b130e;color:#fff6e4;box-shadow:0 0 0 4px #ffffff2e,0 30px 80px #000a"></div>`);
    const row = (y, z, h, k = "") => { const e = $(`<div class="abs" data-text style="left:44px;right:30px;top:${y}px;font-size:${z}px;line-height:1.5;${k}">${h}</div>`); c.append(e); return e; };
    const rows = [row(28, 34, "GitHub", "color:var(--gold)"), row(76, 46, "camboversecenter/<br>CamboVerse"), row(232, 38, s.path ? esc(s.path) : isItem(sj) ? `▸ camboverse-${ITEMS[sj].topic}/<br>&nbsp;&nbsp;&nbsp;▸ ${ITEMS[sj].glb ? "3D models (.glb)" : ITEMS[sj].topic === "sak-yant" ? "SVG · PNG · GLB" : "data · images"}` : `▸ camboverse-provinces/<br>&nbsp;&nbsp;&nbsp;▸ avatar &nbsp;▸ song`, "color:#a9d8b4"), row(372, 46, words("ឥតគិតថ្លៃ · ប្រើ​រក​ស៊ី​ក៏​បាន")), row(462, 34, "CC BY 4.0 · code: Apache-2.0", "color:#a9d8b4"), row(540, 34, `Credit: CamboVerse ${isItem(sj) ? ITEMS[sj].topic.replace(/(^|-)(.)/g, (m, a, c) => (a ? " " : "") + c.toUpperCase()) : "Provinces"} — CamboVerse Center (CC BY 4.0)`, "color:var(--gold)")]; r.append(c, T, N);
    return (t, d, A) => { b.set(t); kin(T, t, .05); show(N, pr(t, .5, .3)); const x = back(pr(t, .2, .5)); c.style.transform = `translateY(${(1 - x) * 1300}px)`; rows.forEach((e, i) => { const q = out(pr(t, .6 + i * .28, .35)); show(e, q); e.style.transform = `translateX(${(1 - q) * -60}px)`; }); };
  },
  // Turntable with short facts popping up.
  spin(r, s) {
    const q = info(s.subject), ry = rays(r, q.ac), o = object(r, s.subject, s.mode || "spin", { cy: 880, size: 900, swing: false }), T = title(s.km || q.km, false, 275, 170), N = en(s.en || q.en, 440); const F = (s.facts || []).map((f, i) => $(`<div class="pill" data-safe data-text style="${i % 2 ? "right:150px" : "left:70px"};top:${[1130, 1020, 560][i % 3]}px;font-size:44px;transform-origin:${i % 2 ? 100 : 0}% 50%">${words(f)}</div>`)); r.append(T, N, ...F);
    return (t, d, A) => { ry(t); const x = back(pr(t, .05, .5)), z = s.mode === "anim"; o.set(z ? t / 6 : t * .15); o.box.style.transform = `scale(${x * (1 + A.bass * .03)})`; kin(T, t, .05); show(N, pr(t, .5, .3)); F.forEach((e, i) => pop(e, t, 1.1 + i * (d - 2) / Math.max(1, F.length), `translateY(${Math.sin(t * 2 + i) * 6}px)`)); };
  },
  // The model comes apart into its real parts, then snaps back.
  parts(r, s) {
    const q = info(s.subject), ry = rays(r, q.ac), o = object(r, s.subject, "parts", { cy: 900, size: 1040 }), T = title(s.km || `ដោះ​*បំបែក*!`, true, 275, 180), N = en(s.en || "Real parts, ready for your app", 440); r.append(T, N);
    return (t, d, A) => { ry(t); const back2 = d - 1; o.set(t < back2 ? pr(t, .5, d - 2) : 1 - io(pr(t, back2, .55))); o.box.style.transform = `scale(${1 + A.bass * .03 + (t > back2 + .5 ? .06 * Math.exp(-(t - back2 - .5) * 8) : 0)})`; kin(T, t, .05); show(N, pr(t, .5, .3)); };
  },
  // A yantra drawn in golden light, following a turning ray. Quiet and respectful: no jokes, no claims of power.
  draw(r, s) {
    const q = info(s.subject); r.style.background = "radial-gradient(circle at 50% 46%,#5a1f1a,#1a0c0b 75%)"; const o = object(r, s.subject, "still", { cy: 860, size: 720 }), T = title(s.km || q.km, false, 275, 170), N = en(s.en || q.en, 435), gh = object(r, s.subject, "still", { cy: 860, size: 720 }), ln = $(`<div class="abs" style="left:537px;top:460px;width:6px;height:400px;background:linear-gradient(#fff0b800,#fff0b8);transform-origin:50% 100%;filter:blur(3px)"></div>`); gh.box.style.opacity = .13; r.append(ln, T, N);
    return (t, d, A) => { const u = io(pr(t, .5, d - 2.2)) * 360; o.box.style.webkitMask = `conic-gradient(#000 ${u}deg,#0000 ${u + 6}deg)`; ln.style.transform = `rotate(${u}deg)`; show(ln, u > 0 && u < 359 ? 1 : 0); const gl = pr(t, d - 1.7, .5); o.box.style.filter = `drop-shadow(0 0 ${14 + 26 * gl + A.bass * 16}px #ffb52e)`; kin(T, t, .05); show(N, pr(t, .5, .3)); };
  },
  // Any picture from the repo (3D instruments, houses, games ...).
  show(r, s) {
    const T = title(s.km, true, 275, 300), N = en(s.en, 575); r.style.background = "radial-gradient(#29503a,#0f1a13 75%)"; const c = $(`<div class="card" style="left:70px;top:680px;width:860px;height:570px;overflow:hidden"><img src="${file(s.file)}" style="width:100%;height:100%;object-fit:${s.fit || "cover"}"></div>`); r.append(c, T, N);
    return (t, d, A) => { kin(T, t, .05); show(N, pr(t, .7, .3)); const x = back(pr(t, .2, .5)); c.style.transform = `perspective(1600px) translateY(${(1 - x) * 1200}px) rotateY(${Math.sin(t * .8) * 9}deg)`; c.firstElementChild.style.transform = `scale(${1.02 + t * .02 + A.bass * .02})`; };
  },
  // Logos only.
  end(r) {
    r.style.background = "#fff"; const num = NUM_LOGO ? `<img id="num" src="${file(NUM_LOGO)}" style="max-width:420px;max-height:330px">` : `<div id="num" style="width:420px;height:250px;border:5px dashed #999;color:#777;font-size:40px;line-height:240px;text-align:center">NUM logo</div>`;
    const a = $(`<div class="abs" data-safe style="left:110px;width:860px;top:400px;height:340px;display:flex;align-items:center;justify-content:center">${num}</div>`), b = $(`<div class="abs" data-safe style="left:210px;width:660px;top:840px"><img id="cv" src="${img("logos/camboverse-color.png")}" style="width:660px;display:block"></div>`); r.append(a, b);
    return t => { pop(a, t, .1); pop(b, t, .35); };
  },
  // Thumbnail (not used in videos).
  thumb(r, s) {
    const it = isItem(s.subject); if (it) { const q = info(s.subject), ry = rays(r, q.ac), o = object(r, s.subject, s.mode || "spin", { cy: 1040, size: 1050 }), T = title(s.km, true, 345, 250); T.style.cssText += ";font-size:190px;line-height:1.3;color:var(--gold);-webkit-text-stroke:22px #0f1a13;paint-order:stroke fill;text-shadow:0 14px 30px #000a"; r.append(T); if (s.mystery && o.c) { o.c.style.filter = "brightness(0) drop-shadow(0 0 26px #fff)"; r.append($(`<div class="abs" style="left:0;right:0;top:820px;text-align:center;font-size:440px;line-height:1;color:var(--gold)">?</div>`)); } return () => { ry(1); o.set(s.at ?? .1); }; } const p = prov(s.subject), b = bg(r, p.id); const TW = 1300 / (1 - p.faceTop / p.faceW); r.lastElementChild.style.background = `linear-gradient(#0f1a13cc 15%,#0f1a1333 45%,#0f1a13aa 95%)`; const f = $(`<img class="abs" src="${img(`facecut/${p.id}.webp`)}" style="width:${TW}px;left:${540 - TW / 2}px;top:${640 - p.faceTop * TW / p.faceW}px;${s.mystery ? "filter:brightness(0) drop-shadow(0 0 30px #ffc94a)" : "filter:drop-shadow(0 0 60px #0009)"}">`), T = title(s.km, true, 345, 250); T.style.cssText += ";font-size:190px;line-height:1.3;color:var(--gold);-webkit-text-stroke:22px #0f1a13;paint-order:stroke fill;text-shadow:0 14px 30px #000a";
    r.append(f, T); if (s.mystery) r.append($(`<div class="abs" style="left:0;right:0;top:800px;text-align:center;font-size:480px;line-height:1;color:var(--gold)">?</div>`)); return t => { b.set(0); };
  },
};

// ---------------------------------------------------------------- timeline
const stage = document.getElementById("stage"), ai = document.getElementById("ai"), wipe = document.getElementById("wipe"); let T0 = 0;
if (SPEC.subject) document.documentElement.style.setProperty("--ac", info(SPEC.subject).ac);
const list = SPEC.scenes.map(s => { const root = $(`<div class="scene"></div>`); stage.append(root); if (!S[s.type]) throw Error("Unknown scene type: " + s.type); const o = { s, root, a: T0, d: s.dur }; T0 += s.dur; o.up = S[s.type](root, s); const refs = [s.subject, s.answer, ...(s.items || []), s.a?.ref, SPEC.subject].filter(Boolean); o.label = s.type === "show" || (refs[0] && isItem(refs[0])) ? "គំរូ​ព្រាង ធ្វើ​ដោយ​ជំនួយ AI · Draft, made with AI help" : "តួអង្គ​និង​ចម្រៀង​បង្កើត​ដោយ AI · AI-generated"; return o; });
const total = T0;
document.fonts.ready.then(async () => {
  await Promise.all(["Moul", "Koulen", "KP"].map(f => document.fonts.load(`700 40px ${f}`, "កខ")).concat(document.fonts.load("700 40px KP", "Ab"))); await Promise.all([...document.images, ...LOAD].map(i => i.decode().catch(() => { throw Error("Image missing: " + i.src); })));
  list.forEach(o => { o.root.style.display = "block"; o.root.querySelectorAll(".title").forEach(e => fit(e, e._max || 300)); o.root.querySelectorAll(".en").forEach(e => { fit(e, 62); if (parseFloat(getComputedStyle(e).fontSize) < 31) e._small = true; }); o.s._layout && o.s._layout(); o.root.style.display = "none"; }); window.READY = true;
}).catch(e => window.FAIL = String(e));
const zero = { bass: 0, bands: Array(16).fill(0) };
window.seek = t => { if (t < 3) t = .6 + t * .8; // the first frame already shows something

  const A = AUDIO ? AUDIO[Math.min(AUDIO.length - 1, Math.max(0, Math.round(t * 30)))] || zero : zero; let cur = list[list.length - 1];
  for (const o of list) if (t >= o.a && t < o.a + o.d) { cur = o; break; }
  for (const o of list) o.root.style.display = o === cur ? "block" : "none"; cur.up(t - cur.a, cur.d, A);
  ai.style.display = cur.s.type === "end" ? "none" : "block"; ai.textContent = cur.label; window.CUR = cur;
  let w = 9; for (const o of list.slice(1)) { const q = t - o.a; if (Math.abs(q) < .3) w = q; } wipe.style.display = w === 9 ? "none" : "block"; if (w !== 9) wipe.style.transform = `translateX(${1390 + w / .3 * 1900}px) rotate(12deg)`;
};
window.TIMELINE = { total, scenes: list.map(o => ({ type: o.s.type, a: o.a, d: o.d })) };
// Layout check: text inside the safe zone, not on a face, not spilling out of its box.
window.qa = () => { const bad = [], c = window.CUR, vis = e => { let o = 1; for (let n = e; n && n !== document.body; n = n.parentElement) o *= +getComputedStyle(n).opacity; return o > .6; };
  c.root.querySelectorAll("[data-safe],[data-text]").forEach(e => { if (e.closest(".side") || !vis(e) || !e.textContent.trim() && !e.querySelector("img")) return; const rg = document.createRange(); rg.selectNodeContents(e); const q = e.hasAttribute("data-safe") && !e.classList.contains("title") && !e.classList.contains("en") ? e.getBoundingClientRect() : rg.getBoundingClientRect(), tx = e.textContent.trim().slice(0, 24);
    if (/undefined|NaN/.test(e.textContent)) bad.push("a field is missing in this scene"); const end = c.s.type === "end"; if (!end && (q.left < 40 || q.right > 950 || q.top < 235 || q.bottom > 1262)) bad.push(`outside safe zone [${[q.left, q.top, q.right, q.bottom].map(Math.round)}]: ${tx}`);
    if (e.hasAttribute("data-text") && e.scrollWidth > e.clientWidth + 3) bad.push("text wider than its box: " + tx);
    if (e._small) bad.push("English line too long, shorten it: " + tx); const f = c.root._face; if (f && e.hasAttribute("data-text") && q.left < f.x + f.w && q.right > f.x && q.top < f.y + f.h && q.bottom > f.y + 20) bad.push("text on the face: " + tx); }); return bad; };
})();
