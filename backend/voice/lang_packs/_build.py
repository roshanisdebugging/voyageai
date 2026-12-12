"""
Builds a pack's module attributes (TABLES, STRINGS, WORDS ... see voice/lang_packs/__init__.py) from the compact data a
language file holds, so the structure is written once and each language file is only its words.

  text     "key = value" lines: everything the language SAYS ({fields} are filled in at run time)
  words    "category = w1 w2 w3" lines: everything it LISTENS for, native script and Roman spellings together;
           categories ending in "+" hold phrases (and dict categories "name:words; name:words"), separated by ";"
  numbers  "n = w1 w2" lines. Languages with regular compounds also give `stems` (tens) and `vowels`.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from voice.lang_packs._safe import sanitise
from voice.text_utils import words as _split

_PROBLEMS = ("place_not_found date_unclear days_range past_date too_far_ahead end_before_start too_long start_first "
             "adults_min children_unclear too_many budget_unclear budget_min").split()
_ENGLISH_MONTHS = None

# short key -> the table it fills; "prefix." keys fill the fields of a table of tables
TABLE_KEYS = {
    "already": "booking_flow:ALREADY", "bk.cancelled": "booking_flow:CANCELLED", "bk.done": "booking_flow:DONE",
    "saved": "booking_flow:SAVED", "sending": "booking_flow:SENDING", "send_failed": "booking_flow:SEND_FAILED",
    "sent": "booking_flow:SENT", "decline": "voice.agent:DECLINE_REPLY", "note": "tour_guide_service:VOICE_NOTE",
    "no_facts": "tour_guide_service:VOICE_NO_FACTS", "ok": "voice.agent:ACK_REPLY", "answer_failed": "voice.agent:ANSWER_FAILED",
    "trip_cancelled": "voice.agent:CANCELLED_REPLY", "confirmed": "voice.agent:CONFIRMED_REPLY",
    "date_again": "voice.agent:DATE_AGAIN", "days_length": "voice.agent:DAYS_LENGTH", "delete": "voice.agent:DELETE_REPLY",
    "edit_unsupported": "voice.agent:EDIT_UNSUPPORTED_REPLY", "fallback": "voice.agent:FALLBACK_BY_LANG",
    "nothing_changed": "voice.agent:NOTHING_CHANGED", "nothing_confirm": "voice.agent:NOTHING_TO_CONFIRM",
    "origin_skipped": "voice.agent:ORIGIN_SKIPPED", "plan_accepted": "voice.agent:PLAN_ACCEPTED",
    "plan_offer": "voice.agent:PLAN_OFFER", "ready": "voice.agent:READY_REPLY", "replaced": "voice.agent:REPLACED_NOTE",
    "try_later": "voice.agent:TRY_LATER_REPLY", "unclear": "voice.agent:UNCLEAR_REPLY",
    **{f"bv.{k.lower()}": f"voice.booking_voice:{k}" for k in
       ("AGE_GUESS", "AIRLINE_ASK", "DECIDE_OFFER", "NAME_UNCLEAR", "NO_TRIP", "RESUMED", "SAY_NAME", "SCREEN_HINT",
        "TYPE_HINT", "TYPE_ONLY", "UNCLEAR")},
    **{f"d.{k.lower()}": f"voice.draft:{k}" for k in
       ("AREA_GIVE_UP", "AREA_RETRY", "NEAR_AREA", "ORIGIN_CHECK", "ORIGIN_GIVE_UP", "ORIGIN_RETRY", "ORIGIN_SAME",
        "ORIGIN_SUGGEST",
        "OWN_PURPOSE", "READBACK", "READBACK_FROM", "SUMMARY")},
    "pg.no_trip": "voice.pages:NO_TRIP_REPLY", "pg.which": "voice.pages:WHICH_PAGE_REPLY",
    "empty": "voice.pipeline:EMPTY_BY_LANG", "act.ask_which": "voice.tools.actions:ASK_WHICH",
    "act.day_tag": "voice.tools.actions:DAY_TAG",
    **{f"lk.{k.lower()}": f"voice.tools.lookups:{k}" for k in
       ("DAY_ON", "MAPS_UNAVAILABLE", "NEARBY_FOUND", "NEARBY_NONE", "NO_LOCATION", "NO_SUCH_TRIP", "RAIN_CHANCE",
        "ROUTE_NONE_STRAIGHT", "ROUTE_UNAVAILABLE", "TEMP_HIGH", "TRAVEL_REPLY", "WEATHER_REPLY", "WHERE_HERE",
        "WHERE_NEAR", "WHICH_MONTH")},
    "one_stop": "voice.tools.smart:ONE_STOP",
}
GROUPS = {"err.": "booking_flow:ERRORS", "ask.": "booking_flow:PROMPTS", "sp.": "booking_flow:_SPOKEN",
          "pb.": "voice.draft:PROBLEMS", "pw.": "voice.draft:PURPOSE_WORDS", "q.": "voice.draft:QUESTIONS",
          "pg.": "voice.pages:CONFIRM", "cat.": "voice.tools.actions:CATEGORY_WORD", "t.": "voice.tools.actions:T",
          "mode.": "voice.tools.lookups:MODE_WORDS", "wj.": "voice.tools.lookups:WEATHER_JUDGEMENT",
          "sm.": "voice.tools.smart:TEXT",
          "sd.": "voice.tools.save_day:TEXT"}


def lines(block: str) -> Dict[str, str]:
    """"key = value" lines -> {key: value}."""
    out: Dict[str, str] = {}
    for line in block.splitlines():
        if line.strip() and not line.startswith("#"):
            key, sep, value = line.partition("=")
            if not sep or key.strip() in out:
                raise ValueError(f"bad or repeated line: {line[:40]!r}")
            out[key.strip()] = value.strip()
    return out


def _w(text: str) -> List[str]:
    return [w for token in text.split() for w in _split(token)]


def _phrases(text: str) -> list:
    return [tuple(_split(p)) for p in text.split(";") if _split(p)]


def numbers_table(block: str, stems: Optional[str] = None, vowels: Optional[Dict[str, str]] = None,
                  join_letter: str = "") -> Dict[str, int]:
    """{word: n}. With `stems` ("20:stem 30:stem ...") tens+ones written as one word are generated too: a vowel-initial
    "one" word takes the stem's last consonant with that vowel sign; every word is also joined as it stands."""
    out: Dict[str, int] = {}
    listed: Dict[int, List[str]] = {}
    for key, value in lines(block).items():
        for word in _w(value):
            out[word] = int(key)
            listed.setdefault(int(key), []).append(word)
    for item in (stems or "").split():
        tens, stem = item.split(":")
        for n in range(1, 10):
            for one in listed.get(n, []):
                if one.isascii():
                    continue
                if vowels and one[0] in vowels:
                    out[stem + join_letter + vowels[one[0]] + one[1:]] = int(tens) + n
                out[stem + one] = int(tens) + n
    return out


def build(code: str, text: str, words: str, numbers: Dict[str, int], months: str, month_words: str, days: str,
          multipliers: str, airlines: str, lang_name: str, keep=()) -> dict:
    t = lines(text)
    w = lines(words)

    # ---- what it says -------------------------------------------------------------------------------------------
    tables: Dict[str, object] = {ref: t[key] for key, ref in TABLE_KEYS.items()}
    for prefix, ref in GROUPS.items():
        tables[ref] = {k[len(prefix):]: v for k, v in t.items()
                       if k.startswith(prefix) and k not in TABLE_KEYS}
    tables["voice.draft:PURPOSE_SKIPPED"] = ""
    for ref in ("voice.agent:CANCELLED_REPLY",):
        tables[ref] = t["trip_cancelled"]
    tables["tour_guide_service:VOICE_DECLINE"] = t["decline"]
    tables["tour_guide_service:VOICE_LANG_RULE"] = (
        f"Reply in natural, simple, colloquial spoken {lang_name} written in its own script (not formal or literary). "
        "Keep it short.")
    tables["voice.agent:OK_NO_REPLY"] = t["ok"]
    tables["voice.agent:PLAN_DECLINED"] = t["ok"]
    or_word, and_word = f" {t['or']} ", f" {t['and']} "
    for module in ("voice.languages", "voice.tools.actions", "voice.tools.lookups"):
        tables[f"{module}:OR_WORD"] = or_word
        tables[f"{module}:AND_WORD"] = and_word
    tables["voice.languages:_RULE_OVERRIDE"] = (
        f"- Always reply in colloquial spoken {lang_name} (its own script, not formal or literary), whatever language "
        "the user speaks. Keep it short.")
    strings = {k[2:]: v for k, v in t.items() if k.startswith("s.")}
    month_names = [m.strip() for m in months.split(",")]
    data = {"lookups.day_words.1": {0: t["dw.0"], 1: t["dw.1"], 2: t["dw.2"]}}

    def partner_notes(n: int, age: int) -> str:     # for the booking partner (a person at a travel desk): plain English
        who = "traveler is" if n == 1 else "travelers are"
        return f"{n} {who} aged {age} or older. Please look for a ground-floor room or a hotel with an elevator."

    def summarize_replacements(parts, more: int, past: bool) -> str:
        body = and_word.join(t["fn.replace"].format(old=old, new=new) for old, new in parts)
        if more > 0:
            body += ", " + t["fn.more_n"].format(n=more)
        return t["fn.done_past" if past else "fn.do_q"].format(body=body)

    funcs = {
        "booking_flow.partner_notes": partner_notes,
        "draft.nights_words": lambda n: t["fn.nights"].format(n=n),
        "draft.people_words": lambda adults, children: t["fn.adults"].format(n=adults)
                                                       + (", " + t["fn.children"].format(n=children) if children else ""),
        "draft.say_date": lambda d: f"{d.day} {month_names[d.month - 1]}",
        "lookups.list_trips_head_tail": lambda n, include_past, more: (
            t["fn.past_trips" if include_past else "fn.trips"].format(n=n), t["fn.more_tail"] if more else "."),
        "lookups.month_name": lambda month: month_names[month - 1],
        "lookups.spoken_duration": lambda mins, h, m: t["fn.min"].format(n=mins) if not h else
            t["fn.hour"].format(n=h) + (" " + t["fn.min"].format(n=m) if m else ""),
        "lookups.which_trip_question": lambda name, count, options:
            (t["fn.which_named"].format(name=name, count=count) if name else t["fn.which"].format(count=count))
            + " " + options + "?",
        "smart.summarize_replacements": summarize_replacements,
    }

    # ---- what it listens for ------------------------------------------------------------------------------------
    def get(*names: str) -> List[str]:
        return [x for name in names for x in _w(w[name])]

    def mapped(pairs) -> dict:
        return {word: value for value, name in pairs for word in _w(w[name])}

    def groups(name: str) -> Dict[str, tuple]:      # "label: a b; label: c"
        out = {}
        for item in w[name].split(";"):
            label, _, values = item.partition(":")
            if values.strip():
                out[label.strip()] = tuple(_w(values))
        return out

    month_map = {m: i + 1 for i, name in enumerate(month_names) for m in _split(name)[:1]}
    for key, value in lines(month_words).items():
        for word in _w(value):
            month_map[word] = int(key)
    day_map = {word: int(key) for key, value in lines(days).items() for word in _w(value)}
    mult_map = {word: int(key) for key, value in lines(multipliers).items() for word in _w(value)}
    digits = {word: str(n) for word, n in numbers.items() if n <= 9}
    airline_phrases = []
    for item in airlines.split(";"):
        name, _, aliases = item.partition(":")
        for alias in aliases.split(","):
            if _split(alias):
                airline_phrases.append((tuple(_split(alias)), name.strip()))
    times = {k: get(k) for k in ("morning", "afternoon", "evening", "night")}
    services = {k: get(k) for k in ("flight", "train", "hotel")}
    parts = {"services": get("services"), **services, "travellers": get("travellers"), "phone": get("phone")}
    yes_core, yes_all = get("yes"), get("yes", "yes_fill")
    no_core, no_all = get("no"), get("no", "no_fill")

    def phrases(name: str) -> list:
        return _phrases(w[name])

    def raw(name: str) -> list:
        return [p.strip() for p in w[name].split(";") if p.strip()]

    word_lists = {
        "voice.agent:_CANCEL_FIRST_WORDS": get("cancel_first"), "voice.agent:_DECLINE_FOLLOWUP_BLOCK": get("block", "trip"),
        "voice.agent:_DECLINE_FOLLOWUP_REFS": get("ref"), "voice.agent:_DELETE_WORDS_BN": get("delete"),
        "voice.agent:_NO": no_all, "voice.agent:_NO_BN": no_all, "voice.agent:_NO_BN_CORE": no_core,
        "voice.agent:_NO_CORE": no_core, "voice.agent:_ORIGIN_SKIP_FILLER": get("skip_filler", "origin_start"),
        "voice.agent:_ORIGIN_SKIP_PHRASES": phrases("skip_phrases+"), "voice.agent:_ORIGIN_START": get("origin_start"),
        "voice.agent:_ORIGIN_WHEN": get("when"), "voice.agent:_PLAN_START": get("start"),
        "voice.agent:_REQUEST_WORDS": get("request", "trip"), "voice.agent:_SAVE_WORDS_BN": get("save"),
        "voice.agent:_THANKS_WORDS": get("thanks"), "voice.agent:_TRIP_WORDS_BN": get("trip"),
        "voice.agent:_YES": yes_all, "voice.agent:_YES_BN": yes_all, "voice.agent:_YES_BN_CORE": yes_core,
        "voice.agent:_YES_CORE": yes_core,
        "voice.bn_words:BN_DAY_WORDS": day_map, "voice.bn_words:BN_MONTH_VARIANTS": month_map,
        "voice.bn_words:BN_MULTIPLIERS": mult_map, "voice.bn_words:BN_NUMBER_VARIANTS": dict(numbers),
        "voice.bn_words:BN_ZERO_ANSWERS": raw("zero+"),
        "voice.booking_voice:NUMBER_WORDS": dict(numbers), "voice.booking_voice:_AC": get("ac"),
        "voice.booking_voice:_AGE_LABELS": get("age"), "voice.booking_voice:_AGE_UNITS": get("age", "year"),
        "voice.booking_voice:_AIRLINE_FILLER": get("airline_filler"),
        "voice.booking_voice:_AIRLINE_PHRASES": airline_phrases, "voice.booking_voice:_SAID_PHRASES": airline_phrases,
        "voice.booking_voice:_BN_AIRLINE_PHRASES": airline_phrases,
        "voice.booking_voice:_ALL_SERVICES": get("all"),
        "voice.booking_voice:_ALL_TIME_WORDS": [x for v in times.values() for x in v],
        "voice.booking_voice:_BOOK": get("book"), "voice.booking_voice:_BUDGET": get("cheap"),
        "voice.booking_voice:_CHEAPEST": get("cheap"),
        "voice.booking_voice:_CANCEL_PHRASES": phrases("cancel_phrases+"),
        "voice.booking_voice:_CANCEL_WORDS": get("cancel"),
        "voice.booking_voice:_CLASS_NUM": mapped((("1A", "first"), ("2A", "second"), ("3A", "third"))),
        "voice.booking_voice:_CLASS_NUM_STAR": mapped(((3, "three"), (4, "four"), (5, "five"))),
        "voice.booking_voice:_DECIDE_PHRASES": phrases("decide_phrases+"),
        "voice.booking_voice:_DECIDE_WORDS": get("decide"), "voice.booking_voice:_DIGIT_WORDS": digits,
        "voice.booking_voice:_DONT_KNOW": get("dont_know"), "voice.booking_voice:_FIX_NAME": get("name"),
        "voice.booking_voice:_FIX_NEG": get("no"), "voice.booking_voice:_F_AIRLINE": get("airline"),
        "voice.booking_voice:_F_CLASS": get("class"), "voice.booking_voice:_F_NUMBER": get("number"),
        "voice.booking_voice:_F_PEOPLE": get("passenger"),
        "voice.booking_voice:_F_PEOPLE_WITH": get("change", "name", "age"),
        "voice.booking_voice:_F_PHONE": get("phone"), "voice.booking_voice:_F_ROOMS": get("room"),
        "voice.booking_voice:_F_TATKAL": get("tatkal"), "voice.booking_voice:_F_TIME": get("time"),
        "voice.booking_voice:_LEAD_LINK": get("lead_link"), "voice.booking_voice:_LUXURY": get("luxury"),
        "voice.booking_voice:_NAME_EXTRA_FILLER": get("name_extra"),
        "voice.booking_voice:_NAME_FILLER": get("name_filler"), "voice.booking_voice:_NAME_MARKERS": get("name"),
        "voice.booking_voice:_NOT_OURS": get("not_ours"), "voice.booking_voice:_NO_WORDS": get("no"),
        "voice.booking_voice:_PARTS": parts, "voice.booking_voice:_PHONE_FILLER": get("phone", "number"),
        "voice.booking_voice:_REPEAT": mapped(((2, "double"), (3, "triple"))),
        "voice.booking_voice:_SERVICE_WORDS": services, "voice.booking_voice:_SLEEPER": get("sleeper"),
        "voice.booking_voice:_STAR": get("star"), "voice.booking_voice:_TIMES": times,
        "voice.booking_voice:_WHO": get("passenger"), "voice.booking_voice:_YATRI_LIKE": get("passenger"),
        "voice.booking_voice:_YES_EXTRA": get("yes"),
        "voice.confirm_words:_FILLER": get("filler", "trip", "thanks_only"),
        "voice.confirm_words:_NEGATIVE": get("no", "change", "wait"),
        "voice.confirm_words:_POSITIVE": get("yes", "do"),
        "voice.confirm_words:_POSITIVE_PHRASES": phrases("positive_phrases+"),
        "voice.nearby_choice:_GO_OUT": get("go_out"),
        "voice.nearby_choice:_GO_OUT_WEAK": get("go_out_weak"),
        "voice.nearby_choice:_WISH": get("wish"),
        "voice.nearby_choice:_FILLER": get("go_filler"),
        "voice.nearby_choice:_NOT_A_STATEMENT": get("go_question"),
        "voice.nearby_choice:_TRIP": get("nb_trip"),
        "voice.nearby_choice:_NEARBY": get("nb_near"),
        "voice.nearby_choice:_NEGATION": get("nb_no"),
        "voice.nearby_choice:_ANSWER_FILLER": get("nb_filler", "go_filler", "go_out", "wish"),
        "voice.nearby_choice:_UNCLEAR": get("yes", "dont_know", "nb_no"),
        "voice.nearby_choice:_HALF": get("half"),
        "voice.nearby_choice:_FULL": get("full"),
        "voice.nearby_choice:_DAY_WORD": get("day"),
        "voice.nearby_choice:_DAY_FILLER": get("day", "day_filler"),
        "voice.nearby_choice:_CITY_FILLER": get("city_filler", "go_filler"),
        "voice.nearby_choice:_OTHER_INTENT": get("go_question", "nb_trip", "nb_near", "go_out", "wish", "nb_no", "yes", "cancel", "cancel_first", "other_intent"),
        "voice.draft:NOT_A_CITY_WORDS": get("skip_filler", "no", "dont_know"),
        "voice.tools.lookups:DAY_WORDS": day_map,
        "trip_purpose:_LABELS_BN": groups("labels+"), "trip_purpose:_SKIP_PHRASES_BN": raw("purpose_skip+"),
        "trip_purpose:_TYPE_WORDS_BN": groups("purpose+"),
    }

    def after() -> None:
        """The airline phrase lists are matched longest phrase first: sort them again with these in."""
        from voice import booking_voice
        for name in ("_AIRLINE_PHRASES", "_SAID_PHRASES"):
            getattr(booking_voice, name).sort(key=lambda item: -len(item[0]))

    return {"CODE": code, "TABLES": tables, "WORDS": sanitise(word_lists, keep), "STRINGS": strings, "DATA": data,
            "FUNCS": funcs, "ACK": t["line.ack"],
            "LINES": {k: t[f"line.{k}"] for k in ("stt_failed", "backend_failed", "stt_limit")},
            "MONTHS": month_names, "RESET": ("voice.bn_words:_NUM", "voice.bn_words:_MON"), "AFTER": after}
