---
name: kouache-group
description: Produce Kouache Group business-storytelling videos (9:16 TikTok/Reels, Arabic, motion graphics in the Kouache black/charcoal + orange/gold identity). Use when the user gives a reference video to "regenerate" in Kouache style keeping its voice, sends a voiceover (e.g. ElevenLabs) to sync a video to, or asks for a new episode of «ما لا يخبرونك به عن إدارة الأعمال». Triggers: كواش قروب, Kouache Group, أعد توليد الفيديو, نفس الصوت, فيديو تيك توك, ريلز.
---

# Kouache Group — video production

Series: **«ما لا يخبرونك به عن إدارة الأعمال»** — business storytelling (accounting, cash flow,
pricing, costs, inventory, management). The viewer should reach the lesson through the story,
never feel lectured. Fictional characters; the founder is never the hero. No hard sell: the
logo appears only at the end.

## House rules (what the user approved)
- 1080×1920, 30 fps, H.264 + AAC, audio normalised to −14 LUFS.
- Identity: background #0b0b0d / charcoal, accents orange #F28C28 and gold #D9AE5B,
  red #E5534B for losses, green #4CC38A for gains. Fonts: Cairo (Arabic), Montserrat (numbers/logo).
- On-screen text in Modern Standard Arabic, short punchy lines, numbers animated
  (count-ups, waterfalls, bars), Western digits.
- Audience: the Arab world in general, including the Gulf. Use **US dollars ($)** for amounts in new
  stories; episodes 1–2 used Algerian dinars (DA) and keep them. Hypothetical figures get an on-screen
  «أرقام افتراضية للتوضيح». Prefer productive assets/partnerships over interest-based examples.
- Series label at top; KOUACHE GROUP wordmark + «BUSINESS • STRATEGY • GROWTH» outro (~5 s after the voice ends).
- Keep content between y≈250 and y≈1550 (TikTok UI covers the bottom and right edge).
- Effects: red flash + screen shake + impact hit (boom) on the key shock moments; brief silence/dip before a reveal.

## Workflow A — "regenerate this video, same voice" (user sends a reference .mp4)
1. **Keep the reference audio as the voice** (user confirmed this is wanted). Same information,
   same story beats, same names/numbers the voice says; Kouache visuals instead of the original look.
2. Analyse timing — no speech recognition is available in the cloud box (HF/model hosts blocked),
   so read timings from the reference frames, which are already synced to its audio:
   `bash .claude/skills/kouache-group/scripts/analyze_ref.sh <ref.mp4> <workdir>`
   then Read every `sheet_N.jpg` (1 frame/s, timestamp top-left, burned captions show the spoken word).
   Write a beat list: second → event (number change, card appears, caption word).
3. Build the page: copy `assets/` (fonts, fonts.css, base.css, components.css, template.html → index.html)
   into a scratch workdir. One `.scene` per beat with `data-s/data-e`; items with `data-in` at the
   beat seconds. Reuse patterns from `examples/` (shop with seller cards & live total board,
   research card, bar chart, ladder, two-column ✓ comparison, warning card, closing question).
   Set `TOTAL` = audio length + ~6 s outro; set `FLASH_AT`/`SHAKE_AT`.
4. Preview before rendering: `TS=5,20,40 node scripts/render.js <workdir> preview <workdir>/prev`
   (writes f_<t>.png); hstack them with ffmpeg and Read the grid. Fix overlaps (long Arabic lines wrap —
   leave ~130 px per line of h2).
5. Render: `node scripts/render.js <workdir> full <workdir>/silent.mp4` (run in background; ~1 min per 20 s).
6. Sound: `bash scripts/make_sfx.sh <workdir>/sfx`, then
   `bash scripts/mux.sh <workdir>/silent.mp4 <ref.mp4 or voice.mp3> <out.mp4> <TOTAL> <workdir>/sfx/boom.wav <hit seconds…>`.
7. Deliver: save to `video-output/<slug>.mp4` (+ page source in `video-output/source-<slug>/`),
   send with SendUserFile (display: render), commit & push. Tell the user which seconds to check.

## Workflow B — user sends a voiceover (e.g. ElevenLabs "Jessica") for a script
- Ask which script text was read if unclear. Align text to audio with pause detection
  (`silencedetect` -35 dB, 0.3 s) + proportional letter-count alignment (see examples/ep1-factory-voiceover.html
  for the result). Then steps 3–7; if the voice has no music, add a quiet bed (make_sfx.sh notes), volume ≈0.22.

## Workflow C — no voice yet
- Write the script in MSA storytelling style (hook in the first 2 s, story, numbers, turning point,
  lesson, one closing line). Ask the user to record it with the same ElevenLabs voice; then Workflow B.

## Files
- `assets/template.html` — engine (scene timeline, seq() number animation, fade(), flash/shake, outro).
- `assets/base.css`, `assets/components.css`, `assets/fonts.css` + `assets/fonts/` — identity, offline fonts.
- `scripts/render.js` — Playwright frame-by-frame renderer (`preview` | `full`), reads `window.TOTAL`.
- `examples/ep1-factory-voiceover.html` — episode 1 (factory that sells a lot but doesn't profit).
- `examples/promotion-trap.html` — promoting the best salesman (Peter principle), synced to reference audio.
