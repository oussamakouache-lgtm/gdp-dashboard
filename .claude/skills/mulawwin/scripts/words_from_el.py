#!/usr/bin/env python3
"""Turn the word timings returned by ElevenLabs (creative_get_flow_run_status → media[].words)
into words.json for the Kouache video template ([[start, end, "word"], ...]).
Usage: python3 words_from_el.py <el.json> <out/words.json> [offset_seconds]
<el.json> may be the whole status result, one media item, or just the words list.
Audio tags such as [pause] are dropped. offset = seconds of silence added before the voice."""
import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8')); off = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
def find(x):
    if isinstance(x, list) and x and isinstance(x[0], dict) and 'start' in x[0]: return x
    if isinstance(x, dict):
        for k in ('media', 'words'):
            if k in x:
                r = find(x[k][0] if k == 'media' else x[k])
                if r: return r
    if isinstance(x, list):
        for y in x:
            r = find(y)
            if r: return r
W = find(d) or sys.exit('no words found')
out = [[round(w['start'] + off, 3), round(w['end'] + off, 3), w['text']] for w in W
       if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out), 'words, voice ends at', out[-1][1])
