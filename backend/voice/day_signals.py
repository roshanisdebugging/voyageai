"""
Save My Day: what code reads in a sentence without the model. Used only while VOICE_SAVE_MY_DAY is on.

is_replan_signal   "train late hai", "aarti miss nahi karni": the turn belongs to replan_today.
is_weather         weather words: that turn goes to the weather, never here.
relative_minutes   "do ghante baad", "in two hours", "আধ ঘণ্টা পরে" -> minutes from now.
mentions_arrival   the sentence says someone arrives / reaches.

Pure functions, no I/O. Word lists for the beta languages are first drafts (not checked by native speakers).
"""
from __future__ import annotations

import re
import unicodedata
from typing import List, Optional

from voice.text_utils import canon, words as tu_words


def _set(*items: str) -> frozenset:
    return frozenset(canon(w) for w in items)


# ---------------- weather: never ours

_WEATHER = _set(
    "weather", "mausam", "mosam", "baarish", "barish", "rain", "raining", "rainy", "temperature", "forecast", "garmi",
    "thand", "thandi",
    "मौसम", "बारिश", "तापमान", "गर्मी", "ठंड", "ठंडी", "আবহাওয়া", "বৃষ্টি", "তাপমাত্রা", "গরম", "ঠান্ডা",
    "વરસાદ", "હવામાન", "તાપમાન", "ಮಳೆ", "ಹವಾಮಾನ", "ತಾಪಮಾನ", "மழை", "வானிலை", "வெப்பநிலை", "వర్షం", "వాతావరణం",
    "ఉష్ణోగ్రత", "മഴ", "കാലാവസ്ഥ", "താപനില", "पाऊस", "हवामान", "ਮੀਂਹ", "ਮੌਸਮ", "ਤਾਪਮਾਨ", "ବର୍ଷା", "ପାଗ", "ତାପମାତ୍ରା")


def is_weather(text: str) -> bool:
    return bool(set(tu_words(text)) & _WEATHER)


# ---------------- a delay, or "I must not miss it"

_LATE = _set(
    "late", "delay", "delayed", "deri", "लेट", "देरी", "डिले", "विलंब", "দেরি", "দেরী", "বিলম্ব", "লেট",
    "મોડું", "મોડી", "મોડા", "મોડો", "લેટ", "વિલંબ", "ತಡ", "ತಡವಾಗಿ", "ತಡವಾಗಿದೆ", "ವಿಳಂಬ", "ಲೇಟ್",
    "தாமதம்", "தாமதமாக", "லேட்", "ఆలస్యం", "ఆలస్యంగా", "లేట్", "വൈകി", "വൈകും", "വൈകിയാണ്", "ലേറ്റ്",
    "उशीर", "उशिरा", "ਲੇਟ", "ਦੇਰੀ", "ਦੇਰ", "ଡେରି", "ବିଳମ୍ବ", "ଲେଟ୍")
# "der" / "देर" is also "a while" ("kitni der lagegi"), so it counts only as being late.
_DER = _set("der", "देर")
_AFTER_DER = _set("ho", "hogi", "hogaya", "hui", "hua", "se", "हो", "होगी", "हुई", "हुआ", "से")
_NOT_AFTER_LATE = _set("night", "raat", "tak", "check", "checkout", "रात", "तक", "चेक", "चेकआउट")
_NOT_BEFORE_DER = _set("kitni", "kitna", "kitne", "thodi", "thoda", "kuch", "कितनी", "कितना", "थोड़ी", "कुछ")

_MISS = _set("miss", "chhoot", "chhut", "chootna", "मिस", "छूट", "छूटना", "মিস")
_EVENT = _set(
    "aarti", "arti", "aarati", "pooja", "puja", "darshan", "checkin", "check", "flight", "train", "bus", "ferry", "show",
    "concert", "match", "wedding", "shaadi", "meeting", "event", "ceremony", "booking", "reservation",
    "आरती", "पूजा", "दर्शन", "चेक", "फ्लाइट", "ट्रेन", "बस", "शो", "शादी", "मीटिंग",
    "আরতি", "পূজা", "দর্শন", "চেক", "ফ্লাইট", "ট্রেন", "বাস", "বিয়ে", "মিটিং")
_OTHER_TOOL = _set("swap", "optimize", "optimise", "ऑप्टिमाइज़", "स्वैप")


def _is_late(ws: List[str]) -> bool:
    for i, w in enumerate(ws):
        before, after = ws[i - 1] if i else "", ws[i + 1] if i + 1 < len(ws) else ""
        if w in _LATE and after not in _NOT_AFTER_LATE:
            return True
        if w in _DER and before not in _NOT_BEFORE_DER and after in _AFTER_DER:
            return True
    return False


def is_replan_signal(text: str) -> bool:
    """A delay, or a must-keep event together with "miss". Never a weather question or a swap / optimize request."""
    ws = tu_words(text)
    if not ws or set(ws) & (_WEATHER | _OTHER_TOOL):
        return False
    return _is_late(ws) or bool(set(ws) & _MISS and set(ws) & _EVENT)


# ---------------- "do ghante baad"

_NUMBERS = {canon(w): n for n, ws in (
    (1, ("ek", "one", "an", "a", "एक", "এক")),
    (2, ("do", "two", "दो", "দুই", "দু")),
    (3, ("teen", "tin", "three", "तीन", "তিন")),
    (4, ("char", "chaar", "four", "चार", "চার")),
    (5, ("paanch", "panch", "five", "पांच", "পাঁচ")),
    (6, ("chhe", "chah", "che", "six", "छह", "छे", "ছয়")),
    (7, ("saat", "seven", "सात", "সাত")),
    (8, ("aath", "eight", "आठ", "আট")),
    (9, ("nau", "nine", "नौ", "নয়")),
    (10, ("das", "ten", "दस", "দশ")),
    (15, ("pandrah", "fifteen", "पंद्रह", "পনেরো", "পনের")),
    (20, ("bees", "twenty", "बीस", "কুড়ি", "বিশ")),
    (30, ("tees", "thirty", "तीस", "ত্রিশ", "তিরিশ")),
    (40, ("chalis", "chaalis", "forty", "चालीस", "চল্লিশ")),
    (45, ("paintalis", "paintaalis", "पैंतालीस", "পঁয়তাল্লিশ")),
    (50, ("pachas", "pachaas", "fifty", "पचास", "পঞ্চাশ")),
) for w in ws}
_FRACTIONS = {canon(w): v for v, ws in (
    (0.5, ("aadha", "aadhe", "adha", "adhe", "half", "आधा", "आधे", "আধ", "আধা")),
    (1.5, ("dedh", "derh", "डेढ़", "দেড়")),
    (2.5, ("dhai", "adhai", "ढाई", "আড়াই")),
) for w in ws}
_HOUR = _set("ghanta", "ghante", "ghanton", "ghnta", "ghnte", "hour", "hours", "hr", "hrs", "घंटा", "घंटे", "घण्टा",
             "घण्टे", "ঘণ্টা", "ঘন্টা", "ঘণ্টার", "ঘন্টার")
_MINUTE = _set("minute", "minutes", "min", "mins", "minat", "मिनट", "মিনিট", "মিনিটের")
_LATER = _set("baad", "bad", "mein", "me", "later", "बाद", "में", "পর", "পরে", "মধ্যে")      # after the unit
_LEADING = _set("in", "after")                                                            # before the number
_EARLIER = _set("pehle", "pahle", "ago", "before", "पहले", "আগে")
_TOKEN = re.compile(r"\d+(?:\.\d+)?|[^\W\d_]+", re.UNICODE)


def _tokens(text: str) -> List[str]:
    """Words and numbers, in order. words() drops digits, so numbers are cut out first and the words normalised."""
    out: List[str] = []
    for part in re.split(r"(\d+(?:\.\d+)?)", unicodedata.normalize("NFC", text or "")):
        if _TOKEN.fullmatch(part or "") and part[0].isdigit():
            out.append(part)
        else:
            out.extend(tu_words(part))
    return out


def _value(token: str) -> Optional[float]:
    if token[0].isdigit():
        return float(token)
    return _FRACTIONS.get(token, _NUMBERS.get(token))


def relative_minutes(text: str) -> Optional[int]:
    """Minutes from now for "<number> <hour|minute> ... baad / mein" or "in / after <number> <unit>", else None.
    "2 ghante late" (a delay) and "do ghante pehle" (earlier) are not times from now."""
    toks = _tokens(text)
    total, first, last = 0.0, None, None
    for i, t in enumerate(toks):
        if t not in _HOUR and t not in _MINUTE:
            continue
        j = i - 1
        if j >= 0 and toks[j] in _set("an", "a") and j >= 1 and toks[j - 1] in _FRACTIONS:      # "half an hour"
            j -= 1
        if j < 0 or (value := _value(toks[j])) is None:
            continue
        if j >= 1 and toks[j - 1] in _set("saade", "sadhe", "साढ़े", "সাড়ে"):
            value, j = value + 0.5, j - 1
        total += value * (60 if t in _HOUR else 1)
        first, last = j if first is None else first, i
    if first is None or total <= 0 or set(toks) & _EARLIER:
        return None
    after = toks[last + 1] if last + 1 < len(toks) else ""
    leading = set(toks[max(0, first - 2):first]) & _LEADING
    return int(round(total)) if after in _LATER or leading else None


_ARRIVE = ("pahunch", "pahuch", "pohoch", "reach", "arriv", "पहुंच", "पहुच", "পৌঁছ", "পৌছ")


def mentions_arrival(text: str) -> bool:
    return any(w.startswith(tuple(canon(p) for p in _ARRIVE)) for w in tu_words(text))
