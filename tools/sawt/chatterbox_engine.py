"""Generate a whole script with Chatterbox, sentence by sentence; write voice.wav + words.json."""
import re, sys, json, torch, torchaudio as ta
torch.set_num_threads(4)
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
script, ref, out = sys.argv[1:4]
EXAG, CFG = float(sys.argv[4]) if len(sys.argv)>4 else 0.7, float(sys.argv[5]) if len(sys.argv)>5 else 0.3
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); sr = m.sr
text = open(script, encoding='utf-8').read()
sents = [s.strip() for s in re.split(r'(?<=[.؟?!])\s+|\n+', text) if s.strip()]
def trim(w, th=0.012):
    a = w.abs().squeeze(0); idx = (a > th).nonzero()
    if len(idx) == 0: return w
    s, e = max(0, idx[0].item() - int(0.03*sr)), min(a.shape[0], idx[-1].item() + int(0.08*sr))
    return w[:, s:e]
pieces, words, t = [], [], 0.0
gap = lambda s: 0.55 if s.endswith('...') else 0.35
for i, s in enumerate(sents):
    torch.manual_seed(7 + i)
    w = trim(m.generate(s, language_id="ar", audio_prompt_path=ref, exaggeration=EXAG, cfg_weight=CFG))
    d = w.shape[-1] / sr
    ws = [x for x in s.split() if re.search(r'[\u0621-\u064A]', x)]
    L = [len(re.sub(r'[^\u0621-\u064A]', '', x)) + 1.5 for x in ws]; tot = sum(L); c = t + 0.05
    span = d - 0.12
    for x, l in zip(ws, L):
        dd = span * l / tot; words.append([round(c, 3), round(c + dd, 3), x]); c += dd
    pieces.append(w); t += d
    g = gap(s); pieces.append(torch.zeros(1, int(g * sr))); t += g
    print(f'{i+1}/{len(sents)} {d:.1f}s  {s[:40]}', flush=True)
ta.save(out + '/voice.wav', torch.cat(pieces, dim=1), sr)
json.dump(words, open(out + '/words.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('total', round(t, 2))
