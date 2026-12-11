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
- Content scope (user rule, 2026-11-28): never name Saudi Arabia (or any single country) and never
  mention pharmacies in scripts or on screen; speak to the Arab world in general.
- Series label at top; KOUACHE GROUP wordmark + «BUSINESS • STRATEGY • GROWTH» outro (~5 s after the voice ends).
- Keep content between y≈250 and y≈1550 (TikTok UI covers the bottom and right edge).
- Effects: red flash + screen shake + impact hit (boom) on the key shock moments; brief silence/dip before a reveal.


## TikTok performance rules (from @kouache_group analytics, 2026-11-28)
Data: the Kouache-style videos got For You 67–74 % (the account is NOT suppressed), but retention
collapsed: ~50 % gone in the first 2 s, average watch 15–21 s of 1:41–1:54, full watch 1.5–3 %,
0 comments. Audience: Egypt 33 %, Algeria 12 %, Saudi 9 %, Palestine/Yemen 7 %, then Turkey,
Libya, Iraq, Sudan. Biggest past hits (1.1M, 530K, 46K) were bright cartoon explainers with big
word captions. Several reposted videos are "Ineligible for recommendation" (unoriginal content).
Therefore every new video must follow these rules:
1. **Hook in frame 0.** The first sentence is the shocking result or a question, not an introduction
   («عندك ستون ألف دولار... ومع ذلك تخسر كل يوم»), and its visual is fully on screen on frame 0
   (`data-in="0"`, no fade). Never open on a dark empty frame or with "X and Y were friends".
2. **45–60 s** (75 s max). Cut setup; one idea per video. Split longer stories into Part 1 / Part 2.
3. **Word-by-word captions** for the whole voice: `scripts/align_voice.py` → `words.json` → `WORDS`
   in the template (`CAP_OFF` to hide them under big titles). Many viewers watch muted.
4. **Something changes every 1.5–2 s** (a number, a card, a caption); no static stretches.
5. **End with a comment question** («وأنت... أمين أم رياض؟ اكتبها في التعليقات») before the logo,
   ideally one that splits viewers into two camps.
6. **Brighter frames:** keep the identity, but use bigger numbers/characters, more contrast and
   colour (gold/orange/green blocks), not mostly-black screens. Text min ~50 px.
7. **Original content only.** Never repost other creators' videos or clips with watermarks; when
   the user sends a reference video, the result must be a genuinely new production (own visuals;
   prefer re-recording the script in the user's ElevenLabs voice over reusing the reference audio).
8. After posting, compare *Average watch time*, *Watched full video* and the retention curve
   against the numbers above; aim for >50 % at 3 s and >25 % full watch.
9. **Test log.** 2026-11-28 «الماكينة التي أكلت الورشة» (frame-0 hook, word captions, 1:07, brighter):
   205 views, avg 12.6 s (19 %), full 1.78 %, 12 likes, 2 comments, 3 saves; still ~50 % lost in the
   first 3–5 s; most likes at 0:03; Saudi share rose to 15 %. Conclusion: graphics-only hooks are not
   enough. Next test: open on **real footage from the user's factory** (machine running, with its
   sound) + big hook text in the first 0.5 s, 35–45 s long; later test a dialect/human voice.

## DEFAULT VISUAL STYLE — "living world" (user rule, 2026-12-11: use it for ALL videos)
The user rejected the dark motion-graphics look as unattractive and gave a reference (bright cartoon
explainer: a shop with shelves, queue of customers, live scoreboards). Every video now uses this style;
start from `assets/world-template.html` (feasibility-study example):
- **One bright continuous world:** sky gradient + drifting clouds, grey city skyline, grey ground strip
  (y≥1500). One central place that stays all video (factory, shop, workshop, office) drawn as flat
  vector, with little people (head circle + rounded body, varied colours) that appear/leave, machines
  in windows, smoke, etc. The place reacts to the story (greys out on a crisis, fills with workers).
- **Dark scoreboards at the top** (`.sb`): small label, big Montserrat number counting live
  (`seq()`), green ▲ / red ▼ and green/red border; 1–3 boards; a dark tag above them («الخطة»،
  «الواقع»، «هالسنة»). Hide boards that are not needed (display none).
- **Pills** (`.pill` red/green/white/dark) next to the place for short facts: «إنذار»، «شهر 3»،
  equations «2,000 × 50 = 100,000»، «الدفع بعد 90 يوماً». One or two at a time.
- **Second half camera move:** the place shrinks onto the ground (world scale ≈0.45) and a white
  info card (`.card`, yellow variant for the rule/CTA) appears at the top with rows that appear one by
  one (`.crow` green/red with ✓ ▲ ▼), then a red conclusion pill.
- **Captions:** one big word (≈120 px, white with thick black stroke) centred in the ground strip, timed
  from ElevenLabs word timestamps or `align_voice.py`.
- Small «حالة افتراضية للتوضيح» on the ground for the first seconds; KOUACHE GROUP small at top;
  dark logo outro at the end. One idea at a time still applies (see feedback note).

## Storytelling rules: suspense + something new (user feedback, 2026-11-29)
The user found the stories predictable and without new information. Every script must pass this:
1. **Open loop in the first line.** State a paradox or a result whose cause is hidden, and answer it
   only near the end («اشترى ماكينة بـ80 ألف... وبعد سنة كانت مغطّاة بالغبار. السبب ليس ما تتوقعه.»).
2. **Escalation with turns.** Every ~10 s a «لكن...» that makes things worse or surprising
   (2–3 complications), not a straight line from problem to lesson.
3. **A twist / non-obvious cause.** The real reason must be one most viewers would NOT guess.
4. **At least one insider fact the viewer did not know**: a specific number, rule of thumb or
   mechanism from real factory practice (e.g. how many sheets/day a CNC must cut to pay its
   instalment, typical board waste %, why a quote is lost). Ask the user for one fact from their
   own factory per episode; their experience is the channel's edge. Never invent statistics:
   label assumptions as such.
5. **A practical rule to take away** (a formula, a 3-question test), not a moral.
6. **Self-check before sending a script:** "What will the viewer know after this that they did not
   know before?" If the answer is vague or generic, rewrite.
7. Cliffhanger option: split strong stories into Part 1 / Part 2 and end Part 1 on the open question.

## Images: real photos + 3D icons (user request, 2026-11-29)
Crude hand-drawn shapes (e.g. the SVG "CNC") look cheap. Use, in this order:
1. **The user's own photos/videos from their factory** (CNC, panels, kitchens, workers): most
   original and credible. Ask the user to send them; put them in `.photo` frames.
2. **Real photos from Wikimedia Commons** (free licences only):
   `python3 scripts/fetch_photo.py "<english terms>" <workdir>/photos [count]` → jpgs + credits.json.
   UNRELIABLE from the cloud: Wikimedia rate-limits the shared egress IP hard (on 2026-11-29 one
   photo came through in 30 min, and it was off-subject). Try it only with a short background run
   (count 2–3) and never block a video on it; prefer options 1 and 3. Look at a contact sheet and keep only clear, on-subject, unbranded images; add the
   credit line to the video description; never use photos of identifiable people as "characters".
   Photo hosts allowed in the gdp-dashboard environment: commons.wikimedia.org, upload.wikimedia.org.
3. **3D icons** — `assets/img3d/*.png` (Microsoft Fluent Emoji 3D, MIT): coin, moneybag, dollar,
   money-wings, factory, bank, gear, saw, wrench, tools, chart-up, chart-down, bar-chart,
   businessperson, factory-worker, shop, office, cart, receipt, package, wood, truck, handshake,
   hourglass, fire, gem, trophy, house, car, brain, cross, check, warning, bulb, calendar, lock,
   brick, chair, bed, door, hospital, thinking, money-mouth, scream, sleeping, rocket, target, key,
   clock, crane. Use `<img class="icon3d" src="img3d/coin.png">` (+ `float(id,t)`), e.g. gold → coin,
   cash → dollar/moneybag, losses → money-wings, people → businessperson/factory-worker.
   Copy the folder into the workdir next to index.html.
Template helpers: `.photo` (+ `.full` for full-bleed) with `kenburns(imgId,t,t0,t1)` for slow
zoom/pan; `.icon3d` (`.sm`/`.lg`). Keep vector shapes only for charts, bars and diagrams.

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
- Ask which script text was read if unclear. Save the script as script.txt and run
  `python3 scripts/align_voice.py <voice.mp3> <script.txt> <workdir>/al` → prints each spoken chunk with
  its seconds (fit cost <2 = clean) and writes `sentences.json` + `words.json` (word timings for captions).
  Place scenes on those seconds, paste words.json into `WORDS`, then steps 4–7; if the voice has no
  music, add a quiet bed (make_sfx.sh notes), volume ≈0.22. A beat with no narration can get a short
  music-only pause spliced into the voice (ffmpeg atrim/concat), as in episode 2.

## Workflow C — no voice yet
- Write the script in MSA: hook sentence first (result/question), story with numbers, turning point,
  lesson, comment question. ~110–130 words ≈ 55–60 s with the Jessica voice (≈10 letters/s).
  Give the script alone, ready to copy, when the user asks for it. Ask the user to record it with the
  same ElevenLabs voice (Jessica; file names may say another voice), then Workflow B.
- If an ElevenLabs key is configured (network secret for api.elevenlabs.io, header xi-api-key, in the
  gdp-dashboard environment), generate the voice directly instead of waiting for a recording.

## Workflow D — image carousel (TikTok photo mode), user request 2026-12-01
- A series of swipeable slides, 1080×1920, 6–8 slides: 1 cover hook (paradox + 3D icon), 3–4 story
  / insider-fact slides, 1 «قاعدتنا» rule card (gold), 1 checklist, 1 CTA («احفظ المنشور»، «اكتب "مصنع"»).
  Same storytelling rules (open loop on the cover, insider fact, practical rule). Text ≥46 px.
- Start from `examples/carousel/feasibility-carousel.html` (copy fonts/, fonts.css, img3d/ next to it),
  one `<section class="slide">` per slide, then `node scripts/render_slides.js <dir> <dir>/out`
  → slide_01.png… Save to `video-output/carousel-NN-<slug>/`, send all slides, commit & push.

## Files
- `assets/template.html` — engine (scene timeline, frame-0 hook, word captions `WORDS`, seq() number animation, fade(), flash/shake, CTA + logo outro).
- `assets/base.css`, `assets/components.css`, `assets/fonts.css` + `assets/fonts/` — identity, offline fonts.
- `scripts/render.js` — Playwright frame-by-frame renderer (`preview` | `full`), reads `window.TOTAL`.
- `scripts/align_voice.py` — voice ↔ script alignment without ASR → sentences.json, words.json.
- `scripts/analyze_ref.sh`, `scripts/make_sfx.sh`, `scripts/mux.sh` — reference analysis, sound effects, final mix.
- `examples/ep1-factory-voiceover.html` — episode 1 (factory that sells a lot but doesn't profit).
- `examples/promotion-trap.html` — promoting the best salesman (Peter principle), synced to reference audio.
- Also see `video-output/source-ep2/` (cash-flow timeline chart, time-warp to a voice) and
  `video-output/source-savings-vs-investing/` (growth chart, purchasing-power bar) on the work branch.
