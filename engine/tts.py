import sys, os, asyncio, json, certifi
# behind a TLS-inspecting proxy (Claude sandbox) trust its CA; on GitHub Actions nothing changes
_CA = os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(_CA):
    certifi.where = lambda: _CA
import edge_tts
async def main(text, voice, out_mp3, out_json, rate="+0%", pitch="+0Hz"):
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    words=[]
    with open(out_mp3,"wb") as f:
        async for ch in c.stream():
            if ch["type"]=="audio": f.write(ch["data"])
            elif ch["type"]=="WordBoundary":
                words.append({"w":ch["text"],"s":ch["offset"]/1e7,"d":ch["duration"]/1e7})
    out=[]
    for w in words:   # the service sometimes merges e.g. "in 1865" into one boundary
        parts=w["w"].split()
        if len(parts)<=1: out.append(w); continue
        tot=sum(len(x) for x in parts); s0=w["s"]
        for x in parts:
            d=w["d"]*len(x)/tot; out.append({"w":x,"s":s0,"d":d}); s0+=d
    json.dump(out, open(out_json,"w"), indent=1)
if __name__=="__main__":
    import time
    for attempt in range(8):
        try:
            asyncio.run(main(*sys.argv[1:])); break
        except Exception as e:
            print("retry", attempt, type(e).__name__, file=sys.stderr); time.sleep(4+attempt*4)
    else: sys.exit(1)
