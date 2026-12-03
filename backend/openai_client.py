"""
Minimal OpenAI chat-completions client (REST API).

Used by ai_provider.OpenAIProvider, cost_guard.OpenAIClassifier, tour_guide_service and voice/agent.py.
Settings (backend/.env):
  OPENAI_API_KEY           required
  OPENAI_MODEL             default "gpt-4.1-mini"
  OPENAI_REASONING_EFFORT  optional override for every call (none|minimal|low|medium|high|xhigh|max);
                           unset = each caller's own value, which is "low"

reasoning_effort is sent only to models that take it, decided up front from the model name
(supports_reasoning_effort: o-series, gpt-5*, gpt-oss*; never gpt-4*), so no first request is wasted.
OPENAI_REASONING_EFFORT changes the value, never which models get it. Safety net: a model that still rejects it
(HTTP 400 naming reasoning_effort) is retried once without it, then remembered for this process.

The same code also talks to Groq's OpenAI-compatible endpoint (itinerary fallback only): pass url=GROQ_CHAT_URL,
api_key=groq_api_key(), model=groq_model().

Keep-alive: non-streamed calls (chat, chat_tools; so the voice brain and the cost guard) share one HTTP session per
process, so only the first call pays the TCP + TLS handshake (~0.35 s from India). If the server closed an idle
pooled connection, the call is retried once on a new connection; never after a timeout. Streamed calls
(chat_stream) still open their own connection.
"""
import http.cookiejar
import json as _json
import logging
import os
import threading
import time
from typing import Any, Dict, Iterator, List, Optional, Set

import requests
from requests.adapters import HTTPAdapter
from urllib3.exceptions import ProtocolError

logger = logging.getLogger("voyageai.openai")

OPENAI_CHAT_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_OPENAI_MODEL = "gpt-4.1-mini"
GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
# llama-3.3-70b-versatile is no longer in Groq's model list (checked 24 Nov 2026); gpt-oss-120b is, with JSON mode.
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"

# Model families that take reasoning_effort. Anything else (gpt-4*, gpt-3.5*, llama, ...) never gets it.
_EFFORT_PREFIXES = ("o1", "o3", "o4", "gpt-5", "gpt-oss", "openai/gpt-oss")


def supports_reasoning_effort(model: str) -> bool:
    m = (model or "").strip().lower()
    return m.startswith(_EFFORT_PREFIXES)


def groq_model() -> str:
    return (os.getenv("GROQ_MODEL") or DEFAULT_GROQ_MODEL).strip()


def groq_api_key() -> str:
    return (os.getenv("GROQ_API_KEY") or "").strip()

# Models that rejected reasoning_effort. Per process; the skip is logged once per model.
_NO_REASONING_EFFORT: Set[str] = set()


class LLMError(RuntimeError):
    """OpenAI call failed (missing key, HTTP error, empty or cut-off answer).

    Safe facts for error logs (voice debug store, logs/voice_errors.md, the reply's error_detail); never the
    request or OpenAI's response text, which can quote the user:
      status       HTTP status, or None (no answer: timeout, connection error, no key)
      code         OpenAI's error "code" field (e.g. rate_limit_exceeded, invalid_api_key), or a fixed reason
                   name of ours (e.g. no_api_key, Timeout, malformed_tool_args)
      model        the model asked
      retry_after  the Retry-After header of a 429 (digits only), or None
    """

    def __init__(self, message: str = "", *, status: Optional[int] = None, code: Optional[str] = None,
                 model: Optional[str] = None, retry_after: Optional[str] = None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.model = model
        self.retry_after = retry_after


class LLMTransient(LLMError):
    """Worth one retry: a 5xx, a timeout, or a malformed tool call."""


class LLMRateLimited(LLMError):
    """OpenAI returned 429: the account's rate limit was hit."""


def llm_model() -> str:
    return (os.getenv("OPENAI_MODEL") or DEFAULT_OPENAI_MODEL).strip()


def _api_key() -> str:
    key = (os.getenv("OPENAI_API_KEY") or "").strip()
    if not key:
        raise LLMError("OPENAI_API_KEY is not set", code="no_api_key", model=llm_model())
    return key


def _safe_code(raw: Any) -> Optional[str]:
    code = "".join(ch for ch in str(raw or "") if ch.isalnum() or ch in "_-.")[:40]
    return code or None


def _retry_after(res) -> Optional[str]:
    try:
        raw = res.headers.get("retry-after")
    except Exception:
        return None
    if not isinstance(raw, str):
        return None
    raw = "".join(ch for ch in raw if ch.isdigit() or ch == ".")[:10]
    return raw or None


def _effort(requested: Optional[str]) -> Optional[str]:
    override = (os.getenv("OPENAI_REASONING_EFFORT") or "").strip().lower()
    return override or requested


def _error_fields(res) -> Dict[str, str]:
    """The provider's error code and param only; never the message, which can quote the user."""
    try:
        err = res.json().get("error")
        if isinstance(err, dict):
            # "effort" is a yes/no match on the message (some models answer code=null, param=null, "Unrecognized
            # request argument supplied: reasoning_effort"). The message text itself is never returned or logged.
            return {"code": str(err.get("code") or "")[:40], "param": str(err.get("param") or "")[:40],
                    "effort": "reasoning_effort" in str(err.get("message") or "")}
    except Exception:
        return {"code": "non_json_body", "param": "", "effort": False}
    return {"code": "", "param": "", "effort": False}


_session_lock = threading.Lock()
_session_obj: Optional[requests.Session] = None


def _session() -> requests.Session:
    """The process-wide keep-alive session (created on first use). Cookies are refused, so no state is kept
    between calls: the same requests as before, only the connection is reused."""
    global _session_obj
    with _session_lock:
        if _session_obj is None:
            s = requests.Session()
            s.cookies.set_policy(http.cookiejar.DefaultCookiePolicy(allowed_domains=[]))
            s.mount("https://", HTTPAdapter(pool_connections=4, pool_maxsize=10))
            _session_obj = s
        return _session_obj


OPENAI_MODELS_URL = "https://api.openai.com/v1/models"


def warm(timeout: float = 5.0) -> Optional[int]:
    """Opens this process's keep-alive connection to OpenAI before a voice session's first turn: GET /v1/models,
    which lists models and bills nothing (no tokens). Returns the HTTP status, or None (no key / failed). Never raises."""
    api_key = (os.getenv("OPENAI_API_KEY") or "").strip()
    if not api_key:
        return None
    try:
        res = _session().get(OPENAI_MODELS_URL, headers={"Authorization": f"Bearer {api_key}"}, timeout=timeout)
        res.close()
        return res.status_code
    except requests.RequestException:
        return None


def _dropped_idle_connection(exc: requests.RequestException) -> bool:
    """The server closed a pooled keep-alive connection ("Connection aborted": RemoteDisconnected / reset).
    Not a timeout, DNS failure or refused connection (those are not retried)."""
    return (isinstance(exc, requests.ConnectionError) and not isinstance(exc, requests.Timeout)
            and bool(exc.args) and isinstance(exc.args[0], ProtocolError))


def _send(url: str, headers: Dict[str, str], payload: Dict[str, Any], timeout: Any, stream: bool):
    if stream:
        return requests.post(url, headers=headers, json=payload, timeout=timeout, stream=True)
    if requests.post is not requests.api.post:
        # A test replaced requests.post: call it, as before the keep-alive session existed.
        return requests.post(url, headers=headers, json=payload, timeout=timeout)
    try:
        return _session().post(url, headers=headers, json=payload, timeout=timeout)
    except requests.RequestException as exc:
        if not _dropped_idle_connection(exc):
            raise
        logger.info("[OPENAI] keep-alive connection was closed by the server; retrying once on a new connection")
        return requests.post(url, headers=headers, json=payload, timeout=timeout)


def _post(body: Dict[str, Any], timeout: Any, effort: Optional[str], *, request_error=LLMError, stream: bool = False,
          url: str = OPENAI_CHAT_URL, api_key: Optional[str] = None):
    """POST one chat request. Adds reasoning_effort only for models that take it (and retries once without it if
    the model rejects it anyway). stream=True asks requests not to read the body yet (used by chat_stream).
    url / api_key: another OpenAI-compatible endpoint (Groq); default OpenAI with OPENAI_API_KEY."""
    api_key = api_key or _api_key()
    model = body["model"]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    send_effort = effort if (effort and supports_reasoning_effort(model) and model not in _NO_REASONING_EFFORT) else None
    for _attempt in range(2):
        payload = dict(body)
        if send_effort:
            payload["reasoning_effort"] = send_effort
        try:
            res = _send(url, headers, payload, timeout, stream)
        except requests.RequestException as exc:
            raise request_error(f"OpenAI request failed: {type(exc).__name__}", code=type(exc).__name__,
                                model=model) from exc

        if res.status_code == 400 and send_effort:
            fields = _error_fields(res)
            if fields["code"] == "unsupported_parameter" or fields["param"] == "reasoning_effort" or fields["effort"]:
                _NO_REASONING_EFFORT.add(model)
                logger.warning("[OPENAI] %s does not accept reasoning_effort; sending without it from now on", model)
                send_effort = None
                continue
        return res
    return res  # pragma: no cover (the loop always returns)


def _raise_for_status(res, *, transient_5xx: bool, model: Optional[str] = None) -> None:
    if res.status_code == 200:
        return
    fields = _error_fields(res)
    code = _safe_code(fields["code"])
    model = model or llm_model()
    if res.status_code == 429:
        raise LLMRateLimited("OpenAI rate limit reached", status=429, code=code, model=model,
                             retry_after=_retry_after(res))
    msg = f"OpenAI HTTP {res.status_code} {fields['code']}".strip()
    if transient_5xx and res.status_code >= 500:
        raise LLMTransient(msg, status=res.status_code, code=code, model=model)
    raise LLMError(msg, status=res.status_code, code=code, model=model)


def chat(
    messages: List[Dict[str, str]],
    *,
    temperature: float = 0.2,
    timeout: float = 30,
    response_format: Optional[Dict[str, Any]] = None,
    max_completion_tokens: Optional[int] = None,
    reasoning_effort: Optional[str] = "low",
    model: Optional[str] = None,
    url: str = OPENAI_CHAT_URL,
    api_key: Optional[str] = None,
) -> str:
    """Returns the assistant message text. Raises LLMError / LLMRateLimited.
    timeout: seconds, or a (connect, read) tuple. model/url/api_key: another OpenAI-compatible endpoint (Groq)."""
    model = model or llm_model()
    body: Dict[str, Any] = {"model": model, "messages": messages, "temperature": temperature}
    if response_format:
        body["response_format"] = response_format
    if max_completion_tokens:
        body["max_completion_tokens"] = max_completion_tokens

    res = _post(body, timeout, _effort(reasoning_effort), url=url, api_key=api_key)
    _raise_for_status(res, transient_5xx=False, model=model)

    try:
        choice = res.json()["choices"][0]
        content = (choice.get("message") or {}).get("content") or ""
    except (ValueError, KeyError, IndexError) as exc:
        raise LLMError("OpenAI returned an unexpected response", status=200, code="unexpected_response",
                       model=model) from exc
    if choice.get("finish_reason") not in (None, "stop"):
        reason = _safe_code(choice.get("finish_reason")) or "unknown"
        raise LLMError(f"OpenAI answer incomplete ({reason})", status=200, code=f"incomplete_{reason}", model=model)
    if not content.strip():
        raise LLMError("OpenAI returned an empty answer", status=200, code="empty_answer", model=model)
    return content.strip()


def chat_stream(
    messages: List[Dict[str, str]],
    *,
    temperature: float = 0.4,
    first_token_timeout: float = 8,
    total_timeout: float = 20,
    max_completion_tokens: Optional[int] = None,
    reasoning_effort: Optional[str] = "low",
) -> Iterator[str]:
    """
    Streamed chat (Server-Sent Events from OpenAI). Yields the answer's text pieces as they arrive.
    first_token_timeout is the longest wait for any bytes (connect, the first piece, and every gap after it);
    total_timeout bounds the whole answer. Raises LLMError / LLMRateLimited / LLMTransient, before or between
    pieces; an answer cut off (finish_reason other than stop) raises LLMError code incomplete_<reason>.
    Closing the generator early closes the HTTP response.
    """
    started = time.monotonic()
    body: Dict[str, Any] = {"model": llm_model(), "messages": messages, "temperature": temperature, "stream": True}
    if max_completion_tokens:
        body["max_completion_tokens"] = max_completion_tokens
    res = _post(body, (min(5.0, first_token_timeout), first_token_timeout), _effort(reasoning_effort),
                request_error=LLMTransient, stream=True)
    try:
        _raise_for_status(res, transient_5xx=True)
        finish = None
        got_text = False
        try:
            for line in res.iter_lines(decode_unicode=False):
                if time.monotonic() - started > total_timeout:
                    raise LLMTransient("OpenAI answer took too long", status=200, code="total_timeout",
                                       model=llm_model())
                if not line or not line.startswith(b"data:"):
                    continue
                data = line[5:].strip()
                if data == b"[DONE]":
                    break
                try:
                    choice = (_json.loads(data.decode("utf-8")).get("choices") or [{}])[0]
                except (ValueError, UnicodeDecodeError, AttributeError, IndexError):
                    continue
                piece = (choice.get("delta") or {}).get("content")
                if isinstance(piece, str) and piece:
                    got_text = True
                    yield piece
                if choice.get("finish_reason"):
                    finish = choice.get("finish_reason")
        except requests.RequestException as exc:
            raise LLMTransient(f"OpenAI stream failed: {type(exc).__name__}", code=type(exc).__name__,
                               model=llm_model()) from exc
        if finish not in (None, "stop"):
            reason = _safe_code(finish) or "unknown"
            raise LLMError(f"OpenAI answer incomplete ({reason})", status=200, code=f"incomplete_{reason}",
                           model=llm_model())
        if not got_text:
            raise LLMError("OpenAI returned an empty answer", status=200, code="empty_answer", model=llm_model())
    finally:
        res.close()


def chat_tools(
    messages: List[Dict[str, Any]],
    tools: List[Dict[str, Any]],
    *,
    tool_choice: Any = "auto",
    temperature: float = 0.2,
    timeout: float = 8,
    reasoning_effort: Optional[str] = "low",
) -> Dict[str, Any]:
    """
    One chat call with function calling ("tools").
    Returns {"content": str | None, "tool_calls": [{"name": str, "arguments": dict}]}.
    Raises LLMError / LLMTransient / LLMRateLimited; a tool call with bad JSON arguments is LLMTransient.
    Error messages carry the status only, never the request or response text (voice: no words in logs).
    """
    body: Dict[str, Any] = {
        "model": llm_model(),
        "messages": messages,
        "tools": tools,
        "tool_choice": tool_choice,
        "temperature": temperature,
    }
    res = _post(body, timeout, _effort(reasoning_effort), request_error=LLMTransient)
    _raise_for_status(res, transient_5xx=True)

    try:
        choice = res.json()["choices"][0]
        message = choice.get("message") or {}
    except (ValueError, KeyError, IndexError) as exc:
        raise LLMError("OpenAI returned an unexpected response", status=200, code="unexpected_response",
                       model=llm_model()) from exc
    if choice.get("finish_reason") not in (None, "stop", "tool_calls"):
        reason = _safe_code(choice.get("finish_reason")) or "unknown"
        raise LLMError(f"OpenAI answer incomplete ({reason})", status=200, code=f"incomplete_{reason}", model=llm_model())

    calls = []
    for call in message.get("tool_calls") or []:
        fn = call.get("function") or {}
        raw_args = fn.get("arguments") or "{}"
        try:
            args = _json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
        except (ValueError, TypeError) as exc:
            raise LLMTransient("OpenAI tool call had malformed arguments", status=200, code="malformed_tool_args",
                               model=llm_model()) from exc
        if not isinstance(args, dict):
            raise LLMError("OpenAI tool call arguments were not an object", status=200, code="tool_args_not_object",
                           model=llm_model())
        calls.append({"name": fn.get("name") or "", "arguments": args})

    content = message.get("content")
    content = content.strip() if isinstance(content, str) and content.strip() else None
    if not calls and not content:
        raise LLMError("OpenAI returned neither text nor a tool call", status=200, code="empty_answer", model=llm_model())
    return {"content": content, "tool_calls": calls}


def chat_json(prompt: str, *, temperature: float = 0.2, timeout: Any = 30,
              reasoning_effort: Optional[str] = "low", model: Optional[str] = None,
              url: str = OPENAI_CHAT_URL, api_key: Optional[str] = None,
              max_completion_tokens: Optional[int] = None) -> str:
    """One user prompt in, a JSON string out (JSON mode). model/url/api_key: see chat()."""
    return chat(
        [{"role": "user", "content": prompt}],
        temperature=temperature,
        timeout=timeout,
        response_format={"type": "json_object"},
        max_completion_tokens=max_completion_tokens,
        reasoning_effort=reasoning_effort,
        model=model,
        url=url,
        api_key=api_key,
    )
