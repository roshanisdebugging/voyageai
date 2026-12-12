"""
"I want to go out" with no destination: ask whether they mean a trip or a nearby outing (VOICE_NEARBY_CHOICE).

Everything here is deterministic word logic and a small Redis state; the model is not involved. The flow itself
(asking, the prefilled draft) is in voice/agent.py (_nearby_turn), which uses the trip draft (voice/draft.py).

Trigger (is_go_out_statement): ONLY a short statement of wanting to go out, made entirely of words we know. One
unknown word (a place name, "dikhao", "kya", "explore", a day, a number) means "not sure": nothing fires and the normal
path runs, so "Goa ghoomne jaana hai", "ghoomne ki jagah dikhao", "kahan ghoomne jaana sahi rahega" and "Explore kholo"
are untouched. "bahar" / "ghoom" alone are not a wish ("main bahar hoon"): they also need a wanting / going word.
Hindi / Hinglish / Devanagari / English / Bengali here; the other voice languages add their own words from their packs.

The state "awaiting_trip_or_nearby" (Redis voice:nearby:{user}:{conversation}, 10 minutes) never swallows a message:
only a short answer made of known words is used; anything else clears it and goes the normal way.
"""
from __future__ import annotations

import json
import os
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, Optional, Tuple

from voice.text_utils import canon, words as tu_words

STATE_TTL_SECONDS = 10 * 60
AWAITING_CHOICE = "awaiting_trip_or_nearby"
AWAITING_CITY = "awaiting_city"
MAX_CHOICE_ASKS = 2            # the question, and once more after an answer that was neither
LATE_HOUR = 16                 # after this hour (India time) the outing is for tomorrow
MAX_STATEMENT_WORDS = 16
MAX_ANSWER_WORDS = 8


def enabled() -> bool:
    """VOICE_NEARBY_CHOICE, default on. Off = the voice agent behaves exactly as before this feature."""
    return os.getenv("VOICE_NEARBY_CHOICE", "true").strip().lower() not in ("0", "false", "no", "off")


def _set(*ws: str) -> frozenset:
    return frozenset(canon(w) for w in ws)


# ---------------------------------------------------------------- the trigger

# One of these (or a weak word with a wish, or an English phrase below) must be present.
_GO_OUT = _set(
    "ghoomne", "ghumne", "ghoomna", "ghumna", "ghoomenge", "ghumenge", "ghoomney", "ghumney",
    "घूमने", "घुमने", "घूमना", "घुमना", "घूमेंगे", "घूमें",
    "ঘুরতে", "ঘুরব", "ঘুরবো", "বেড়াতে")
# "outside" / a bare "ghoom": said as much about where one is as about wanting to go, so a _WISH word is needed too.
_GO_OUT_WEAK = _set("bahar", "ghoom", "ghum", "बाहर", "घूम", "घुम", "বাইরে", "ঘুরে")
_WISH = _set("jaana", "jana", "jaane", "jane", "jaaun", "jaun", "jaoon", "chalo", "chalte", "chalein", "mann", "man", "mun",
             "dil", "chahta", "chahti", "chahte", "chahiye",
             "जाना", "जाने", "जाऊं", "जाऊँ", "चलो", "चलते", "चलें", "मन", "दिल", "चाहता", "चाहती", "चाहते", "चाहिए",
             "যেতে", "যাব", "যাবো", "যাই", "চাই", "চাইছি", "চাইছে", "ইচ্ছে", "ইচ্ছা", "মন", "যাওয়া", "যাওয়ার")
_GO_OUT_PHRASES = (("go", "out"), ("going", "out"), ("go", "somewhere"), ("going", "somewhere"), ("outing",),
                   ("for", "a", "trip"), ("on", "a", "trip"), ("take", "a", "trip"))

# Every other word of the statement must be one of these: wanting, going, "somewhere", fillers. Never a place, a day,
# a number, a question word, a page or "jagah / batao / dikhao" (those are requests, not the wish to go out).
_FILLER = _set(
    # Hinglish
    "mujhe", "mera", "meri", "mere", "main", "mai", "hum", "humein", "hame", "ko", "ka", "ki", "ke", "kahin", "kahi",
    "kuch", "koi", "kisi", "jaana", "jana", "jaane", "jane", "chalo", "chalte", "chalein", "hai", "hain", "ho", "hoon",
    "hu", "hun", "raha", "rahi", "rahe", "hoga", "mann", "man", "mun", "dil", "kar", "karo", "karna", "karne", "karta",
    "karti", "karen", "chahta", "chahti", "chahte", "chahiye", "plan", "abhi", "aaj", "bas", "yaar", "yar", "bhai", "na",
    "toh", "to", "bhi", "ek", "thoda", "thodi", "sa", "si", "wala", "wali", "bahut", "bohot", "lag", "laga", "acha", "achha", "mein", "me", "se", "kar", "ja", "jaa", "jaaun", "jaun", "jaoon",
    # Devanagari
    "मुझे", "मेरा", "मेरी", "मेरे", "मैं", "हम", "हमें", "को", "का", "की", "के", "कहीं", "कुछ", "कोई", "किसी", "जाना",
    "जाने", "चलो", "चलते", "चलें", "है", "हैं", "हो", "हूं", "रहा", "रही", "रहे", "होगा", "मन", "दिल", "कर", "करो", "करना",
    "करने", "चाहता", "चाहती", "चाहते", "चाहिए", "प्लान", "अभी", "आज", "बस", "यार", "भाई", "ना", "तो", "भी", "एक", "थोड़ा",
    "थोड़ी", "सा", "सी", "वाला", "वाली", "बहुत", "लग", "लगा", "अच्छा", "में", "से", "जा", "जाऊं", "जाऊँ",
    # English
    "i", "m", "want", "wanna", "to", "go", "going", "gonna", "out", "for", "a", "an", "on", "trip", "outing", "somewhere",
    "some", "feel", "feeling", "like", "would", "love", "let", "s", "us", "we", "ll", "d", "really", "just", "kind", "of",
    "bit", "now", "today", "tonight", "maybe", "please", "take", "little", "ve",
    # Bengali
    "আমি", "আমার", "আমাকে", "কোথাও", "যেতে", "যাব", "যাবো", "যাই", "চাই", "চাইছি", "চাইছে", "ইচ্ছে", "ইচ্ছা", "করছে",
    "করে", "হচ্ছে", "মন", "মনে", "একটু", "কিছু", "আজ", "এখন", "প্ল্যান", "করতে", "করব", "আছে", "হয়েছে", "খুব", "ভাবছি",
    "করি", "চলো", "যাওয়ার", "যাওয়া", "ভীষণ", "ই")

# A question or a request for something: never a statement of wanting to go out (checked on its own so a later edit to
# _FILLER can't let one through).
_NOT_A_STATEMENT = _set(
    "kya", "kyun", "kyon", "kaun", "kaunsi", "kaunsa", "kaunse", "kaise", "kab", "kahan", "kahaan", "kitna", "kitne",
    "kidhar", "what", "where", "which", "how", "when", "why", "who", "should", "can", "could", "dikhao", "dikha", "kholo",
    "open", "show", "page", "explore", "jagah", "jagahen", "batao", "bata", "suggest", "places", "spots", "ideas",
    "क्या", "क्यों", "कौन", "कौनसी", "कैसे", "कब", "कहां", "कहाँ", "कितना", "कितने", "किधर", "दिखाओ", "दिखा", "खोलो",
    "जगह", "बताओ", "बता", "एक्सप्लोर",
    "কোথায়", "কী", "কি", "কেন", "কখন", "কীভাবে", "কোন", "দেখাও", "খোলো", "জায়গা", "বলো")


def _has_phrase(ws: list, phrase: Tuple[str, ...]) -> bool:
    n = len(phrase)
    return any(tuple(ws[i:i + n]) == phrase for i in range(len(ws) - n + 1))


def is_go_out_statement(text: str) -> bool:
    """True only for a short statement that wants to go out and names nothing else (see the module notes)."""
    if "?" in (text or "") or "？" in (text or ""):
        return False
    ws = tu_words(text)
    if not ws or len(ws) > MAX_STATEMENT_WORDS:
        return False
    if any(w in _NOT_A_STATEMENT for w in ws) or any(ch.isdigit() for ch in text):
        return False
    wish = any(w in _GO_OUT_WEAK for w in ws) and any(w in _WISH for w in ws)
    if not (wish or any(w in _GO_OUT for w in ws) or any(_has_phrase(ws, p) for p in _GO_OUT_PHRASES)):
        return False
    known = _FILLER | _GO_OUT | _GO_OUT_WEAK | _WISH
    return all(w in known for w in ws)


# ---------------------------------------------------------------- the answer: trip or nearby

_TRIP = _set("trip", "trips", "yatra", "safar", "tour", "door", "dur", "far", "ट्रिप", "यात्रा", "सफर", "टूर", "दूर",
             "ট্রিপ", "ট্রিপে", "ভ্রমণ", "যাত্রা", "সফর", "দূরে")
_NEARBY = _set("aaspaas", "aaspas", "aas", "paas", "nazdeek", "nazdik", "najdik", "nearby", "near", "local", "close",
               "yahin", "आसपास", "आस", "पास", "नजदीक", "नजदीकी", "यहीं", "কাছাকাছি", "আশেপাশে", "আশেপাশেই",
               "কাছে", "কাছেই", "নিকটে", "এখানেই")
_NEGATION = _set("nahi", "nahin", "nai", "na", "no", "not", "t", "mat", "नहीं", "ना", "না", "নয়", "নাহ")
# Words that make an answer an answer but decide nothing.
_ANSWER_FILLER = _set(
    "hi", "hai", "ho", "ya", "ki", "ke", "ka", "ko", "mein", "me", "main", "pe", "par", "se", "bas", "sirf", "abhi", "aaj",
    "ek", "wala", "wali", "sa", "bahut", "thoda", "ghoomna", "ghoomne", "ghumna", "jaana", "jana", "chahta", "chahti",
    "chahiye", "hoon", "mujhe", "mera", "mann", "karo", "kar", "chalo", "option", "pehla", "dusra", "doosra", "the",
    "a", "an", "just", "only", "go", "going", "on", "in", "to", "for", "i", "want", "would", "like", "let", "s", "lets",
    "take", "short", "quick", "one", "please", "ji", "wo", "woh", "vo", "wahi", "same", "aur", "and", "or", "ya", "या", "और",
    "অথবা", "বা", "আর",
    "ही", "है", "हो", "या", "की", "के", "का", "को", "में", "पे", "पर", "से", "बस", "सिर्फ", "अभी", "आज", "एक", "वाला", "वाली",
    "घूमना", "घूमने", "जाना", "चाहता", "चाहती", "चाहिए", "हूं", "मुझे", "मेरा", "मन", "करो", "कर", "चलो", "जी", "वो", "वही",
    "আমি", "চাই", "চাইছি", "ঘুরতে", "যেতে", "একটু", "শুধু", "ই", "এই", "ঘোরা", "যাব", "যাবো", "টা", "টাই", "করতে", "চাইছে")
# An answer to "A or B?" that is neither: "haan", "kuch bhi", "pata nahi", "dono", "hmm".
_UNCLEAR = _set(
    "haan", "ha", "han", "haa", "yes", "yeah", "yep", "ok", "okay", "theek", "thik", "accha", "achha", "hmm", "hm", "umm",
    "uh", "kuch", "bhi", "koi", "pata", "nahi", "nahin", "dono", "both", "either", "any", "whatever", "dekhte", "dekhenge",
    "maybe", "sure", "pata", "na", "no", "don", "t", "know", "idea", "not",
    "हां", "हा", "ठीक", "ओके", "कुछ", "भी", "कोई", "पता", "नहीं", "दोनों", "हम्म", "अच्छा", "ना", "देखते", "देखेंगे",
    "হ্যাঁ", "হ্যা", "ঠিক", "ওকে", "যেকোনো", "কিছু", "জানি", "না", "দুটোই", "উভয়", "হুম", "যা", "খুশি")


def classify_answer(text: str) -> Optional[str]:
    """"trip" | "nearby" | "unclear" | None. None = not an answer to our question (anything with a word we don't know,
    a question, a long sentence): the caller clears the state and the message goes the normal way."""
    if "?" in (text or ""):
        return None
    ws = tu_words(text)
    if not ws or len(ws) > MAX_ANSWER_WORDS or any(ch.isdigit() for ch in text):
        return None
    known = _TRIP | _NEARBY | _NEGATION | _ANSWER_FILLER | _UNCLEAR | _HALF | _FULL | _DAY_FILLER   # "aaspaas, aadha din"
    if not all(w in known for w in ws):
        return None
    trip, nearby = any(w in _TRIP for w in ws), any(w in _NEARBY for w in ws)
    if trip and nearby:
        # "trip nahi, aaspaas" / "not a trip, nearby": the one that is negated is the one they don't want
        trip_no, nearby_no = _negated(ws, _TRIP), _negated(ws, _NEARBY)
        if trip_no and not nearby_no:
            return "nearby"
        if nearby_no and not trip_no:
            return "trip"
        return "unclear"
    if trip or nearby:
        if any(w in _NEGATION for w in ws):
            return "nearby" if trip else "trip"       # "trip nahi" -> nearby, "aaspaas nahi" -> trip
        return "trip" if trip else "nearby"
    return "unclear"


def _negated(ws: list, kws: frozenset) -> bool:
    """A negation right after the word ("trip nahi") or just before it ("not a trip", "no trip")."""
    after = any(i + 1 < len(ws) and w in kws and ws[i + 1] in _NEGATION for i, w in enumerate(ws))
    before = any(w in kws and any(p in _NEGATION for p in ws[max(0, i - 2):i]) for i, w in enumerate(ws))
    return after or (before and not any(i + 1 < len(ws) and ws[i + 1] in _NEGATION for i in range(len(ws)) if ws[i] in _NEARBY | _TRIP))


# ---------------------------------------------------------------- full day or half day

_HALF = _set("aadha", "adha", "aadhe", "adhe", "aadhi", "adhi", "half", "आधा", "आधे", "आधी", "অর্ধেক", "আধা", "আধ", "অর্ধ")
_FULL = _set("poora", "pura", "poore", "pure", "puri", "poori", "full", "whole", "saara", "sara", "dinbhar", "पूरा", "पूरे",
             "पुरा", "पूरी", "सारा", "दिनभर", "পুরো", "সারাদিন", "সম্পূর্ণ", "পূর্ণ")
_DAY_FILLER = _set("din", "ka", "ki", "ke", "ho", "hai", "hi", "chahiye", "day", "a", "the", "please", "one", "ji", "bhar",
                   "dena", "kar", "karo", "kariye", "rakhiye", "rakho", "mujhe", "main", "mai", "plan", "theek", "se", "ye",
                   "दिन", "का", "की", "के", "हो", "है", "ही", "चाहिए", "जी", "भर", "करो", "कर", "मुझे", "प्लान", "ठीक",
                   "দিন", "দিনের", "চাই", "করুন", "করো", "ই", "টা")
_DAY_WORD = _set("din", "day", "dinbhar", "दिन", "दिनभर", "দিন", "দিনের", "সারাদিন")


def day_part_from(text: str) -> Optional[str]:
    """"HALF" / "FULL" from the words, or None (neither, or both)."""
    ws = tu_words(text)
    half, full = any(w in _HALF for w in ws), any(w in _FULL for w in ws)
    if half == full:
        return None
    return "HALF" if half else "FULL"


def day_part_answer(text: str) -> Optional[str]:
    """day_part_from, for the answer to "Poora din ya aadha din?": in a longer sentence the half / full word must sit
    next to a day word, so "pura budget teen hazaar" does not decide the day part."""
    part = day_part_from(text)
    if part is None or only_day_part_words(text):
        return part
    ws = tu_words(text)
    kind = _HALF if part == "HALF" else _FULL
    near = any(w in kind and (w in _DAY_WORD or any(x in _DAY_WORD for x in ws[max(0, i - 1):i + 2])) for i, w in enumerate(ws))
    return part if near else None


def only_day_part_words(text: str) -> bool:
    """The whole answer is the day part ("poora din", "aadha din hi chahiye"): nothing else in it for the model."""
    ws = tu_words(text)
    return bool(ws) and len(ws) <= MAX_ANSWER_WORDS and all(w in _HALF or w in _FULL or w in _DAY_FILLER for w in ws)


# ---------------------------------------------------------------- the city, when the device has none

_CITY_FILLER = _set("mein", "me", "main", "mai", "hoon", "hu", "hun", "ho", "hai", "hain", "abhi", "aap", "i", "am", "in",
                    "im", "m", "the", "city", "shehar", "se", "from", "ji", "yahan", "yahin", "bas", "mera", "ghar", "rehta",
                    "rehti", "rahta", "rahti", "raha", "rahi", "ka", "ki", "ke", "now", "currently", "at", "live", "living",
                    "में", "मैं", "हूं", "हूँ", "हो", "है", "हैं", "अभी", "आप", "शहर", "से", "जी", "यहां", "यहीं", "मेरा", "घर",
                    "रहता", "रहती", "रह", "रहा", "रही", "का", "की", "के",
                    "আমি", "আমার", "আছি", "এখন", "শহর", "শহরে", "থেকে", "থাকি", "বাড়ি", "তে", "এ")
# A word that shows the answer is something else (a request, a page, the weather, the trip itself).
_OTHER_INTENT = _set("trip", "yatra", "safar", "weather", "mausam", "baarish", "rain", "kholo", "open", "dikhao", "show",
                     "explore", "map", "food", "page", "plan", "nearby", "aaspaas", "kya", "kahan", "kaun", "what", "where",
                     "ट्रिप", "यात्रा", "मौसम", "बारिश", "खोलो", "दिखाओ", "क्या", "कहां", "कहाँ", "कौन", "প্ল্যান", "ট্রিপ",
                     # cancel / yes / a wish to go: not a city ("rehne do", "Goa jaana hai")
                     "cancel", "stop", "rehne", "rahne", "chhodo", "chodo", "nahi", "nahin", "no", "haan", "yes", "ok", "okay",
                     "jaana", "jana", "jaane", "ghoomne", "ghoomna", "ghumne", "ghumna", "go", "want",
                     "कैंसल", "रद्द", "रहने", "छोड़ो", "नहीं", "हां", "ठीक", "जाना", "जाने", "घूमने", "घूमना",
                     "বাতিল", "থাক", "না", "হ্যাঁ", "যেতে", "ঘুরতে", "আবহাওয়া", "বৃষ্টি", "দেখাও", "খোলো")
MAX_CITY_WORDS = 3


def city_from_answer(text: str) -> Optional[str]:
    """The city said in answer to "Aap kis shehar mein ho?" ("Jaipur", "Jaipur mein hoon", "I'm in Pune") or None.
    Code only strips the filler words; the place search decides whether it is a place."""
    if "?" in (text or "") or any(ch.isdigit() for ch in text or ""):
        return None
    ws = tu_words(text)
    if not ws or len(ws) > 8 or any(w in _OTHER_INTENT for w in ws):
        return None
    rest = [w for w in ws if w not in _CITY_FILLER]
    if not rest or len(rest) > MAX_CITY_WORDS:
        return None
    return " ".join(rest)


# ---------------------------------------------------------------- the outing's date

def now_ist() -> datetime:
    return datetime.now(timezone(timedelta(hours=5, minutes=30)))


def outing_date(now: Optional[datetime] = None) -> date:
    """Today (India), or tomorrow once it is after 16:00."""
    now = now or now_ist()
    return now.date() + timedelta(days=1 if now.hour >= LATE_HOUR else 0)


# ---------------------------------------------------------------- the pending state (Redis)

def _key(user_id: str, conversation_id: str) -> str:
    return f"voice:nearby:{user_id}:{conversation_id}"


def load(redis_conn, user_id: str, conversation_id: str) -> Optional[Dict[str, Any]]:
    try:
        raw = redis_conn.get(_key(user_id, conversation_id))
        if not raw:
            return None
        data = json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw)
        return data if isinstance(data, dict) and data.get("stage") in (AWAITING_CHOICE, AWAITING_CITY) else None
    except Exception:
        return None


def save(redis_conn, user_id: str, conversation_id: str, state: Dict[str, Any]) -> None:
    redis_conn.setex(_key(user_id, conversation_id), STATE_TTL_SECONDS, json.dumps(state))


def clear(redis_conn, user_id: str, conversation_id: str) -> None:
    try:
        redis_conn.delete(_key(user_id, conversation_id))
    except Exception:
        pass


def find_place(name: str):
    """The existing India-only place search (voice/tools/lookups.find_place); looked up at call time."""
    from voice.tools import lookups
    return lookups.find_place(name)
