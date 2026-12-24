#!/usr/bin/env python3
"""Align a voiceover to its script without speech recognition.

Usage: python3 align_voice.py <voice.mp3|.mp4> <script.txt> <out_dir>

Splits the audio at pauses (silencedetect -35 dB, 0.3 s), then fits the script's words to those
speech chunks by letter count (dynamic programming, chunk ends preferred at punctuation).
Writes:
  <out_dir>/sentences.json  [[start, end, "text"], ...]   one entry per speech chunk
  <out_dir>/words.json      [[start, end, "word"], ...]   word timings (proportional inside a chunk)
and prints the chunk list so you can map scenes to seconds. A cost under ~2 means a clean fit;
a high cost usually means the recording does not read this exact text — ask the user.
"""
import json, math, os, re, subprocess, sys

audio, script, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                     '-of', 'csv=p=0', audio]))
log = subprocess.run(['ffmpeg', '-i', audio, '-af', 'silencedetect=noise=-35dB:d=0.3', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
ev = re.findall(r'silence_(start|end): ([0-9.]+)', log)
ch, cur = [], 0.0
for k, v in ev:
    v = float(v)
    if k == 'start':
        ch.append((cur, v))
    else:
        cur = v
if cur < dur - 0.2:
    ch.append((cur, dur))
ch = [c for c in ch if c[1] - c[0] > 0.15]

W = open(script, encoding='utf-8').read().split()
L = [max(1, len(re.sub(r'[^؀-ۿA-Za-z0-9]', '', w))) + 1 for w in W]
punct = [bool(re.search(r'[،.؟!:…?,]$', w)) for w in W]
pre = [0]
for x in L:
    pre.append(pre[-1] + x)
n, m = len(W), len(ch)
R = pre[-1] / sum(b - a for a, b in ch)
INF = 1e18
dp = [[INF] * (n + 1) for _ in range(m + 1)]
bk = [[0] * (n + 1) for _ in range(m + 1)]
dp[0][0] = 0
for j in range(1, m + 1):
    d = ch[j - 1][1] - ch[j - 1][0]
    for i in range(1, n + 1):
        for k in range(max(0, i - 40), i):
            if dp[j - 1][k] >= INF:
                continue
            c = dp[j - 1][k] + math.log(((pre[i] - pre[k]) / d) / R) ** 2 + (0 if punct[i - 1] or i == n else 0.6)
            if c < dp[j][i]:
                dp[j][i], bk[j][i] = c, k
print('fit cost', round(dp[m][n], 2), '| chunks', m, '| words', n, '| duration', round(dur, 2))
i, spans = n, []
for j in range(m, 0, -1):
    k = bk[j][i]
    spans.append((ch[j - 1][0], ch[j - 1][1], k, i))
    i = k
spans.reverse()
sent, words = [], []
for a, b, k, i in spans:
    sent.append([round(a, 2), round(b, 2), ' '.join(W[k:i])])
    tot = pre[i] - pre[k]
    for w in range(k, i):
        t0 = a + (b - a) * (pre[w] - pre[k]) / tot
        t1 = a + (b - a) * (pre[w + 1] - pre[k]) / tot
        words.append([round(t0, 2), round(t1, 2), W[w]])
    print(f'{a:7.2f}-{b:7.2f}  {" ".join(W[k:i])}')
json.dump(sent, open(os.path.join(out, 'sentences.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(words, open(os.path.join(out, 'words.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', os.path.join(out, 'sentences.json'), os.path.join(out, 'words.json'))
