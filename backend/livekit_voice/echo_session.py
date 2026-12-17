"""Echo mode's session (VOICE_ECHO_MODE=1; settings in echo_config.py). agent.entrypoint calls run() instead of the
normal session, which stays in agent.py untouched (bypassed, not removed).

The voice transport alone: no brain (brain_client is not even imported), no backend call, no acks, no barge-in, no
failure lines, no TTS REST fallback. Kept as in a normal session: the STT cap (SttBudget), the turn log (TurnLog), the
heartbeat, the idle / max-length limits, LeaveGrace and (except raw) the speak guard.

  raw         mic frames -> the agent's track, unchanged (raw_loopback). No VAD, STT or TTS.
  fixed       VAD -> the agent says ECHO_FIXED_TEXT (Sarvam TTS). No STT.
  transcript  VAD -> Sarvam STT -> {"type": "transcript"} -> Sarvam TTS says exactly that transcript.

Messages to the page (on top of the normal transcript / reply_audio / reply_audio_done / session_end / alive):
  voice_control  {"type": "agent_mode", "echo": mode, "sample_rate", "speak_guard", "fixed_text"}   once, at start
                 {"type": "alive", "echo": mode}                                                     the heartbeat
                 {"type": "raw_stats", ...}   raw only, every RAW_STATS_S: frames in / pushed, capture_frame waits,
                                              the SDK's queued_duration and the agent's inbound NetEq counters
  reply          {"type": "vad", "state": speech_started | speech_ended | dropped | ignored | transcribing | idle}
                 {"type": "echo_reply", "id", "mode", "text"}     what is about to be said (nothing to act on)
                 {"type": "echo_timing", "id", ...}               per utterance, from the end of speech (EchoTimings)
Page -> agent:   voice_control {"type": "echo_speak_test"}       the test page's "Speak test line"

This module never imports agent.py (agent.py runs as __main__): run() is given the agent module and uses its classes.
"""
import asyncio
import json
import logging
import time
from typing import Callable, Dict, Optional

from livekit import rtc
from livekit.agents import AutoSubscribe, JobContext

logger = logging.getLogger("cruiser-agent")
REPLY_TOPIC = "reply"
RAW_STATS_S = 1.0   # raw mode: how often the loopback's counters go to the room (instrumentation, test_loopback.py)


def frame_dbfs(frame: rtc.AudioFrame) -> float:
    """RMS level of one 16-bit frame, in dBFS."""
    import numpy as np
    a = np.frombuffer(bytes(frame.data), dtype=np.int16).astype(np.float64)
    if not len(a):
        return -120.0
    rms = float(np.sqrt(np.mean(a * a)))
    return 20 * np.log10(rms / 32768) if rms > 0 else -120.0


async def raw_loopback(track: rtc.Track, source: rtc.AudioSource, stats, activity: Callable[[], None],
                       activity_dbfs: float, report: Optional[Callable[[Dict], None]] = None,
                       room: Optional[rtc.Room] = None) -> None:
    """ECHO_MODE=raw: every mic frame goes straight back out on the agent's track, unchanged. The mic is read at
    source.sample_rate (agent.RAW_SAMPLE_RATE = 48000, the rate WebRTC decodes Opus at: no resampling); a frame at
    another rate or channel count stops the loopback with an error in the log (never resampled).

    With `report`: every RAW_STATS_S, {"type": "raw_stats", frames_in, frames_out (capture_frame returned),
    loud_in (frames above -50 dBFS), max_gap_ms (between mic frames), capture_wait_max_ms (longest capture_frame
    await), sdk_queued_ms (AudioSource.queued_duration: an estimate, see the TODO in agent.Speaker), inbound (the
    agent's own receive counters from `room`, cumulative)} for test_loopback.py. Counters only, never audio."""
    import rtc_stats
    stream = rtc.AudioStream(track, sample_rate=source.sample_rate, num_channels=1)
    frames = 0
    counts = {"frames_out": 0, "loud_in": 0, "max_gap": 0.0, "capture_wait_max": 0.0}
    report_at = time.perf_counter() + 2.0
    max_gap = 0.0
    last = time.perf_counter()

    async def reporter() -> None:
        seq = 0
        while True:
            await asyncio.sleep(RAW_STATS_S)
            seq += 1
            inbound = None
            if room is not None and room.isconnected():
                inbound = rtc_stats.inbound_audio(rtc_stats.reports(await room.get_rtc_stats()))
            report({"type": "raw_stats", "seq": seq, "frames_in": frames, "frames_out": counts["frames_out"],
                    "loud_in": counts["loud_in"], "max_gap_ms": round(counts["max_gap"] * 1000, 1),
                    "capture_wait_max_ms": round(counts["capture_wait_max"] * 1000, 1),
                    "sdk_queued_ms": round(source.queued_duration * 1000, 1), "inbound": inbound})
            counts["max_gap"] = counts["capture_wait_max"] = 0.0

    def reporter_ended(t: asyncio.Task) -> None:
        if not t.cancelled() and t.exception() is not None:
            logger.error("raw loopback: the raw_stats reporter failed: %r", t.exception())

    reporter_task = asyncio.ensure_future(reporter()) if report else None
    if reporter_task:
        reporter_task.add_done_callback(reporter_ended)
    try:
        async for event in stream:
            frame = event.frame
            now = time.perf_counter()
            counts["max_gap"] = max(counts["max_gap"], now - last)
            max_gap, last = max(max_gap, now - last), now
            if now >= report_at:   # every 2 s: how much audio waits on the agent's track (= added latency)
                logger.info("raw loopback: %d frames, agent track queue %.0f ms, longest gap between mic frames "
                            "%.0f ms", frames, source.queued_duration * 1000, max_gap * 1000)
                report_at, max_gap = now + 2.0, 0.0
            if frames == 0:
                logger.info("raw loopback: first mic frame %d Hz, %d ch, %d samples (%.1f ms) -> agent track %d Hz",
                            frame.sample_rate, frame.num_channels, frame.samples_per_channel,
                            frame.samples_per_channel * 1000 / frame.sample_rate, source.sample_rate)
                if frame.sample_rate != source.sample_rate or frame.num_channels != 1:
                    raise RuntimeError(f"raw loopback: mic frame {frame.sample_rate} Hz / {frame.num_channels} ch "
                                       f"does not match the agent track {source.sample_rate} Hz / 1 ch")
            frames += 1
            stats.audio_s += frame.samples_per_channel / frame.sample_rate
            level = frame_dbfs(frame)
            if level > -50.0:
                counts["loud_in"] += 1
            if frames % 10 == 0 and level > activity_dbfs:   # no VAD in raw mode: the idle timer
                activity()
            t0 = time.perf_counter()
            await source.capture_frame(frame)
            counts["capture_wait_max"] = max(counts["capture_wait_max"], time.perf_counter() - t0)
            counts["frames_out"] += 1
    except asyncio.CancelledError:
        raise
    except Exception:
        logger.exception("raw loopback failed after %d frames", frames)
        raise
    finally:
        if reporter_task:
            reporter_task.cancel()
        logger.info("raw loopback: mic track ended after %d frames (%.1f s), %d pushed to the agent track",
                    frames, stats.audio_s, counts["frames_out"])
        await stream.aclose()


class EchoTimings:
    """E2: per utterance, measured from the END OF SPEECH. One plain log line each, and the same numbers to the page as
    {"type": "echo_timing", ...} on the "reply" topic:
        utt-003  speech 1.42s | stt 610ms | tts_first 480ms | first_frame 1190ms | gaps 0 | mode=transcript | chars=34
    first_frame = end of speech (for "Speak test line": the page message's arrival) -> the first audio frame pushed to
    the LiveKit track. stt / tts_first are the provider calls' own times (Sarvam STT; time to the first TTS chunk)."""

    def __init__(self, mode: str, publish):
        self.mode, self.publish = mode, publish
        self.open: Dict[str, Dict] = {}
        self.tasks: set = set()

    @staticmethod
    def _blank(rid: str) -> Dict:
        return {"id": rid, "speech_s": None, "stt_ms": None, "chars": 0}

    def start(self, rid: str, speech_s: Optional[float]) -> None:
        self.open[rid] = {**self._blank(rid), "speech_s": round(speech_s, 2) if speech_s is not None else None}

    def add(self, rid: str, **fields) -> None:
        self.open.setdefault(rid, self._blank(rid)).update(fields)

    def item_done(self, rid: str, info: Dict) -> None:
        """Speaker.on_item_done: the reply's audio finished, was cut, or failed."""
        if "ack" in info or "line" in info:
            return
        failed = bool(info.get("tts_error")) and info.get("first_frame_ms") is None
        self.finish(rid, tts_first_ms=info.get("tts_first_ms"), tts_total_ms=info.get("tts_total_ms"),
                    first_frame_ms=info.get("first_frame_ms"), gaps=info.get("gaps"), tts_error=info.get("tts_error"),
                    outcome="interrupted" if info.get("interrupted") else ("tts_failed" if failed else "spoken"))

    def line(self, entry: Dict) -> str:
        def ms(key: str) -> str:
            return f"{entry[key]}ms" if entry.get(key) is not None else "-"
        speech = f"{entry['speech_s']:.2f}s" if entry.get("speech_s") is not None else "-"
        gaps = entry.get("gaps")
        text = (f"{entry['id']}  speech {speech} | stt {ms('stt_ms')} | tts_first {ms('tts_first_ms')} | "
                f"first_frame {ms('first_frame_ms')} | gaps {gaps if gaps is not None else '-'} | "
                f"mode={self.mode} | chars={entry.get('chars') or 0}")
        if entry.get("outcome") not in (None, "spoken"):
            text += f" | {entry['outcome']}" + (f" ({entry['tts_error']})" if entry.get("tts_error") else "")
        return text

    def finish(self, rid: str, **fields) -> None:
        entry = self.open.pop(rid, self._blank(rid))
        entry.update(fields)
        entry["mode"] = self.mode
        ok = entry.get("outcome") in (None, "spoken")
        (logger.info if ok else logger.warning)("echo_timing %s", self.line(entry))
        task = asyncio.create_task(self._send({"type": "echo_timing", **entry}, rid))
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)

    async def _send(self, message: Dict, rid: str) -> None:
        try:
            await self.publish(REPLY_TOPIC, json.dumps(message, ensure_ascii=False))
        except Exception as err:   # e.g. the room already closed
            logger.warning("%s echo_timing not sent (%s)", rid, type(err).__name__)


async def run(ctx: JobContext, mode: str, a) -> None:
    """One echo session. `a` is the agent module (its classes and settings)."""
    room_name = ctx.room.name
    raw = mode == "raw"
    stats = a.SessionStats()
    saver = a.UtteranceSaver(a.RECORDINGS / room_name if a.DEBUG_WAV and not raw else None)
    started: set = set()
    tasks: set = set()
    stt_tasks: set = set()
    try:
        meta = json.loads(ctx.job.metadata or "{}")
    except ValueError:
        meta = {}
    user_id = meta.get("user_id")
    logger.info("session %s: user %s | %s", room_name, "set" if user_id else "MISSING", a.echo_disabled_line(mode))
    if raw:
        logger.warning("ECHO MODE raw: HEADPHONES REQUIRED. Your own voice comes straight back; on a laptop speaker it "
                       "feeds back into the mic and howls.")

    async def publish(topic: str, message: str) -> None:
        await ctx.room.local_participant.publish_data(message, reliable=True, topic=topic)

    def spawn(coro) -> asyncio.Task:
        task = asyncio.create_task(coro)
        tasks.add(task)
        task.add_done_callback(tasks.discard)
        return task

    def send_state(state: str, rid: Optional[str] = None) -> None:
        """The test page's VAD / pipeline state."""
        spawn(publish(REPLY_TOPIC, json.dumps({"type": "vad", "state": state, **({"id": rid} if rid else {})})))

    sample_rate = a.RAW_SAMPLE_RATE if raw else a.tts_live.sample_rate()
    source = rtc.AudioSource(sample_rate, 1)
    turnlog = a.TurnLog()
    timings = EchoTimings(mode, publish)
    session_started = time.perf_counter()
    ending: Dict[str, Optional[str]] = {"reason": None}
    speaker = None
    if not raw:
        def no_rest_fallback(_text: str, _language: Optional[str]):
            """SpeechStream's REST fallback is off in echo mode: a streaming failure is reported as itself."""
            return a.tts_live.Speech(None, sample_rate, 0, "rest_fallback_off_in_echo_mode")

        def on_item_done(rid: str, info: Dict) -> None:
            turnlog.item_done(rid, info)
            timings.item_done(rid, info)

        speaker = a.Speaker(source, publish, stats, guard=a.SPEAK_GUARD, on_item_done=on_item_done,
                            open_stream=lambda text, lang, http: a.tts_live.SpeechStream(text, lang, http,
                                                                                         rest=no_rest_fallback))
        logger.info("tts: %s, agent track %d Hz", "HTTP stream" if speaker.streaming else "REST", sample_rate)
    else:
        logger.info("raw loopback: mic read at %d Hz, agent track %d Hz (they must match)", a.RAW_SAMPLE_RATE,
                    sample_rate)

    async def end_session(reason: str) -> None:
        if ending["reason"]:
            return
        ending["reason"] = reason
        logger.info("session %s: ending (%s)", room_name, reason)
        try:
            await publish(a.CONTROL_TOPIC, json.dumps({"type": "session_end", "reason": reason}))
        except Exception as err:
            logger.warning("session %s: session_end not sent (%s)", room_name, type(err).__name__)
        if speaker is not None:
            await speaker.close()
        await asyncio.sleep(0.5)
        try:
            await ctx.delete_room()
        except Exception as err:
            logger.warning("session %s: room not deleted (%s)", room_name, type(err).__name__)
        ctx.shutdown(reason=reason)

    budget = a.SttBudget(a.STT_PER_MIN, on_exceeded=lambda: spawn(end_session("stt_limit")))
    # Failure lines are off (the line function plays nothing); STT failing STT_DOWN_AFTER times in a row still ends it.
    health = a.Health(lambda _rid, _name, _lang: False, lambda reason: spawn(end_session(reason)))
    limits = a.SessionLimits(busy=lambda: stats.speaking or bool(stt_tasks)
                             or (speaker is not None and speaker.busy()))
    data_rate = a.DataRate()
    test_lines = {"n": 0}

    def speak(rid: str, text: str, language: Optional[str], ended: float) -> None:
        """Echo reply: tell the page what will be said (echo_reply: nothing to act on), then say it."""
        timings.add(rid, chars=len(text))
        spawn(publish(REPLY_TOPIC, json.dumps({"type": "echo_reply", "id": rid, "mode": mode, "text": text},
                                              ensure_ascii=False)))
        speaker.say(rid, text, language, ended)

    async def echo_transcribe(uid: str, pcm: bytes, ended: float) -> None:
        """transcript mode: Sarvam STT -> the transcript message (as a normal session's) -> say exactly that."""
        send_state("transcribing", uid)
        results = await a.transcribe_both(pcm)   # Sarvam only: echo mode forces STT_COMPARE=0
        describe = a.describe if a.LOG_TRANSCRIPTS else a.describe_counts
        logger.info("%s %s", uid, " | ".join(describe(name, r) for name, r in results.items()))
        sarvam = results.get("sarvam") or {}
        stats.stt_calls += 1
        stats.stt_audio_s += len(pcm) / 2 / a.SAMPLE_RATE
        if sarvam.get("error"):
            stats.stt_errors["sarvam"] = stats.stt_errors.get("sarvam", 0) + 1
        else:
            stats.stt_seconds.setdefault("sarvam", []).append(sarvam.get("seconds") or 0.0)
        stt_ms = int((sarvam.get("seconds") or 0) * 1000)
        turnlog.add(uid, pieces=1, audio_ms=len(pcm) * 1000 // (2 * a.SAMPLE_RATE), stt_ms=stt_ms,
                    **({"stt_error": str(sarvam["error"])[:60]} if sarvam.get("error") else {}))
        timings.add(uid, stt_ms=stt_ms)
        health.stt(uid, not sarvam.get("error"), sarvam.get("language"))
        await publish(a.TRANSCRIPT_TOPIC, json.dumps({"type": "transcript", "id": uid, "results": results},
                                                     ensure_ascii=False))
        stats.sent_after_s.append(time.perf_counter() - ended)
        await asyncio.to_thread(saver.save_text, uid, results)
        text = "" if sarvam.get("error") or sarvam.get("echo") else (sarvam.get("text") or "").strip()
        if not text:
            error = str(sarvam.get("error") or "")[:60] or None
            logger.warning("%s nothing to echo (%s)", uid, f"stt error {error}" if error else "empty transcript")
            turnlog.done(uid, outcome="skipped", reason="stt_error" if error else "empty_transcript")
            timings.finish(uid, outcome="stt_error" if error else "empty_transcript", tts_error=error)
            send_state("idle", uid)
            return
        speak(uid, text, sarvam.get("language") or None, ended)

    def on_utterance(uid: str, pcm: bytes, rate: int, ended: float, _continues: bool) -> None:
        timings.start(uid, len(pcm) / 2 / rate)
        if mode == "fixed":   # no STT: the fixed line, every time
            speak(uid, a.ECHO_FIXED_TEXT, "hi-IN", ended)
            return
        if not budget.take("utterance"):   # over the STT cap: the session is ending
            timings.finish(uid, outcome="stt_cap")
            return
        task = asyncio.create_task(echo_transcribe(uid, pcm, ended))
        stt_tasks.add(task)

        def done(t: asyncio.Task) -> None:
            stt_tasks.discard(t)
            if not t.cancelled() and t.exception() is not None:   # loud: the real error, with its traceback
                logger.error("%s echo transcript failed", uid, exc_info=t.exception())
                timings.finish(uid, outcome="error", tts_error=type(t.exception()).__name__)
        task.add_done_callback(done)

    def speak_test_line() -> None:
        """The test page's "Speak test line": the output path alone, timed from this message's arrival."""
        if speaker is None:
            logger.warning("speak test line: raw mode has no TTS")
            spawn(publish(REPLY_TOPIC, json.dumps({"type": "error", "stage": "echo", "code": "raw_mode_has_no_tts",
                                                   "message": "Raw mode has no TTS: use fixed or transcript."})))
            return
        test_lines["n"] += 1
        rid = f"test-{test_lines['n']:03d}"
        timings.start(rid, None)
        speak(rid, a.ECHO_FIXED_TEXT, "hi-IN", time.perf_counter())

    def on_data(packet: rtc.DataPacket) -> None:
        msg = a.accept_page_packet(packet, user_id, data_rate)
        if msg is None or msg["type"] == "voice_context":   # the page's context: nothing uses it in echo mode
            return
        limits.touch()
        if msg["type"] == "echo_speak_test":
            speak_test_line()
        else:
            logger.info("control %s ignored (echo mode: no brain)", msg["type"])

    def start_track(track: rtc.Track) -> None:
        if track.kind != rtc.TrackKind.KIND_AUDIO or track.sid in started:
            return
        started.add(track.sid)
        if raw:
            logger.info("raw loopback: listening to a mic track")
            spawn(raw_loopback(track, source, stats, limits.touch, a.RAW_ACTIVITY_DBFS,
                               report=lambda m: spawn(publish("voice_control", json.dumps(m))), room=ctx.room))
            return
        logger.info("echo %s: listening to a mic track (speak guard %s)", mode, "on" if a.SPEAK_GUARD else "off")
        spawn(a.run_vad(a.mic_frames(track), ctx.proc.userdata["vad"], stats, saver, on_utterance,
                        ignore=speaker.guarded, activity=limits.touch, on_vad=send_state))

    grace = a.LeaveGrace(lambda: len(ctx.room.remote_participants), lambda why: ctx.shutdown(reason=why))

    async def watch_limits() -> None:
        while not ending["reason"]:
            await asyncio.sleep(1.0)
            reason = limits.check()
            if reason:
                await end_session(reason)

    async def send_alive(message: str) -> None:
        await publish(a.CONTROL_TOPIC, message)

    async def log_summary() -> None:
        grace.cancel()
        ending["reason"] = ending["reason"] or "user left"
        if speaker is not None:
            await speaker.close()
        if stt_tasks:
            await asyncio.wait(set(stt_tasks), timeout=7)
        await source.aclose()
        logger.info("session %s (echo %s): %s", room_name, mode, stats.summary())
        if not raw:
            logger.info("session %s stt: %s", room_name, stats.stt_summary())
            logger.info("session %s chain: %s", room_name, stats.chain_summary())
        turnlog.flush()
        logger.info("voice_session %s", json.dumps({**a.session_record(
            stats, minutes=(time.perf_counter() - session_started) / 60, end_reason=ending["reason"],
            turns=turnlog.count, health=health.counts(), budget=budget, reconnect_waits=grace.waits),
            "echo_mode": mode}, separators=(",", ":"), sort_keys=True))

    ctx.add_shutdown_callback(log_summary)
    if speaker is not None:
        spawn(speaker.warm())   # opens the Sarvam TTS connection (a keyless GET: nothing billed); never the backend
    ctx.room.on("track_subscribed", lambda track, _pub, _p: start_track(track))
    ctx.room.on("participant_disconnected", lambda p: grace.left(getattr(p, "disconnect_reason", None)))
    ctx.room.on("participant_connected", lambda _p: grace.joined())
    ctx.room.on("data_received", on_data)
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    logger.info("joined room %s (echo %s)", room_name, mode)
    options = rtc.TrackPublishOptions()
    options.source = rtc.TrackSource.SOURCE_MICROPHONE
    await ctx.room.local_participant.publish_track(
        rtc.LocalAudioTrack.create_audio_track(a.AGENT_TRACK_NAME, source), options)
    guard_on = bool(a.SPEAK_GUARD and not raw)
    logger.info("agent audio track published (%d Hz, speak guard %s)", source.sample_rate, "on" if guard_on else "off")
    await publish(a.CONTROL_TOPIC, json.dumps({"type": "agent_mode", "echo": mode, "sample_rate": source.sample_rate,
                                               "speak_guard": guard_on, "fixed_text": a.ECHO_FIXED_TEXT},
                                              ensure_ascii=False))
    limits.touch()
    spawn(watch_limits())
    spawn(a.heartbeat(send_alive, lambda: not ending["reason"], extra={"echo": mode}))
    logger.info("session limits: idle %.0f s, max %.0f s", a.IDLE_TIMEOUT_S, a.MAX_SESSION_S)
    for participant in ctx.room.remote_participants.values():
        for pub in participant.track_publications.values():
            if pub.track is not None:
                start_track(pub.track)
