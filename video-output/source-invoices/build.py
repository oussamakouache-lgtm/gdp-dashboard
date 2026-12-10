#!/usr/bin/env python3
"""Build index.html from page.tpl.html + words.json.
In the template, {{anchor words|offset}} becomes the second at which that phrase is spoken (+offset).
With a real voice: python3 align_voice.py voice.mp3 script.txt al && cp al/words.json . && python3 build.py"""
import json,re,sys,os
d=os.path.dirname(os.path.abspath(__file__))
W=json.load(open(os.path.join(d,'words.json'),encoding='utf-8'))
norm=lambda s:re.sub(r'[^ء-ي0-9]','',re.sub(r'[ً-ْ]','',s))
NW=[norm(w[2]) for w in W]
def at(m):
    body=m.group(1); off=0.0
    if '|' in body: body,o=body.split('|'); off=float(o)
    occ=1
    if '#' in body: body,o=body.split('#'); occ=int(o)
    ph=[norm(x) for x in body.split()]; c=0
    for i in range(len(NW)-len(ph)+1):
        if NW[i:i+len(ph)]==ph:
            c+=1
            if c==occ: return f"{W[i][0]+off:.2f}"
    sys.exit('anchor not found: '+body)
src=open(os.path.join(d,os.environ.get('TPL','page.tpl.html')),encoding='utf-8').read()
end=W[-1][1]
src=src.replace('__WORDS__',json.dumps([[w[0],w[1],w[2]] for w in W],ensure_ascii=False)).replace('__VEND__',f"{end:.2f}")
out=re.sub(r'\{\{(.+?)\}\}',at,src)
open(os.path.join(d,os.environ.get('OUT','index.html')),'w',encoding='utf-8').write(out);print('ok, voice end',end)
