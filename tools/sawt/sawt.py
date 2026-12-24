#!/usr/bin/env python3
"""«صوت» — Arabic voiceover generator for Kouache videos.
Default engine: Chatterbox Multilingual (open source, natural delivery, runs locally; see README).
Other engines: Microsoft Azure Speech (SSML control), Edge preview.

Script (plain Arabic) → prepared text → SSML (pauses, speed, pronunciation) → Azure neural voice
→ voice.mp3 + words.json ([[start, end, "word"], ...]) for the video captions.

Usage:
  python3 sawt.py script.txt out_dir [--voice ar-AE-HamdanNeural] [--rate +0%] [--pitch +0%]
                  [--engine azure|azure-rest|edge] [--ssml-only]

Azure credentials: AZURE_SPEECH_REGION (e.g. westeurope) and AZURE_SPEECH_KEY. In the cloud session
the key is injected by the network proxy, so AZURE_SPEECH_KEY may be a dummy value there.

Script markup (all optional):
  ...            long pause (suspense)          ،  short pause      . ؟ !  sentence pause
  [pause]        extra pause (0.7 s)            [slow] … [/slow]  slower passage
  [fast] … [/fast]  faster passage              {كلمة|نطقها}   say «نطقها» but caption «كلمة»
Pronunciation lexicon: lexicon.tsv next to this file (word<TAB>how to say it, with tashkeel).
Add every word the voice gets wrong once; it is fixed in all future episodes.
"""
import argparse, json, os, re, sys, html
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARAKAT = re.compile(r'[\u064B-\u0652\u0670]')
AR_WORD = re.compile(r'[\u0621-\u064A\u064B-\u0652\u0670]+')

VOICES = {  # Azure Arabic neural voices (male first). Pick one per series.
    'ar-AE-HamdanNeural': 'رجل، فصحى خليجية واضحة', 'ar-SA-HamedNeural': 'رجل، فصحى رسمية',
    'ar-EG-ShakirNeural': 'رجل، نبرة مصرية خفيفة', 'ar-JO-TaimNeural': 'رجل، نبرة شامية',
    'ar-QA-MoazNeural': 'رجل', 'ar-KW-FahedNeural': 'رجل', 'ar-OM-AbdullahNeural': 'رجل',
    'ar-DZ-IsmaelNeural': 'رجل، نبرة مغاربية', 'ar-MA-JamalNeural': 'رجل، نبرة مغاربية',
    'ar-AE-FatimaNeural': 'امرأة', 'ar-SA-ZariyahNeural': 'امرأة', 'ar-EG-SalmaNeural': 'امرأة',
}

DIALECT = {'هالسنة': 'هذه السنة', 'شوف': 'انظر', 'مو': 'ليس', 'مش': 'ليس', 'ليش': 'لماذا', 'اللي': 'الذي/التي',
           'بس': 'لكن/فقط', 'زي': 'مثل', 'وش': 'ماذا', 'شنو': 'ماذا', 'واش': 'هل', 'بزاف': 'كثيرًا', 'وايد': 'كثيرًا',
           'الحين': 'الآن', 'دلوقتي': 'الآن', 'عشان': 'لأن', 'علشان': 'لأن', 'كمان': 'أيضًا', 'حيكون': 'سيكون',
           'بدك': 'تريد', 'تبي': 'تريد', 'عايز': 'تريد', 'فلوس': 'المال', 'مصاري': 'المال'}


def strip(w): return HARAKAT.sub('', w).replace('ـ', '')


def load_lexicon():
    lex = {}
    f = HERE / 'lexicon.tsv'
    if f.exists():
        for line in f.read_text(encoding='utf-8').splitlines():
            if line.strip() and not line.startswith('#') and '\t' in line:
                k, v = line.split('\t', 1)
                lex[strip(k.strip())] = v.strip()
    return lex


def num_words(n):
    try:
        from num2words import num2words
        return num2words(n, lang='ar').replace(' و ', ' و')
    except Exception:
        return None


def genitive(w):
    w = re.sub(r'(\S+)ون\b', r'\1ين', w)
    return w.replace('اثنان', 'اثنين').replace('ألفان', 'ألفين').replace('مئتان', 'مئتين')


def prepare(text, warn):
    """Normalise the script. Returns a list of tokens: ('w', said, shown) | ('b', ms) | ('rate', '+0%')."""
    text = text.replace('…', '...')
    # «بـ 40$» / «بـ40» : glue the preposition to the number and use the genitive form
    PREP = r'(بـ|لـ|ب|ل|في|من|إلى|على|بعد|قبل|حوالي|نحو)'
    text = re.sub(PREP + r'\s?ـ?\s*(?=\$?\s?\d)', lambda m: m.group(1).rstrip('ـ') + '\u2063', text)
    text = text.replace('ـ', '')
    text = re.sub(r'\s+', ' ', text)
    # money / percent / plain numbers → words (reported for review: case endings may need fixing)
    def money(m):
        n = int((m.group(1) or m.group(2)).replace(',', '')); w = num_words(n)
        if not w: return m.group(0)
        w = f'{w} دولار'
        warn.append(f'رقم «{m.group(0)}» ← «{w}» (راجِع الإعراب)'); return w
    text = re.sub(r'\$\s?(\d[\d,]*)|(\d[\d,]*)\s?\$', money, text)
    def pct(m):
        w = num_words(int(m.group(1)));
        if not w: return m.group(0)
        warn.append(f'«{m.group(0)}» ← «{w} بالمئة»'); return f'{w} بالمئة'
    text = re.sub(r'(\d+)\s?%', pct, text)
    def num(m):
        w = num_words(int(m.group(0).replace(',', '')))
        if not w: return m.group(0)
        warn.append(f'رقم «{m.group(0)}» ← «{w}» (راجِع الإعراب)'); return w
    text = re.sub(r'\d[\d,]*', num, text)
    # preposition + number: «ب\u2063أربعون» → «بأربعين», «في\u2063خمسة» → «في خمسة»
    def gen(m):
        p, rest = m.group(1), m.group(2)
        g = genitive(rest)
        return (p + g) if p in ('ب', 'ل') else (p + ' ' + g)
    text = re.sub(r'(\S+)\u2063(\S+(?: ألف| مليون| دولار| بالمئة)*)', gen, text)
    lex = load_lexicon()
    toks = []
    pos = 0
    pat = re.compile(r'\{([^|}]+)\|([^}]+)\}|\[(pause|slow|/slow|fast|/fast)\]|(\.\.\.)|([،,؛])|([.؟?!:])|(\S+)')
    for m in pat.finditer(text):
        shown, said, tag, dots, comma, stop, word = m.groups()
        if shown:
            toks.append(('w', said.strip(), shown.strip()))
        elif tag == 'pause': toks.append(('b', 700))
        elif tag in ('slow', 'fast'): toks.append(('rate', '-12%' if tag == 'slow' else '+10%'))
        elif tag in ('/slow', '/fast'): toks.append(('rate', None))
        elif dots: toks.append(('b', 550))
        elif comma: toks.append(('b', 180))
        elif stop: toks.append(('stop', stop))
        elif word:
            core = re.sub(r'^[«"(]+|[»")]+$', '', word)
            trail = re.findall(r'(\.\.\.|[.،,؛؟?!:])$', core)
            core = re.sub(r'(\.\.\.|[.،,؛؟?!:])$', '', core)
            b = strip(core)
            for cand in (b, re.sub(r'^[وف]', '', b)):
                if cand in DIALECT: warn.append(f'كلمة عامية «{core}» ← {DIALECT[cand]}')
            if re.search(r'[A-Za-z]{2,}', core): warn.append(f'حروف لاتينية «{core}»: اكتبها بالعربية')
            said = lex.get(b, core)
            toks.append(('w', said, core))
            if trail:
                t = trail[0]
                toks.append(('b', 550) if t == '...' else ('b', 180) if t in '،,؛' else ('stop', t))
    return toks


def to_ssml(toks, voice, rate, pitch, lang):
    out, cur, open_rate = [], [], None
    def flush():
        if cur: out.append(' '.join(cur)); cur.clear()
    for t in toks:
        if t[0] == 'w':
            said, shown = t[1], t[2]
            if said.startswith('ipa:'):
                cur.append(f'<phoneme alphabet="ipa" ph="{html.escape(said[4:])}">{html.escape(shown)}</phoneme>')
            else:
                cur.append(html.escape(said))
        elif t[0] == 'b':
            flush(); out.append(f'<break time="{t[1]}ms"/>')
        elif t[0] == 'stop':
            if cur: cur[-1] += '؟' if t[1] in '؟?' else '.'
            flush(); out.append('<break time="320ms"/>')
        elif t[0] == 'rate':
            flush()
            if open_rate: out.append('</prosody>'); open_rate = None
            if t[1]: out.append(f'<prosody rate="{t[1]}">'); open_rate = t[1]
    flush()
    if open_rate: out.append('</prosody>')
    body = '\n'.join(out)
    return (f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" '
            f'xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="{lang}">\n'
            f'<voice name="{voice}"><prosody rate="{rate}" pitch="{pitch}">\n{body}\n</prosody></voice></speak>')


def shown_words(toks): return [t[2] for t in toks if t[0] == 'w']


def azure_sdk(ssml, mp3, region, key):
    import azure.cognitiveservices.speech as sdk
    cfg = sdk.SpeechConfig(subscription=key, region=region)
    cfg.set_speech_synthesis_output_format(sdk.SpeechSynthesisOutputFormat.Audio48Khz192KBitRateMonoMp3)
    cfg.set_property(sdk.PropertyId.SpeechServiceResponse_RequestSentenceBoundary, 'false')
    px = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    if px:
        m = re.match(r'https?://(?:[^@/]+@)?([^:/]+):(\d+)', px)
        if m: cfg.set_proxy(m.group(1), int(m.group(2)))
    cfg.set_property_by_name('OPENSSL_CONTINUE_ON_CRL_DOWNLOAD_FAILURE', 'true')
    syn = sdk.SpeechSynthesizer(speech_config=cfg, audio_config=sdk.audio.AudioOutputConfig(filename=str(mp3)))
    words = []
    def wb(e):
        if e.boundary_type == sdk.SpeechSynthesisBoundaryType.Word:
            s = e.audio_offset / 1e7; words.append([round(s, 3), round(s + e.duration.total_seconds(), 3), e.text])
    syn.synthesis_word_boundary.connect(wb)
    r = syn.speak_ssml_async(ssml).get()
    if r.reason != sdk.ResultReason.SynthesizingAudioCompleted:
        raise RuntimeError(f'Azure: {r.reason} {getattr(r, "cancellation_details", "") and r.cancellation_details.error_details}')
    return words


def azure_rest(ssml, mp3, region, key):
    import urllib.request
    req = urllib.request.Request(f'https://{region}.tts.speech.microsoft.com/cognitiveservices/v1', data=ssml.encode('utf-8'),
        headers={'Ocp-Apim-Subscription-Key': key, 'Content-Type': 'application/ssml+xml',
                 'X-Microsoft-OutputFormat': 'audio-48khz-192kbitrate-mono-mp3', 'User-Agent': 'sawt'})
    Path(mp3).write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return None  # no word timings over REST: align afterwards


def edge_preview(toks, voice, rate, mp3):
    """Free preview through the Edge read-aloud endpoint (same voices, no SSML control)."""
    import asyncio, edge_tts
    text = ''
    for t in toks:
        text += (' ' + t[1]) if t[0] == 'w' else ('...' if t[0] == 'b' and t[1] >= 500 else '،' if t[0] == 'b' else '. ' if t[0] == 'stop' else '')
    words = []
    async def go():
        c = edge_tts.Communicate(text, voice, rate=rate, boundary='WordBoundary', proxy=os.environ.get('HTTPS_PROXY'))
        with open(mp3, 'wb') as f:
            async for ch in c.stream():
                if ch['type'] == 'audio': f.write(ch['data'])
                elif ch['type'] == 'WordBoundary':
                    s = ch['offset'] / 1e7; words.append([round(s, 3), round(s + ch['duration'] / 1e7, 3), ch['text']])
    asyncio.run(go()); return words


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('script'); ap.add_argument('out')
    ap.add_argument('--voice', default='ar-AE-HamdanNeural'); ap.add_argument('--rate', default='+0%')
    ap.add_argument('--pitch', default='+0%'); ap.add_argument('--engine', default='chatterbox', choices=['chatterbox', 'azure', 'azure-rest', 'edge'])
    ap.add_argument('--ssml-only', action='store_true'); ap.add_argument('--list-voices', action='store_true')
    a = ap.parse_args()
    if a.list_voices:
        for k, v in VOICES.items(): print(f'{k:24} {v}')
        return
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    warn = []
    toks = prepare(Path(a.script).read_text(encoding='utf-8'), warn)
    lang = '-'.join(a.voice.split('-')[:2])
    ssml = to_ssml(toks, a.voice, a.rate, a.pitch, lang)
    (out / 'voice.ssml').write_text(ssml, encoding='utf-8')
    for w in warn: print('تنبيه:', w)
    shown = shown_words(toks)
    print(f'{len(shown)} كلمة · تقريبًا {len(shown)/2.1:.0f} ث · SSML: {out/"voice.ssml"}')
    if a.ssml_only: return
    mp3 = out / 'voice.mp3'
    region, key = os.environ.get('AZURE_SPEECH_REGION', ''), os.environ.get('AZURE_SPEECH_KEY', 'injected-by-proxy')
    if a.engine == 'chatterbox':
        # spoken text with lexicon applied; sentences keep their punctuation for natural pauses
        spoken = ''
        for t in toks:
            spoken += (' ' + t[1]) if t[0] == 'w' else ('...' if t[0] == 'b' and t[1] >= 500 else '،' if t[0] == 'b' else t[1] + '\n' if t[0] == 'stop' else '')
        (out / 'spoken.txt').write_text(spoken.strip(), encoding='utf-8')
        import subprocess
        py = os.environ.get('SAWT_PYTHON', sys.executable)
        ref = os.environ.get('SAWT_REF', str(HERE / 'voices' / 'kouache_male_ref.wav'))
        subprocess.run([py, str(HERE / 'chatterbox_engine.py'), str(out / 'spoken.txt'), ref, str(out), '0.7', '0.3'], check=True,
                       env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(out / 'voice.wav'), '-b:a', '192k', str(mp3)], check=True)
        words = json.loads((out / 'words.json').read_text(encoding='utf-8'))
    elif a.engine == 'edge': words = edge_preview(toks, a.voice, a.rate, mp3)
    else:
        if not region: sys.exit('AZURE_SPEECH_REGION is not set (e.g. westeurope)')
        words = (azure_sdk if a.engine == 'azure' else azure_rest)(ssml, mp3, region, key)
    if words:
        # captions show the written word, not the lexicon spelling
        if len(words) == len(shown): words = [[s, e, w] for (s, e, _), w in zip(words, shown)]
        (out / 'words.json').write_text(json.dumps(words, ensure_ascii=False), encoding='utf-8')
        print(f'words.json: {len(words)} كلمة، ينتهي الصوت عند {words[-1][1]:.1f} ث')
    else:
        print('لا توجد توقيتات كلمات من هذا المحرّك: استعمل align_voice.py على voice.mp3')
    print('الصوت:', mp3)


if __name__ == '__main__':
    main()
