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
const title = (km, fun, top = 285, maxH = 300) => { const e = $(`<div class="title${fun ? " fun" : ""}" data-safe data-text style="top:${top}px">${words(km)}</div>`); e._max = maxH; return e; }; // thumbnail only
// Kinetic text. Each phrase (a line, or an array entry) flies in, lives on the beat, and leaves: nothing stays on screen like a slide.
// Returns update(t, d, A) -> presence 0..1, so that the camera can push in on the picture when the words are gone.
const IN = ["slam", "left", "drop", "flip", "right", "zoom"], OUT = ["through", "whipR", "fall", "scatter", "whipL", "through"], TY = []; let seedT = 0;
function type(r, km, enS, { y = 300, h = 300, at = .05, loop = false, calm = false, size = 200, until = 0, rest = 1.5, moul = false, max = 2.1, from } = {}) {
  const K = (Array.isArray(km) ? km : String(km || "").split("\n")).filter(Boolean), Es = (Array.isArray(enS) ? enS : [enS]), base = from ?? seedT; seedT += K.length;
  const mk = (cls, html) => { const e = $(`<div class="${cls}" data-safe data-text>${html}</div>`); e.style.opacity = 0; r.append(e); return e; };
  const B = K.map(k => mk("beat" + (moul ? " moul" : ""), words(k))), N = Es.map(e => e ? mk("en", String(e).split(" ").map(w => `<span class="w">${esc(w)}</span>`).join(" ")) : null); TY.push(() => { B.forEach(b => { b.style.fontSize = (moul ? size * .66 : size) + "px"; fit(b, h); b.style.top = y + (h - b.offsetHeight) / 2 + "px"; }); N.forEach(e => { if (!e) return; e.style.top = y + h + 18 + "px"; fit(e, 120); if (parseFloat(getComputedStyle(e).fontSize) < 36) e._small = true; }); });
  const wIn = (st, x, i, n) => { const e = back(x), o = out(x), q = 1 - e; if (calm) return [`translateY(${(1 - o) * 40}px)`, x, 0];
    return { slam: [`scale(${1 + (1 - o) * 2.8})`, x * 3, (1 - o) * 14], left: [`translateX(${-q * 1150}px) skewX(${(1 - o) * 28}deg)`, x * 5, (1 - o) * 8], right: [`translateX(${q * 1150}px) skewX(${-(1 - o) * 28}deg)`, x * 5, (1 - o) * 8], drop: [`translateY(${-q * 800}px) rotate(${(1 - o) * (i % 2 ? 26 : -26)}deg)`, x * 5, (1 - o) * 5], flip: [`perspective(900px) translateY(${q * 170}px) rotateX(${-q * 105}deg)`, x * 4, 0], zoom: [`scale(${Math.max(.01, e)}) rotate(${(1 - o) * (i % 2 ? 50 : -50)}deg)`, x * 4, 0] }[st]; };
  const wOut = (st, x, i) => { const q = x * x; if (calm) return [`translateY(${-q * 30}px)`, 1 - x, 0]; const a = rnd(i + base * 7) * 6.28;
    return { through: [`scale(${1 + q * 3.4})`, 1 - x * 1.15, q * 16], whipL: [`translateX(${-q * 1300}px) skewX(${q * 34}deg)`, 1, q * 10], whipR: [`translateX(${q * 1300}px) skewX(${-q * 34}deg)`, 1, q * 10], fall: [`translateY(${q * 700}px) rotate(${q * (i % 2 ? 60 : -60)}deg)`, 1 - q, 0], scatter: [`translate(${Math.cos(a) * q * 800}px,${Math.sin(a) * q * 600}px) rotate(${q * 200}deg) scale(${1 + q})`, 1 - q, 0] }[st]; };
  const draw = (el, u, hold, si, t, A) => { if (!el) return; const W = el.querySelectorAll(".w"), n = W.length, gap = Math.min(calm ? .1 : .06, .32 / n), D = calm ? .6 : .32, X = calm ? .5 : .24; el._mv = u < D + gap * n || u > hold - X; if (u < 0 || u >= hold) { el.style.opacity = 0; return; } el.style.opacity = 1;
    el.style.transform = `scale(${1 + u * .022 + (calm ? 0 : A.bass * .045)})`; const ist = IN[si % 6], ost = OUT[si % 6], xo = pr(u, hold - X, X);
    W.forEach((w, i) => { const [tr, o, bl] = xo > 0 ? wOut(ost, xo, i) : wIn(ist, pr(u, i * gap, D), i, n); w.style.transform = tr + (calm || xo > 0 ? "" : ` translateY(${Math.sin(t * 5 + i * 1.3) * 5}px)`); w.style.opacity = cl(o); w.style.filter = bl > .4 ? `blur(${bl}px)` : "none"; });
    if (ist === "slam" && !calm && u > .2 && u < .6) { const a = 20 * Math.exp(-(u - .2) * 11); r._sh = [Math.sin(u * 90) * a, Math.cos(u * 77) * a]; } };
  const f = (t, d, A) => { r._sh = null; const n = K.length, av = (until || d) - at - .1, hold = cl(av / n, .9, calm ? 4 : max), cyc = n * hold, per = cyc + rest; f.tight = av / n < .9; let tt = t - at, c = 0; if (loop && tt > 0) { c = Math.floor(tt / per); if (at + c * per + cyc > (until || d) + .05) { c = 0; tt = 99; } else tt -= c * per; }
    if (until && t > until) tt = 99; B.forEach((b, k) => draw(b, tt - k * hold, hold, base + k + c, t, A)); if (N.length > 1) N.forEach((e, k) => draw(e, tt - k * hold - .12, hold - .12, base + k + c + 1, t, A)); else draw(N[0], tt - .25, cyc - .25, base + c + 1, t, A);
    return Math.min(pr(tt, -.3, .3), 1 - io(pr(tt, cyc - .25, .5))); };
  f.els = [...B, ...N.filter(Boolean)]; return f;
}
// Camera: with words, the picture sits below them; without words, it moves to the middle and grows.
const cam = p => ({ y: -(1 - p) * 150, z: 1 + (1 - p) * .16 });
const caps = s => s.replace(/(^|-)(.)/g, (m, a, c) => (a ? " " : "") + c.toUpperCase());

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

const d0 = s => s.dur || 0;
// ---------------------------------------------------------------- scenes: make(root, scene) -> update(t, duration, audio)
const S = {
  // Big question over the avatar.
  hook(r, s) {
    const it = isItem(s.subject), ry = it && rays(r, info(s.subject).ac), a = it ? object(r, s.subject, s.mode || "spin", { cy: 1160, size: 1040 }) : avatar(r, s.subject, { headY: 780 });
    const sh = $(`<div class="shade"></div>`); r.append(sh); if (it) sh.style.background = "linear-gradient(#0f1a13b3 10%,#0f1a1300 40%)"; const X = type(r, s.km, s.en, { y: 340, h: 300, from: 0 }); r._face = a.face;
    return (t, d, A) => { const i = out(pr(t, 0, .5)), p = X(t, d, A), c = cam(p); show(sh, .4 + .6 * p); if (it) { ry(t); a.set(t * .2 + (1 - i) * .5); a.box.style.transform = `translateY(${(1 - i) * 900 + c.y}px) scale(${c.z + A.bass * .05})`; if (s.mystery && a.c) a.c.style.filter = "brightness(0)"; } else a.set(t, { dy: (1 - i) * 700 + c.y, z: (c.z - 1) * .5 + A.bass * .015 }); };
  },
  // The purpose of the video in three hits: what we made, that it is free, who it is for.
  why(r, s) {
    const calm = isItem(s.subject) && ITEMS[s.subject].topic === "sak-yant", it = isItem(s.subject), ry = it && rays(r, info(s.subject).ac), a = it ? object(r, s.subject, "spin", { cy: 1190, size: 1040 }) : avatar(r, s.subject, { headY: 800 }); const sh = $(`<div class="shade"></div>`); r.append(sh); if (it) sh.style.background = "linear-gradient(#0f1a13b3 10%,#0f1a1300 42%)"; r._face = a.face;
    const X = type(r, [s.what, "*ឥត​គិត​ថ្លៃ!*", `សម្រាប់ *${s.who}*`], s.en, { y: 340, h: 320, calm, size: 210, max: 2.4, from: 0 });
    const st = $(`<div class="abs" style="left:240px;top:890px;width:600px;height:600px;border-radius:50%;border:26px solid var(--gold);opacity:0"></div>`); r.append(st);
    return (t, d, A) => { const p = X(t, d, A), hold = (d - .15) / 3, k = Math.floor(t / hold), u = t - k * hold, kick = calm ? 0 : .1 * Math.exp(-u * 6), c = cam(Math.max(p, .5)); show(sh, .5 + .5 * p); if (it) { ry(t * (calm ? .4 : 2)); a.set(t * .22); a.box.style.transform = `translateY(${c.y}px) scale(${c.z + kick})`; } else a.set(t, { dy: c.y, z: kick }); if (!calm) { st.style.transform = `scale(${.6 + u * 3})`; show(st, cl(.8 - u * 1.6)); } };
  },
  // Silhouette, clues, options, countdown, reveal.
  guess(r, s) {
    const it = isItem(s.answer), L0 = info(s.answer), ry = it && rays(r, L0.ac), a = it ? object(r, s.answer, "spin", { cy: 860, size: 900 }) : avatar(r, s.answer, { headY: 520, H: 1820, blur: 0 }); const tiles = [];
    for (let i = 0; i < (it ? 0 : 40); i++) { const e = $(`<div class="abs" style="left:${(i % 5) * 216}px;top:${Math.floor(i / 5) * 240}px;width:217px;height:241px;background:${(i + Math.floor(i / 5)) % 2 ? "#1d3426" : "#16281d"}"></div>`); tiles.push(e); a.pl.after(e); }
    r.append($(`<div class="shade"></div>`));
    
    const clues = s.clues.map((c, i) => $(`<div class="pill" data-safe data-text style="${i % 2 ? "right:110px" : "left:110px"};top:${(it ? 1000 : 860) + i * (it ? 84 : 118)}px;${it ? "font-size:40px;" : ""}transform-origin:${i % 2 ? 100 : 0}% 50%">${words(c)}</div>`));
    const L = ["ក", "ខ", "គ"], opts = s.options.map((o, i) => { const q = info(o); return $(`<div class="card" data-safe data-text style="left:120px;top:${800 + i * 146}px;width:840px;height:128px;font-size:58px;line-height:128px;padding-left:150px"><span class="abs" style="left:0;width:120px;height:128px;text-align:center;background:var(--ac);border-radius:36px 0 0 36px">${L[i]}</span>${q.km} <span style="font-size:32px;opacity:.65">${esc(q.en.split(" · ")[0].replace(/ \(.*/, ""))}</span></div>`); });
    const n = $(`<div class="abs" style="left:440px;top:560px;width:200px;height:200px;font-size:140px;line-height:200px;text-align:center;color:var(--gold)"></div>`), ring = $(`<svg class="abs" style="left:410px;top:530px" width="260" height="260"><circle cx="130" cy="130" r="115" fill="#0f1a13cc" stroke="#fff3" stroke-width="16"/><circle class="k" cx="130" cy="130" r="115" fill="none" stroke="#ffc94a" stroke-width="16" stroke-linecap="round" pathLength="1" transform="rotate(-90 130 130)"/></svg>`);
    const Z = $(`<div class="pill" data-safe data-text style="left:50%;top:1135px;font-size:60px;background:var(--gold)">${words(s.after || "ទាយ​ត្រូវ​ទេ? Comment!")}</div>`); r.append(...clues, ...opts, ring, n, Z); const R0 = s.dur - (s.reveal || 4), Q = type(r, s.km || (it ? "ទាយ​មើល!\n*អ្វី​ហ្នឹង?*" : "ទាយ​ខេត្ត!"), s.en || null, { h: 260, loop: true, until: R0 - 3, from: 0 }), Q2 = type(r, ["គិត​លឿន!"], null, { at: R0 - 2.9, h: 230, until: R0, max: 2.7, from: 3 }), Y = type(r, L0.km, L0.en, { at: R0 + .02, h: 230, moul: true, size: 230, max: 3.4, from: 0 }); const conf = confetti(r);
    return (t, d, A) => { const R = d - (s.reveal || 4), C = R - 3, O = C - 3, cs = (O - 1.2) / clues.length; const rv = t >= R;
      r._face = rv ? a.face : null; if (it) { ry(t); a.set(t * .13); a.box.style.transform = `translateY(${rv ? -30 : t > O - .2 ? -60 * out(pr(t, O - .2, .3)) : (1 - out(pr(t, 0, .5))) * 800}px) scale(${rv ? 1 + .12 * back(pr(t, R, .4)) : .86 + A.bass * .04})`; } else a.set(t, { z: rv ? .05 * back(pr(t, R, .4)) : A.bass * .01, dy: rv ? 0 : (1 - out(pr(t, 0, .5))) * 400 });
      if (a.c) a.c.style.filter = rv ? "none" : "brightness(0) drop-shadow(0 0 22px #ffc94acc)";
      tiles.forEach((e, i) => { const x = pr(t, 1 + rnd(i + 3) * (R - 2) * 1.6, .35); show(e, rv ? 0 : 1 - x); e.style.transform = `rotateY(${x * 90}deg)`; });
      { const sh = []; for (const f of [Q, Q2, Y]) { f(t, d, A); sh.push(r._sh); } r._sh = sh.find(Boolean) || null; } pop(Z, t, R + 1, `translateX(-50%) rotate(${Math.sin(t * 6) * 3}deg)`);
      clues.forEach((e, i) => { pop(e, t, 1 + i * cs, `translate(${(1 - back(pr(t, 1 + i * cs, .45))) * (i % 2 ? 900 : -900)}px,${Math.sin(t * 3 + i * 2) * 9}px) rotate(${Math.sin(t * 2.3 + i) * 2.5}deg)`); if (t > O - .2) show(e, 1 - pr(t, O - .2, .2)); });
      opts.forEach((e, i) => { if (rv) { show(e, 0); return; } const x = back(pr(t, O + i * .15, .4)), ok = info(s.options[i]).km === L0.km && s.options[i] === s.answer; e.style.transform = `translateX(${(1 - x) * 1100}px) scale(${rv && ok ? 1.04 : 1})`; show(e, t < O ? 0 : rv && !ok ? .28 : 1); e.style.background = rv && ok ? "#8fe39a" : ""; });
      const k = t >= C && !rv; show(ring, k ? 1 : 0); show(n, k ? 1 : 0); if (k) { const u = (t - C) % 1; n.textContent = "៣២១"[Math.floor(t - C)]; n.style.transform = `scale(${1.35 - .35 * out(cl(u * 3))})`; ring.querySelector(".k").style.strokeDasharray = `${1 - (t - C) / 3} 1`; }
      conf(t - R); };
  },
  // Reel of all provinces: the viewer pauses the video to get one.
  reel(r, s) {
    const refs = s.items || PROV.map(p => p.id), it = isItem(refs[0]), ry = it && rays(r, info(refs[0]).ac), b = it ? { set: ry } : bg(r, s.avatar || "08-kampot"), cw = $(`<div class="fill"></div>`); const W = 700, G = 760;
    const order = refs.map((p, i) => [rnd(i + (s.seed || 1)), p]).sort((x, y) => x[0] - y[0]).map(x => x[1]), n = order.length;
    const cards = order.map(ref => { const q = info(ref), pic = it ? file(SPINS[`${ref}:still`]?.[0] || ITEMS[ref].file) : img(`facecut/${prov(ref).id}.webp`); return $(`<div class="card" style="left:${540 - W / 2}px;top:605px;width:${W}px;height:765px;background:${it ? `radial-gradient(circle at 50% 40%,#fff6e4,${q.ac})` : q.ac};overflow:hidden"><img src="${pic}" style="position:absolute;left:${it ? 60 : 35}px;top:${it ? 15 : 0}px;width:${it ? 580 : 630}px;height:${it ? "580px;object-fit:contain" : "auto"}"><div class="abs" data-text style="left:0;right:0;bottom:0;padding:4px 10px 12px;text-align:center;background:var(--cream);font:400 ${q.km.length > 16 ? 42 : 60}px/1.6 Moul">${q.km}<div style="font:700 34px/1.2 KP">${esc(q.en)}</div></div></div>`); });
    cw.append(...cards); r.append(cw); const X = type(r, s.km || "ចុច​ផ្អាក!", s.en || "Tap to pause. Which one did you get?", { y: 310, h: 210, loop: true, rest: 1.8, from: 0 });
    return (t, d, A) => { b.set(t); const p = X(t, d, A); cw.style.transform = `translateY(${-(1 - p) * 130 - 40}px) scale(${1 + (1 - p) * .1 + A.bass * .02})`; // steps on the beat; each card holds long enough to land a pause on it
      const step = s.step || .42, k = Math.floor(t / step), u = io(cl((t / step - k) * 2.2)), pos = k + u;
      cards.forEach((c, i) => { let q = ((i - pos) % n + n * 1.5) % n - n / 2; const a = Math.abs(q); show(c, a < 1.6 ? 1 : 0); c.style.zIndex = 9 - Math.round(a); c.style.display = a < 1.6 ? "block" : "none"; c.classList.toggle("side", a > .06); c.style.transform = `perspective(1500px) translateX(${q * G}px) rotateY(${cl(q, -1, 1) * -38}deg) scale(${1 - .16 * cl(a)})`; }); };
  },
  // Character card with roles orbiting behind and in front of the avatar.
  meet(r, s) {
    const a = avatar(r, s.subject, { headY: 600 }), p = a.p; r.append($(`<div class="shade"></div>`)); r._face = a.face; 
    const roles = (s.roles || ["អ្នកចម្រៀង", "មគ្គុទ្ទេសក៍", "ជំនួយការ", "ពិធីករ"]).map(x => $(`<div class="pill" style="left:540px;top:1080px">${words(x)}</div>`)); r.append(...roles); const X = type(r, s.km || `សួស្តី!\nខ្ញុំ​ឈ្មោះ *${p.nameKm}*\nពី *${p.provinceKm}*`, s.en || `${p.name}, AI character of ${p.province}`, { h: 240, from: 0 });
    return (t, d, A) => { const c = cam(X(t, d, A)); a.set(t, { dy: (1 - out(pr(t, 0, .5))) * 500 + c.y, z: (c.z - 1) * .5 + A.bass * .01 });
      roles.forEach((e, i) => { const x = back(pr(t, .7 + i * .25, .5)), th = t * 1.05 + i * 6.283 / roles.length, z = Math.sin(th); e.style.zIndex = z > 0 ? 5 : 0; a.c.style.zIndex = 2; a.c.style.position = "absolute"; show(e, x * (z > 0 ? 1 : .75));
        e.style.transform = `translate(-50%,-50%) translate(${Math.cos(th) * 280}px,${z * 95}px) scale(${x * (.82 + .22 * z)})`; }); };
  },
  // The province song on a roneat whose wooden bars jump with the music.
  song(r, s) {
    const a = avatar(r, s.subject, { headY: 640 }), p = a.p; r.append($(`<div class="shade"></div>`)); r._face = a.face; 
    const bars = Array.from({ length: 16 }, (_, i) => { const u = (i - 7.5) / 7.5; return [$(`<div class="rn" style="left:${112 + i * 54}px;top:${1050 + (1 - u * u) * 60}px;width:46px;height:${190 - i * 4}px"></div>`), u]; }); r.append(...bars.map(b => b[0])); const X = type(r, s.km || ["ស្តាប់!", p.songKm], s.en || "Made with Suno AI. Free to reuse with credit.", { h: 280, max: 2.8, from: 0 });
    return (t, d, A) => { const c = cam(X(t, d, A)); a.set(t, { dy: (1 - out(pr(t, 0, .5))) * 500 + c.y, z: (c.z - 1) * .5 + A.bass * .02 });
      bars.forEach(([e, u], i) => { const x = back(pr(t, .3 + i * .03, .4)), v = A.bands[i]; show(e, x); e.style.transform = `translateY(${(1 - x) * 300 - v * 95}px) rotate(${u * 7}deg)`; e.style.filter = `brightness(${.8 + v * .9})`; }); };
  },
  // A vs B: viewers vote in the comments.
  versus(r, s) {
    const [L, R] = [s.a, s.b].map((o, k) => { const q = info(o.ref), it = isItem(o.ref), w = $(`<div class="abs" style="left:${k * 540}px;top:0;width:540px;height:1920px;overflow:hidden;background:${it ? `radial-gradient(circle at 50% 42%,${q.ac},color-mix(in srgb,${q.ac} 30%,${k ? "#3a1420" : "#12304a"}) 70%)` : q.ac}">${it ? "" : `<img class="abs" src="${img(`plate/${prov(o.ref).id}.webp`)}" style="height:1920px;left:-450px;filter:blur(4px)"><div class="shade"></div><img class="abs mv" src="${img(`facecut/${prov(o.ref).id}.webp`)}" style="left:-60px;top:540px;width:660px">`}</div>`); const ob = it && object(w, o.ref, "spin", { cx: k ? 235 : 305, cy: 830, size: 640 }); if (ob) ob.box.classList.add("mv");
      const t = $(`<div class="pill" data-safe data-text style="left:${k ? 560 : 120}px;width:${400}px;top:1080px;padding:8px 6px;font-size:46px;white-space:normal;background:${q.ac}">${words(o.km || q.km)}<div style="font-size:30px;line-height:1.2;padding-bottom:8px">${esc(o.en || q.en)}</div></div>`); return { w, t, ob, m: w.querySelector(".mv") }; });
    const v = $(`<div class="abs" style="left:450px;top:880px;width:180px;height:180px;border-radius:50%;background:#e2473f;font-size:84px;line-height:180px;text-align:center;box-shadow:0 0 0 12px var(--cream)">VS</div>`); r.append(L.w, R.w, L.t, R.t, v); const X = type(r, s.km, s.en || "Vote in the comments", { h: 200, loop: true, from: 0 });
    return (t, d, A) => { const i = back(pr(t, .1, .5)); L.w.style.transform = `translateX(${(i - 1) * 560}px)`; R.w.style.transform = `translateX(${(1 - i) * 560}px)`; pop(v, t, .5, `rotate(${Math.sin(t * 5) * 6}deg)`); const p = X(t, d, A), foc = Math.sin(t * 1.7); pop(L.t, t, .9, `translateY(${-A.bass * 16}px)`); pop(R.t, t, 1.1, `translateY(${-A.bass * 16}px)`);
      const g = foc, zz = 1 + (1 - p) * .1; L.m.style.transform = `translateY(${-(1 - p) * 60}px) scale(${zz + .07 * g})`; R.m.style.transform = `translateY(${-(1 - p) * 60}px) scale(${zz - .07 * g})`; L.m.style.filter = `brightness(${1 + .18 * g})`; R.m.style.filter = `brightness(${1 - .18 * g})`; L.ob && L.ob.set(t * .14); R.ob && R.ob.set(-t * .14); };
  },
  // One product idea on a phone. app: chat | player | game | lesson
  app(r, s) {
    const it = isItem(s.subject), p = it ? { ...info(s.subject), accent: info(s.subject).ac } : prov(s.subject), b = it ? { set: rays(r, p.ac) } : bg(r, p.id); const ph = $(`<div class="phone"><div class="screen"><div class="mock">គំរូ · mock-up</div></div></div>`), sc = ph.firstElementChild; r.append(ph); const X = type(r, s.km, s.en, { h: 170, y: 300, size: 170, loop: d0(s) > 7.5, rest: 2.4, from: 1 }); let up = () => {};
    const nav = h => sc.append($(`<div class="abs nav">${h}</div>`)); const head = (a, c) => `<div class="abs" style="left:0;right:0;top:0;height:170px;background:${p.accent}"><div class="abs" style="left:28px;top:34px">${a}</div><div class="abs" data-text style="left:158px;top:44px;font-size:42px;line-height:1.35">${c}</div></div>`;
    if (s.app === "chat") { sc.insertAdjacentHTML("beforeend", head(roundImg(p.id, 110), `${p.nameKm} <span style="font-size:26px;background:#0f1a13;color:#fff;border-radius:8px;padding:2px 10px">AI</span><div style="font-size:26px;opacity:.7">${p.province}</div>`));
      let y = 192; const L = s.lines.map(l => { const e = $(`<div class="bub" data-text style="top:${y}px;${l.me ? "right:24px;background:#0f1a13;color:#fff;transform-origin:100% 100%" : `left:24px;background:${p.accent}66;transform-origin:0 100%`}">${words(l.km)}</div>`); sc.append(e); y += e.offsetHeight + 18; e._y = y; return e; }); nav(`<div style="width:500px;height:84px;border-radius:42px;background:#0f1a1314;margin-right:16px"></div><div style="width:84px;height:84px;border-radius:50%;background:${p.accent};font-size:50px;line-height:80px;text-align:center">➤</div>`); s._layout = () => { let y = 192; L.forEach(e => { e.style.top = y + "px"; y += e.offsetHeight + 18; }); };
      up = (t, d) => L.forEach((e, i) => pop(e, t, 1 + i * (d - 2.4) / L.length)); }
    if (s.app === "player") { sc.style.background = "#14231a"; sc.style.color = "#fff6e4"; const c = $(`<div class="abs" style="left:110px;top:80px;width:400px;height:400px;border-radius:36px;overflow:hidden;background:${p.accent}"><img src="${img(`plate/${p.id}.webp`)}" class="abs" style="width:560px;left:-80px;top:-150px"><img src="${img(`facecut/${p.id}.webp`)}" class="abs" style="width:400px;left:0;top:10px"></div>`), tx = $(`<div class="abs" data-text style="left:20px;right:20px;top:495px;text-align:center;font-size:40px;line-height:1.6">${words(p.songKm)}</div>`), eq = Array.from({ length: 16 }, (_, i) => $(`<div class="abs" style="left:${70 + i * 31}px;top:660px;width:20px;height:80px;border-radius:9px;background:${p.accent};transform-origin:50% 100%"></div>`)), bar = $(`<div class="abs" style="left:70px;top:765px;width:480px;height:10px;border-radius:5px;background:var(--gold);transform-origin:0 0"></div>`); sc.append(c, tx, ...eq, bar); nav(`<div style="font-size:64px;color:#fff;letter-spacing:52px;padding-left:52px">◀<span style="color:var(--gold)">▶</span>▶</div>`);
      up = (t, d, A) => { c.style.transform = `scale(${1 + A.bass * .06}) rotate(${Math.sin(t * 2) * 1.5}deg)`; eq.forEach((e, i) => e.style.transform = `scaleY(${.08 + A.bands[i] * .95})`); bar.style.transform = `scaleX(${.12 + .3 * t / d})`; }; }
    if (s.app === "game") { sc.style.background = "linear-gradient(#24406b,#7a4a8f 50%,#f0935a)"; const ids = s.items || [p.id, "10-kep", "13-mondulkiri"]; const cs = ids.map(id => { const q = prov(id), h = 640, k = h / (q.body.box[3] - q.body.box[1]); return $(`<div class="abs" style="left:310px;top:300px;width:0;height:640px"><div class="abs" style="left:-150px;top:575px;width:300px;height:70px;border-radius:50%;background:${q.accent};box-shadow:0 0 50px ${q.accent}"></div><img class="abs" src="${img(`cut/${q.id}.webp`)}" style="width:${q.body.w * k}px;left:${-q.body.headX * k}px;top:${-q.body.headTop * k - 30}px"></div>`); }), nm = $(`<div class="pill" data-text style="left:50%;top:118px;font-size:42px;background:var(--gold)"></div>`), hd = $(`<div class="abs" data-text style="left:0;right:0;top:56px;text-align:center;color:#fff;font-size:44px">${words("ជ្រើសរើស​តួអង្គ")}</div>`); sc.append(...cs, nm, hd); nav(ids.map((q, i) => `<div class="tb" style="width:130px;height:130px;margin:0 12px;border-radius:26px;overflow:hidden;background:${prov(q).accent}">${roundImg(q, 130).replace("border-radius:50%", "border-radius:0")}</div>`).join("")); const tb = [...sc.querySelectorAll(".tb")];
      up = (t, d) => { const pos = Math.min(ids.length, Math.floor(t / (d / (ids.length + 1))) + io(pr(t % (d / (ids.length + 1)), d / (ids.length + 1) - .45, .45))), n = ids.length; cs.forEach((c, i) => { const q = ((i - pos) % n + n * 1.5) % n - n / 2; c.style.zIndex = 5 - Math.round(Math.abs(q)); c.style.transform = `translateX(${q * 260}px) scale(${1 - .4 * Math.min(1, Math.abs(q))})`; c.style.filter = `brightness(${1 - .5 * Math.min(1, Math.abs(q))})`; });
        const q = prov(ids[Math.round(pos) % n]); nm.textContent = `${q.nameKm} · ${q.provinceKm}`; nm.style.transform = `translateX(-50%)`; nm.style.zIndex = 9; tb.forEach((e, i) => { const on = i === Math.round(pos) % n; e.style.outline = on ? "8px solid #ffc94a" : "none"; e.style.transform = `scale(${on ? 1.08 : .9})`; }); }; }
    if (s.app === "ar") { const pl = prov(s.place || "24-takeo"); sc.append($(`<img src="${img(`plate/${pl.id}.webp`)}" class="abs" style="height:2000px;left:0;top:-560px;filter:blur(2px)">`)); const o = object(sc, s.subject, "spin", { cx: 310, cy: 470, size: 640 }), rg = $(`<div class="abs" style="left:80px;top:610px;width:460px;height:120px;border:6px dashed #fff;border-radius:50%"></div>`), tg = $(`<div class="pill" data-text style="left:50%;top:60px;font-size:38px">${words(p.km)}</div>`); sc.append(rg, tg); nav(`<div style="width:130px;height:130px;border-radius:50%;border:12px solid #fff;background:#ffffff55"></div>`);
      up = (t, d) => { const x = back(pr(t, 1.1, .5)); show(o.box, cl(x * 3)); o.box.style.transform = `translateY(${(1 - x) * -500}px) scale(${.5 + .5 * x})`; o.set(Math.max(0, t - 1.6) * .16); rg.style.transform = `scale(${1 + .06 * Math.sin(t * 5)})`; show(rg, t < 1.6 ? 1 : .35); pop(tg, t, 1.9, "translateX(-50%)"); }; }
    if (s.app === "build") { sc.style.background = "linear-gradient(#8fd3ff,#e6f5d8 17%,#8fd07a 18%,#4f9648)"; const ob = (s.items || [s.subject]).map((ref, i) => { const o = object(sc, ref, "spin", { cx: [310, 150, 480][i % 3], cy: [330, 560, 590][i % 3], size: [420, 330, 330][i % 3] }); return o; }), hd = $(`<div class="pill" data-text style="left:28px;top:70px;font-size:36px">${words(s.hud || "ភូមិ​ខ្ញុំ")}</div>`); sc.append(hd); nav((s.items || [s.subject]).map(x => `<div style="width:150px;height:150px;margin:0 12px;border-radius:26px;background:#ffffffd0 url('${file((SPINS[`${x}:spin`] || [ITEMS[x].file])[5] || ITEMS[x].file)}') center/86% no-repeat"></div>`).join("")); const tb = [...sc.querySelectorAll(".nav>div")];
      up = (t, d) => ob.forEach((o, i) => { const x = back(pr(t, .9 + i * .8, .45)); show(o.box, cl(x * 4)); o.box.style.transform = `translateY(${(1 - x) * -400}px)`; tb[i].style.transform = `scale(${1 + .25 * Math.exp(-(((t - .9 - i * .8) * 4) ** 2))})`; o.set(.09 + i * .07 + (t > 3.4 ? (t - 3.4) * .1 : 0)); }); }
    if (s.app === "lesson") { sc.insertAdjacentHTML("beforeend", head(it ? "" : roundImg(p.id, 110), `${s.headKm || "រៀន​ភាសា​ខ្មែរ"}<div style="font-size:26px;opacity:.7">${esc(s.headEn || "Learn Khmer with songs")}</div>`)); const l = $(`<div class="abs" data-text style="left:24px;right:24px;top:196px;text-align:center;font-size:52px;line-height:1.7">${words(s.lyric)}</div>`); sc.append(l); const os = s.choices.map((c, i) => $(`<div class="abs" data-text style="left:50px;right:50px;top:${400 + i * 112}px;height:94px;border-radius:26px;background:#fff;box-shadow:0 0 0 4px #0f1a1322;font-size:40px;line-height:94px;text-align:center">${esc(c)}</div>`)); sc.append(...os);
      up = (t, d) => { kin(l, t, .8); os.forEach((e, i) => { pop(e, t, 1.6 + i * .2); e.style.background = t > d - 2 && i === s.answer ? "#8fe39a" : "#fff"; }); }; }
    return (t, d, A) => { b.set(t); const p = X(t, d, A), x = back(pr(t, .1, .6)); ph.style.transform = `perspective(1800px) translateY(${(1 - x) * 1200 - (1 - p) * 165}px) rotateY(${-38 * (1 - io(pr(t, .1, 1.1))) + Math.sin(t * .9) * 5}deg) rotateZ(${8 * (1 - x) + Math.sin(t * .7) * .8}deg) scale(${1 + (1 - p) * .1 + A.bass * .012})`; up(t, d, A); };
  },
  // "Not finished: you continue." Solid blocks = what exists, dashed = what developers add.
  open(r, s) {
    const sj = s.subject || SPEC.subject || "08-kampot", b = isItem(sj) ? { set: rays(r, info(sj).ac) } : bg(r, sj), X = type(r, s.km || "មិន​ទាន់​ចប់​ទេ!\n*អ្នក*​ជា​អ្នក​បន្ត", s.en || "An open resource. Continue the work.", { h: 260, max: 3, calm: isItem(sj) && ITEMS[sj].topic === "sak-yant", from: 0 });
    const have = s.have || (isItem(sj) ? ["គំរូ 3D", "រូបភាព", "ឯកសារ"] : ["ចម្រៀង", "តួអង្គ AI", "ទំនុកច្រៀង"]), add = s.add || ["App", "ហ្គេម", "គំនិត​អ្នក"]; const mk = (x, i, solid) => $(`<div class="abs" data-safe data-text style="left:${110 + (i % 3) * 292}px;top:${solid ? 740 : 980}px;width:276px;height:200px;border-radius:30px;font-size:44px;line-height:200px;text-align:center;white-space:nowrap;${solid ? "background:var(--cream);color:var(--ink);box-shadow:0 14px 0 #0006" : "border:6px dashed var(--gold);color:var(--gold)"}">${words(x)}</div>`);
    const H = have.map((x, i) => mk(x, i, 1)), D = add.map((x, i) => mk(x, i, 0)); r.append(...H, ...D);
    return (t, d, A) => { b.set(t); X(t, d, A); H.forEach((e, i) => { const x = back(pr(t, .7 + i * .18, .4)); show(e, cl(x * 3)); e.style.transform = `translateY(${(x - 1) * 260}px)`; }); D.forEach((e, i) => pop(e, t, 1.5 + i * .25, `translateY(${Math.sin(t * 5 + i) * 7 - A.bass * 12}px)`)); };
  },
  // Where to get it, licence, credit.
  get(r, s) {
    const sj = s.subject || SPEC.subject || "08-kampot", it = isItem(sj), calm = it && ITEMS[sj].topic === "sak-yant", b = it ? { set: rays(r, info(sj).ac) } : bg(r, sj), tp = it ? ITEMS[sj].topic : "provinces", repo = "camboversecenter/CamboVerse";
    const ob = it ? object(r, sj, SPINS[`${sj}:spin`] ? "spin" : "none", { cy: 1530, size: 700 }) : null; const mk = (cls, css, h) => { const e = $(`<div class="${cls}" data-safe data-text style="${css}">${h}</div>`); r.append(e); return e; };
    const gh = mk("pill", "left:50%;top:560px;font-size:56px;background:#0b130e;color:#fff", "GitHub"), bar = mk("card", "left:110px;top:680px;width:860px;height:130px;border-radius:65px;font-size:47px;line-height:130px;text-align:center;white-space:nowrap", ""), fo = mk("pill", "left:50%;top:845px;font-size:46px;background:#1f5b3a;color:#fff", s.path ? esc(s.path) : `▸ camboverse-${tp}/`), fr = mk("pill", "left:50%;top:965px;font-size:58px;background:var(--gold)", words("ប្រើ​រក​ស៊ី​ក៏​បាន")), cr = mk("abs", "left:130px;width:820px;top:1085px;text-align:center;font-size:33px;line-height:1.45;text-shadow:0 2px 12px #000", `CC BY 4.0 · code: Apache-2.0<br><span style="color:var(--gold)">Credit: CamboVerse ${caps(tp)} — CamboVerse Center (CC BY 4.0)</span>`);
    const X = type(r, s.km || "មិន​ទាន់​ចប់!\n*យក​ទៅ​បន្ត!*", s.en || ["Not finished yet", "Take it, build on it"], { h: 170, y: 290, size: 180, loop: true, rest: .1, max: 1.45, calm, from: 0 }); let last = "";
    return (t, d, A) => { b.set(t); X(t, d, A); if (ob) { ob.set(t * .2); ob.box.style.transform = `translateY(${(1 - out(pr(t, .1, .6))) * 700}px) scale(${1 + (calm ? 0 : A.bass * .06)})`; } const fly = (e, at, x, y, c = "translateX(-50%) ") => { const q = pr(t, at, .4), k = 1 - (calm ? out(q) : back(q)); show(e, cl(q * 4)); e._mv = q < 1; e.style.transform = `${c}translate(${x * k}px,${y * k}px) rotate(${k * x / 60}deg) translateY(${q === 1 ? Math.sin(t * 3 + at * 9) * 6 : 0}px) scale(${1 + (calm ? 0 : A.bass * .05)})`; };
      fly(gh, .3, 0, -900); fly(bar, .5, 0, 900, ""); const n = Math.floor(cl((t - .8) / 1) * repo.length), tx = repo.slice(0, n) + (n < repo.length || Math.floor(t * 2.5) % 2 ? "|" : "\u2009"); if (tx !== last) bar.textContent = last = tx; fly(fo, 1.9, 1000, 0); fly(fr, 2.3, -1000, 0); fly(cr, 2.7, 0, 500, ""); };
  },
  // Turntable with short facts popping up.
  spin(r, s) {
    const q = info(s.subject), ry = rays(r, q.ac), o = object(r, s.subject, s.mode || "spin", { cy: 880, size: 900, swing: false }), X = type(r, s.km || q.km, s.en || q.en, { h: 200, moul: !s.km, max: 2.6, from: 0 }); const F = (s.facts || []).map((f, i) => $(`<div class="pill" data-safe data-text style="${i % 2 ? "right:120px" : "left:120px"};top:${[1130, 1020, 560][i % 3]}px;font-size:44px;transform-origin:${i % 2 ? 100 : 0}% 50%">${words(f)}</div>`)); r.append(...F);
    return (t, d, A) => { ry(t); const x = back(pr(t, .05, .5)), z = s.mode === "anim"; o.set(z ? t / 6 : t * .15); const c = cam(X(t, d, A)); o.box.style.transform = `translateY(${c.y * .4}px) scale(${x * (c.z + A.bass * .04)})`; F.forEach((e, i) => { const h = 1.1 + i * (d - 2) / Math.max(1, F.length), L = Math.max(1.6, (d - 2) / Math.max(1, F.length) + .5), q = pr(t, h + L, .25); pop(e, t, h, `translateX(${((1 - back(pr(t, h, .4))) + q * q) * (i % 2 ? 900 : -900)}px) rotate(${Math.sin(t * 2.4 + i) * 3}deg)`); }); };
  },
  // The model comes apart into its real parts, then snaps back.
  parts(r, s) {
    const q = info(s.subject), ry = rays(r, q.ac), o = object(r, s.subject, "parts", { cy: 960, size: 1120 }); const X = type(r, s.km || `ដោះ​*បំបែក*!`, s.en || "Real parts, ready for your app", { h: 200, from: 0 });
    return (t, d, A) => { ry(t); const back2 = d - 1; o.set(t < back2 ? pr(t, .5, d - 2) : 1 - io(pr(t, back2, .55))); const c = cam(X(t, d, A)); o.box.style.transform = `translateY(${c.y}px) scale(${c.z + A.bass * .04 + (t > back2 + .5 ? .06 * Math.exp(-(t - back2 - .5) * 8) : 0)})`; };
  },
  // A yantra drawn in golden light, following a turning ray. Quiet and respectful: no jokes, no claims of power.
  draw(r, s) {
    const q = info(s.subject); r.style.background = "radial-gradient(circle at 50% 46%,#5a1f1a,#1a0c0b 75%)"; const o = object(r, s.subject, "still", { cy: 860, size: 720 }), X = type(r, s.km || q.km, s.en || q.en, { h: 190, calm: true, moul: !s.km, from: 0 }), gh = object(r, s.subject, "still", { cy: 860, size: 720 }), ln = $(`<div class="abs" style="left:537px;top:460px;width:6px;height:400px;background:linear-gradient(#fff0b800,#fff0b8);transform-origin:50% 100%;filter:blur(3px)"></div>`); gh.box.style.opacity = .13; r.append(ln); const zm = [o.box, gh.box, ln];
    return (t, d, A) => { const c = cam(X(t, d, A)); r.style.setProperty("--cy", c.y * .35 + "px"); zm.forEach(e => { e.style.translate = `0 ${c.y * .35}px`; if (e !== ln) e.style.scale = c.z; }); const u = io(pr(t, .5, d - 2.2)) * 360; o.box.style.webkitMask = `conic-gradient(#000 ${u}deg,#0000 ${u + 6}deg)`; ln.style.transform = `rotate(${u}deg)`; show(ln, u > 0 && u < 359 ? 1 : 0); const gl = pr(t, d - 1.7, .5); o.box.style.filter = `drop-shadow(0 0 ${14 + 26 * gl + A.bass * 16}px #ffb52e)`; };
  },
  // Any picture from the repo (3D instruments, houses, games ...).
  show(r, s) {
    const X = type(r, s.km, s.en, { h: 230, calm: s.calm ?? (isItem(SPEC.subject || "") && ITEMS[SPEC.subject].topic === "sak-yant"), from: 1 }); r.style.background = "radial-gradient(#29503a,#0f1a13 75%)"; const c = $(`<div class="card" style="left:90px;top:660px;width:900px;height:600px;overflow:hidden"><img src="${file(s.file)}" style="width:100%;height:100%;object-fit:${s.fit || "cover"}"></div>`); r.append(c);
    return (t, d, A) => { const m = cam(X(t, d, A)), x = back(pr(t, .2, .5)); c.style.transform = `perspective(1600px) translateY(${(1 - x) * 1200 + m.y}px) scale(${m.z}) rotateY(${Math.sin(t * .8) * 9}deg)`; c.firstElementChild.style.transform = `scale(${1.02 + t * .02 + A.bass * .02})`; };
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
  list.forEach(o => o.root.style.display = "block"); TY.forEach(f => f()); list.forEach(o => { o.root.querySelectorAll(".title").forEach(e => fit(e, e._max || 300)); o.s._layout && o.s._layout(); o.root.style.display = "none"; }); window.READY = true;
}).catch(e => window.FAIL = String(e));
const zero = { bass: 0, bands: Array(16).fill(0) };
window.seek = t => { if (t < 3) t = .6 + t * .8; // the first frame already shows something

  const A = AUDIO ? AUDIO[Math.min(AUDIO.length - 1, Math.max(0, Math.round(t * 30)))] || zero : zero; let cur = list[list.length - 1];
  for (const o of list) if (t >= o.a && t < o.a + o.d) { cur = o; break; }
  for (const o of list) o.root.style.display = o === cur ? "block" : "none"; cur.root._sh = null; cur.up(t - cur.a, cur.d, A);
  ai.style.display = cur.s.type === "end" ? "none" : "block"; ai.textContent = cur.label; window.CUR = cur;
  // Cuts: a krama wipe and a zoom punch take turns.
  let w = 9, wi = 0; list.forEach((o, i) => { const q = t - o.a; if (i && Math.abs(q) < .3) { w = q; wi = i; } }); const kr = wi % 2 || cur.s.type === "end" || list[wi]?.s.type === "end"; wipe.style.display = w === 9 || !kr ? "none" : "block"; if (w !== 9 && kr) wipe.style.transform = `translateX(${1390 + w / .3 * 1900}px) rotate(12deg)`;
  const sh = cur.root._sh || [0, 0]; let z = 1.03, bl = 0; if (w !== 9 && !kr) { const q = w < 0 ? pr(w, -.2, .2) ** 2 : (1 - out(pr(w, 0, .3))); z += q * (w < 0 ? .7 : .55); bl = q * 18; } if (cur.s.type === "end") z = 1; cur.root.style.transform = `translate(${sh[0]}px,${sh[1]}px) scale(${z})`; cur.root.style.filter = bl > .5 ? `blur(${bl}px)` : "none"; window.MOVING = w !== 9;
};
window.TIMELINE = { total, scenes: list.map(o => ({ type: o.s.type, a: o.a, d: o.d })) };
// Layout check: text inside the safe zone, not on a face, not spilling out of its box.
window.qa = () => { const bad = [], c = window.CUR, vis = e => { let o = 1; for (let n = e; n && n !== document.body; n = n.parentElement) o *= +getComputedStyle(n).opacity; return o > .6; };
  c.root.querySelectorAll("[data-safe],[data-text]").forEach(e => { if (window.MOVING || e._mv || e.closest(".side") || !vis(e) || !e.textContent.trim() && !e.querySelector("img")) return; const rg = document.createRange(); rg.selectNodeContents(e); const q = e.hasAttribute("data-safe") && !/\b(title|en|beat)\b/.test(e.className) ? e.getBoundingClientRect() : rg.getBoundingClientRect(), tx = e.textContent.trim().slice(0, 24);
    if (/undefined|NaN/.test(e.textContent)) bad.push("a field is missing in this scene"); const end = c.s.type === "end"; if (!end && (q.left < 60 || q.right > 1020 || (q.top > 900 && (q.left < 85 || q.right > 995)) || q.top < 235 || q.bottom > 1262)) bad.push(`outside safe zone [${[q.left, q.top, q.right, q.bottom].map(Math.round)}]: ${tx}`);
    if (e.hasAttribute("data-text") && e.scrollWidth > e.clientWidth + 3) bad.push("text wider than its box: " + tx);
    if (e._small) bad.push("English line too long, shorten it: " + tx); if (/\b(en|beat|title)\b/.test(e.className) && Math.abs((q.left + q.right) / 2 - 540) > 45) bad.push("text is not centred: " + tx); const f = c.root._face; if (f && e.hasAttribute("data-text") && q.left < f.x + f.w && q.right > f.x && q.top < f.y + f.h && q.bottom > f.y + 20) bad.push("text on the face: " + tx); }); return bad; };
})();
