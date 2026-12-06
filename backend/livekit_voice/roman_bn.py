"""
Bengali on LiveKit: the agent's speech-to-text (Sarvam, mode "translit") returns Bengali speech in ROMAN letters
("Hyan dekhao.", language bn-IN), while the voice code's Bengali word lists are in Bangla script. This module is the
bridge, used by brain_route.py only: /ws/voice and the shared word lists are unchanged.

prepare() runs on a Bengali turn (Sarvam said bn, or the user chose Bengali):
  1. a pure command (every word is a known yes / no / cancel word) is handed to the brain in Bangla script, so the
     existing Bengali lists read it;
     NOT while a free-text question is open (a name, phone, email, place, area, purpose, or any question the model
     asked): there "Dao", "Thak" or "Din" is a surname or a place, never a command, and the words go on as said;
  2. a delete or "change the trip" request is handed over with those words in the form the code already knows;
  3. while a yes / no question is open, an answer that holds a yes word but is not a clear yes or no ("thik hobe
     kina", "thik nei mone hochhe") is asked again here, so a loose match can never take it as yes;
  4. everything else reaches the brain exactly as heard.

reply_tts_language(): on "auto", a reply written in Bangla script is spoken with bn-IN (voice/lang.detect_lang only
knows Hindi and English).

Word lists only ever grow here. Logs nothing: these are the user's words.
"""
import logging
from typing import Optional, Tuple

from voice.text_utils import words

logger = logging.getLogger("voice")

MAX_COMMAND_WORDS = 8
MAX_ANSWER_WORDS = 4      # a longer sentence at a trip question is a correction: the model handles it (it can't confirm)
MAX_BOOKING_WORDS = 6     # booking_voice.yes_no takes any yes word in up to 6 words
CANCEL_TEXT = "বাতিল করো"   # what an exact cancel phrase is handed over as: every cancel check reads it
BANGLA_SHARE = 0.3        # of a reply's letters: Bengali with English place names still counts

# Roman spelling(s) -> the Bangla word the existing lists hold.
_COMMAND = {
    # yes
    "হ্যাঁ": "hyan hyaan hya hyaa hae", "হুঁ": "hun", "ঠিক": "thik theek", "সঠিক": "sothik shothik",
    "অবশ্যই": "obosshoi obossoi oboshyoi obosyoi", "নিশ্চয়ই": "nischoi nishchoi nischoy nishchoy",
    "একদম": "ekdom akdom", "আছে": "ache achhe", "দেখাও": "dekhao dekhaw dekao", "দেখান": "dekhan dekhaan",
    "বানাও": "banao", "বানান": "banan", "বানিয়ে": "baniye banie", "করুন": "korun", "করো": "koro", "করে": "kore",
    "দিন": "din", "দাও": "dao daw", "শুরু": "shuru suru", "চলো": "cholo",
    # no / cancel
    "না": "na naa nah nei", "নয়": "noy", "বাতিল": "batil baatil", "থাক": "thak thaak", "থাকুক": "thakuk",
    "ভুল": "bhul vul", "দরকার": "dorkar darkar", "বদলান": "bodlan", "বদলাও": "bodlao", "দাঁড়ান": "daran",
    "দাঁড়াও": "darao", "থামো": "thamo", "থামুন": "thamun", "বাদ": "bad baad", "এখন": "ekhon akhon",
}
# Hindi / English words that may sit in a Bengali command; the existing lists read them as they are.
_KEEP = frozenset("ok okay yes yeah no haan han ha ji cancel confirm proceed please plz trip plan booking".split())
_DELETE = {"ট্রিপ": "trip tripta", "প্ল্যান": "plan planta", "যাত্রা": "jatra", "সেভ": "save saved",
           "ডিলিট": "delete dilit", "মুছে": "muche muchhe mucche", "মুছুন": "muchun muchhun",
           "মোছো": "mocho mochho muchho", "সরাও": "sorao", "সরান": "soran", "সরিয়ে": "soriye sorie"}
# For "change the trip": into the words voice/agent.is_trip_edit_request knows. The weather / budget / day words
# are here so that those requests still go to their own tools.
_EDIT = {"change": "bodlao bodlan bodle bodol bodlaben paltao paltan palte", "add": "jog jukto jure",
         "trip": "tripta", "plan": "planta", "ye": "ei eta etai etake ete", "rain": "brishti bristi borsha",
         "weather": "abohawa", "budget": "bajet", "kharcha": "khoroch", "parso": "porshu", "dobara": "abar",
         "দিন": "din"}


def _table(groups) -> dict:
    return {roman: target for target, spellings in groups.items() for roman in spellings.split()}


_COMMAND_MAP, _DELETE_MAP, _EDIT_MAP = _table(_COMMAND), _table(_DELETE), _table(_EDIT)
_YES_TOKENS = {w for t in ("হ্যাঁ", "হুঁ", "ঠিক", "সঠিক", "অবশ্যই") for s in (t, *_COMMAND[t].split()) for w in words(s)}
_YES_TOKENS |= {w for w in words("ok okay yes yeah yep sure haan haanji han ha ji hain sahi bilkul হ্যা হাঁ ওকে চলবে")}


def _cancel_phrases() -> frozenset:
    heads, tails = ("batil", "baatil", "cancel", "বাতিল", "ক্যানসেল"), ("", "koro", "korun", "kore din", "kore dao",
                                                                      "করো", "করুন", "করে দিন", "করে দাও")
    phrases = {f"{h} {t}" for h in heads for t in tails}
    phrases |= {f"{h} {t}" for h in ("bad", "baad", "বাদ") for t in ("dao", "daw", "din", "দাও", "দিন")}
    # "thak" / থাক (with or without dao / din) is NOT here: it may be a surname (Thakur said short, "Thak Dao"), so at a
    # free-text step it stays a name; "batil koro" and the others above cancel
    phrases |= {"ekhon na", "akhon na", "এখন না"}
    return frozenset(" ".join(words(p)) for p in phrases)


_CANCEL_PHRASES = _cancel_phrases()


def is_exact_cancel(text: str) -> bool:
    """The WHOLE utterance is a cancel phrase. A name that holds one of the words ("Bad Roy", "Batil Koro Ali") is not."""
    return " ".join(words(text)) in _CANCEL_PHRASES and not any(ch.isdigit() for ch in text)


def is_bengali_turn(language: Optional[str], voice_language: Optional[str]) -> bool:
    return (language or "").lower().startswith("bn") or (voice_language or "").lower() == "bn"


def _convert(toks, table) -> str:
    return " ".join(table.get(w, w) for w in toks)


def _clear(text: str) -> bool:
    """The strict code reads it: a plain yes or no, or a natural yes."""
    from voice.agent import yes_or_no
    from voice.confirm_words import is_positive_confirmation
    return yes_or_no(text) is not None or is_positive_confirmation(text)


def to_command(text: str) -> str:
    """A pure command in Bangla script; anything else (any unknown word, any digit) unchanged."""
    toks = words(text)
    if not toks or len(toks) > MAX_COMMAND_WORDS or any(ch.isdigit() for ch in text) or _clear(text):
        return text
    if not all(w in _COMMAND_MAP or w in _KEEP or "ঀ" <= w[0] <= "৿" for w in toks):
        return text
    return _convert(toks, _COMMAND_MAP) if any(w in _COMMAND_MAP for w in toks) else text


def to_request(text: str, trip) -> str:
    """A delete request, or (with a trip open and no question waiting) a "change the trip" request, in the words the
    code knows; anything else unchanged. Both get a fixed reply, so the model never sees the rewritten text."""
    from voice.agent import is_delete_request, is_trip_edit_request
    toks = words(text)
    if is_delete_request(text) or (trip is not None and is_trip_edit_request(text, trip)):
        return text
    delete = _convert(toks, {**_COMMAND_MAP, **_DELETE_MAP})
    if is_delete_request(delete):
        return delete
    if trip is not None:
        edit = _convert(toks, _EDIT_MAP)
        if is_trip_edit_request(edit, trip):
            return edit
    return text


BOOKING_YES_NO = ("phone_ok", "review", "train_tatkal")      # booking questions answered yes / no
BOOKING_EDIT = ("change",)                                   # "what do you want to change?": an edit question


def _question_open(redis_conn, user_id: str, conversation_id: str, trip) -> Tuple[bool, bool, bool, bool]:
    """(a trip yes / no question is open, a booking yes / no question is open, a booking edit question is open,
    a FREE-TEXT question is open). Free text = something is waiting for words (a booking field, a trip draft's city /
    area / purpose, or a question the model asked) and no yes / no or edit question is."""
    import booking_flow as BF
    from voice import agent, draft as D, pending as P
    card = P.get(redis_conn, user_id, conversation_id)
    draft = D.load(redis_conn, user_id, conversation_id)
    shown = redis_conn.get(agent._pending_key(user_id, conversation_id))      # "Map par dikhaun?"
    asked = bool(card or shown or (draft is not None and draft.awaiting in ("date", "origin_check", "origin_same",
                                                                           "card")))
    booking = edit = False
    trip_id = getattr(trip, "id", None)
    state = BF.load(redis_conn, user_id, trip_id) if trip_id else None
    if state is not None:
        question = BF.current_question(state) or ""
        booking = (question in BOOKING_YES_NO or question.endswith("_age_confirm")
                   or state.age_guess is not None or state.airline_guess is not None
                   or state.decide_offer == question)
        edit = question in BOOKING_EDIT
    free = not (asked or booking or edit) and bool(
        draft is not None or state is not None or agent._model_asked(redis_conn, user_id, conversation_id))
    return asked, booking, edit, free


def prepare(redis_conn, user_id: str, conversation_id: str, text: str, trip) -> Tuple[str, bool]:
    """(the text for the brain, ask again instead). Blocking (Redis). Never raises: on an error the text goes on
    as heard."""
    try:
        from voice import booking_voice as BV
        asked, booking, edit, free = _question_open(redis_conn, user_id, conversation_id, trip)
        if free:   # words wanted: a name, phone, place, ... never read as a command (except a whole cancel phrase)
            return (CANCEL_TEXT if is_exact_cancel(text) else text), False
        waiting = asked or booking or edit
        sent = to_command(text)
        if sent == text:
            sent = to_request(text, None if waiting else trip)
        toks = words(sent)
        limit = MAX_BOOKING_WORDS if booking else MAX_ANSWER_WORDS
        if ((asked or booking) and len(toks) <= limit and not any(ch.isdigit() for ch in sent)
                and set(words(text)) & _YES_TOKENS and not _clear(sent)
                and not BV.is_cancel(sent) and not (booking and BV.yes_no(sent) == "no")):
            return sent, True
        return sent, False
    except Exception as err:
        logger.warning("[VOICE] livekit roman_bn skipped: %s", type(err).__name__)
        return text, False


def reply_tts_language(reply: Optional[str]) -> Optional[str]:
    """"bn-IN" for a reply written in Bangla script, else None (the usual rule)."""
    letters = [ch for ch in (reply or "") if ch.isalpha()]
    bangla = sum(1 for ch in letters if "ঀ" <= ch <= "৿")
    return "bn-IN" if letters and bangla / len(letters) >= BANGLA_SHARE else None
