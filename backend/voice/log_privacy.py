"""Step 9 item 6: tracebacks in the "voice" log keep their frames (file, line, code) but never the exception's
message, which can quote what the user said (a KeyError on a word, a ValueError with the input, a provider error
echoing the prompt). "RuntimeError: <user's words>" becomes "RuntimeError: (message hidden)".

Installed once on the "voice" logger (every voice module logs through it: /ws/voice and LiveKit alike). Only what
is written to the log changes; nothing the user sees or the code does.
"""
import logging
import traceback

HIDDEN = "(message hidden)"
_MARK = "_voice_no_exception_text"


def _hide(exc_info) -> str:
    lines = []
    for chunk in traceback.format_exception(*exc_info):
        for line in chunk.rstrip("\n").split("\n"):
            # Frames ("  File ...", "    code") are indented; "Traceback (...)" and the chain notes are fixed text.
            # Anything else at column 0 is "Type: message" (or a message continuing on its own line).
            fixed = (line.startswith((" ", "Traceback (most recent call last)")) or not line
                     or line.startswith(("During handling of the above exception",
                                         "The above exception was the direct cause")))
            if fixed:
                lines.append(line)
            else:
                head = line.split(":", 1)[0]
                looks_like_type = head.replace(".", "").replace("_", "").isalnum() and " " not in head
                if looks_like_type and ":" in line:
                    lines.append(f"{head}: {HIDDEN}")
                elif looks_like_type:
                    lines.append(head)
                # else: a continuation line of a multi-line message: dropped
    return "\n".join(lines)


class NoExceptionText(logging.Filter):
    """Sets a record's exc_text to the traceback minus exception messages. logging.Formatter prints exc_text as is
    when it is already set (it formats exc_info only when exc_text is empty), so exc_info stays on the record
    (handlers that check for it keep working) but its message is never written."""

    def filter(self, record: logging.LogRecord) -> bool:
        if record.exc_info and record.exc_info[0] is not None:
            try:
                record.exc_text = _hide(record.exc_info)
            except Exception:
                record.exc_text = f"{record.exc_info[0].__name__}: {HIDDEN}"
        return True


def install(logger_name: str = "voice") -> None:
    """Idempotent."""
    lg = logging.getLogger(logger_name)
    if not getattr(lg, _MARK, False):
        lg.addFilter(NoExceptionText())
        setattr(lg, _MARK, True)
