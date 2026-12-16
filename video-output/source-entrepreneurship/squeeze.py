import subprocess, re, json, sys
src, words_in, out, words_out = sys.argv[1:5]
KEEP=0.38
log = subprocess.run(["ffmpeg","-i",src,"-af","silencedetect=noise=-35dB:d=0.45","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([0-9.]+)",log)]; en=[float(x) for x in re.findall(r"silence_end: ([0-9.]+)",log)]
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
cuts=[]  # (cut_from, cut_to) removed segments
for s,e in zip(st,en):
    if s<0.05 or e>dur-0.05: continue
    if e-s>KEEP: m=(s+e)/2; cuts.append((m-(e-s-KEEP)/2, m+(e-s-KEEP)/2))
keep=[];p=0
for a,b in cuts: keep.append((p,a)); p=b
keep.append((p,dur))
f="".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[s{i}];" for i,(a,b) in enumerate(keep))
f+="".join(f"[s{i}]" for i in range(len(keep)))+f"concat=n={len(keep)}:v=0:a=1[o]"
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",src,"-filter_complex",f,"-map","[o]","-ar","44100","-b:a","192k",out],check=True)
def mp(t): return t-sum(min(b,t)-a for a,b in cuts if t>a)
W=json.load(open(words_in)); W=[[round(mp(a),3),round(mp(b),3),w] for a,b,w in W]
json.dump(W,open(words_out,"w"),ensure_ascii=False); print(len(cuts),"cuts, ends",W[-1][1])
