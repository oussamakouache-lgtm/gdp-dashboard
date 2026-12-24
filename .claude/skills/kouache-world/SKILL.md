---
name: kouache-world
description: «عالم كواش» — produce Kouache Group TikTok/Reels videos in the user's approved, locked style: bright cartoon "living world" (sky, clouds, city, grey ground, one central place with little people), dark live scoreboards, pills, white info cards, one big caption word, natural Chatterbox voice (tools/sawt). Use whenever the user asks for a new Kouache video, says «عالم كواش» / kouache-world, or asks to generate a video "بنفس الطريقة". Same font, same colours, same layout, same voice every time.
---

# عالم كواش — Kouache World video skill (LOCKED STYLE)

The user approved this exact look and voice on 2026-12-11 (feasibility-study video, v2).
Reproduce it **exactly**: do not change fonts, colours, voice or layout unless the user asks.
Reference build: `examples/feasibility-study.html`. Start every video from `assets/template.html`.

## 1. Voice (fixed) — Chatterbox via the «صوت» program (user decision 2026-12-24)
- Engine: **Chatterbox Multilingual** (open source, runs in the session, no ElevenLabs — the user
  asked not to use ElevenLabs; Microsoft Hamed/Hamdan were rejected as robotic). Settings: expressive
  take «ب»: `exaggeration 0.7`, `cfg_weight 0.3`, male reference `tools/sawt/voices/kouache_male_ref.wav`.
  If the user sends a 10–15 s recording of their own voice, use it as the reference (`SAWT_REF`).
- Run: `python3 tools/sawt/sawt.py script.txt <dir> --engine chatterbox` (setup in tools/sawt/README.md:
  venv with `chatterbox-tts` + `setuptools<81`, `SAWT_PYTHON`, `HF_HUB_DISABLE_XET=1`). Output:
  `voice.mp3` + `words.json` (word timings, letter-proportional inside each sentence). ~6 s CPU per
  second of audio: run it in the background.
- Script in Modern Standard Arabic, 110–140 words (~60–75 s). Tashkeel on ambiguous words; numbers in
  words; add every mispronounced word to `tools/sawt/lexicon.tsv`. Dollars ($). Never name a country,
  never mention pharmacies (user rules).
- When the user just wants the script, give the script alone, ready to copy.

## 2. Look (fixed)
Canvas 1080×1920, 30 fps. Fonts: **Cairo** (Arabic, weights 700/900) and **Montserrat** 800
(numbers, logo) — offline in `assets/fonts`.

| Element | Colour |
|---|---|
| Sky gradient | `#9fc1d3` → `#cfe0e8` → `#e7e3d6` |
| Clouds | `rgba(255,255,255,.75)` |
| City skyline | `#b7bdc0` |
| Ground strip (y ≥ 1500) | `#7d7a76`, edge `#6a6763` |
| Scoreboard body / tag | `#1e2a2f`, label `#b8c2c6`, value white |
| Up / good | `#2fbf71` (pill `#2fa866`) |
| Down / bad | `#e5534b` (pill `#d63c31`) |
| Gold (rule card, study board) | `#D9AE5B`, card bg `#fffdf3` |
| Brand orange | `#F28C28` |
| Info card | white, border `#1e2a2f` 5 px, radius 34 |
| Factory | walls `#f6efe2`, roof/frame `#2e6f7e`, sign `#2f6fd0`, windows `#bfe0ec`, door `#8b5e3c` |
| People | skin `#f1c9a5`, bodies `#e5534b #2f6fd0 #2fa866 #F28C28 #8e5cc9 #d6a21e #2fa8a8 #c94f8a` |
| Outro | bg `#0e0e11`, gold line `#D9AE5B`, KOUACHE white + GROUP orange |

## 3. Layout & motion (fixed)
1. **World:** sky + 3 drifting clouds + skyline (top 1180) + ground. One central place for the
   story (factory by default; adapt to workshop/shop/office with the same flat style) at
   ~y 760–1500, little people that appear one by one, machines in windows, smoke. The place
   reacts: greys out on a crisis (grayscale .6), fills with workers when things start.
2. **Scoreboards** (`.sb`, top 250, 440 px wide): label + Montserrat 58 px number counting with
   `seq()`, ▲ green / ▼ red, border green/red/gold; max 3; hide unused ones (display none).
   Dark tag above (top 196): «الخطة» / «البداية» / «الواقع».
3. **Pills** (`.pill`, top ~520/620): short facts — «شهر 4 · إنذار»، «الدفع بعد 90 يوماً»،
   equations. Max two at a time; `pop` for shocks.
4. **Second half (≈ midpoint, on the reveal sentence):** camera move — world scales to 0.45 onto the
   ground; white info cards (`.card`, top 230) replace each other: rows `.crow` green/red with ✓ ▲ ▼
   appearing one per spoken phrase, a red conclusion pill; **yellow card** for «قاعدتنا» and the
   final question; CTA pill dark «اكتب ... 👇».
5. **Caption:** one word at a time, Cairo 900, 120 px, white with 10 px black stroke, centred at
   top 1590 in the ground strip, punctuation stripped, pop-in 0.1 s.
6. «حالة افتراضية للتوضيح» on the ground for the first 5 s; «KOUACHE GROUP» small at top 120;
   red edge flash on shock moments; dark logo outro (~5 s) with a one-line takeaway in gold.
7. One idea on screen at a time; every element appears exactly when its words are spoken.

## 4. Story (same rules as the channel)
Hook = paradox/result in the first sentence; 2–3 «لكن...» turns; a non-obvious cause; one insider
fact from the user's factory experience (ask for it; label it «من تجربتنا»); a practical rule
(«قاعدتنا»); a comment question at the end. Hypothetical numbers only, labelled.

## 5. Build steps
1. Workdir in the scratchpad; copy `assets/*` (fonts, fonts.css, img3d, template.html → index.html).
2. Put word timings in `WORDS` ([[start,end,"word"],…]) and set each `show(id,t,in,out,pop)`,
   `seq()` key and the camera time to the spoken words. `TOTAL` = voice end + 5 s.
3. Preview: `TS=1,10,30,50 node scripts/render.js <dir> preview <dir>/prev` → hstack → Read; fix.
4. Render: `node scripts/render.js <dir> full <dir>/silent.mp4` (background, ~2 min per minute).
5. Sound: `bash scripts/mix.sh <silent.mp4> <voice.mp3> <out.mp4> <TOTAL> <turn_s> <hit_s…>`
   (turn_s = the «قاعدتنا»/hope moment; hits = shock moments + logo).
6. Save to `video-output/<slug>.mp4` + source in `video-output/source-<slug>/`, send it
   (SendUserFile, render), commit & push, and give a copy-ready caption with 4–5 hashtags.
