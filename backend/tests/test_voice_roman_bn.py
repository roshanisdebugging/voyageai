"""
Bengali on LiveKit: Sarvam (mode translit) returns bn-IN speech in ROMAN letters, but the voice code's Bengali word
lists are in Bangla script. The LiveKit brain route (livekit_voice/roman_bn.py) bridges the two; /ws/voice and the
shared voice code are unchanged. The real brain runs through /internal/voice/turn (tests/voice_route_harness.py):
SQLite, an in-memory Redis, the model faked. No real AI, STT, TTS or Google call.

Checks:
  1. sentences from real recordings: yes runs what was asked, questions reach the model word for word.
  2. at a trip draft: Roman Bengali yes / no / cancel at the date read-back and the Confirm card.
  3. unknown or unclear answers never count as "yes": re-asked, nothing runs, the question stays open.
  4. delete and "change the trip" requests in Roman Bengali get the fixed replies.
  5. on Auto a Bangla reply is spoken with bn-IN; Hindi / English turns are untouched.
  6. the shared word lists (/ws/voice's) behave as before.

Run from backend/: python -m tests.test_voice_roman_bn
"""
import sys
from datetime import timedelta
from types import SimpleNamespace
from unittest import mock

import tests.voice_route_harness as H  # first: patches dotenv, the DB, Redis and the model

from trip_lifecycle import today_ist
from voice import agent, draft as D, pending as P

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


H.seed_trips()
R = H.fake_redis
BANGLA_REPLY = "আপনার ট্রিপ বানাচ্ছি।"
_n = [0]


def conv():
    _n[0] += 1
    return f"voice-rbn-{_n[0]}"


def llm(content="ঠিক আছে।"):
    H.LLM["fn"] = lambda messages: {"content": content, "tool_calls": []}
    H.LLM["calls"], H.LLM["last"] = 0, None


def turn(c, text, cid, language="bn-IN", voice_language="bn", trip=...):
    r = H.post_turn(c, H.turn_body(conversation_id=cid, text=text, language=language, voice_language=voice_language,
                                   trip_id=trip))
    return r.json()


def map_pending(cid):
    agent.save_pending(R, H.OWNER, cid, [{"type": "map_focus", "lat": 26.9, "lng": 75.8, "name": "Hawa Mahal"},
                                         {"type": "navigate", "to": "/map"}])


def date_draft(cid):
    day = lambda n: (today_ist() + timedelta(days=n)).isoformat()  # noqa: E731
    d = D.TripDraftState(destination={"id": "c1", "name": "Darjeeling"}, origin_skipped=True, start_date=day(30),
                         end_date=day(32), adults=2, children=0, budget_inr=40000,
                         purpose_asked=True, purpose_skipped=True)
    d.awaiting = "date"
    D.save(R, H.OWNER, cid, d)


def card(cid):
    """A trip draft read back, confirmed by a plain haan: the Confirm card is now pending."""
    date_draft(cid)
    P.clear(R, H.OWNER, cid)
    agent.draft_next(R, H.OWNER, cid, _confirmed(cid), "bn")
    return P.get(R, H.OWNER, cid)


def _confirmed(cid):
    d = D.load(R, H.OWNER, cid)
    d.dates_confirmed, d.awaiting = True, None
    D.save(R, H.OWNER, cid, d)
    return d


def confirmed_dates(cid):
    d = D.load(R, H.OWNER, cid)
    return bool(d and d.dates_confirmed)


def ran(body):
    return [a.get("type") for a in body["reply"].get("ui_actions") or []]


with H.TestClient(H.app) as c:
    print("== 1. sentences from the recordings (Sarvam, bn-IN)")
    for lang in ("bn", "auto"):
        cid = conv()
        map_pending(cid)
        llm()
        b = turn(c, "Hyan dekhao.", cid, voice_language=lang)
        check(f"{lang}: 'Hyan dekhao.' after 'show on the map?' runs the map actions, no model call",
              "map_focus" in ran(b) and H.LLM["calls"] == 0, (b["reply"], H.LLM["calls"]))
    for said in ("Accha, amar ashepaishe kono medical shop ache ki?", "Amar ashepaishe kono hospital ache ki kono?",
                 "Amar theke koto dur ache eta?"):
        llm()
        turn(c, said, conv())
        check(f"question reaches the model word for word: {said!r}",
              H.LLM["calls"] == 1 and H.LLM["last"][-1]["content"] == said, H.LLM["last"] and H.LLM["last"][-1])

    print("\n== 2. trip draft: yes / no / cancel")
    for said in ("hyan", "Hyan.", "thik ache", "hyan baniye din", "হ্যাঁ বানিয়ে দিন", "haan thik ache"):
        cid = conv()
        date_draft(cid)
        llm()
        b = turn(c, said, cid)
        check(f"date read-back + {said!r} = yes, no model call", confirmed_dates(cid) and H.LLM["calls"] == 0,
              (b["reply"]["reply_text"], H.LLM["calls"]))
    for said in ("hyan baniye din", "hyan", "thik ache", "হ্যাঁ বানিয়ে দিন"):
        cid = conv()
        ok = card(cid) is not None
        llm()
        b = turn(c, said, cid)
        check(f"Confirm card + {said!r} confirms", ok and b["reply"]["action"] == "trip_confirm" and H.LLM["calls"] == 0,
              (ok, b["reply"]))
    for said in ("na", "na dorkar nei", "thak", "batil koro", "cancel koro", "ekhon na"):
        cid = conv()
        ok = card(cid) is not None
        llm()
        b = turn(c, said, cid)
        check(f"Confirm card + {said!r} cancels, nothing created",
              ok and P.get(R, H.OWNER, cid) is None and b["reply"]["action"] != "trip_confirm" and "submit_review" not in ran(b),
              (b["reply"], P.get(R, H.OWNER, cid)))

    print("\n== 3. unknown or unclear is never yes")
    for said in ("thik nei", "thik noy", "thik hobe kina", "thik ache ki", "ok bujhlam na"):
        cid = conv()
        card(cid)
        llm()
        b = turn(c, said, cid)
        check(f"Confirm card + {said!r}: not confirmed", b["reply"]["action"] != "trip_confirm"
              and "submit_review" not in ran(b), b["reply"])
        cid = conv()
        date_draft(cid)
        llm()
        turn(c, said, cid)
        check(f"date read-back + {said!r}: dates not confirmed", not confirmed_dates(cid))
    for said in ("thik hobe kina", "thik ache ki", "ok bujhlam na"):
        cid = conv()
        card(cid)
        llm()
        b = turn(c, said, cid)
        check(f"Confirm card + {said!r}: asked again in Bengali, card kept, no model call",
              b["reply"]["reply_text"] == agent.UNCLEAR_REPLY["bn"] and P.get(R, H.OWNER, cid) is not None
              and H.LLM["calls"] == 0 and b["tts_language"] == "bn-IN", (b["reply"], b["tts_language"]))
    from voice import booking_voice as BV
    import booking_flow as BF
    state = SimpleNamespace(age_guess=None, airline_guess=None, decide_offer=None)
    for said, saved in (("thik hobe kina", False), ("thik nei", False), ("thik lagche", False), ("hyan", True),
                        ("thik ache", True), ("na", True)):
        seen = []
        with mock.patch.object(BF, "load", lambda *a: state), \
                mock.patch.object(BF, "current_question", lambda s: "review"), \
                mock.patch.object(BV, "safe_handle", lambda text, *a, **k: seen.append(text) or None):
            llm()
            turn(c, said, conv(), trip=H.OWN_TRIP)
        yes = [t for t in seen if BV.yes_no(t) == "yes"]
        if saved:
            check(f"booking review + {said!r}: handed to the booking as a clear answer",
                  len(seen) == 1 and BV.yes_no(seen[0]) == ("no" if said == "na" else "yes"), seen)
        else:
            check(f"booking review + {said!r}: never a yes", not yes, seen)

    print("\n== 4. delete and change-the-trip")
    for said in ("amar trip muche din", "amar trip ta delete kore din", "ei trip ta muchhe dao"):
        llm()
        b = turn(c, said, conv(), trip=H.OWN_TRIP)
        check(f"delete refused: {said!r}", b["reply"]["reply_text"] == agent.DELETE_REPLY["bn"] and H.LLM["calls"] == 0,
              (b["reply"]["reply_text"], H.LLM["calls"]))
    for said in ("ei trip ta bodle din", "trip e notun jayga jog korun", "amar plan ta paltan eta te"):
        llm()
        b = turn(c, said, conv(), trip=H.OWN_TRIP)
        check(f"edit not supported: {said!r}", b["reply"]["action"] == "edit_unsupported" and H.LLM["calls"] == 0,
              (b["reply"]["action"], H.LLM["calls"]))
    for said in ("brishti hole plan ta bodlao", "porshu din ta bodlao"):
        llm()
        turn(c, said, conv(), trip=H.OWN_TRIP)
        check(f"weather / day change still goes to the model, word for word: {said!r}",
              H.LLM["calls"] == 1 and H.LLM["last"][-1]["content"] == said, H.LLM["last"] and H.LLM["last"][-1])

    print("\n== 5. TTS language; Hindi and English untouched")
    for stt in ("bn-IN", "hi-IN", None):
        llm("এখানে দুটো ভালো হাসপাতাল আছে।")
        b = turn(c, "Amar ashepaishe kono hospital ache ki kono?", conv(), language=stt, voice_language="auto")
        check(f"auto (STT {stt}): a Bangla reply is spoken with bn-IN", b["tts_language"] == "bn-IN", b["tts_language"])
    for reply, want in (("Aapke paas do achhe hospital hain.", "hi-IN"), ("There are two hospitals nearby.", "en-IN"),
                        ("आपके पास दो अस्पताल हैं।", "hi-IN")):
        llm(reply)
        b = turn(c, "hospital batao", conv(), language="hi-IN", voice_language="auto")
        check(f"auto: {want} reply unchanged", b["tts_language"] == want, b["tts_language"])
    llm("এখানে একটা হাসপাতাল আছে।")
    b = turn(c, "hospital batao", conv(), language="hi-IN", voice_language="hi")
    check("a chosen Hindi voice stays hi-IN", b["tts_language"] == "hi-IN", b["tts_language"])
    for said in ("thik nei", "ei trip ta bodle din", "thak"):
        llm("Theek hai.")
        turn(c, said, conv(), language="hi-IN", voice_language="auto", trip=H.OWN_TRIP)
        check(f"a hi-IN turn is passed through untouched: {said!r}",
              H.LLM["calls"] == 1 and H.LLM["last"][-1]["content"] == said, H.LLM["last"] and H.LLM["last"][-1])

print("\n== 5b. a free-text question is never converted (a surname like Dao, Thak, Din)")
with H.TestClient(H.app) as c:
    def at_booking(qid, said):
        seen = []
        with mock.patch.object(BF, "load", lambda *a: state), \
                mock.patch.object(BF, "current_question", lambda s: qid), \
                mock.patch.object(BV, "safe_handle", lambda text, *a, **k: seen.append(text) or None):
            llm()
            b = turn(c, said, conv(), trip=H.OWN_TRIP)
        return seen, b

    for qid in ("traveller_1_name", "phone", "email", "hotel_area", "flight_airline", "hotel_rooms"):
        for said in ("Dao", "Thak", "Din", "Dao Roy", "Amar nam Dao", "Hyan Dao"):
            seen, b = at_booking(qid, said)
            check(f"booking {qid}: {said!r} reaches the booking as said", seen == [said], seen)
    for said, want in (("thak", "থাক"), ("hyan", "হ্যাঁ"), ("thik ache", "ঠিক আছে"), ("na", "na")):
        seen, b = at_booking("review", said)
        check(f"booking review: {said!r} is read as a yes / no answer ({want})", seen == [want], seen)
    seen, b = at_booking("train_tatkal", "noy")
    check("booking tatkal (a yes / no question): 'noy' is read as no", seen == ["নয়"], seen)
    seen, b = at_booking("train_tatkal", "thik hobe kina")
    check("booking tatkal: 'thik hobe kina' is asked again",
          b["reply"]["reply_text"] == agent.UNCLEAR_REPLY["bn"] and seen == [], (b["reply"]["reply_text"], seen))
    seen, b = at_booking("change", "batil koro")
    check("booking 'what to change?' (an edit question): 'batil koro' is read", seen == ["বাতিল করো"], seen)
    # a trip draft asking for a city / area / purpose: free text
    for said in ("Dao", "Thak", "Thak Dao"):
        cid = conv()
        D.save(R, H.OWNER, cid, D.TripDraftState(destination=None))
        llm()
        turn(c, said, cid)
        check(f"trip draft asking for a place: {said!r} reaches the model as said",
              H.LLM["calls"] == 1 and H.LLM["last"][-1]["content"] == said, H.LLM["last"] and H.LLM["last"][-1])
    # the model's own question
    cid = conv()
    agent.save_turn(R, H.OWNER, cid, "ekta jayga bolo", "Apni kon sohor e jete chan?")
    llm()
    turn(c, "Thak", cid)
    check("after the model asked a question: 'Thak' reaches it as said",
          H.LLM["calls"] == 1 and H.LLM["last"][-1]["content"] == "Thak", H.LLM["last"] and H.LLM["last"][-1])
    # a plain command with nothing open is still read
    llm()
    turn(c, "hyan dekhao", conv())
    check("a plain command with nothing open: 'hyan dekhao' is read in Bangla script",
          H.LLM["last"][-1]["content"] == "হ্যাঁ দেখাও", H.LLM["last"] and H.LLM["last"][-1])

print("\n== 5c. an EXACT cancel phrase cancels even at a free-text step; a name that merely holds the word never does")
CANCEL = "বাতিল করো"
with H.TestClient(H.app) as c:
    for qid in ("traveller_1_name", "phone", "email", "hotel_area"):
        for said in ("batil koro", "Batil koro.", "cancel koro", "cancel korun", "cancel kore din", "bad dao", "bad din",
                     "baad dao", "batil", "cancel", "ekhon na", "বাতিল করুন", "বাদ দিন", "বাদ দাও", "ক্যানসেল করো",
                     "এখন না"):
            seen, b = at_booking(qid, said)
            check(f"booking {qid}: {said!r} cancels", seen == [CANCEL], seen)
        for said in ("Dao", "Bad", "Bad Roy", "Rahul Bad", "Amar nam Batil", "Batil Koro Ali", "Cancel Sharma",
                     "Thak Dao", "Bad Dao Roy", "Ravi cancel koro", "আমার নাম বাদ", "বাতিল আলী", "Ekhon Na Sen", "Thak", "থাক"):
            seen, b = at_booking(qid, said)
            check(f"booking {qid}: the name {said!r} reaches the booking as said", seen == [said], seen)
    check("the cancel text is one the booking reads as cancel", BV.is_cancel(CANCEL))
    cid = conv()
    D.save(R, H.OWNER, cid, D.TripDraftState(destination=None))
    llm()
    b = turn(c, "batil koro", cid)
    check("trip draft asking for a place: 'batil koro' cancels the draft, no model call",
          D.load(R, H.OWNER, cid) is None and H.LLM["calls"] == 0, (b["reply"]["reply_text"], H.LLM["calls"]))
    cid = conv()
    D.save(R, H.OWNER, cid, D.TripDraftState(destination=None))
    llm()
    turn(c, "Batil Koro Ali", cid)
    check("trip draft: the name 'Batil Koro Ali' does not cancel it", D.load(R, H.OWNER, cid) is not None
          and H.LLM["last"][-1]["content"] == "Batil Koro Ali", H.LLM["last"] and H.LLM["last"][-1])
    llm()
    seen, b = [], turn(c, "batil koro", conv(), language="hi-IN", voice_language="auto", trip=H.OWN_TRIP)
    check("a hi-IN turn: 'batil koro' is left alone", H.LLM["last"][-1]["content"] == "batil koro", H.LLM["last"][-1])

print("\n== 6. the shared word lists (also /ws/voice) as before")
check("yes_or_no is unchanged for Roman Bengali outside LiveKit", agent.yes_or_no("hyan dekhao") is None)
check("yes_or_no is unchanged for Bangla / Hindi / English", agent.yes_or_no("হ্যাঁ") == "yes"
      and agent.yes_or_no("haan") == "yes" and agent.yes_or_no("no") == "no")

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
