"""Stage 0 gate check. Standalone LiveKit worker-socket ping probe: registers a worker under an agent name nobody dispatches, sends the
same WorkerPing the SDK sends every 1 s, and logs each pong's round trip plus this process's own loop lag.
Nothing else runs in this process, so a slow pong here is the network or LiveKit, not the agent.
Run it beside the agent (agent.py dev): a "worker ping timed out" in the agent's log at the same second as a
no_pong_2s line here is the network, not the agent. Rows: pong <ms>, no_pong_2s <ms> (the SDK drops its connection at
2 s), loop_lag <ms> (this process's own loop, > 100 ms only), registered, ws_*.
Usage (from backend/livekit_voice): .venv/Scripts/python.exe worker_ping_probe.py <seconds> <out.tsv>"""
import asyncio, os, sys, time
from pathlib import Path
from urllib.parse import urlparse, urljoin

from dotenv import load_dotenv
import aiohttp
from livekit import api
from livekit.protocol import agent

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
DUR, OUT = float(sys.argv[1]), sys.argv[2]


async def main():
    url = os.environ["LIVEKIT_URL"]
    jwt = api.AccessToken(os.environ["LIVEKIT_API_KEY"], os.environ["LIVEKIT_API_SECRET"]) \
        .with_grants(api.VideoGrants(agent=True)).to_jwt()
    p = urlparse(url)
    base = f"{p.scheme.replace('http', 'ws')}://{p.netloc}{p.path}".rstrip("/") + "/"
    out = open(OUT, "w", buffering=1)
    out.write("t_wall\tkind\tms\n")
    pending = {}
    async with aiohttp.ClientSession() as s:
        ws = await s.ws_connect(urljoin(base, "agent"), headers={"Authorization": f"Bearer {jwt}"}, autoping=True,
                                heartbeat=30)
        req = agent.WorkerMessage()
        req.register.type = agent.JT_ROOM
        req.register.agent_name = "cruiser-ping-probe"
        await ws.send_bytes(req.SerializeToString())

        async def reader():
            async for m in ws:
                if m.type != aiohttp.WSMsgType.BINARY:
                    out.write(f"{time.time():.3f}\tws_{m.type.name}\t\n")
                    continue
                sm = agent.ServerMessage()
                sm.ParseFromString(m.data)
                if sm.WhichOneof("message") == "pong":
                    ts = sm.pong.last_timestamp
                    if ts in pending:
                        out.write(f"{time.time():.3f}\tpong\t{time.perf_counter() * 1000 - pending.pop(ts):.1f}\n")
                elif sm.WhichOneof("message") == "register":
                    out.write(f"{time.time():.3f}\tregistered\t\n")
            out.write(f"{time.time():.3f}\tws_closed\t\n")

        async def pinger():
            while True:
                ts = time.time_ns() // 1_000_000
                pending[ts] = time.perf_counter() * 1000
                await ws.send_bytes(agent.WorkerMessage(ping=agent.WorkerPing(timestamp=ts)).SerializeToString())
                # a ping unanswered for 2 s is what makes the SDK drop the connection
                for old, sent in list(pending.items()):
                    if time.perf_counter() * 1000 - sent > 2000:
                        out.write(f"{time.time():.3f}\tno_pong_2s\t{time.perf_counter() * 1000 - sent:.1f}\n")
                        pending.pop(old)
                await asyncio.sleep(1.0)

        async def lag():
            while True:
                t = time.perf_counter()
                await asyncio.sleep(0.05)
                d = (time.perf_counter() - t - 0.05) * 1000
                if d > 100:
                    out.write(f"{time.time():.3f}\tloop_lag\t{d:.1f}\n")

        tasks = [asyncio.create_task(c()) for c in (reader, pinger, lag)]
        await asyncio.sleep(DUR)
        for t in tasks:
            t.cancel()
        await ws.close()


asyncio.run(main())
