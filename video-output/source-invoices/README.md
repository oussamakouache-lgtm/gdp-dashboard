# «الرقم الذي لا ينظر إليه أحد» — عدد الفواتير

- `script.txt` — النص الذي يُقرأ في ElevenLabs (نفس صوت Jessica).
- `page.tpl.html` + `build.py` — صفحة الفيديو؛ التوقيتات مربوطة بكلمات النص، فتتزامن تلقائيًا مع أي تسجيل.
- `words.json` — حاليًا توقيتات تقديرية (مسودة بدون صوت).

عند وصول الصوت:
```
python3 .claude/skills/kouache-group/scripts/align_voice.py voice.mp3 video-output/source-invoices/script.txt /tmp/al
cp /tmp/al/words.json video-output/source-invoices/ && python3 video-output/source-invoices/build.py
node .claude/skills/kouache-group/scripts/render.js video-output/source-invoices full silent.mp4
bash .claude/skills/kouache-group/scripts/mux.sh silent.mp4 voice.mp3 out.mp4 <TOTAL> boom.wav <hit seconds = FLASH_AT>
```
