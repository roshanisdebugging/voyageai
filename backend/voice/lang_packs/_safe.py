"""
Shared rule for every pack: its words go into the SHARED word sets of the process, so they must not change how Hindi,
English or Bengali speech is read (tests/test_voice_lang_leak.py). Two things are removed from a pack's WORDS:

  - Roman words from the lists that CUT words out of a traveller's name or phone answer ("Anna", "Per" are names);
  - words that are an everyday word, name or filler in Hindi / English / Bengali ("hmm" is not a yes).

Speech-to-text for a pack language is pinned to its own code and answers in its own script, so little is lost.
"""
from typing import Any, Dict, Iterable

NATIVE_ONLY = ("_NAME_FILLER", "_NAME_EXTRA_FILLER", "_NAME_MARKERS", "_FIX_NAME", "_PHONE_FILLER", "_LEAD_LINK",
               "_F_PEOPLE_WITH", "_AGE_LABELS")

# everyday words in hi / en / bn speech that some pack spells the same way
AMBIGUOUS = frozenset("""um uh hm hmm mm ha han ho na en per anna akka oru sari ok_ aan aam an on in is am are the to of it me my
mom sir_ ji hi he we us do so go be by or at as if up man men day date when what who why how car bus time name phone
number one two three room hotel train flight page plan book save show map trip home food kal aaj ab bas ek aur per cancel thanks super please
हो हे हा ही आज तो ना बस करा सहा बारा सात मी परवा don एक और जी में से को का की है हैं मत नाम सर कल अब ये वो""".split()) - {"ok_", "sir_"}


def sanitise(words: Dict[str, Any], keep: Iterable[str] = ()) -> Dict[str, Any]:
    """A copy of a pack's WORDS without the unsafe entries. `keep`: ambiguous words this pack may still use (a word
    that means exactly the same in Hindi / English, e.g. a number)."""
    blocked = AMBIGUOUS - set(keep)

    def clean(value: Any, native: bool) -> Any:
        def ok(w: Any) -> bool:
            if not isinstance(w, str):
                return True
            return w not in blocked and not (native and w.isascii())
        if isinstance(value, dict):
            return {k: (v if not isinstance(v, (set, list, tuple, frozenset)) else clean(v, native))
                    for k, v in value.items() if isinstance(v, (set, list, tuple, frozenset)) or ok(k)}
        return type(value)(w for w in value if ok(w))

    return {ref: clean(value, ref.rpartition(":")[2] in NATIVE_ONLY) for ref, value in words.items()}
