---
name: mulawwin
description: «ملون» — Arabic text-to-speech for Kouache Group videos. Turns a script into a Modern Standard Arabic voiceover (فصحى مبسّطة يفهمها الخليجي والمصري والمغاربي) with ElevenLabs, plus word timings for the video captions. Use when the user says ملون / مُلوِّن, asks to convert a script to voice («حوّل السكريبت إلى صوت»، «اعمل الصوت»، «تعليق صوتي»), or when a Kouache video needs a voice and none was sent.
---

# ملون (Mulawwin) — Arabic voice for Kouache videos

Goal: one clear, warm voice in **simplified Modern Standard Arabic** that the whole Arab world
understands: Gulf, Egypt, the Levant and the Maghreb. No dialect words, no single-country accent.
The output feeds the `kouache-group` skill (Workflow B) directly.

Tools: the ElevenLabs connector (`mcp__Elevenlabs_MCP__*`; load them with ToolSearch
`select:mcp__Elevenlabs_MCP__creative_generate_speech,mcp__Elevenlabs_MCP__creative_get_flow_run_status,mcp__Elevenlabs_MCP__creative_list_voices`).
Generations spend the user's ElevenLabs credits.

## 1. Prepare the text (always)
1. Save the script as `video-output/voice/<slug>.txt` and run
   `python3 .claude/skills/mulawwin/scripts/msa_check.py <file>`: fix every flagged line.
2. Writing rules for the spoken text:
   - **MSA, simple and modern:** short sentences (≤ 20 words), everyday MSA words
     (هذه السنة، انظر، لماذا، الذي، لكن، الآن). No dialect: هالسنة، شوف، مو، ليش، اللي، بس، دلوقتي، الحين، بزاف…
   - **Numbers in words** («ألفٌ وثمانمئةٍ وستون», «ثلاثة وتسعون ألفًا»), rounded where the screen shows the
     exact figure («زادت اثنين بالمئة» while the screen shows +2.3%). Currency: «دولار».
   - **Tashkeel only where a word is ambiguous or often misread**: case endings on key words
     (رقمٌ، ألفٌ، محلُّك، السببُ), shadda (تتحمّله، رفعتَ). Do not vowel the whole text.
   - **Pauses from punctuation:** «،» short, «.» normal, «...» long/suspense, «؟» rising. Before a reveal put «...».
   - **Audio tags (eleven_v4 only), sparingly, in English:** `[confident]` at the start, `[dramatically]`
     before the twist, `[pause]` before a key number, `[warmly]` for the closing question. At most one tag per
     ~3 sentences; a tag holds until the next one.
   - Content rules of the channel still apply (no single country named, no pharmacies, $ amounts).
3. Show the user the final spoken text only if they asked for the script; otherwise go straight on.

## 2. Pick the voice
Only voice_ids returned by `creative_list_voices` (languages `["ar"]`) or given by the user. Tested defaults:
| Voice | voice_id | Use |
|---|---|---|
| **Faris** (MSA, warm, expressive), the default | `6rg2cIGMpQkamFnMbSFU` | Kouache storytelling, ads |
| Hazem (MSA, calm young narrator) | `dRiIeMFZ75ih5ms4vu3j` | calm explainers |
| Sami (MSA, deep documentary) | `G8JlAkRqultLZRw96K8h` | serious and dramatic topics |
The user also recorded episode «عدد الفواتير» (2026-12-10) themselves with the ElevenLabs voice
*James – Husky, Engaging and Bold* (eleven_v4). If they want that voice, ask for its voice_id or search it with
`creative_list_voices(search="James husky")`. Keep **one voice per series** once the user picks one.
Re-check that a voice_id still exists (list_voices) if a call fails with "voice not found".

## 3. Generate
- Model: `eleven_v4` (Arabic + audio tags + word timings). `generations_count: 1`, never re-call to retry.
- For a full episode (> ~40 s), first call with `estimate_only: true` and tell the user the cost in credits
  (reference: 54 credits for 8.6 s, about 6 credits/s, so roughly 700 credits for 2 minutes).
- Then call `creative_generate_speech(prompt=<text>, model_id="eleven_v4", voice_id=<id>, generations_count=1)`,
  keep `flow_id`/`session_ids`, and poll `creative_get_flow_run_status` every `poll_after_seconds` until
  `all_completed` (or `has_failures`: report it, do not regenerate without asking).
- To regenerate one bad sentence, generate only that sentence on the same `flow_id` and splice it in with ffmpeg.

## 4. Save the word timings (captions + scene sync)
The finished status returns `media[0].words` (start/end of every word). Write the status JSON (or just the
words list) to `video-output/voice/<slug>.el.json`, then
`python3 .claude/skills/mulawwin/scripts/words_from_el.py <slug>.el.json video-output/source-<slug>/words.json`.
This replaces `align_voice.py`: the timings are exact. The Kouache page builder
(`video-output/source-invoices/build.py` pattern: `{{anchor words|offset}}` → seconds) reads this file.

## 5. Get the audio file
- Try: `curl -sS -o video-output/voice/<slug>.mp3 "<media[0].url>"`.
- The file host **elevenlabsusercontent.com is not allowed** in the gdp-dashboard cloud environment (the user
  declined adding it on 2026-12-10; do not propose it again unless they ask). When curl gets a proxy 403, give
  the user the `product_link.url` (ElevenLabs history item) or the flow `url` and ask them to download the mp3 and
  send it in the chat. The timings from step 4 already match that file.
- Check: `ffprobe` duration ≈ last word end + ~0.3 s.

## 6. Hand over to the video
Continue with `kouache-group` Workflow B, steps 3–7, using `words.json` from step 4 (skip align_voice.py), the
mp3 from step 5, `TOTAL` = voice end + ~5.5 s, and impact hits on the shock words.

## Files
- `scripts/msa_check.py`: flags dialect words (with the MSA replacement), digits, Latin words and long sentences; estimates length.
- `scripts/words_from_el.py`: ElevenLabs word timings → `words.json` (drops audio tags, optional offset).
