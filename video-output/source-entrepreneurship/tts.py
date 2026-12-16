import os, asyncio, json, sys, edge_tts
async def main(txt, mp3, js):
    c = edge_tts.Communicate(open(txt).read(), sys.argv[5] if len(sys.argv)>5 else "ar-SA-HamedNeural", rate=sys.argv[4] if len(sys.argv)>4 else "+0%", boundary="WordBoundary", proxy=os.environ["HTTPS_PROXY"])
    words=[]
    with open(mp3,"wb") as f:
        async for ch in c.stream():
            if ch["type"]=="audio": f.write(ch["data"])
            elif ch["type"]=="WordBoundary":
                s=ch["offset"]/1e7; words.append([round(s,3),round(s+ch["duration"]/1e7,3),ch["text"]])
    json.dump(words,open(js,"w"),ensure_ascii=False)
    print(len(words),"words, ends",words[-1][1])
asyncio.run(main(*sys.argv[1:4]))
