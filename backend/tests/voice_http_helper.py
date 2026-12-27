"""Drives the LiveKit brain routes (/internal/voice/*) on the real app, as the agent does. Used by the voice step tests
that ran over the /ws/voice socket before it was removed. Import before `main` (it sets a fake agent secret)."""
import base64
import itertools
import os

SECRET = "test-secret-not-real"
os.environ["AGENT_INTERNAL_SECRET"] = SECRET
_ids = itertools.count(1)


def _post(client, path, body):
    r = client.post(f"/internal/voice/{path}", headers={"x-agent-secret": SECRET}, json=body)
    assert r.status_code == 200, (path, r.status_code, r.text[:300])
    return r.json()


def turn(client, user_id, conv, text, language="hi-IN", pcm=None, **fields):
    """One turn: the whole answer ({"ok", "reply": {...}, "tts_language", ...} or {"ok": False, "error"})."""
    body = {"user_id": user_id, "conversation_id": conv, "utterance_id": f"utt-{next(_ids):03d}", "text": text,
            "language": language, "audio_ms": 1000, **fields}
    if pcm is not None:
        body.update(debug_audio_b64=base64.b64encode(pcm).decode(), audio_ms=len(pcm) * 1000 // 32000)
    return _post(client, "turn", body)


def reply(client, user_id, conv, text, **fields):
    out = turn(client, user_id, conv, text, **fields)
    assert out.get("ok"), out
    return out["reply"]


def control(client, user_id, conv, kind, pending_id=None, **fields):
    """confirm / cancel -> the confirm_result; draft_done -> None."""
    return _post(client, "control", {"user_id": user_id, "conversation_id": conv, "kind": kind, "pending_id": pending_id,
                                     **fields}).get("result")


def debug_failure(client, user_id, conv, stage, detail, pcm=None, **fields):
    body = {"user_id": user_id, "conversation_id": conv, "utterance_id": f"utt-{next(_ids):03d}", "stage": stage,
            "detail": detail, **fields}
    if pcm is not None:
        body.update(audio_b64=base64.b64encode(pcm).decode(), audio_ms=len(pcm) * 1000 // 32000)
    return _post(client, "debug_failure", body)


def end(client, user_id, conv):
    return _post(client, "end", {"user_id": user_id, "conversation_id": conv})
