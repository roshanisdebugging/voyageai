"""
Booking questions, review, and confirmed requests. The draft stays in Redis until confirmation.

The answers live only in Redis (booking:flow:{user}:{trip}, 2 hours, renewed on every change) and are deleted on
cancel and on finish. The screen (WS booking:* / REST /api/trips/{id}/booking*) and voice (voice/booking_voice.py)
call the SAME functions here, so both read and write the same state.

CODE decides the steps, validates every answer and writes the texts. The current question is always the first one
not answered yet (like the voice trip draft's next_step), so "change X" at the review only clears X and the flow
comes back to the review by itself.

Logs: flags and counts only ([BOOKING FLOW] step=hotel_type answered=true skipped=false). Never names, ages,
phone numbers or any user words.
"""
import json
import logging
import re
import unicodedata
from dataclasses import asdict, dataclass, field
import os
import uuid
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from voice.lang_packs import fn, lt
from voice.languages import screen_lang, script_range   # on-screen labels: hi / en as before, Bengali -> English

logger = logging.getLogger("booking")

FLOW_TTL_SECONDS = 2 * 60 * 60
ANY = "any"                                     # "aap decide karo" / "koi bhi"
SERVICES = ["flight", "train", "hotel"]
SERVICE_QUESTIONS = {
    "flight": ["flight_time", "flight_airline"],
    "train": ["train_class", "train_time", "train_tatkal"],
    "hotel": ["hotel_type", "hotel_rooms"],
}
TIMES = ["morning", "afternoon", "evening", "night"]
CLOCK_TIME = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
TIME_WINDOW = re.compile(rf"({CLOCK_TIME})–({CLOCK_TIME})")
HOTEL_RATING = re.compile(r"rating:([1-5])")
TRAIN_CLASSES = ["SL", "3A", "2A", "1A"]
HOTEL_TYPES = ["budget", "3star", "4plus"]
YES_NO = ["yes", "no"]
CHOICES: Dict[str, List[str]] = {          # the allowed values of each tap question ("any" always allowed)
    "flight_time": TIMES, "train_time": TIMES, "train_class": TRAIN_CLASSES, "hotel_type": HOTEL_TYPES,
    "train_tatkal": YES_NO, "flight_airline": ["cheapest"],
}
MAX_ROOMS = 9
NAME_MIN, NAME_MAX = 2, 60
AIRLINE_MAX = 40
AGE_MAX = 110
ADULT_AGE = 18
MAX_TRAVELLERS = 20
CHANGE_PARTS = ["services", "flight", "train", "hotel", "travellers", "phone"]

TEST_NOTE = {"hi": "Test version: kuch bheja nahi jayega", "en": "Test version: nothing will be sent"}
CONSENT = {"hi": "Ye details hamare booking partner ko bheji jayengi.", "en": "These details will be sent to our booking partner."}
DONE = {"hi": "Abhi ye test hai. Kuch bheja nahi gaya.", "en": "This is a test for now. Nothing was sent.", "bn": "এখন এটা পরীক্ষামূলক। কিছু পাঠানো হয়নি।"}
CANCELLED = {"hi": "Theek hai.", "en": "Okay.", "bn": "ঠিক আছে।"}
OFFER = {"hi": "Train, flight ya hotel book karwana hai?", "en": "Want to book a train, flight or hotel?"}

LABELS = {
    "hi": {
        "flight": "Flight", "train": "Train", "hotel": "Hotel",
        "morning": "Subah", "afternoon": "Dopahar", "evening": "Shaam", "night": "Raat",
        "SL": "Sleeper", "3A": "3AC", "2A": "2AC", "1A": "1AC",
        "budget": "Budget", "3star": "3-star", "4plus": "4-star+",
        "yes": "Haan", "no": "Nahi", "cheapest": "Jo sasta mile", ANY: "Aap decide karo",
        "travellers": "Travellers", "phone": "Phone", "services": "Services",
    },
    "en": {
        "flight": "Flight", "train": "Train", "hotel": "Hotel",
        "morning": "Morning", "afternoon": "Afternoon", "evening": "Evening", "night": "Night",
        "SL": "Sleeper", "3A": "3AC", "2A": "2AC", "1A": "1AC",
        "budget": "Budget", "3star": "3-star", "4plus": "4-star+",
        "yes": "Yes", "no": "No", "cheapest": "Cheapest", ANY: "You decide",
        "travellers": "Travellers", "phone": "Phone", "services": "Services",
    },
}

PROMPTS = {
    "hi": {
        "services": "Train, flight ya hotel book karwana hai? Ek ya zyada chuniye.",
        "flight_time": "Flight kis time chahiye? Subah, dopahar, shaam ya raat?",
        "flight_airline": "Koi khaas airline, ya jo sasta mile?",
        "train_class": "Train mein kaunsi class? Sleeper, 3AC, 2AC ya 1AC?",
        "train_time": "Train kis time chahiye? Subah, dopahar, shaam ya raat?",
        "train_tatkal": "Tatkal chalega?",
        "hotel_type": "Hotel kaisa chahiye? Budget, 3-star ya 4-star se upar?",
        "hotel_rooms": "Kitne kamre chahiye? 1 se 9.",
        "name_adult": "Yatri {n} ka naam?",
        "name_child": "Bachche {n} ka naam?",
        "travellers_intro": "Ab yatriyon ke naam aur umar.",
        "age": "{name} ki umar?",
        "age_child_check": "{name} ki umar {age}? Ye bachche ki jagah hai. Sahi hai?",
        "age_adult_check": "{name} ki umar {age}? Ye bade yatri ki jagah hai. Sahi hai?",
        "phone": "Ek mobile number boliye, 10 digit ka.",
        "phone_ok": "Number: {digits}. Sahi hai?",
        "review": "Sahi hai?",
        "review_screen": "Sab details check kijiye.",
        "change": "Kya badalna hai? Flight, train, hotel, travellers ya phone?",
    },
    "en": {
        "services": "Flight, train or hotel? Pick one or more.",
        "flight_time": "What time for the flight? Morning, afternoon, evening or night?",
        "flight_airline": "Any particular airline, or the cheapest?",
        "train_class": "Which train class? Sleeper, 3AC, 2AC or 1AC?",
        "train_time": "What time for the train? Morning, afternoon, evening or night?",
        "train_tatkal": "Is Tatkal okay?",
        "hotel_type": "What kind of hotel? Budget, 3-star or 4-star and above?",
        "hotel_rooms": "How many rooms? 1 to 9.",
        "name_adult": "Traveller {n}'s name?",
        "name_child": "Child {n}'s name?",
        "travellers_intro": "Now the travellers' names and ages.",
        "age": "How old is {name}?",
        "age_child_check": "{name} is {age}? This is a child's place. Is that right?",
        "age_adult_check": "{name} is {age}? This is an adult's place. Is that right?",
        "phone": "Please give one mobile number, 10 digits.",
        "phone_ok": "Number: {digits}. Is that right?",
        "review": "Is that right?",
        "review_screen": "Please check the details.",
        "change": "What should I change? Flight, train, hotel, travellers or phone?",
    },
    "bn": {'services': "ট্রেন, ফ্লাইট নাকি হোটেল বুক করবেন? এক বা একাধিক বেছে নিন।",
           'flight_time': "ফ্লাইট কখন চাই? সকাল, দুপুর, সন্ধ্যা নাকি রাত?",
           'flight_airline': "কোনো নির্দিষ্ট এয়ারলাইন, নাকি যেটা সবচেয়ে সস্তা?",
           'train_class': "ট্রেনে কোন ক্লাস? স্লিপার, 3AC, 2AC নাকি 1AC?",
           'train_time': "ট্রেন কখন চাই? সকাল, দুপুর, সন্ধ্যা নাকি রাত?",
           'train_tatkal': "তৎকাল চলবে?",
           'hotel_type': "কেমন হোটেল চাই? বাজেট, 3-star নাকি 4-star বা তার উপরে?",
           'hotel_rooms': "কয়টা রুম লাগবে? 1 থেকে 9।",
           'name_adult': "যাত্রী {n}-এর নাম?",
           'name_child': "বাচ্চা {n}-এর নাম?",
           'travellers_intro': "এবার যাত্রীদের নাম আর বয়স।",
           'age': "{name}-এর বয়স কত?",
           'age_child_check': "{name}-এর বয়স {age}? এটা বাচ্চার জায়গা। ঠিক আছে?",
           'age_adult_check': "{name}-এর বয়স {age}? এটা বড়দের জায়গা। ঠিক আছে?",
           'phone': "একটা মোবাইল নম্বর বলুন, 10 সংখ্যার।",
           'phone_ok': "নম্বর: {digits}। ঠিক আছে?",
           'review': "ঠিক আছে?",
           'review_screen': "সব তথ্য দেখে নিন।",
           'change': "কী বদলাতে হবে? ফ্লাইট, ট্রেন, হোটেল, যাত্রী নাকি ফোন?"},
}

ERRORS = {
    "hi": {
        "services_empty": "Kam se kam ek chuniye: flight, train ya hotel.",
        "choice_invalid": "Samajh nahi aaya.",
        "name_invalid": "Naam mein sirf akshar ho sakte hain, 2 se 60 tak.",
        "name_script": "Naam English ya Hindi mein likhiye.",
        "airline_invalid": "Airline ka naam sirf aksharon mein boliye.",
        "airline_script": "Airline ka naam English ya Hindi mein likhiye.",
        "airline_name_needed": "Kaunsi airline?",
        "age_mismatch": "Trip ke adult aur child ages check karke confirm kijiye.",
        "age_invalid": "Umar 0 se 110 ke beech ek poora number boliye.",
        "rooms_invalid": "Kamre 1 se 9 tak ho sakte hain.",
        "phone_invalid": "Ye number sahi nahi lagta. 10 digit ka mobile number boliye, jo 6, 7, 8 ya 9 se shuru ho.",
        "decide_not_allowed": "Ye aapko batana hoga.",
        "stale": "Ye sawaal badal gaya hai.",
        "trip_past": "Ye trip khatam ho chuki hai.",
        "save_failed": "Request save nahi ho payi. Thodi der baad phir try kijiye.",
        "no_travellers": "Is trip mein koi yatri nahi hai.",
    },
    "en": {
        "services_empty": "Pick at least one: flight, train or hotel.",
        "choice_invalid": "I didn't get that.",
        "name_invalid": "A name can only have letters, 2 to 60 of them.",
        "name_script": "Please write the name in English or Hindi.",
        "airline_invalid": "Please say the airline's name in letters only.",
        "airline_script": "Please write the airline's name in English or Hindi.",
        "airline_name_needed": "Which airline?",
        "age_mismatch": "Check and confirm ages that differ from the trip’s adult and child categories.",
        "age_invalid": "Please give an age as a whole number from 0 to 110.",
        "rooms_invalid": "Rooms can be 1 to 9.",
        "phone_invalid": "That number doesn't look right. Please give a 10-digit mobile number starting with 6, 7, 8 or 9.",
        "decide_not_allowed": "I need this one from you.",
        "stale": "This question has changed.",
        "trip_past": "This trip is already over.",
        "save_failed": "The request couldn't be saved. Please try again in a little while.",
        "no_travellers": "This trip has no travellers.",
    },
    "bn": {'services_empty': "অন্তত একটা বেছে নিন: ফ্লাইট, ট্রেন বা হোটেল।",
           'choice_invalid': "বুঝতে পারলাম না।",
           'name_invalid': "নামে শুধু অক্ষর থাকতে পারে, 2 থেকে 60টা।",
           'name_script': "নামটা ইংরেজি, হিন্দি বা বাংলায় লিখুন।",
           'airline_invalid': "এয়ারলাইনের নামটা শুধু অক্ষরে বলুন।",
           'airline_script': "এয়ারলাইনের নামটা ইংরেজি, হিন্দি বা বাংলায় লিখুন।",
           'airline_name_needed': "কোন এয়ারলাইন?",
           'age_mismatch': "ট্রিপের বড়দের আর বাচ্চাদের হিসেবের সঙ্গে যে বয়সগুলো মিলছে না, সেগুলো দেখে কনফার্ম করুন।",
           'age_invalid': "বয়সটা 0 থেকে 110-এর মধ্যে একটা পূর্ণ সংখ্যায় বলুন।",
           'rooms_invalid': "রুম 1 থেকে 9টা হতে পারে।",
           'phone_invalid': "নম্বরটা ঠিক মনে হচ্ছে না। 6, 7, 8 বা 9 দিয়ে শুরু হওয়া 10 সংখ্যার মোবাইল নম্বর বলুন।",
           'decide_not_allowed': "এটা আপনাকেই বলতে হবে।",
           'stale': "এই প্রশ্নটা বদলে গেছে।",
           'trip_past': "এই ট্রিপ শেষ হয়ে গেছে।",
           'save_failed': "অনুরোধটা সেভ করা গেল না। একটু পরে আবার চেষ্টা করুন।",
           'no_travellers': "এই ট্রিপে কোনো যাত্রী নেই।"},
}


class BookingError(ValueError):
    """A refused action (past trip, no travellers). The code is safe to show; the text never quotes the user."""

    def __init__(self, code: str):
        super().__init__(ERRORS["en"].get(code, code))
        self.code = code


@dataclass
class BookingState:
    trip_id: str
    adults: int
    children: int
    services: List[str] = field(default_factory=list)
    answers: Dict[str, Any] = field(default_factory=dict)       # question id -> value ("any" = "aap decide karo")
    travellers: List[Dict[str, Any]] = field(default_factory=list)  # one per person: adults first, then children
    phone: Optional[str] = None                                 # 10 digits
    phone_ok: bool = False                                      # set ONLY after the digit-by-digit read-back got a yes
    age_check: Optional[int] = None                             # an age waiting for "sahi hai?" (adult < 18 / child 18+)
    account_name: Optional[str] = None                          # offered for the first traveller (yes / no)
    choosing_change: bool = False                               # "nahi" at the review: which part to change?
    finished: bool = False
    editing_services: bool = False                              # Back / "change services": the choice is shown again
    voice_lang: str = "hi"                                      # the language of the sentence that started the voice flow
    age_guess: Optional[int] = None                             # voice: two ages said ("25, 75"): "Umar 75 hai?" asked
    airline_guess: Optional[str] = None                         # voice: an airline not in AIRLINES: "<x> airline? Sahi hai?"
    misses: int = 0                                             # voice: answers not understood for miss_question
    miss_question: Optional[str] = None
    decide_offer: Optional[str] = None                          # voice: "Kya main 'aap decide karo' maan loon?" asked
    voice_conversation: Optional[str] = None                    # the voice conversation whose last reply asked a question
    voice_asked_at: float = 0.0

    def traveller_count(self) -> int:
        return self.adults + self.children


# ---------------- Redis

def _key(user_id: str, trip_id: str) -> str:
    return f"booking:flow:{user_id}:{trip_id}"


def load(redis_conn, user_id: str, trip_id: str) -> Optional[BookingState]:
    try:
        raw = redis_conn.get(_key(user_id, trip_id))
        if not raw:
            return None
        data = json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw)
        return BookingState(**{k: v for k, v in data.items() if k in BookingState.__dataclass_fields__})
    except Exception:
        return None


def save(redis_conn, user_id: str, state: BookingState) -> None:
    redis_conn.setex(_key(user_id, state.trip_id), FLOW_TTL_SECONDS, json.dumps(asdict(state)))


def delete(redis_conn, user_id: str, trip_id: str) -> None:
    try:
        redis_conn.delete(_key(user_id, trip_id))
    except Exception:
        pass


def log_event(event: str, state: Optional[BookingState] = None, **flags: Any) -> None:
    """Flags and counts only. Never names, ages, phone numbers or words."""
    parts = [f"event={event}"]
    if state is not None:
        parts.append(f"services={len(state.services)} travellers={state.traveller_count()}")
    parts += [f"{k}={str(v).lower() if isinstance(v, bool) else v}" for k, v in flags.items()]
    logger.info("[BOOKING FLOW] %s", " ".join(parts))


# ---------------- validation (shared by screen and voice)

NAME_PUNCTUATION = " .-'"


def _is_letter(ch: str) -> bool:
    return unicodedata.category(ch)[0] in "LM"


def _allowed_letter(ch: str, lang: Optional[str] = None) -> bool:
    """Latin (with accents) or Devanagari letters and vowel marks only. Any other script (Ol Chiki, Bengali, Tamil...)
    is refused: speech-to-text sometimes writes a Hindi name in a script the app can't read back.
    Exception: a booking whose voice language is Bengali (lang "bn", feat/bengali) also takes Bengali letters, since
    its speech-to-text is pinned to Bengali and writes names in Bangla script."""
    if "\u0900" <= ch <= "\u097f":
        return _is_letter(ch)
    if lang == "bn" and "\u0980" <= ch <= "\u09ff":
        return _is_letter(ch)
    if (span := script_range(lang)) is not None and span[0] <= ord(ch) <= span[1]:     # a language added by a pack
        return _is_letter(ch)
    if "\u0300" <= ch <= "\u036f":                 # combining accents (Latin)
        return True
    return _is_letter(ch) and unicodedata.name(ch, "").startswith("LATIN")


def name_problem(raw: Any, max_chars: int = NAME_MAX, lang: Optional[str] = None) -> Optional[str]:
    """None when the name is fine; "script" for letters outside Latin / Devanagari (and Bengali for a Bengali voice
    booking); "invalid" otherwise."""
    if not isinstance(raw, str):
        return "invalid"
    text = " ".join(unicodedata.normalize("NFC", raw).split())
    if any(_is_letter(ch) and not _allowed_letter(ch, lang) for ch in text):
        return "script"
    if not (NAME_MIN <= len(text) <= max_chars):
        return "invalid"
    if any(not (_is_letter(ch) or ch in NAME_PUNCTUATION) for ch in text):
        return "invalid"
    if sum(1 for ch in text if unicodedata.category(ch)[0] == "L") < 2:
        return "invalid"
    return None


# ---------------- airlines: the known Indian airlines and how they are said / typed (voice adds STT mishearings)

AIRLINES: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("Air India Express", ("air india express", "airindia express", "ai express", "एयर इंडिया एक्सप्रेस",
                           "एअर इंडिया एक्सप्रेस")),
    ("Air India", ("air india", "airindia", "air indiya", "एयर इंडिया", "एअर इंडिया", "एयरइंडिया")),
    ("IndiGo", ("indigo", "indi go", "indigo airlines", "इंडिगो", "इंडीगो", "इण्डिगो", "इंडी गो")),
    ("SpiceJet", ("spicejet", "spice jet", "spice", "स्पाइसजेट", "स्पाइस जेट", "स्पाइस")),
    ("Akasa Air", ("akasa", "akasa air", "aakasa", "akasha air", "aakasa air", "आकासा", "अकासा", "आकासा एयर",
                   "अकासा एयर", "आकाशा एयर")),
    ("Alliance Air", ("alliance air", "alliance", "एलायंस एयर", "अलायंस एयर", "एलायंस", "अलायंस")),
    ("Star Air", ("star air", "starair", "स्टार एयर")),
    ("Fly91", ("fly91", "fly 91", "fly ninety one", "flyninetyone", "फ्लाई 91", "फ्लाई नाइंटी वन")),
)
_AIRLINE_SUFFIX = ("airlines", "airline", "airways", "एयरलाइंस", "एयरलाइन", "एयरवेज")


def _airline_key(text: str) -> str:
    kept = [ch if unicodedata.category(ch)[0] in "LMN" else " " for ch in unicodedata.normalize("NFC", text or "").lower()]
    words = "".join(kept).split()
    while words and words[-1] in _AIRLINE_SUFFIX:
        words = words[:-1]
    return " ".join(words)


_AIRLINE_KEYS = {_airline_key(alias): name for name, aliases in AIRLINES for alias in aliases + (name,)}


def airline_name(value: Any) -> Optional[str]:
    """The airline's normal name ("IndiGo") when the whole answer is one of its known forms ("indigo", "इंडिगो",
    "Spice Jet airlines"); None otherwise."""
    if not isinstance(value, str):
        return None
    k = _airline_key(value)
    return _AIRLINE_KEYS.get(k) or _AIRLINE_KEYS.get(k.replace(" ", ""))


def clean_name(raw: Any, max_chars: int = NAME_MAX, lang: Optional[str] = None) -> Optional[str]:
    """Latin or Devanagari letters, spaces and . - ' only, 2..max_chars characters, at least 2 letters."""
    if name_problem(raw, max_chars, lang) is not None:
        return None
    return " ".join(unicodedata.normalize("NFC", raw).split())


def _ascii_digits(text: str) -> str:
    out = []
    for ch in text:
        if ch.isdigit():
            try:
                out.append(str(unicodedata.digit(ch)))
            except (TypeError, ValueError):
                return ""
    return "".join(out)


def normalize_phone(raw: Any) -> Optional[str]:
    """Indian mobile: 10 digits starting 6-9, optional +91 / 91 / 0 prefix. Anything but digits, spaces, '+', '-'
    and brackets is refused (letters are never dropped silently)."""
    if isinstance(raw, int):
        raw = str(raw)
    if not isinstance(raw, str) or not raw.strip():
        return None
    text = raw.strip()
    if any(not (ch.isdigit() or ch in " +-()") for ch in text):
        return None
    digits = _ascii_digits(text)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) != 10 or digits[0] not in "6789":
        return None
    return digits


def parse_age(raw: Any) -> Optional[int]:
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        n = raw
    elif isinstance(raw, str) and raw.strip() and all(ch.isdigit() for ch in raw.strip()):
        n = int(_ascii_digits(raw.strip()))
    else:
        return None
    return n if 0 <= n <= AGE_MAX else None


def spaced_digits(phone: str) -> str:
    """Digit by digit, in two groups: "9 8 7 6 5, 4 3 2 1 0"."""
    return f"{' '.join(phone[:5])}, {' '.join(phone[5:])}"


# ---------------- the questions (order decides the flow)

def question_ids(s: BookingState) -> List[str]:
    q = ["services"]
    for svc in SERVICES:
        if svc in s.services:
            q += SERVICE_QUESTIONS[svc]
    for i in range(s.traveller_count()):
        q += [f"t{i}_name", f"t{i}_age"]
    return q + ["phone", "phone_ok", "review"]


def _traveller(qid: str) -> Optional[Tuple[int, str]]:
    m = re.fullmatch(r"t(\d+)_(name|age)", qid)
    return (int(m.group(1)), m.group(2)) if m else None


def is_answered(s: BookingState, qid: str) -> bool:
    if qid == "services":
        return bool(s.services)
    t = _traveller(qid)
    if t:
        i, part = t
        return i < len(s.travellers) and s.travellers[i].get(part) is not None
    if qid == "phone":
        return s.phone is not None
    if qid == "phone_ok":
        return s.phone_ok
    if qid == "review":
        return s.finished
    return qid in s.answers


def base_question(s: BookingState) -> str:
    if s.editing_services:
        return "services"
    for qid in question_ids(s):
        if not is_answered(s, qid):
            return qid
    return "review"


def current_question(s: BookingState) -> str:
    """The question on screen / asked by voice now, including the small yes/no sub-steps."""
    qid = base_question(s)
    if s.age_check is not None and (_traveller(qid) or (0, ""))[1] == "age":
        return qid + "_confirm"
    if qid == "review" and s.choosing_change:
        return "change"
    return qid


ELDERLY_AGE = 60                                # a traveller this old or older: the partner gets a room note


def older_travellers(s: BookingState) -> int:
    return sum(1 for t in s.travellers if isinstance(t.get("age"), int) and t["age"] >= ELDERLY_AGE)


def partner_notes(s: BookingState, lang: str = "hi") -> List[str]:
    """Notes for the booking partner, derived by CODE from the ages (never asked as a separate question)."""
    n = older_travellers(s)
    if not n:
        return []
    if (hook := fn("booking_flow.partner_notes", lang)) is not None:
        return [hook(n, ELDERLY_AGE)]
    if lang == "en":
        traveler = "traveler is" if n == 1 else "travelers are"
        return [f"{n} {traveler} aged {ELDERLY_AGE} or older. Please look for a ground-floor room or a hotel with an elevator."]
    return [f"{n} yatri {ELDERLY_AGE} saal ya usse upar hain; lift ya ground floor wala kamra dekhein."]


def _is_child(s: BookingState, i: int) -> bool:
    return i >= s.adults


def _person_label(s: BookingState, i: int, lang: str) -> str:
    name = (s.travellers[i].get("name") if i < len(s.travellers) else None)
    if name:
        return name
    if _is_child(s, i):
        return lt("booking_flow.person_label.1", lang, {"hi": "Bachcha {n}", "bn": "বাচ্চা {n}", "en": "Child {n}"}, n=i - s.adults + 1).format(n=i - s.adults + 1)
    return lt("booking_flow.person_label.2", lang, {"hi": "Yatri {n}", "bn": "যাত্রী {n}", "en": "Traveller {n}"}, n=i + 1).format(n=i + 1)


# ---------------- applying answers

@dataclass
class Outcome:
    ok: bool
    error: Optional[str] = None      # an ERRORS code
    finished: bool = False
    request: Optional[Dict[str, Any]] = None   # the saved booking request (stage 3), at the final confirmation


def _drop_service_answers(s: BookingState, svc: str) -> None:
    for qid in SERVICE_QUESTIONS[svc]:
        s.answers.pop(qid, None)


def _reset_travellers(s: BookingState) -> None:
    s.travellers = [{"name": None, "age": None} for _ in range(s.traveller_count())]
    s.age_check = None


def change_part(s: BookingState, part: str) -> bool:
    """Review: clear one part only; the flow asks it again and comes back to the review by itself.
    "traveller:N" clears one traveller's name and age (the review screen's per-traveller edit)."""
    one = re.fullmatch(r"traveller:(\d+)", part or "")
    if one and int(one.group(1)) < len(s.travellers):
        i = int(one.group(1))
        s.choosing_change = False
        s.travellers[i] = {"name": None, "age": None}
        s.age_check = None
        return True
    if part not in CHANGE_PARTS:
        return False
    s.choosing_change = False
    if part == "services":
        s.editing_services = True
    elif part in SERVICE_QUESTIONS:
        if part not in s.services:
            s.services = [x for x in SERVICES if x in s.services or x == part]
        _drop_service_answers(s, part)
    elif part == "travellers":
        _reset_travellers(s)
    elif part == "phone":
        s.phone, s.phone_ok = None, False
    return True


def _details_question(qid: str) -> bool:
    return qid in ("phone", "phone_ok") or _traveller(qid.removesuffix("_confirm")) is not None


def _apply_details(s: BookingState, value: Any) -> Outcome:
    entries = value.get("travellers")
    if not isinstance(entries, list) or len(entries) != s.traveller_count():
        return Outcome(False, "choice_invalid")
    raw_phone = value.get("phone")
    phone = normalize_phone(raw_phone) if isinstance(raw_phone, (str, int)) else None
    if not phone:
        return Outcome(False, "phone_invalid")

    travellers = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            return Outcome(False, "choice_invalid")
        name = entry.get("name")
        problem = name_problem(name) if isinstance(name, str) else "invalid"
        if problem:
            return Outcome(False, "name_script" if problem == "script" else "name_invalid")
        age = parse_age(entry.get("age"))
        if age is None:
            return Outcome(False, "age_invalid")
        if _is_child(s, index) != (age < ADULT_AGE) and value.get("confirmAgeMismatch") is not True:
            return Outcome(False, "age_mismatch")
        travellers.append({"name": clean_name(name), "age": age})

    s.travellers = travellers
    s.phone, s.phone_ok = phone, True
    s.age_check = s.age_guess = None
    return Outcome(True)


def apply_answer(s: BookingState, question: str, value: Any) -> Outcome:
    """The ONE place answers are checked. `question` must be the current question (a stale screen is refused)."""
    qid = current_question(s)
    if question == "traveler_details" and isinstance(value, dict):
        if s.finished or not (_details_question(qid) or qid == "review"):
            return Outcome(False, "stale")
        return _apply_details(s, value)
    if question == "traveler_details_back" and _details_question(qid):
        previous = [key for key in question_ids(s) if key != "services" and not _details_question(key) and key != "review"]
        if not previous:
            return Outcome(False, "stale")
        s.answers.pop(previous[-1], None)
        s.age_check = s.age_guess = None
        return Outcome(True)
    if question != qid:
        return Outcome(False, "stale")
    t = _traveller(qid)

    if qid == "services":
        chosen = value if isinstance(value, list) else [value]
        chosen = [x for x in SERVICES if x in chosen]
        if not chosen:
            return Outcome(False, "services_empty")
        s.services = chosen
        s.editing_services = False
        for svc in SERVICES:
            if svc not in chosen:
                _drop_service_answers(s, svc)
        return Outcome(True)

    if qid == "flight_airline":
        if value in ("cheapest", ANY):
            s.answers[qid] = value
            return Outcome(True)
        known = airline_name(value)
        if known:                                   # stored (and shown / spoken) by its normal name
            s.answers[qid] = known
            return Outcome(True)
        problem = name_problem(value, AIRLINE_MAX, s.voice_lang)
        if problem:
            return Outcome(False, "airline_script" if problem == "script" else "airline_invalid")
        name = clean_name(value, AIRLINE_MAX, s.voice_lang)
        s.answers[qid] = name
        return Outcome(True)

    if isinstance(value, str):
        window = TIME_WINDOW.fullmatch(value) if qid in ("flight_time", "train_time") else None
        if (window and window[1] != window[2]) or (qid == "hotel_type" and HOTEL_RATING.fullmatch(value)):
            s.answers[qid] = value
            return Outcome(True)

    if qid in CHOICES:
        if value != ANY and value not in CHOICES[qid]:
            return Outcome(False, "choice_invalid")
        s.answers[qid] = value
        return Outcome(True)

    if qid == "hotel_rooms":
        if value == ANY:
            s.answers[qid] = ANY
            return Outcome(True)
        n = parse_age(value)
        if n is None or not 1 <= n <= MAX_ROOMS:
            return Outcome(False, "rooms_invalid")
        s.answers[qid] = n
        return Outcome(True)

    if t and t[1] == "name":
        i = t[0]
        if value == ANY:
            return Outcome(False, "decide_not_allowed")
        problem = name_problem(value, lang=s.voice_lang)
        if problem:
            return Outcome(False, "name_script" if problem == "script" else "name_invalid")    # never stored
        s.travellers[i]["name"] = clean_name(value, lang=s.voice_lang)
        return Outcome(True)

    if t and t[1] == "age":
        i = t[0]
        if value == ANY:
            return Outcome(False, "decide_not_allowed")
        age = parse_age(value)
        if age is None:
            return Outcome(False, "age_invalid")
        child = _is_child(s, i)
        if (child and age >= ADULT_AGE) or (not child and age < ADULT_AGE):
            s.age_check = age                       # ask once: "sahi hai?"
            return Outcome(True)
        s.travellers[i]["age"] = age
        return Outcome(True)

    if qid.endswith("_age_confirm"):
        i = (_traveller(qid[: -len("_confirm")]) or (0, ""))[0]
        if value == "yes":
            s.travellers[i]["age"] = s.age_check
            s.age_check = None
            return Outcome(True)
        if value == "no":
            s.age_check = None
            return Outcome(True)
        return Outcome(False, "choice_invalid")

    if qid == "phone":
        if value == ANY:
            return Outcome(False, "decide_not_allowed")
        phone = normalize_phone(value)
        if not phone:
            return Outcome(False, "phone_invalid")
        s.phone, s.phone_ok = phone, False
        return Outcome(True)

    if qid == "phone_ok":
        if value == "yes":
            s.phone_ok = True
            return Outcome(True)
        if value == "no":
            s.phone = None
            return Outcome(True)
        return Outcome(False, "choice_invalid")

    if qid == "review":
        if value == "yes":
            s.finished = True
            return Outcome(True, finished=True)
        if value == "no":
            s.choosing_change = True
            return Outcome(True)
        if isinstance(value, str) and value.startswith("change:") and change_part(s, value[len("change:"):]):
            return Outcome(True)
        return Outcome(False, "choice_invalid")

    if qid == "change":
        part = value[len("change:"):] if isinstance(value, str) and value.startswith("change:") else value
        if isinstance(part, str) and change_part(s, part):
            return Outcome(True)
        return Outcome(False, "choice_invalid")

    return Outcome(False, "choice_invalid")


def go_back(s: BookingState) -> bool:
    """Back button: the previous question is asked again (its answer is cleared)."""
    if s.age_check is not None:
        s.age_check = None
        return True
    if s.choosing_change:
        s.choosing_change = False
        return True
    if s.editing_services:
        return False
    order = question_ids(s)
    k = order.index(base_question(s))
    if k == 0:
        return False
    prev = order[k - 1]
    t = _traveller(prev)
    if prev == "services":
        s.editing_services = True               # the earlier choice stays selected on the screen
    elif t:
        s.travellers[t[0]][t[1]] = None
    elif prev == "phone":
        s.phone, s.phone_ok = None, False
    elif prev == "phone_ok":
        s.phone_ok = False
    else:
        s.answers.pop(prev, None)
    return True


# ---------------- texts and the screen's view

def _value_label(value: Any, lang: str) -> str:
    if isinstance(value, str):
        if rating := HOTEL_RATING.fullmatch(value):
            return rating[1] + (" star" if rating[1] == "1" else " stars")
        if (window := TIME_WINDOW.fullmatch(value)) and window[2] < window[1]:
            return value + (" (agle din)" if lang == "hi" else " (+1 day)")
    if isinstance(value, int):
        return str(value)
    return LABELS[screen_lang(lang)].get(value, str(value))     # labels: hi / en; Bengali -> English


def summary_lines(s: BookingState, lang: str) -> List[Dict[str, str]]:
    lang = screen_lang(lang)     # on screen: Bengali -> English
    L = LABELS[lang]
    hi = lang == "hi"
    lines: List[Dict[str, str]] = []
    a = s.answers
    if "flight" in s.services:
        airline = a.get("flight_airline")
        lines.append({"part": "flight", "label": L["flight"], "text": ", ".join([
            f"{'Time' if not hi else 'Samay'}: {_value_label(a.get('flight_time'), lang)}",
            f"Airline: {_value_label(airline, lang)}"])})
    if "train" in s.services:
        lines.append({"part": "train", "label": L["train"], "text": ", ".join([
            f"Class: {_value_label(a.get('train_class'), lang)}",
            f"{'Time' if not hi else 'Samay'}: {_value_label(a.get('train_time'), lang)}",
            f"Tatkal: {_value_label(a.get('train_tatkal'), lang)}"])})
    if "hotel" in s.services:
        hotel = {"part": "hotel", "label": L["hotel"], "text": ", ".join([
            f"{'Type' if not hi else 'Prakaar'}: {_value_label(a.get('hotel_type'), lang)}",
            f"{'Rooms' if not hi else 'Kamre'}: {_value_label(a.get('hotel_rooms'), lang)}"])}
        notes = partner_notes(s, lang)
        if notes:
            hotel["note"] = " ".join(notes)     # under the hotel summary only
        lines.append(hotel)
    for i, t in enumerate(s.travellers):         # one line per traveller, each with its own edit
        label = (f"Bachcha {i - s.adults + 1}" if hi else f"Child {i - s.adults + 1}") if _is_child(s, i) \
            else (f"Yatri {i + 1}" if hi else f"Traveller {i + 1}")
        lines.append({"part": f"traveller:{i}", "label": label, "text": f"{t.get('name')} ({t.get('age')})"})
    lines.append({"part": "phone", "label": L["phone"], "text": f"{s.phone[:5]} {s.phone[5:]}" if s.phone else "—"})
    return lines


_SPOKEN = {
    "hi": {"morning": "subah", "afternoon": "dopahar", "evening": "shaam", "night": "raat", ANY: "jo mile",
           "SL": "sleeper", "3A": "3AC", "2A": "2AC", "1A": "1AC", "budget": "budget", "3star": "3-star",
           "4plus": "4-star ya upar", "cheapest": "sasti", "tatkal_yes": "Tatkal chalega", "tatkal_no": "Tatkal nahi",
           "room": "kamra", "rooms": "kamre", "traveller": "yatri", "travellers": "yatri",
           "consent": "Details booking partner ko bheji jayengi."},
    "en": {"morning": "morning", "afternoon": "afternoon", "evening": "evening", "night": "night", ANY: "any",
           "SL": "sleeper", "3A": "3AC", "2A": "2AC", "1A": "1AC", "budget": "budget", "3star": "3-star",
           "4plus": "4-star or above", "cheapest": "cheapest", "tatkal_yes": "Tatkal okay", "tatkal_no": "no Tatkal",
           "room": "room", "rooms": "rooms", "traveller": "traveller", "travellers": "travellers",
           "consent": "Details go to our booking partner."},
    "bn": {'morning': "সকাল",
           'afternoon': "দুপুর",
           'evening': "সন্ধ্যা",
           'night': "রাত",
           ANY: "যেটা পাওয়া যায়",
           'SL': "স্লিপার",
           '3A': "3AC",
           '2A': "2AC",
           '1A': "1AC",
           'budget': "বাজেট",
           '3star': "3-star",
           '4plus': "4-star বা তার উপরে",
           'cheapest': "সবচেয়ে সস্তা",
           'tatkal_yes': "তৎকাল চলবে",
           'tatkal_no': "তৎকাল নয়",
           'room': "রুম",
           'rooms': "রুম",
           'traveller': "জন যাত্রী",
           'travellers': "জন যাত্রী",
           'consent': "তথ্য আমাদের বুকিং পার্টনারের কাছে যাবে।"},
}
_HI_COUNT = ["", "ek", "do", "teen", "chaar", "paanch", "chhe", "saat", "aath", "nau", "das"]


def _count_words(n: int, lang: str) -> str:
    return _HI_COUNT[n] if lang == "hi" and 0 < n < len(_HI_COUNT) else str(n)


def spoken_review(s: BookingState, lang: str) -> str:
    """Natural and short (about 25 words) for voice: no "key: value", no names; "aap decide karo" is "jo mile".
    The screen shows the full review with names."""
    W = _SPOKEN[lang]
    a = s.answers
    say = lambda v: W.get(v, _value_label(v, lang))  # noqa: E731

    def joined(*vals: Any) -> str:
        words = [say(v) for v in vals if v is not None]
        uniq = [w for k, w in enumerate(words) if w not in words[:k]]   # "jo mile, jo mile" -> "jo mile"
        return ", ".join(uniq)

    parts: List[str] = []
    if "flight" in s.services:
        airline = a.get("flight_airline")
        named = airline not in (None, ANY, "cheapest")
        head = (lt("booking_flow.spoken_review.1", lang, {"hi": "Sasti flight", "bn": "সবচেয়ে সস্তা flight", "en": "Cheapest flight"})
                if airline == "cheapest" else "Flight")
        parts.append(f"{head} {joined(a.get('flight_time'))}" + (f", {airline}." if named else "."))
    if "train" in s.services:
        tatkal = {"yes": W["tatkal_yes"], "no": W["tatkal_no"]}.get(a.get("train_tatkal"))
        parts.append(f"Train {joined(a.get('train_class'), a.get('train_time'))}" + (f", {tatkal}." if tatkal else "."))
    if "hotel" in s.services:
        rooms = a.get("hotel_rooms")
        room_text = f", {_count_words(rooms, lang)} {W['room'] if rooms == 1 else W['rooms']}" if isinstance(rooms, int) else ""
        parts.append(f"Hotel {joined(a.get('hotel_type'))}{room_text}.")
    n = s.traveller_count()
    who = f"{_count_words(n, lang)} {W['traveller'] if n == 1 else W['travellers']}."
    parts.append(who[0].upper() + who[1:])
    if s.phone:
        parts.append(f"Phone {s.phone[:5]} {s.phone[5:]}.")
    parts.append(W["consent"])
    return " ".join(parts)


def prompt_for(s: BookingState, qid: str, lang: str, spoken: bool = False) -> str:
    P = PROMPTS[lang]
    t = _traveller(qid)
    if t and t[1] == "name":
        i = t[0]
        if _is_child(s, i):
            return P["name_child"].format(n=i - s.adults + 1)
        return P["name_adult"].format(n=i + 1)
    if t and t[1] == "age":
        return P["age"].format(name=_person_label(s, t[0], lang))
    if qid.endswith("_age_confirm"):
        i = (_traveller(qid[: -len("_confirm")]) or (0, ""))[0]
        key = "age_child_check" if _is_child(s, i) else "age_adult_check"
        return P[key].format(name=_person_label(s, i, lang), age=s.age_check)
    if qid == "phone_ok":
        return P["phone_ok"].format(digits=spaced_digits(s.phone or ""))
    if qid == "review":
        if not spoken:
            return P["review_screen"]             # the screen shows the summary and the consent line under it
        return f"{spoken_review(s, lang)} {P['review']}"
    return P[qid]


def _choices(s: BookingState, qid: str, lang: str) -> List[Dict[str, str]]:
    L = LABELS[screen_lang(lang)]     # buttons on screen: Bengali -> English
    if qid == "services":
        return [{"value": x, "label": L[x]} for x in SERVICES]
    if qid == "flight_airline":
        return [{"value": "cheapest", "label": L["cheapest"]}, {"value": ANY, "label": L[ANY]}]
    if qid in CHOICES:
        return [{"value": x, "label": L[x]} for x in CHOICES[qid]] + [{"value": ANY, "label": L[ANY]}]
    if qid == "hotel_rooms":
        return [{"value": str(n), "label": str(n)} for n in range(1, MAX_ROOMS + 1)] + [{"value": ANY, "label": L[ANY]}]
    if qid.endswith("_age_confirm") or qid == "phone_ok":
        return [{"value": "yes", "label": L["yes"]}, {"value": "no", "label": L["no"]}]
    if qid == "change":
        return [{"value": f"change:{p}", "label": L[p]} for p in CHANGE_PARTS]
    return []


def _kind(qid: str) -> str:
    t = _traveller(qid)
    if qid == "services":
        return "services"
    if t:
        return "name" if t[1] == "name" else "age"
    if qid in ("phone", "review", "change"):
        return qid
    if qid.endswith("_age_confirm") or qid == "phone_ok":
        return "yesno"
    return "choice"


def _section(s: BookingState, qid: str) -> Tuple[int, int]:
    sections = ["services"] + [x for x in SERVICES if x in s.services] + ["travellers", "phone", "review"]
    if qid == "services":
        name = "services"
    elif _traveller(qid) or qid.endswith("_age_confirm"):
        name = "travellers"
    elif qid in ("phone", "phone_ok"):
        name = "phone"
    elif qid in ("review", "change"):
        name = "review"
    else:
        name = next((svc for svc, qs in SERVICE_QUESTIONS.items() if qid in qs), "services")
    return sections.index(name) + 1, len(sections)


CARD_LABELS = {
    "hi": {"services": "Services", "flight_time": "Flight ka time", "flight_airline": "Airline", "train_class": "Train class",
           "train_time": "Train ka time", "train_tatkal": "Tatkal", "hotel_type": "Hotel type", "hotel_rooms": "Kamre",
           "phone": "Phone"},
    "en": {"services": "Services", "flight_time": "Flight time", "flight_airline": "Airline", "train_class": "Train class",
           "train_time": "Train time", "train_tatkal": "Tatkal", "hotel_type": "Hotel type", "hotel_rooms": "Rooms",
           "phone": "Phone"},
}
NOW_LABELS = {
    "hi": {"services": "kya book karna hai", "flight_time": "flight ka time", "flight_airline": "airline",
           "train_class": "train ki class", "train_time": "train ka time", "train_tatkal": "Tatkal",
           "hotel_type": "hotel ka type", "hotel_rooms": "kamre", "name": "{who} ka naam", "age": "{who} ki umar",
           "phone": "phone number", "phone_ok": "phone number check", "review": "sab check karein",
           "change": "kya badalna hai", "prefix": "Ab"},
    "en": {"services": "what to book", "flight_time": "flight time", "flight_airline": "airline",
           "train_class": "train class", "train_time": "train time", "train_tatkal": "Tatkal",
           "hotel_type": "hotel type", "hotel_rooms": "rooms", "name": "{who}'s name", "age": "{who}'s age",
           "phone": "phone number", "phone_ok": "phone number check", "review": "check everything",
           "change": "what to change", "prefix": "Now"},
}
EMPTY = "-"


def _row_key(qid: str) -> Optional[str]:
    """The card row a question fills (None for the review)."""
    if qid.endswith("_age_confirm"):
        qid = qid[: -len("_confirm")]
    t = _traveller(qid)
    if t:
        return f"traveller:{t[0]}"
    if qid in ("phone", "phone_ok"):
        return "phone"
    if qid in ("review", "change"):
        return None
    return qid


def card(s: BookingState, lang: str = "hi") -> Dict[str, Any]:
    lang = screen_lang(lang)     # the card is on screen: Bengali -> English
    """The live summary on the booking screen: every field of the chosen services, "-" until answered, the
    current one marked. Same Redis state as voice, so a voice answer shows up here after the refresh event."""
    C = CARD_LABELS[lang]
    qid = current_question(s)
    now_key = _row_key(qid)
    rows: List[Dict[str, Any]] = [{"key": "services", "label": C["services"],
                                   "value": ", ".join(LABELS[lang][x] for x in s.services) if s.services and not s.editing_services
                                   else EMPTY}]
    for svc in SERVICES:
        if svc in s.services:
            for q in SERVICE_QUESTIONS[svc]:
                v = s.answers.get(q)
                rows.append({"key": q, "label": C[q], "value": EMPTY if v is None else _value_label(v, lang)})
    for i, t in enumerate(s.travellers):
        name, age = t.get("name"), t.get("age")
        if name is None and age is None:
            value = EMPTY
        else:
            value = f"{name or EMPTY}, {age if age is not None else EMPTY}" + (" saal" if lang == "hi" and age is not None else "")
        rows.append({"key": f"traveller:{i}", "label": _person_label(BookingState(s.trip_id, s.adults, s.children), i, lang),
                     "value": value})
    rows.append({"key": "phone", "label": C["phone"], "value": f"{s.phone[:5]} {s.phone[5:]}" if s.phone else EMPTY})
    for r in rows:
        r["current"] = r["key"] == now_key
    N = NOW_LABELS[lang]
    t = _traveller(qid[: -len("_confirm")] if qid.endswith("_confirm") else qid)
    if t:
        who = _person_label(BookingState(s.trip_id, s.adults, s.children), t[0], lang)
        what = N["name" if t[1] == "name" else "age"].format(who=who)
    else:
        what = N.get(qid, "")
    return {"rows": rows, "now": f"{N['prefix']}: {what}" if what else ""}


def view(s: BookingState, lang: str = "hi", error: Optional[str] = None) -> Dict[str, Any]:
    """Everything the screen needs for the current step. No prices, no availability, no suggestions."""
    qid = current_question(s)
    step, total = _section(s, qid)
    t = _traveller(qid) or _traveller(qid[: -len("_confirm")] if qid.endswith("_confirm") else "")
    out: Dict[str, Any] = {
        "active": True,
        "tripId": s.trip_id,
        "question": qid,
        "kind": _kind(qid),
        "prompt": prompt_for(s, qid, lang),
        "choices": _choices(s, qid, lang),
        "allowText": qid in ("flight_airline",) or _kind(qid) in ("name", "age", "phone"),
        "selected": list(s.services) if qid == "services" else [],
        "progress": {"step": step, "total": total, "label": f"{step} of {total}"},
        "canBack": qid != "services" or s.choosing_change,
        "testNote": test_note(lang),
        "error": ERRORS[lang].get(error) if error else None,
        "errorCode": error,
        "card": card(s, lang),
    }
    if t:
        out["traveller"] = {"index": t[0] + 1, "isChild": _is_child(s, t[0]), "total": s.traveller_count()}
    if qid == "t0_name" and s.account_name and s.adults > 0:
        out["accountName"] = s.account_name     # the screen's optional "Mera naam" button (filled only on tap)
    if _details_question(qid) or qid == "review":
        out["travelDetails"] = {
            "travelers": [
                {"name": entry.get("name"), "age": entry.get("age"), "isChild": _is_child(s, index)}
                for index, entry in enumerate(s.travellers)
            ],
            "phone": s.phone,
        }
    if qid in ("flight_time", "train_time", "flight_airline", "hotel_type", "hotel_rooms"):
        out["currentAnswer"] = s.answers.get(qid)
    if qid in ("review", "change"):
        out["summary"] = summary_lines(s, lang)
        out["consent"] = CONSENT[screen_lang(lang)]
        out["partnerNotes"] = partner_notes(s, screen_lang(lang))     # on screen / to the partner: hi or en only
    return out


# ---------------- stage 3: the confirmed request (booking_requests)

SAVED = {"hi": "Aapki request save ho gayi hai: {no}. Abhi ye test hai, partner ko nahi bheji gayi.",
         "en": "Your request is saved: {no}. This is a test for now; it was not sent to the partner.", "bn": "আপনার অনুরোধ সেভ হয়েছে: {no}। এখন এটা পরীক্ষামূলক, পার্টনারের কাছে পাঠানো হয়নি।"}
# Stage 4 (BOOKING_NOTIFY_ENABLED=true): the wording follows notify_status; "bhej di gayi hai" only once really sent.
SENDING = {"hi": "Aapki request save ho gayi hai: {no}. Partner ko bhej rahe hain.",
           "en": "Your request is saved: {no}. We are sending it to the partner.", "bn": "আপনার অনুরোধ সেভ হয়েছে: {no}। পার্টনারের কাছে পাঠাচ্ছি।"}
SENT = {"hi": "Aapki request save ho gayi hai: {no}. Partner ko bhej di gayi hai, wo {hours} ghante mein sampark karenge.",
        "en": "Your request is saved: {no}. It has been sent to the partner; they will contact you within {hours} hours.", "bn": "আপনার অনুরোধ সেভ হয়েছে: {no}। পার্টনারের কাছে পাঠানো হয়েছে, ওঁরা {hours} ঘণ্টার মধ্যে যোগাযোগ করবেন।"}
SEND_FAILED = {"hi": "Request save hai ({no}), par partner ko bhejna nahi ho paya. Hum dobara koshish karenge.",
               "en": "Your request is saved ({no}), but sending it to the partner failed. We will try again.", "bn": "অনুরোধ সেভ হয়েছে ({no}), কিন্তু পার্টনারের কাছে পাঠানো যায়নি। আমরা আবার চেষ্টা করব।"}
NOTIFY_LINES = {   # the trip page's status card (the request number is on the line above)
    "hi": {"sending": "Partner ko bhej rahe hain…", "sent": "Partner ko bhej di gayi hai, wo {hours} ghante mein sampark karenge.",
           "failed": "Partner ko bhejna nahi ho paya. Hum dobara koshish karenge."},
    "en": {"sending": "Sending it to the partner…", "sent": "Sent to the partner; they will contact you within {hours} hours.",
           "failed": "Sending it to the partner failed. We will try again."},
}
ALREADY = {"hi": "Aapki request {no} pehle se save hai.", "en": "Your request {no} is already saved.", "bn": "আপনার অনুরোধ {no} আগে থেকেই সেভ করা আছে।"}
STATUS_LABELS = {
    "hi": {"new": "Save ho gayi", "contacted": "Partner ne sampark kiya", "booked": "Booking ho gayi", "cancelled": "Cancel"},
    "en": {"new": "Saved", "contacted": "Partner contacted you", "booked": "Booked", "cancelled": "Cancelled"},
}


class RequestExists(BookingError):
    """The trip already has an open request: no new flow."""

    def __init__(self, request: Dict[str, Any]):
        super().__init__("request_exists")
        self.request = request


def notify_enabled() -> bool:
    """BOOKING_NOTIFY_ENABLED (default false). Until the email step exists, never claim the request was sent."""
    return os.getenv("BOOKING_NOTIFY_ENABLED", "").strip().lower() == "true"


def test_note(lang: str = "hi") -> Optional[str]:
    """"Test version: kuch bheja nahi jayega" only while nothing is emailed."""
    return None if notify_enabled() else TEST_NOTE[screen_lang(lang)]


def notify_state(notify_status: Optional[str]) -> str:
    """off / sending / sent / failed, as the customer sees it (pending and sending both read "sending")."""
    if not notify_enabled() or notify_status in (None, "off"):
        return "off"
    return {"pending": "sending", "sending": "sending", "sent": "sent", "failed": "failed"}.get(notify_status, "sending")


def saved_text(request: Optional[Dict[str, Any]], lang: str) -> str:
    request = request or {}
    no = request.get("requestNo", "")
    state = request.get("notify") or "off"
    if not notify_enabled() or state == "off":
        return SAVED[lang].format(no=no)
    from booking_mail import reply_hours
    texts = {"sending": SENDING, "sent": SENT, "failed": SEND_FAILED}[state]
    return texts[lang].format(no=no, hours=reply_hours())


def already_text(request: Dict[str, Any], lang: str) -> str:
    return ALREADY[lang].format(no=request.get("requestNo", ""))


def _public(row, lang: str = "hi") -> Dict[str, Any]:
    """What the owner's screen / voice may show: number and status only (no names, ages or phone)."""
    from models_booking import OPEN_STATUSES
    out = {"requestNo": row.request_no, "status": row.status,
           "statusLabel": STATUS_LABELS[screen_lang(lang)].get(row.status, row.status), "open": row.status in OPEN_STATUSES,
           "createdAt": row.created_at.isoformat() if row.created_at else None}
    notify = notify_state(row.notify_status)
    out["notify"] = notify
    if notify != "off" and row.status == "new":
        from booking_mail import reply_hours
        out["notifyText"] = NOTIFY_LINES[screen_lang(lang)][notify].format(hours=reply_hours())
    return out


def current_request(db, user_id: str, trip_id: str, lang: str = "hi") -> Optional[Dict[str, Any]]:
    """This user's latest request for this trip (the trip is owner-checked by the caller)."""
    from models_booking import BookingRequestModel as R
    row = (db.query(R).filter(R.trip_id == trip_id, R.user_id == user_id)
           .order_by(R.created_at.desc(), R.request_seq.desc()).first())
    return _public(row, lang) if row else None


def _next_number(db) -> int:
    from sqlalchemy import func
    from models_booking import BookingRequestModel as R, FIRST_NUMBER, REQUEST_NO_SEQ
    if db.get_bind().dialect.name == "postgresql":
        return int(db.execute(REQUEST_NO_SEQ.next_value()).scalar())
    return int(db.query(func.max(R.request_seq)).scalar() or FIRST_NUMBER - 1) + 1   # SQLite (tests only)


def save_request(s: BookingState, user_id: str, lang: str = "hi") -> Tuple[Dict[str, Any], bool]:
    """Create the trip's request, or return its open one (a double tap / voice + tap never makes two).
    The partial unique index decides a race: the loser gets the winner's row. Returns (request, created)."""
    from sqlalchemy.exc import IntegrityError
    from database import SessionLocal
    from models_booking import BookingRequestModel as R, OPEN_STATUSES
    db = SessionLocal()
    try:
        def open_row():
            return db.query(R).filter(R.trip_id == s.trip_id, R.status.in_(OPEN_STATUSES)).first()
        row = open_row()
        if row is not None:
            return _public(row, lang), False
        now = datetime.now(timezone.utc)
        n = _next_number(db)
        chosen = [q for svc in SERVICES if svc in s.services for q in SERVICE_QUESTIONS[svc]]
        row = R(id=f"brq_{uuid.uuid4().hex[:16]}", request_seq=n, request_no=f"BR-{n}", trip_id=s.trip_id,
                user_id=user_id, status="new", services=list(s.services),
                preferences={q: s.answers[q] for q in chosen if q in s.answers},
                travellers=[{"name": t.get("name"), "age": t.get("age")} for t in s.travellers],
                phone=s.phone, partner_note=" ".join(partner_notes(s, screen_lang(lang))) or None,
                consent_text=CONSENT.get(screen_lang(lang), CONSENT["hi"]), consented_at=now,
                notify_status="pending" if notify_enabled() else "off",
                created_at=now, updated_at=now)
        db.add(row)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            row = open_row()
            if row is None:
                raise
            return _public(row, lang), False
        return _public(row, lang), True
    finally:
        db.close()


# ---------------- entry points (screen WS/REST and voice)

def _trip_is_past(trip) -> bool:
    from trip_lifecycle import today_ist
    try:
        return date.fromisoformat(str(trip.end_date)[:10]) < today_ist()
    except ValueError:
        return False


def _counts(trip) -> Tuple[int, int]:
    travellers = trip.travelers or []
    adults = sum(1 for t in travellers if isinstance(t, dict) and t.get("type") != "CHILD")
    children = sum(1 for t in travellers if isinstance(t, dict) and t.get("type") == "CHILD")
    return adults, children


def _account_name(db, user_id: str) -> Optional[str]:
    try:
        from models_db import UserProfileModel
        p = db.query(UserProfileModel).filter(UserProfileModel.user_id == user_id).first()
        return clean_name(f"{p.first_name or ''} {p.last_name or ''}".strip()) if p else None
    except Exception:
        return None


def start(redis_conn, db, user_id: str, trip, services: Optional[List[str]] = None, *, lang: str = "hi") -> BookingState:
    """Resume the flow for this trip, or start a new one. `trip` is already owner-checked by the caller."""
    s = load(redis_conn, user_id, trip.id)
    if s is not None:
        log_event("resume", s, step=current_question(s))
        return s
    existing = current_request(db, user_id, trip.id, lang)
    if existing and existing["open"]:
        log_event("start_blocked", None, open_request=True)
        raise RequestExists(existing)
    if trip.status == "COMPLETED" or _trip_is_past(trip):
        raise BookingError("trip_past")
    adults, children = _counts(trip)
    if adults + children == 0:
        raise BookingError("no_travellers")
    adults, children = min(adults, MAX_TRAVELLERS), min(children, MAX_TRAVELLERS - min(adults, MAX_TRAVELLERS))
    s = BookingState(trip_id=trip.id, adults=adults, children=children, account_name=_account_name(db, user_id))
    _reset_travellers(s)
    chosen = [x for x in SERVICES if x in (services or [])]
    if chosen:
        s.services = chosen
    save(redis_conn, user_id, s)
    log_event("start", s, services_given=bool(chosen), account_name_known=bool(s.account_name))
    return s


def answer(redis_conn, user_id: str, trip_id: str, question: str, value: Any,
           lang: str = "hi") -> Tuple[Optional[BookingState], Outcome]:
    s = load(redis_conn, user_id, trip_id)
    if s is None:
        return None, Outcome(False, "expired")
    qid = current_question(s)
    out = apply_answer(s, str(question or ""), value)
    log_event("answer", s, step=re.sub(r"^t\d+_", "traveller_", qid), answered=out.ok,
              skipped=bool(out.ok and value == ANY), error=out.error or "none")
    if out.finished:
        # Stage 3: the request row first; the Redis state is deleted only after the row is committed.
        # A failure keeps the Redis state untouched (the review is asked again) and logs only the error class.
        try:
            req, created = save_request(s, user_id, lang)
        except Exception as err:
            log_event("request_save_failed", s, error=type(err).__name__)
            return load(redis_conn, user_id, trip_id), Outcome(False, "save_failed")
        delete(redis_conn, user_id, trip_id)
        mail = False
        if notify_enabled() and req.get("notify") == "sending":
            # Stage 4: the email goes from a background thread (sent once: booking_mail claims the row first).
            try:
                import booking_mail
                booking_mail.send_in_background(req["requestNo"])
                mail = True
            except Exception as err:
                log_event("mail_start_failed", s, error=type(err).__name__)
        log_event("finish", s, sent=False, created=created, notify=notify_enabled(), mail_started=mail,
                  older_travellers=older_travellers(s))   # counts and flags only
        out.request = req
    else:
        save(redis_conn, user_id, s)
    return s, out


def correct_name(redis_conn, user_id: str, trip_id: str, index: int, name: Optional[str]) -> Tuple[Optional[BookingState], Outcome]:
    """Voice: "संज नहीं, रोशन झा" / "naam badlo". Before the review only. The traveller's name is replaced (same checks
    as any name) or cleared (name None: the name is asked again), and the age is cleared so it is asked again.
    Nothing else changes; the next question comes from the usual order."""
    s = load(redis_conn, user_id, trip_id)
    if s is None:
        return None, Outcome(False, "expired")
    if s.finished or not 0 <= index < len(s.travellers):
        return s, Outcome(False, "stale")
    if name is not None:
        problem = name_problem(name, lang=s.voice_lang)
        if problem:
            return s, Outcome(False, "name_script" if problem == "script" else "name_invalid")   # never stored
    s.travellers[index] = {"name": clean_name(name, lang=s.voice_lang) if name is not None else None, "age": None}
    s.age_check = None
    save(redis_conn, user_id, s)
    log_event("name_fix", s, new_name=name is not None)       # a flag only
    return s, Outcome(True)


def edit_field(redis_conn, user_id: str, trip_id: str, field: str) -> Tuple[Optional[BookingState], bool]:
    """Voice, at the review only: clear ONE answer ("flight_airline", "hotel_rooms", "phone", ...) or the travellers
    ("travellers" / "traveller:N"), so only that question is asked again and the flow comes back to the review.
    Every other answer stays. (state, done); done False = not at the review or not one of this flow's questions."""
    s = load(redis_conn, user_id, trip_id)
    if s is None:
        return None, False
    if s.finished or current_question(s) != "review":
        return s, False
    if field == "phone":
        s.phone, s.phone_ok = None, False
    elif field == "travellers" or field.startswith("traveller:"):
        if not change_part(s, field):
            return s, False
    elif field in question_ids(s) and field in s.answers:
        s.answers.pop(field)
    else:
        return s, False
    save(redis_conn, user_id, s)
    log_event("review_edit", s, field=re.sub(r"^traveller:\d+$", "traveller", field))   # the field id only
    return s, True


def back(redis_conn, user_id: str, trip_id: str) -> Optional[BookingState]:
    s = load(redis_conn, user_id, trip_id)
    if s is None:
        return None
    moved = go_back(s)
    save(redis_conn, user_id, s)
    log_event("back", s, moved=moved)
    return s


def cancel(redis_conn, user_id: str, trip_id: str) -> bool:
    s = load(redis_conn, user_id, trip_id)
    delete(redis_conn, user_id, trip_id)
    log_event("cancel", s, had_flow=s is not None)
    return s is not None


# ---------------- the WS / REST response shape

def response(s: Optional[BookingState], out: Optional[Outcome] = None, lang: str = "hi",
             request: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if out is not None and out.finished:
        return {"active": False, "finished": True, "message": saved_text(out.request, lang), "request": out.request,
                "testNote": test_note(lang)}
    if s is None:
        res = {"active": False, "expired": bool(out and out.error == "expired"), "offer": OFFER[screen_lang(lang)],
               "testNote": test_note(lang), "request": request}
        if request and request.get("status") == "new" and request.get("notify", "off") != "off":
            res["message"] = saved_text(request, lang)      # stage 4: the email's real state (sending / sent / failed)
        return res
    return view(s, lang, out.error if out is not None and not out.ok else None)


SCREEN_ACTIONS = {"booking:get", "booking:start", "booking:answer", "booking:back", "booking:cancel", "booking:request"}


def screen_action(redis_conn, db, user_id: str, trip, action: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """WS booking:* and the REST routes. `trip` is the owner-checked trip; the key is always the session user's."""
    lang = "en"
    if action == "booking:request":                # read-only: this user's latest request for this trip
        return {"request": current_request(db, user_id, trip.id, lang)}
    if action == "booking:get":
        s = load(redis_conn, user_id, trip.id)
        return response(s, lang=lang, request=None if s else current_request(db, user_id, trip.id, lang))
    if action == "booking:start":
        services = data.get("services") if isinstance(data.get("services"), list) else None
        try:
            return response(start(redis_conn, db, user_id, trip, services, lang=lang), lang=lang)
        except RequestExists as err:
            return {"active": False, "request": err.request, "message": already_text(err.request, lang),
                    "testNote": test_note(lang)}
    if action == "booking:answer":
        question = str(data.get("question") or "")[:40]
        raw = data.get("value")
        value = _screen_details(raw) if question == "traveler_details" else _screen_value(raw)
        s, out = answer(redis_conn, user_id, trip.id, question, value, lang)
        return response(s, out, lang)
    if action == "booking:back":
        return response(back(redis_conn, user_id, trip.id), lang=lang)
    if action == "booking:cancel":
        cancel(redis_conn, user_id, trip.id)
        return {"active": False, "cancelled": True, "message": CANCELLED[lang], "offer": OFFER[lang],
                "request": current_request(db, user_id, trip.id, lang)}
    raise ValueError("Unknown booking action")


def _screen_value(raw: Any) -> Any:
    """Only short strings, small ints or a short list of strings come from the screen."""
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        return raw
    if isinstance(raw, str):
        return raw[:80]
    if isinstance(raw, list):
        return [x[:20] for x in raw[:5] if isinstance(x, str)]
    return None


def _screen_details(raw: Any) -> Any:
    if not isinstance(raw, dict):
        return None
    entries = raw.get("travellers")
    if not isinstance(entries, list) or len(entries) > MAX_TRAVELLERS:
        return None
    if any(not isinstance(entry, dict) for entry in entries):
        return None
    return {
        "travellers": [{"name": _screen_value(entry.get("name")), "age": _screen_value(entry.get("age"))} for entry in entries],
        "phone": _screen_value(raw.get("phone")),
        "confirmAgeMismatch": raw.get("confirmAgeMismatch") is True,
    }
