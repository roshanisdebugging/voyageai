"""
Save My Day (voice tool replan_today, flag VOICE_SAVE_MY_DAY, default OFF).

"Train 90 minute late hai, hotel check-in karna hai aur aarti miss nahi karni" -> ONE plan for the rest of today,
spoken as a preview, applied only after a yes.

The model only EXTRACTS what was said (delay, arrival time, low walking, hotel, one must-keep event). Code asks for
what is missing, one question at a time, builds the plan (day_replan.py) and applies it. It never invents a time:
a time the model returns is dropped unless the user's sentence carries it.

Same propose -> pending confirmation -> apply pattern as voice/tools/smart.py. Apply changes only today's unfinished,
unbooked activities, through itinerary_service.execute_refinement_actions_service (all or nothing), and only if today
is still exactly as it was at the preview.
Questions that are waiting for an answer are kept in Redis voice:saveday:{user}:{conversation}, 10 minutes.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

import day_replan as DR
from voice import day_signals as DS, pages, pending as P
from voice.languages import tkey
from voice.text_utils import canon, words as tu_words

logger = logging.getLogger("voice")

TOOL_NAME = "replan_today"
STATE_TTL_SECONDS = 10 * 60
IST = timezone(timedelta(hours=5, minutes=30))
MAX_DELAY_MIN = 24 * 60


def enabled() -> bool:
    """VOICE_SAVE_MY_DAY, default OFF. Off: no tool, no prompt lines, no state, nothing changes."""
    return os.getenv("VOICE_SAVE_MY_DAY", "false").strip().lower() in ("1", "true", "yes", "on")


_STR = {"type": ["string", "null"]}
TOOL: Dict[str, Any] = {
    "type": "function",
    "function": {
        "name": TOOL_NAME,
        "description": "Re-plan the REST OF TODAY of the open trip after something went wrong (a late train or flight, "
                       "little walking possible, an event that must not be missed). Asks before changing. Pass only what "
                       "the user said.",
        "parameters": {"type": "object", "properties": {
            "delay_minutes": {"type": ["number", "null"], "description": "How late the user is, in minutes, if said."},
            "arrival_time": {**_STR, "description": "New arrival or start time as 24-hour HH:MM, only if said."},
            "arrival_place": {**_STR, "description": "Where they arrive: 'station', 'airport' or a place name."},
            "low_walking": {"type": ["boolean", "null"], "description": "True if someone can't walk much."},
            "hotel": {"type": ["boolean", "null"], "description": "True if they need to reach or check in at the hotel."},
            "hotel_name": {**_STR, "description": "The hotel's name, only if said."},
            "event_name": {**_STR, "description": "The one thing they must not miss, in English letters ('Ganga aarti')."},
            "event_time": {**_STR, "description": "That event's time as 24-hour HH:MM, ONLY if the user said it."},
        }},
    },
}

PROMPT_LINES = """- replan_today: something went wrong TODAY on the open trip and the rest of today must be re-planned (a late train
  or flight, can't walk much, an event not to miss: "train 90 minute late hai, aarti miss nahi karni, ab kya karein").
  Never guess a time. If our last question was about this re-plan, call it again with the answer. Needs an open trip.
"""
PROMPT_ANCHOR = "- optimize_day:"


def add_prompt_lines(prompt: str) -> str:
    return prompt.replace(PROMPT_ANCHOR, PROMPT_LINES + PROMPT_ANCHOR, 1) if enabled() else prompt


# ---------------- what is said

TEXT: Dict[str, Dict[str, str]] = {
    "q_arrival": {"hi": "Aap kitne baje pahunchoge?", "en": "What time will you arrive?", "bn": "আপনি কটায় পৌঁছাবেন?"},
    "q_arrival_station": {"hi": "Aap station kitne baje pahunchoge?", "en": "What time will you reach the station?",
                          "bn": "আপনি কটায় স্টেশনে পৌঁছাবেন?"},
    "q_event_time": {"hi": "{event} kitne baje hai?", "en": "What time is {event}?", "bn": "{event} কটায়?"},
    "q_place": {"hi": "{what} kahan hai? Jagah ka naam batayein.", "en": "Where is {what}? Tell me the place name.",
                "bn": "{what} কোথায়? জায়গার নাম বলুন।"},
    "q_start": {"hi": "Aap kahan se shuru karoge?", "en": "Where will you be starting from?", "bn": "আপনি কোথা থেকে শুরু করবেন?"},
    "no_today": {"hi": "Is trip mein aaj ka koi plan nahi hai.", "en": "This trip has no plan for today.",
                 "bn": "এই ট্রিপে আজকের কোনো প্ল্যান নেই।"},
    "keep": {"hi": "Rakhenge: {items}.", "en": "Keep: {items}.", "bn": "থাকছে: {items}।"},
    "move": {"hi": "Time badlenge: {items}.", "en": "Move: {items}.", "bn": "সময় বদলাবে: {items}।"},
    "skip": {"hi": "Chhodenge: {items}.", "en": "Skip: {items}.", "bn": "বাদ যাবে: {items}।"},
    "leave": {"hi": "{event} ke liye {time} tak nikal jaiye.", "en": "Leave for {event} by {time}.",
              "bn": "{event}-এর জন্য {time}-এর মধ্যে বেরিয়ে পড়ুন।"},
    "conditional": {"hi": "Yeh plan tabhi theek hai jab {event} {time} par ho.", "en": "This is conditional on {event} being at {time}.",
                    "bn": "এই প্ল্যান {event} {time}-এ হলে তবেই খাটবে।"},
    "plan_time": {"hi": "{event} ka time aapke plan se liya hai, confirm kar lijiye.",
                  "en": "I took the time of {event} from your plan. Please confirm it.",
                  "bn": "{event}-এর সময় আপনার প্ল্যান থেকে নেওয়া, একবার মিলিয়ে নিন।"},
    "walk": {"hi": "Maine maana hai ki ek baar mein {m} meter se zyada paidal nahi.",
             "en": "I've assumed no more than {m} metres of walking at a time.",
             "bn": "ধরে নিয়েছি একবারে {m} মিটারের বেশি হাঁটবেন না।"},
    "vehicle": {"hi": "{places} tak auto ya cab lijiye.", "en": "Take an auto or cab to {places}.",
                "bn": "{places} যেতে অটো বা ক্যাব নিন।"},
    "start_from": {"hi": "Maana hai ki aap {place} se chaloge.", "en": "I've assumed you start from {place}.",
                   "bn": "ধরে নিয়েছি আপনি {place} থেকে বেরোবেন।"},
    "arrival_calc": {"hi": "Delay jodkar pahunchne ka time {time} maana hai.", "en": "With the delay, I've taken your arrival as {time}.",
                     "bn": "দেরি ধরে আপনার পৌঁছানোর সময় {time} ধরেছি।"},
    "unsure": {"hi": "Raaste ke time andaaza hain; seedhiyon aur bheed ki jaankari nahi hai.",
               "en": "Travel times are estimates, and I have no stairs or crowd information.",
               "bn": "যাতায়াতের সময় আন্দাজ; সিঁড়ি বা ভিড়ের তথ্য নেই।"},
    "unknown_hours": {"hi": "{items} ke khulne ka time pata nahi.", "en": "I don't know the opening hours of {items}.",
                      "bn": "{items} কখন খোলা থাকে জানা নেই।"},
    "untouched": {"hi": "{items} waise hi rahega.", "en": "{items} stays as it is.", "bn": "{items} যেমন আছে তেমনই থাকবে।"},
    "hotel_after": {"hi": "{event} se pehle hotel nahi ho payega, isliye hotel baad mein.",
                    "en": "The hotel doesn't fit before {event}, so it comes after.",
                    "bn": "{event}-এর আগে হোটেল হবে না, তাই হোটেল পরে।"},
    "hotel_dropped": {"hi": "Aaj hotel check-in is plan mein fit nahi ho raha.", "en": "The hotel check-in doesn't fit into today's plan.",
                      "bn": "আজকের প্ল্যানে হোটেল চেক-ইন আঁটছে না।"},
    "tight": {"hi": "Time kam hai: seedhe {event} jaiye, {time} tak pahunchenge.",
              "en": "It's very tight: go straight to {event}, you'd arrive at {time}.",
              "bn": "সময় খুব কম: সোজা {event}-এ যান, {time}-এ পৌঁছাবেন।"},
    "missed": {"hi": "{event} shuru hone tak nahi pahunch payenge: seedhe jayein to {time} par pahunchenge.",
               "en": "You can't make the start of {event}: going straight there you'd arrive at {time}.",
               "bn": "{event} শুরুর আগে পৌঁছানো যাবে না: সোজা গেলে {time}-এ পৌঁছাবেন।"},
    "cant": {"hi": "{event} tak ka raasta nahi mila, plan nahi bana.", "en": "I couldn't find a route to {event}, so there's no plan.",
             "bn": "{event} যাওয়ার রাস্তা পেলাম না, প্ল্যান হল না।"},
    "apply_q": {"hi": "Apply karun?", "en": "Shall I apply it?", "bn": "এটা করে দেব?"},
    "leave_short": {"hi": "{event} {at} maankar {time} tak niklein; time andaaza hain.",
                    "en": "Taking {event} as {at}, leave by {time}; times are estimates.",
                    "bn": "{event} {at} ধরে {time}-এর মধ্যে বেরোন; সময় আন্দাজ।"},
    "unsure_short": {"hi": "Time andaaza hain.", "en": "Times are estimates.", "bn": "সময় আন্দাজ।"},
    "applied": {"hi": "Ho gaya, aaj ka plan badal diya.", "en": "Done. Today's plan is updated.", "bn": "হয়ে গেছে, আজকের প্ল্যান বদলে দিলাম।"},
    "no_change": {"hi": "Itinerary mein kuch badalne ki zaroorat nahi.", "en": "Nothing in the itinerary needs to change.",
                  "bn": "ইটিনেরারিতে কিছু বদলানোর দরকার নেই।"},
}


def _t(key: str, lang: str, **kw: Any) -> str:
    return TEXT[key][tkey(lang)].format(**kw)


def _say(minute: int) -> str:
    h, m = minute // 60 % 24, minute % 60
    return f"{h % 12 or 12}:{m:02d} {'PM' if h >= 12 else 'AM'}"


def _slot(minute: int) -> str:
    h, m = minute // 60 % 24, minute % 60
    return f"{h % 12 or 12:02d}:{m:02d} {'PM' if h >= 12 else 'AM'}"     # the itinerary's own "06:45 PM"


def clock_minute(slot: Any) -> Optional[int]:
    """A time slot that is an exact time ("06:45 PM", "18:45") as minutes, else None ("Evening")."""
    text = str(slot or "").strip().upper()
    for fmt in ("%I:%M %p", "%H:%M", "%I %p"):
        try:
            t = datetime.strptime(text, fmt)
            return t.hour * 60 + t.minute
        except ValueError:
            continue
    return None


# ---------------- never a time the user did not say

_TIME_MARKERS = {canon(w) for w in (
    "baje", "bajे", "oclock", "clock", "am", "pm", "noon", "midnight", "minute", "minutes", "min", "mins", "ghanta",
    "ghante", "hour", "hours", "saade", "sadhe", "sava", "paune", "dopahar", "बजे", "मिनट", "घंटा", "घंटे", "साढ़े", "सवा",
    "पौने", "दोपहर", "টায়", "টার", "মিনিট", "ঘণ্টা", "ঘন্টা", "দুপুর")}
_PM_WORDS = {canon(w) for w in ("pm", "shaam", "sham", "raat", "dopahar", "evening", "night", "afternoon", "शाम", "रात",
                                "दोपहर", "সন্ধ্যা", "সন্ধ্যায়", "বিকেল", "বিকেলে", "রাত", "রাতে", "দুপুর", "দুপুরে")}
_AM_WORDS = {canon(w) for w in ("am", "subah", "morning", "सुबह", "সকাল", "সকালে")}
# the other words a bare time answer may carry; anything else goes to the model
_ANSWER_FILLER = {canon(w) for w in (
    "baje", "ko", "tak", "par", "pe", "hai", "hoga", "hogi", "lagbhag", "karib", "around", "about", "at", "by", "the",
    "i", "ll", "will", "we", "it", "is", "its", "reach", "arrive", "pahunchenge", "pahunchunga", "pahunchungi",
    "pahunchenge", "main", "mai", "hum", "ji", "oclock", "o", "clock", "बजे", "को", "तक", "पर", "पे", "है", "होगा", "होगी",
    "लगभग", "करीब", "पहुंचेंगे", "पहुंचूंगा", "पहुंचूंगी", "मैं", "हम", "जी", "টায়", "টার", "টা", "সময়", "নাগাদ", "আমি", "আমরা",
    "পৌঁছাব", "পৌঁছাবো")}
_NUMBER = re.compile(r"\d+(?:[:.]\d{2})?")


def _said_numbers(text: str) -> List[int]:
    return [int(re.split(r"[:.]", n)[0]) for n in _NUMBER.findall(text or "")]


def _model_time(raw: Any, transcript: str) -> Optional[int]:
    """The model's "HH:MM" as minutes, only when the sentence carries a time (and, if it has digits, this hour)."""
    minute = clock_minute(raw)
    if minute is None:
        return None
    numbers = _said_numbers(transcript)
    if numbers:
        return minute if any(n in (minute // 60, minute // 60 % 12 or 12) for n in numbers) else None
    return minute if set(tu_words(transcript)) & _TIME_MARKERS else None


def _from_now(offset: int) -> Optional[int]:
    """Today's minute of the day `offset` minutes from now (India), or None past midnight."""
    now = now_ist()
    minute = now.hour * 60 + now.minute + offset
    return minute if minute < 24 * 60 else None


def clean_args(args: Any, transcript: str) -> Dict[str, Any]:
    """What the model extracted, checked against the sentence. Unsaid times are dropped, never guessed."""
    args = args if isinstance(args, dict) else {}
    out: Dict[str, Any] = {}
    delay = args.get("delay_minutes")
    if isinstance(delay, (int, float)) and not isinstance(delay, bool) and 0 < delay <= MAX_DELAY_MIN \
            and (_said_numbers(transcript) or set(tu_words(transcript)) & _TIME_MARKERS):
        out["delay"] = int(delay)
    offset = DS.relative_minutes(transcript)
    if offset is None:
        for key, name in (("arrival_time", "arrival"), ("event_time", "event_time")):
            minute = _model_time(args.get(key), transcript)
            if minute is not None:
                out[name] = minute
    else:
        # "do ghante baad": the model does not know the clock, so its times are ignored and code adds to now
        minute = _from_now(offset)
        if minute is not None and DS.mentions_arrival(transcript):
            out["arrival"] = minute
    for key in ("arrival_place", "hotel_name", "event_name"):
        value = args.get(key)
        if isinstance(value, str) and value.strip():
            out[key] = value.strip()[:80]
    if args.get("low_walking") is True:
        out["low_walking"] = True
    if args.get("hotel") is True or out.get("hotel_name"):
        out["hotel"] = True
    if "arrival_place" not in out:
        ws = set(tu_words(transcript))
        if ws & {canon(w) for w in ("train", "station", "ट्रेन", "स्टेशन", "ট্রেন", "স্টেশন")}:
            out["arrival_place"] = "station"
        elif ws & {canon(w) for w in ("flight", "airport", "फ्लाइट", "एयरपोर्ट", "ফ্লাইট", "বিমানবন্দর")}:
            out["arrival_place"] = "airport"
    return out


def parse_time_answer(text: str, not_before: int) -> Optional[int]:
    """A bare answer to our time question ("6 baje", "6:30", "shaam 7 baje") -> minutes, else None. Without am / pm or
    a day part, the first such time that is not before `not_before`."""
    found = _NUMBER.findall(text or "")
    ws = tu_words(re.sub(_NUMBER, " ", text or ""))
    if len(found) != 1 or len(ws) > 6 or "?" in text:
        return None
    if any(w not in _ANSWER_FILLER and w not in _PM_WORDS and w not in _AM_WORDS for w in ws):
        return None
    parts = re.split(r"[:.]", found[0])
    hour, mins = int(parts[0]), int(parts[1]) if len(parts) > 1 else 0
    if hour > 23 or mins > 59:
        return None
    if hour <= 12:
        if set(ws) & _PM_WORDS:
            hour = hour % 12 + 12
        elif set(ws) & _AM_WORDS:
            hour %= 12
        elif hour * 60 + mins < not_before and (hour % 12 + 12) * 60 + mins >= not_before:
            hour = hour % 12 + 12
    return hour * 60 + mins


_NOT_A_PLACE = {canon(w) for w in (
    "kholo", "open", "dikhao", "show", "explore", "weather", "mausam", "baarish", "kya", "what", "kahan", "where", "cancel",
    "rehne", "chhodo", "stop", "haan", "nahi", "yes", "no", "ok", "खोलो", "दिखाओ", "मौसम", "बारिश", "क्या", "कहां", "रहने",
    "छोड़ो", "हां", "नहीं", "দেখাও", "খোলো", "আবহাওয়া", "বাতিল", "থাক", "হ্যাঁ", "না", "কোথায়")}


def place_answer(text: str) -> Optional[str]:
    """A short answer that can be a place name ("Dashashwamedh Ghat"), else None."""
    ws = tu_words(text)
    if "?" in (text or "") or not ws or len(ws) > 6 or set(ws) & _NOT_A_PLACE:
        return None
    return text.strip(" .।")[:80]


# ---------------- state

def _key(user_id: str, conversation_id: str) -> str:
    return f"voice:saveday:{user_id}:{conversation_id}"


def load_state(redis_conn, user_id: str, conversation_id: str) -> Optional[Dict[str, Any]]:
    try:
        raw = redis_conn.get(_key(user_id, conversation_id))
        data = json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw) if raw else None
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _save_state(redis_conn, user_id: str, conversation_id: str, state: Dict[str, Any]) -> None:
    redis_conn.setex(_key(user_id, conversation_id), STATE_TTL_SECONDS, json.dumps(state))


def clear_state(redis_conn, user_id: str, conversation_id: str) -> None:
    try:
        redis_conn.delete(_key(user_id, conversation_id))
    except Exception:
        pass


# ---------------- outside world (tests replace these)

def now_ist() -> datetime:
    return datetime.now(IST)


def find_place(query: str) -> Optional[Dict[str, Any]]:
    from voice.tools import lookups
    return lookups.find_place(query)


def place_hours(place_id: Optional[str]):
    """The place's weekly hours (cache, else one Place Details call), or None = unknown."""
    import open_places as OP
    if not place_id:
        return None
    try:
        return OP.cached_place(place_id) or (OP.fetch_place(place_id) if OP.enabled() else None)
    except Exception:
        return None


def route_function(user_id: str) -> Callable:
    """Google Routes (services/routes_service.py), each pair and mode asked once per request."""
    from places import _run_sync
    from services import routes_service as RS
    seen: Dict[Tuple, Optional[Tuple[int, float]]] = {}

    def route(a, b, mode):
        key = (a, b, mode)
        if key not in seen:
            try:
                got = _run_sync(RS.compute_route(a[0], a[1], b[0], b[1], mode, user_id=user_id))
                seen[key] = (-(-got["duration_s"] // 60), float(got["distance_m"]))
            except RS.RouteNotFound:
                seen[key] = None
        return seen[key]               # RouteUnavailable goes up: no plan without real travel times
    return route


# ---------------- today's activities

def _today_rows(db, trip_id: str, today: str):
    from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel
    itin = (db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip_id)
            .order_by(ItineraryModel.version.desc()).first())
    if not itin:
        return None, []
    day = next((d for d in db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itin.id).all()
                if str(d.date)[:10] == today), None)
    if day is None:
        return None, []
    rows = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == day.id).all()
    return day, sorted(rows, key=lambda a: (clock_minute(a.time_slot) is None, clock_minute(a.time_slot) or 0, a.id))


def _protected(a) -> bool:
    import itinerary_service as svc
    return svc._is_protected(a) or bool(a.is_confirmed)


def _editable(a) -> bool:
    return not _protected(a) and str(a.activity_type or "").upper() != "TRANSIT"


def snapshot(day, rows) -> str:
    data = [str(day.id), str(day.date)] + sorted(
        [str(a.id), a.time_slot, a.title, a.activity_type, a.latitude, a.longitude, bool(a.is_done), bool(a.is_confirmed),
         a.booking_reference_id] for a in rows)
    return hashlib.sha256(json.dumps(data, default=str).encode("utf-8")).hexdigest()


def _point(a) -> Optional[Tuple[float, float]]:
    return (float(a.latitude), float(a.longitude)) if a.latitude is not None and a.longitude is not None else None


def _same_word(a: str, b: str) -> bool:
    """Equal spellings (double letters aside); consonant skeletons only across scripts ("आरती" / "aarti"), because
    two English words share them too easily ("art" / "aarti")."""
    from voice.draft import _skeleton
    if re.sub(r"(.)\1+", r"\1", a) == re.sub(r"(.)\1+", r"\1", b):
        return True
    return not (a.isascii() and b.isascii()) and len(_skeleton(a)) >= 2 and _skeleton(a) == _skeleton(b)


def _sounds_like(name: str, rows) -> Optional[Any]:
    """The activity the words point at ("aarti" -> "Ganga Aarti at Dashashwamedh Ghat"): more than half of the name's
    telling words must be in its title, so "Ganga aarti" is not a "Ganga boat ride"."""
    generic = {"the", "at", "visit", "ghat", "temple", "hotel", "in", "of"}
    wanted = [w for w in tu_words(name) if w not in generic and len(w) >= 3]
    if not wanted:
        return None
    scored = [(sum(any(_same_word(w, t) for t in tu_words(a.title or "")) for w in wanted), a) for a in rows]
    best = max(scored, key=lambda p: p[0], default=(0, None))
    return best[1] if best[0] * 2 > len(wanted) else None


_HOTEL_TITLE = re.compile(r"hotel|check.?in|homestay|guest ?house|resort|hostel|dharamshala", re.IGNORECASE)


# ---------------- the ask turn

def _result(text: str, *, action: str = "smart_ask", step: Optional[str] = None, code: Optional[str] = None,
            detail: Optional[str] = None, pending=None, ui_actions=None):
    from voice.tools import smart
    return smart._result(text, action=action, step=step, code=code, detail=detail, pending=pending, ui_actions=ui_actions)


def propose(args: Dict[str, Any], user_id: str, trip, lang: str, redis_conn, conversation_id: str,
            location: Optional[Tuple[float, float]] = None, db=None):
    """args = clean_args(...). Merged with what is already known; asks the next missing thing, or previews the plan.
    Never raises; nothing in the itinerary changes here."""
    from services.routes_service import RouteUnavailable
    from voice.tools import smart
    from voice.tools.lookups import ROUTE_UNAVAILABLE
    state = load_state(redis_conn, user_id, conversation_id) or {}
    if state.get("trip_id") != trip.id:
        state = {}
    state.pop("asking", None)
    state.update(args)
    state.update({"trip_id": trip.id, "lang": lang})
    clear_state(redis_conn, user_id, conversation_id)
    try:
        with smart._session(db) as s:
            row = smart._owned_trip(s, trip, user_id)
            if row is None:
                return _result(smart.TEXT["not_found"][tkey(lang)], action="smart_failed", step="failed", code="not_found")
            return _plan(s, row, state, user_id, lang, redis_conn, conversation_id, location)
    except RouteUnavailable:
        return _result(ROUTE_UNAVAILABLE[tkey(lang)], action="smart_failed", step="failed", code="routes_unavailable")
    except Exception as err:
        logger.exception("[VOICE SAVE DAY] failed while asking")
        return _result(smart.TEXT["failed"][tkey(lang)], action="smart_failed", step="failed", code=type(err).__name__,
                       detail=type(err).__name__)


def _plan(db, trip, state, user_id, lang, redis_conn, conversation_id, location):
    from voice.tools import smart
    now = now_ist()
    today, now_min = now.date().isoformat(), now.hour * 60 + now.minute
    day, rows = _today_rows(db, trip.id, today)
    if day is None or not rows:
        return _result(_t("no_today", lang), step="failed", code="no_today")
    dest = trip.destination if isinstance(trip.destination, dict) else {}
    city = str(dest.get("city") or dest.get("name") or "").split(",")[0].strip()

    def ask(field: str, text: str):
        _save_state(redis_conn, user_id, conversation_id, {**state, "asking": field})
        return _result(text, step="ask")

    def search(name: str) -> Optional[Tuple[str, Tuple[float, float], Optional[str]]]:
        hit = find_place(f"{name}, {city}" if city and city.lower() not in name.lower() else name)
        if not hit or hit.get("latitude") is None:
            return None
        return (str(hit.get("name") or name), (float(hit["latitude"]), float(hit["longitude"])),
                hit.get("place_id") or hit.get("id"))

    station = state.get("arrival_place")
    transit = next((a for a in rows if str(a.activity_type or "").upper() == "TRANSIT" and not a.is_done), None)

    # 1. when the rest of the day starts
    arrival, calculated = state.get("arrival"), False
    if arrival is None and state.get("delay") and transit is not None and clock_minute(transit.time_slot) is not None:
        arrival, calculated = clock_minute(transit.time_slot) + state["delay"], True
    if arrival is None and (state.get("delay") or station):
        return ask("arrival", _t("q_arrival_station" if station == "station" else "q_arrival", lang))
    start = max(arrival if arrival is not None else now_min, now_min)
    start = -(-start // 5) * 5

    # 2. the event: its time is read from the plan or asked, never made up
    event, event_row, from_plan = None, None, False
    name = state.get("event_name")
    if name:
        event_row = _sounds_like(name, [a for a in rows if not a.is_done])
        title = event_row.title if event_row is not None else name
        minute = state.get("event_time")
        if minute is None and event_row is not None:
            minute, from_plan = clock_minute(event_row.time_slot), clock_minute(event_row.time_slot) is not None
        if minute is None:
            return ask("event_time", _t("q_event_time", lang, event=title))
        point, place_id = (_point(event_row), event_row.place_id) if event_row is not None else (None, None)
        if point is None:
            found = search(state.get("event_place") or name)
            if found is None:
                return ask("event_place", _t("q_place", lang, what=name))
            _name, point, place_id = found
        event = DR.FixedEvent(title, point, minute, key=str(event_row.id) if event_row is not None else "event")

    # 3. the hotel
    hotel, hotel_row = None, None
    if state.get("hotel"):
        named = state.get("hotel_name")
        free = [a for a in rows if not a.is_done and a is not event_row]
        hotel_row = (_sounds_like(named, free) if named else None) or next(
            (a for a in free if _HOTEL_TITLE.search(a.title or "")), None)
        if hotel_row is not None and _point(hotel_row) is not None:
            hotel = DR.Stop(str(hotel_row.id), hotel_row.title, _point(hotel_row), "hotel")
        else:
            wanted = state.get("hotel_place") or named
            found = search(wanted) if wanted else None
            if found is None:
                return ask("hotel_place", _t("q_place", lang, what=named or "Hotel"))
            hotel = DR.Stop("hotel", found[0], found[1], "hotel")

    # 4. where they start from
    start_name, start_point = None, None
    if state.get("start_place"):
        found = search(state["start_place"])
        start_name, start_point = (found[0], found[1]) if found else (None, None)
    elif transit is not None and _point(transit) is not None and (station or state.get("delay")):
        start_name, start_point = transit.location_name or transit.title, _point(transit)
    elif station:
        found = search({"station": "railway station", "airport": "airport"}.get(station, station))
        start_name, start_point = (found[0], found[1]) if found else (None, None)
    elif location is not None:
        start_point = (float(location[0]), float(location[1]))
    if start_point is None:
        return ask("start_place", _t("q_start", lang))

    # 5. the stops that may move, and what stays as it is
    taken = {id(x) for x in (event_row, hotel_row) if x is not None}
    movable = [a for a in rows if _editable(a) and id(a) not in taken and not _HOTEL_TITLE.search(a.title or "")]
    located = [a for a in movable if _point(a) is not None]
    located.sort(key=lambda a: str(a.activity_type or "").upper() != "DINING")     # stable: meals first, then in order
    room = DR.MAX_STOPS - (1 if hotel else 0)
    candidates, left_over = located[:room], located[room:] + [a for a in movable if _point(a) is None]
    stops = ([hotel] if hotel else []) + [
        DR.Stop(str(a.id), a.title, _point(a), "dining" if str(a.activity_type or "").upper() == "DINING" else "sight",
                str(a.activity_type or "SIGHTSEEING").upper(), place_hours(a.place_id)) for a in candidates]
    booked = [a for a in rows if not a.is_done and _protected(a) and a is not event_row and clock_minute(a.time_slot) is not None]
    blocked = [(clock_minute(a.time_slot), clock_minute(a.time_slot) + DR.visit_minutes(a.activity_type)) for a in booked]

    walk_limit = DR.DEFAULT_MAX_WALK_M if state.get("low_walking") else None
    plan = DR.replan_day(stops, start, event, walk_limit, route_function(user_id), start_point=start_point, date=today,
                         blocked=blocked)
    if plan.status == "impossible":
        return _result(_t("cant", lang, event=event.title), step="failed", code=plan.reason)

    # 6. the changes to the itinerary
    by_id = {str(a.id): a for a in rows}
    keep, move, actions = [], [], []
    for p in plan.stops:
        act = by_id.get(p.key)
        item = f"{p.title} {_say(p.start)}"
        if act is not None and _editable(act) and clock_minute(act.time_slot) != p.start:
            move.append(item)
            actions.append({"type": "REPLACE_ACTIVITY", "activityId": str(act.id),
                            "replacement": {"timeSlot": _slot(p.start)}})
        else:
            keep.append(item)
    skipped = []
    for stop in plan.skipped:
        act = by_id.get(stop.key)
        if stop.kind == "hotel":
            continue                       # said by hotel_dropped; a hotel entry is never removed
        if act is not None and _editable(act):
            skipped.append(stop.title)
            actions.append({"type": "REMOVE_ACTIVITY", "activityId": str(act.id)})

    # 7. the preview: all of it on the Confirm card, a few short sentences spoken
    said: List[str] = []
    if plan.reason == "hotel_after_event":
        said.append(_t("hotel_after", lang, event=event.title))
    elif plan.reason == "hotel_dropped":
        said.append(_t("hotel_dropped", lang))
    elif plan.reason == "event_tight":
        said.append(_t("tight", lang, event=event.title, time=_say(plan.event_arrival)))
    elif plan.reason == "event_missed":
        said.append(_t("missed", lang, event=event.title, time=_say(plan.event_arrival)))
    for key, items in (("keep", keep), ("move", move), ("skip", skipped)):
        if items:
            said.append(_t(key, lang, items=", ".join(items)))
    if event is not None and plan.reason not in ("event_tight", "event_missed"):
        said.append(_t("leave", lang, event=event.title, time=_say(plan.leave_by)))
    if calculated:
        said.append(_t("arrival_calc", lang, time=_say(arrival)))
    if start_name:
        said.append(_t("start_from", lang, place=start_name))
    if walk_limit:
        said.append(_t("walk", lang, m=walk_limit))
        rides = [p.title for p in plan.stops if p.mode == "drive"]
        if rides:
            said.append(_t("vehicle", lang, places=", ".join(rides)))
    if event is not None:
        said.append(_t("plan_time" if from_plan else "conditional", lang, event=event.title,
                       **({} if from_plan else {"time": _say(event.minute)})))
    said.append(_t("unsure", lang))
    if plan.unknown_hours:
        said.append(_t("unknown_hours", lang, items=", ".join(plan.unknown_hours)))
    as_is = [a.title for a in booked + left_over]
    if as_is:
        said.append(_t("untouched", lang, items=", ".join(as_is)))

    spoken = _spoken(plan, event, state.get("event_name"), move, skipped, lang)
    if not actions:
        return _result(" ".join(spoken + [_t("no_change", lang)]), step="no_change")
    detail = "\n".join(said + [_t("apply_q", lang)])
    pc = P.save(redis_conn, user_id, conversation_id, TOOL_NAME, detail,
                {"trip_id": trip.id, "date": today, "day_number": int(day.day_number), "snapshot": snapshot(day, rows),
                 "actions": actions})
    result = _result(" ".join(spoken + [_t("apply_q", lang)]), step="ask", pending=pc)
    result.pending_confirmation["title"] = "Update today's plan?"
    return result


def _short(name: str, limit: int = 28) -> str:
    """A title as it is said aloud: "Ganga Aarti at Dashashwamedh Ghat" -> "Ganga Aarti"."""
    head = re.split(r"\s+(?:at|in|near)\s+|\s+[-–—|]\s+|[,(:]", str(name or "").strip(), maxsplit=1)[0].strip() or str(name)
    if len(head) <= limit:
        return head
    return head[:limit].rsplit(" ", 1)[0] or head[:limit]


def _listed(items: List[str], shown: int) -> str:
    more = len(items) - shown
    return ", ".join(items[:shown]) + (f" +{more}" if more > 0 else "")


def _spoken(plan, event, event_name: Optional[str], move: List[str], skipped: List[str], lang: str) -> List[str]:
    """At most three short sentences before "Apply karun?": what changes, what is skipped, when to leave."""
    name = _short(event_name or event.title, 24) if event is not None else ""
    warning, leave = None, None
    if plan.reason in ("event_tight", "event_missed"):
        warning = _t("tight" if plan.reason == "event_tight" else "missed", lang, event=name, time=_say(plan.event_arrival))
    else:
        if plan.reason == "hotel_after_event":
            warning = _t("hotel_after", lang, event=name)
        elif plan.reason == "hotel_dropped":
            warning = _t("hotel_dropped", lang)
        if event is not None:
            leave = _t("leave_short", lang, event=name, at=_say(event.minute), time=_say(plan.leave_by))
    moved = [m.rsplit(" ", 2) for m in move]                    # "Title 6:30 PM" -> title, time, am/pm
    moved = [f"{_short(t, 24)} {h} {ap}" for t, h, ap in moved]
    change = _t("move", lang, items=_listed(moved, 1)) if moved else None
    skip = _t("skip", lang, items=_listed([_short(t, 24) for t in skipped], 2)) if skipped else None
    if warning and leave and change and skip:
        change = None                                           # the card has it; the warning and the skip matter more
    out = [x for x in (warning, change, skip, leave) if x]
    if leave is None and len(out) < 3:
        out.append(_t("unsure_short", lang))
    return out


def _open_question(redis_conn, user_id: str, conversation_id: str, trip) -> Optional[Dict[str, Any]]:
    state = load_state(redis_conn, user_id, conversation_id)
    if not state or state.get("trip_id") != trip.id or not state.get("asking"):
        return None
    return state


def in_trip_today(trip) -> bool:
    start, end = str(getattr(trip, "start_date", "") or "")[:10], str(getattr(trip, "end_date", "") or "")[:10]
    return bool(start and end) and start <= now_ist().date().isoformat() <= end


def must_replan(transcript: str, trip, redis_conn, user_id: str, conversation_id: str) -> bool:
    """True when this turn belongs to replan_today whatever the model would choose: a question of ours is waiting, or
    the sentence says something is late / must not be missed while the trip is on. Weather questions never."""
    if not enabled() or trip is None or not trip.id or DS.is_weather(transcript):
        return False
    if _open_question(redis_conn, user_id, conversation_id, trip) is not None:
        return True
    return in_trip_today(trip) and DS.is_replan_signal(transcript)


_APPLY_WORDS = {canon(w) for w in ("apply", "lagu", "laagu", "maine", "bola", "bol", "diya", "अप्लाई", "लागू", "मैंने", "बोला",
                                   "बोल", "दिया")}


def says_yes(transcript: str) -> bool:
    """"Ha, apply karo" / "Maine bola haan" to "Apply karun?"."""
    from voice.confirm_words import is_positive_confirmation
    rest = [w for w in tu_words(transcript) if w not in _APPLY_WORDS]
    return bool(rest) and is_positive_confirmation(" ".join(rest))


def _time_answer(transcript: str, not_before: int) -> Optional[int]:
    offset = DS.relative_minutes(transcript)
    if offset is None:
        return parse_time_answer(transcript, not_before)
    return _from_now(offset) if len(tu_words(transcript)) <= 8 and "?" not in transcript else None


def answer_turn(transcript: str, lang: str, user_id: str, trip, redis_conn, conversation_id: str,
                location: Optional[Tuple[float, float]] = None):
    """Before the model: a bare answer to our question ("6 baje", "do ghante baad", "Assi Ghat"), or "rehne do" to
    drop it. None = not one: the model then reads it, with replan_today forced (must_replan)."""
    if not enabled() or trip is None or not trip.id:
        return None
    state = _open_question(redis_conn, user_id, conversation_id, trip)
    if state is None:
        return None
    from voice import agent, booking_voice as BV
    if agent.yes_or_no(transcript) == "no" or BV.is_cancel(transcript):
        clear_state(redis_conn, user_id, conversation_id)
        return _result(agent.NOTHING_CHANGED[state.get("lang") or lang], action="smart_cancel", step="cancelled")
    field = state["asking"]
    if field in ("arrival", "event_time"):
        now = now_ist()
        after = now.hour * 60 + now.minute if field == "arrival" else (state.get("arrival") or now.hour * 60 + now.minute)
        value: Any = _time_answer(transcript, after)
    else:
        value = None if DS.is_weather(transcript) or DS.is_replan_signal(transcript) else place_answer(transcript)
    if value is None:
        return None
    return propose({field: value}, user_id, trip, state.get("lang") or lang, redis_conn, conversation_id, location)


# ---------------- the confirm turn

def apply_confirmed(pending: Dict[str, Any], user_id: str, lang: str, db=None):
    """Applies the previewed changes, all together, only if today is exactly as it was at the preview."""
    import itinerary_service as svc
    from ownership import find_owned_trip
    from voice.tools import smart
    data = pending.get("data") or {}

    def failed(key: str, code: str, detail: Optional[str] = None):
        return _result(smart.TEXT[key][tkey(lang)], action="smart_failed", step="failed", code=code, detail=detail)

    try:
        with smart._session(db) as s:
            row = find_owned_trip(s, data.get("trip_id"), user_id)
            if row is None:
                return failed("not_found", "not_found")
            today = now_ist().date().isoformat()
            day, rows = _today_rows(s, row.id, today)
            if data.get("date") != today or day is None or snapshot(day, rows) != data.get("snapshot"):
                return failed("stale", "stale")
            editable = {str(a.id) for a in rows if _editable(a)}
            actions = data.get("actions") or []
            if not actions or any(a.get("activityId") not in editable for a in actions):
                return failed("stale", "stale")
            svc.execute_refinement_actions_service(s, row.id, actions)   # one commit; done / booked refuses all
    except Exception as err:
        logger.warning("[VOICE SAVE DAY] apply failed: %s", type(err).__name__, exc_info=True)
        return failed("failed", "service_failed", type(err).__name__)
    n = int(data.get("day_number") or 0)
    route, _ = pages.resolve("itinerary", n if 1 <= n <= pages.MAX_DAY else None, True)
    ui = [{"type": "refresh", "what": "itinerary"}] + ([{"type": "navigate", "to": route}] if route else [])
    return _result(_t("applied", lang), action="smart_applied", step="applied", ui_actions=ui)
