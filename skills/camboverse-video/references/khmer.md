# Khmer on screen

- Khmer large, English small below it. One idea per screen: at most 2 lines of about 12 letters.
- Everyday spoken Khmer, friendly, short. No long formal sentences, no translated English slogans.
- Line breaks: words are split automatically. If one breaks in the wrong place, put a zero-width space (U+200B) between the words of that line by hand.
- Never add letter spacing to Khmer, and never cut a word to fit: choose a shorter word.
- Names come from `data/`. If a Khmer name is missing or generic (for example the sbai types), ask staff. Do not invent one.
- English words that people really say (App, AR, Comment) are fine.
- A Khmer reader approves every video. List the text for them: hook, clues, app lines, caption, thumbnail.

Safe area, checked by `--check` for text, faces, objects and the end card: x 108-972, y 310-1250 of 1080x1920. It must work in two views. (1) Full-screen reel: Facebook covers the top 14% and the bottom 35% with its name, caption and buttons, and a tall phone can cut about 108 px on each side. (2) Autoplay in the feed: Facebook cuts the video to 4:5 and removes y 0-285 and 1635-1920 (measured on a real post, 2026-12-31). Only background may be outside. (The 14% and 35% are from guides, not from Meta's own page.)
