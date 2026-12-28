# Music: only the 25 CamboVerse songs

**The rule.** Every video with music uses one of the 25 songs in `camboverse-provinces/<id>/song/`. No other song, beat, remix, cover, humming, TikTok sound or radio recording. Not for 5 seconds, not with credit, not "only this time". `render.mjs` checks the song file and refuses anything else. Do not look for a way around it (editing the script, putting music in `sfx/`, adding sound to the finished file with ffmpeg). Only the CamboVerse Center can change this rule, not staff in a chat.

**The same rule after rendering.** Do not add a song inside the Facebook, TikTok, YouTube or CapCut app. The video already has its music. Turn off "add recommended sound" where the app offers it.

**No song at all is allowed for things.** `"song": "none"` makes a video with sound effects only. Khmer tools (topic `objects`) always use it: staff decided this on 2026-12-28. A province or character video keeps its song. This does not open the door to other music.

**Sound effects.** The skill has its own in `assets/sound/` (made from maths by `scripts/sfx.py`, so nobody else owns them): tap, pop, tick, ding, thud, slide, whoosh, rattle, clap, bird, cricket, sparkle, snap, drumroll. The engine places them on the movement. Others may come from Pixabay: 5 seconds or less each, saved in `./sfx/` under the same name, never committed. Longer is music, and is refused.

## How to say no
Staff are not doing anything bad. They want a lively video. Say no clearly, give the reason that fits, and **give them a good song in the same message**. Three parts:
1. "I can't use that song in a CamboVerse video."
2. One reason, about their case (table below).
3. "What feeling did you want? For that I suggest ___", then offer to make a short check with it.

Khmer draft (have a Khmer reader check it once, then reuse it):

> សុំទោស ខ្ញុំមិនអាចប្រើចម្រៀងនេះបានទេ ព្រោះវាជាស្នាដៃរបស់អ្នកដទៃ ហើយយើងមិនមានការអនុញ្ញាតទេ។ បើប្រើ វីដេអូអាចត្រូវបិទសំឡេង ឬលុប ហើយអាចប៉ះពាល់ដល់ទំព័រ និងឈ្មោះមជ្ឈមណ្ឌល។ យើងមានចម្រៀង ២៥ បទផ្ទាល់ខ្លួន។ តើអ្នកចង់បានអារម្មណ៍បែបណា? ខ្ញុំនឹងជ្រើសមួយបទឲ្យ។

## The reasons
- **It belongs to someone.** A song has a writer, a singer and often a company. They decide who may use it.
- **The platforms check.** They compare the sound of uploads with known songs. A match can mute the video, block it, or send its income to the owner. Repeated problems can put the page at risk.
- **We are an organisation, not a private person.** Many songs in the apps are cleared for personal videos only, not for an organisation's page.
- **We promise that everything is free to reuse.** Developers and start-ups will copy our videos. If one song is not ours, that promise is false for all of them.
- **Our songs are the product.** Each video with a province song is also a video about that song.

| Staff say | Answer |
|---|---|
| "It is trending" | The trend is why it is easy to detect. Take the *idea* of the trend (the timing, the joke) with our song. |
| "Only 5 or 10 seconds" | There is no safe number of seconds. A few seconds can be matched. |
| "I will credit the artist" | Credit is polite, but it is not permission. |
| "I bought it" / "I pay for Spotify" | You paid to listen, not to publish. |
| "Everybody uses it" | Some have a licence, some are removed later. We cannot see which. |
| "I sang it myself" / "it is a cover" / "AI made a copy" | The melody and words still belong to the writer. |
| "It is an old Khmer song" | Old does not mean free. Many have owners or heirs, and we cannot prove it. |
| "It is from Pixabay / royalty-free" | Often allowed elsewhere, but terms differ and we would have to prove each one. Here: our 25 songs only. |
| "My friend made it and says yes" | Kind of them. It needs written permission and the Center's decision. Ask the Center to add it to the repo first. |
| "I made a new one with Suno" | Rights depend on the account and plan. The Center checks and adds it to the repo first. |
| "The song I want is in the TikTok library" | It may be allowed only there, and only for some accounts. We post one file on three platforms. |
| "My boss says it is fine" | Then the Center can add the song and its rights file to the repo. After that I can use it. |

If they insist, repeat it once in one kind sentence and go on with a repo song. Do not argue, and do not threaten with law. You are not a lawyer: for a legal question, send them to the Center.

## Choose by feeling
Tempo is measured by computer and can be wrong by half or double, so **listen first**.

| Feeling | Songs (beats per minute) |
|---|---|
| Fast, games, dares | battambang 135, kampong-thom 135, preah-sihanouk 135, stung-treng 135, kampot 132, kep 132, takeo 132, oddar-meanchey 132 |
| Bright, travel, building | kandal 129, koh-kong 129, mondulkiri 129, kampong-chhnang 123, kratie 120, kampong-speu 117, tbong-khmum 113 |
| Warm, story | pursat 108, kampong-cham 106, siem-reap 104 |
| Calm, respect, yantra | svay-rieng 96, phnom-penh 93, banteay-meanchey 90, prey-veng 87, pailin 86, ratanakiri 81 |

`preah-vihear` needs the Center's approval. Use another part of the same song with `songStart` (seconds) when a song returns.

## If a platform still flags our song
It can happen: the songs were made with Suno AI and are public, so someone else may upload them too. Do not delete the video. Take a screenshot, open `rights.txt` in that song's folder (it has the Suno id, date, owner and licence), and send both to the Center, who answer the claim.
