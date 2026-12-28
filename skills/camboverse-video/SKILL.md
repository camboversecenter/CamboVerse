---
name: camboverse-video
description: Make short vertical videos (9:16, 31-58 s) with a thumbnail and caption for Facebook, YouTube Shorts and TikTok from the CamboVerse open repository - provinces, avatars, songs, houses, instruments, games, attire, yantras, carts, boats, Kun Khmer. Use when CamboVerse or NUM staff ask for a CamboVerse video, reel, short, TikTok, teaser, quiz video or thumbnail, or when they do not know what to make: it proposes ideas with reasons and coaches staff to a stronger video. Renders on this computer with a browser and ffmpeg; no video API, no GPU, no voice-over.
---

# CamboVerse micro videos

This is video, not a slide: text jumps in, hits and leaves, and pictures carry the scene.

One video = one small idea, fun first, then one thing a developer or startup could build with it. Make many small videos about a subject, not one that explains everything.

## Before the first video
Run `node scripts/check.mjs`. Tell staff in simple words what is missing:
- **NUM logo**: ask for the official file. Never draw, download or generate one. Without it only `--draft` works, and a draft is never posted.
- **Sound effects**: optional. Give staff the Pixabay list that the script prints. Do not commit the files.

## Make a video
1. **Propose three ideas with reasons, recommend one, then challenge the staff member.** Follow `references/coach.md` every time (read once per session). Staff should never have to invent the idea. Start with `node scripts/ideas.mjs --pick`; the full list is `node scripts/ideas.mjs houses`. Do not write `video.json` until staff have chosen and answered the challenge, or said to go ahead.
2. Read the subject's own page in the repo (`camboverse-provinces/<id>/province.md`, or `source` in `data/catalog.json`). Use only facts written there. If it is not written, leave it out.
3. Copy the closest file from `examples/` and edit it. Scene list: `references/scenes.md`. Khmer writing: `references/khmer.md`. Rules: `references/rules.md` (read once per session).
4. `node scripts/render.mjs my.json --check` (seconds). Fix every layout problem, then **look at** `out/<id>/review-sheet.jpg` and the thumbnail. The check cannot see a dull picture, a wrong word or a hidden face.
5. `node scripts/render.mjs my.json`. It takes about 2 minutes, more the first time a 3D model is used. Run it in the background, one video at a time.
6. Give staff the folder: video, thumbnail, `caption.txt`. Ask a Khmer reader to approve all Khmer text before posting. Say that you drafted it.

## Shape that works
| Part | Time | Job |
|---|---|---|
| Hook | 0-4 s | A question or a mystery. No logo, no greeting, no "welcome". |
| **Purpose** | 5-6 s, before second 13 | The `why` scene: what we made, that it is free, who it is for. A stranger must be able to say what the video is for. |
| Play | 8-12 s | Guess, pause, vote, take apart, draw. The viewer does something. |
| Use | 7-10 s | One phone mock-up: chat, player, game, AR, build or lesson. |
| Get | 5 s | Not finished, continue it, find it on GitHub. |
| End | 5 s | NUM logo and CamboVerse logo, with all notices, licence, credit and references below them. |

Batches: change the format each time (guess, then vote, then pause), and change the app idea. Two videos about the same province must not share a hook or a use.
