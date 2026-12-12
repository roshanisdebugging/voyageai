"""Language pack: Tamil (ta-IN). Colloquial SPOKEN Tamil in Tamil script, short sentences, polite "-ங்க" forms, verbs
that do not tell the speaker's gender (பண்றேன், சொல்லுங்க), so the same lines suit the male voice. English loanwords
the way people say them (ட்ரிப், ஹோட்டல், பட்ஜெட், ஃப்ளைட்).

NOT yet reviewed by a native speaker (the owner reviews every string before the first paid TTS call).

On by default as a beta language; VOICE_BETA_LANGUAGES overrides the list (voice/languages.py). Speech-to-text is pinned
to ta-IN in codemix mode, so Sarvam normally returns Tamil script; the word lists also carry the Roman spellings Sarvam
may write (aamaam, illai, venaam ...) and Tamil / Roman digits are read as numbers by the code itself.

Structure: see voice/lang_packs/__init__.py. TABLES / STRINGS / DATA / FUNCS are what Tamil SAYS; WORDS are what it
LISTENS for. tests/test_voice_lang_complete.py fails on any missing key, tests/test_voice_lang_tamil.py runs the words
through the real code.
"""
from voice.lang_packs._safe import sanitise
from voice.text_utils import words as _words

CODE = "ta"


def _w(text: str) -> list:
    """Words in the form the code compares (NFC, lowercase), from a space separated string."""
    return [w for token in text.split() for w in _words(token)]


def _phrases(*items: str) -> list:
    return [tuple(_words(item)) for item in items]


# ------------------------------------------------------------------------------------------------------ numbers
_ONES = ["பூஜ்யம்", "ஒன்று", "இரண்டு", "மூன்று", "நான்கு", "ஐந்து", "ஆறு", "ஏழு", "எட்டு", "ஒன்பது", "பத்து",
         "பதினொன்று", "பன்னிரண்டு", "பதின்மூன்று", "பதினான்கு", "பதினைந்து", "பதினாறு", "பதினேழு", "பதினெட்டு",
         "பத்தொன்பது", "இருபது"]
# the way people say them (spoken forms)
_SPOKEN = {0: ["சுழியம்", "ஜீரோ"], 1: ["ஒண்ணு", "ஒன்னு", "ஒரு"], 2: ["ரெண்டு", "ரெண்டு"], 3: ["மூணு"], 4: ["நாலு"],
           5: ["அஞ்சு"], 9: ["ஒம்பது"], 11: ["பதினொண்ணு"], 12: ["பன்னெண்டு", "பன்னிரெண்டு"], 13: ["பதிமூணு"],
           14: ["பதினாலு"], 15: ["பதினஞ்சு"], 19: ["பத்தொம்பது"], 40: ["நாப்பது"], 50: ["அம்பது"], 90: ["தொன்னூறு"]}
_ROMAN = {0: "poojyam suzhiyam zero", 1: "onru onnu oru ondru onnu", 2: "irandu rendu", 3: "moonru moonu moonru",
          4: "naangu naalu", 5: "ainthu anju ayndhu", 6: "aaru", 7: "ezhu ezhu", 8: "ettu", 9: "onbadhu ombadhu onbathu",
          10: "pathu patthu", 11: "padhinondru pathinonnu", 12: "panirandu panneendu", 13: "padhimoonu pathimoonu",
          14: "padhinaangu padhinaalu", 15: "padhinaindhu padhinanju", 16: "padhinaaru", 17: "padhinezhu",
          18: "padhinettu", 19: "pathonbathu pathombathu", 20: "irubadhu irupathu", 30: "muppadhu muppathu",
          40: "naarpadhu naappadhu", 50: "aimbadhu ambadhu", 60: "arubadhu arupathu", 70: "ezhubadhu ezhupathu",
          80: "enbadhu enbathu", 90: "thonnooru thonnuru", 100: "nooru"}
_TENS = {20: "இருபது", 30: "முப்பது", 40: "நாற்பது", 50: "ஐம்பது", 60: "அறுபது", 70: "எழுபது", 80: "எண்பது",
         90: "தொண்ணூறு"}
_TENS_STEM = {20: "இருபத்", 30: "முப்பத்", 40: "நாற்பத்", 50: "ஐம்பத்", 60: "அறுபத்", 70: "எழுபத்", 80: "எண்பத்",
              90: "தொண்ணூற்"}
_VOWEL_SIGN = {"அ": "", "ஆ": "ா", "இ": "ி", "ஈ": "ீ", "உ": "ு", "ஊ": "ூ", "எ": "ெ", "ஏ": "ே", "ஐ": "ை", "ஒ": "ொ", "ஓ": "ோ"}


def _numbers() -> dict:
    """{word: n} for 0..100: formal and spoken forms, Roman spellings, and tens+ones written as one word."""
    out = {}
    for n, word in enumerate(_ONES):
        out[word] = n
    for n, spoken in _SPOKEN.items():
        for word in spoken:
            out[word] = n
    for n, roman in _ROMAN.items():
        for word in roman.split():
            out[word] = n
    out.update({word: n for n, word in _TENS.items()})
    out["நூறு"] = 100
    out["நூத்து"] = 100
    for tens, stem in _TENS_STEM.items():
        for ones_n in range(1, 10):
            for ones in [_ONES[ones_n]] + [w for w in _SPOKEN.get(ones_n, []) if w != "ஒரு"]:
                if ones[0] in _VOWEL_SIGN:          # இருபத் + ஒன்று -> இருபத்தொன்று
                    out[stem + "த" + _VOWEL_SIGN[ones[0]] + ones[1:]] = tens + ones_n
                out[stem + ones] = tens + ones_n
                out[stem + "தி" + ones] = tens + ones_n
    return {_words(k)[0] if len(_words(k)) == 1 else k: v for k, v in out.items()}


NUMBERS = _numbers()
MONTHS = ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்",
          "நவம்பர்", "டிசம்பர்"]
MONTH_WORDS = {w: i + 1 for i, m in enumerate(MONTHS) for w in [m]}
MONTH_WORDS.update({"பெப்ரவரி": 2, "ஃபிப்ரவரி": 2, "ஜன்வரி": 1, "ஆகஸ்டு": 8, "செப்டெம்பர்": 9, "ஜூன்": 6, "ஜுன்": 6,
                    "ஜூலை": 7, "ஜுலை": 7, "மார்ச்சு": 3, "ஏப்ரல்": 4, "டிசெம்பர்": 12, "நவம்பர்": 11, "அக்டோபர்": 10,
                    # Roman spellings Sarvam may write
                    "janavari": 1, "pebravari": 2, "pibravari": 2, "maarch": 3, "eapral": 4, "april": 4, "mei": 5,
                    "joon": 6, "joolai": 7, "aagast": 8, "september": 9, "septembar": 9, "aktobar": 10, "navambar": 11,
                    "disambar": 12, "disembar": 12})
DAYS = {"இன்னைக்கு": 0, "இன்னிக்கு": 0, "இன்று": 0, "இன்றைக்கு": 0, "நாளைக்கு": 1, "நாளை": 1, "நாளைய": 1,
        "நாளன்னைக்கு": 2, "நாளன்னிக்கு": 2, "நாளைமறுநாள்": 2, "மறுநாள்": 1,
        "innaikku": 0, "innikku": 0, "indru": 0, "indraikku": 0, "naalaikku": 1, "naalai": 1, "naalaiku": 1,
        "naalannaikku": 2, "naalannikku": 2, "naalaimarunaal": 2, "marunaal": 1}
MULTIPLIERS = {"ஆயிரம்": 1000, "ஆயிரத்து": 1000, "லட்சம்": 100000, "இலட்சம்": 100000, "லட்ச": 100000, "கோடி": 10000000,
               "aayiram": 1000, "ayiram": 1000, "latcham": 100000, "laksham": 100000, "lakh": 100000, "kodi": 10000000}
DIGITS = {w: str(n) for w, n in NUMBERS.items() if n <= 9 and w not in ("ஒரு", "oru")}
DIGITS.update({"ஒரு": "1", "oru": "1"})
NUMBER_VARIANTS = {**{w: n for w, n in NUMBERS.items()}}
ZERO_ANSWERS = ("யாரும் இல்ல", "யாருமில்ல", "யாரும் இல்லை", "யாருமில்லை", "யாரும் வரல", "குழந்தைங்க இல்ல", "குழந்தைகள் இல்ல",
                "குழந்தை இல்ல", "இல்ல", "இல்லை", "வேண்டாம்", "யாரும் இல்லீங்க", "illa", "illai", "yarum illa", "yarumilla")

# ----------------------------------------------------------------------------------------- yes / no / cancel words
_YES_CORE = _w("""ஆமா ஆமாம் ஆம் ஆமாங்க ஆமாமா சரி சரிங்க சரிதான் சரியா சரியாதான் ஓகே ஒகே ஓக்கே ஓகேங்க ஓகே.
கண்டிப்பா கண்டிப்பாக கட்டாயம் கட்டாயமா நிச்சயமா நிச்சயம் உறுதி கன்பார்ம் கன்ஃபார்ம் உறுதிப்படுத்து
காட்டுங்க காட்டு காமிங்க காமி தாராளமா உம் ஹ்ம் ஹும்
aamaa aamam aamaam aam aama aamanga saringa sari seri sarithan saridhan sariya ok okay okey kandippa kandippaa
kandipaa nichayama nischayama confirm kaattunga kaatunga kaattu kaamunga um hmm""")
_YES_FILL = _w("""பண்ணுங்க பண்ணு பண்ணிடுங்க பண்ணிருங்க செய்ங்க செய்யுங்க செய்து போடுங்க போடு தாங்க குடுங்க கொடுங்க
ப்ளீஸ் இருக்கு இருக்குங்க தான் ஒரு உருவாக்குங்க ஆக்குங்க அதான் இதான்
pannunga pannu panunga pannidunga seiyunga seyyunga podunga podu thaanga kudunga please plz irukku irukkunga dhaan thaan oru""")
_NO_CORE = _w("""இல்ல இல்லை இல்லைங்க இல்லீங்க இல்லங்க வேண்டாம் வேணாம் வேண்டா வேணா வேணாங்க வேண்டாங்க நோ கூடாது ரத்து
கேன்சல் கான்சல் நிறுத்துங்க நிறுத்து போதும் தப்பு தவறு வேண்டாமே விடுங்க
illa illai illainga illeenga illanga vendam venam vendaam venaam venda vena venaanga vendanga no nope koodadhu koodathu
raththu rathu cancel kensal niruthunga niruthu podhum pothum thappu thavaru vendame vidunga""")
_NO_FILL = _w("""பண்ணாதீங்க பண்ணாதே பண்ணாத செய்யாதீங்க செய்யாத தேவையில்ல தேவை நன்றி நன்றிங்க தேங்க்ஸ் ட்ரிப் டிரிப் ப்ளீஸ்
pannadheenga pannaadheenga seyyadheenga thevai thevaiyilla nandri nanri thanks thank you trip please""")
_CANCEL = _w("""ரத்து கேன்சல் கான்சல் நிறுத்து நிறுத்துங்க விடுங்க விடு raththu rathu cancel kensal niruthu niruthunga vidunga vidu""")
_THANKS = _w("""நன்றி நன்றிங்க தேங்க்ஸ் தேங்க்யூ சூப்பர் செம கலக்கல் அருமை ஓகே சரி நல்லது நல்லா நல்லாருக்கு ரொம்ப அண்ணா அண்ணே தம்பி சார்
மேடம் போதும் அவ்ளோதான் முடிஞ்சுது ஆச்சு
nandri nanri thanks thankyou super sema kalakkal arumai ok sari nalladhu nalla nallaruku romba anna annae thambi sir madam
podhum avlodhan mudinjuthu aachu""")

_TRIP_WORDS = _w("""ட்ரிப் டிரிப் ட்ரிப்பு பயணம் பயணத்தை ப்ளான் பிளான் இட்டினரி இட்டினெரி trip payanam payanathai plan itinerary""")
_DELETE = _w("""அழி அழிங்க அழிச்சிடுங்க நீக்கு நீக்குங்க டெலீட் டெலிட் அகற்று azhi azhinga azhichidunga neekku neekkunga delete deleet akatru""")
_SAVE = _w("""சேவ் சேவ்டு சேமி சேமிச்ச save saved semi""")
_REF = _w("""இது இதை இதுக்கு இதோட இத அது அதை அதுக்கு அதோட அத idhu ithu idhai ithai idhukku adhu athu adhai athai adhukku""")
_TRIPISH_BLOCK = _w("""ட்ரிப் டிரிப் பயணம் ஹோட்டல் ஓட்டல் உணவு சாப்பாடு டிக்கெட் மேப் வரைபடம் இடம் பட்ஜெட் பஸ் ரயில் ட்ரெயின் டாக்சி கேப் ஆட்டோ பீச்
கடற்கரை விமானம் ஏர்போர்ட் மழை வானிலை திற திறங்க காட்டு காட்டுங்க புக் புக்கிங் இன்னைக்கு நாளைக்கு
trip payanam hotel ottal unavu sappadu ticket map idam budget bus rail train taxi cab auto beach kadarkarai vimanam airport
mazhai vaanilai thira kaattu book booking""")
_REQUEST = _w("""பண்ணுங்க பண்ணு செய் செய்யுங்க உருவாக்கு உருவாக்குங்க போடு போடுங்க ப்ளான் பிளான் புக் புக்கிங் கன்பார்ம் ஆரம்பி
ஆரம்பிங்க தொடங்கு தொடங்குங்க ட்ரிப் டிரிப் பயணம்
pannunga pannu seiyunga seyyunga podunga plan book booking confirm arambi arambinga thodangu thodangunga trip payanam""")
_PLAN_START = _w("""ஆரம்பிங்க ஆரம்பி தொடங்குங்க தொடங்கு இதுல இதை இதிலிருந்து இதுலேர்ந்து பண்ணுங்க செய்யுங்க ப்ளான் பிளான் சரி ப்ளீஸ் இருந்து
arambinga arambi thodangunga thodangu idhula idhai idhulerndhu pannunga seiyunga plan please irundhu""")
_ORIGIN_START = _w("""எங்கிருந்து எங்கே எங்க இருந்து ஆரம்பம் தொடக்கம் ஸ்டார்ட் புறப்பாடு புறப்படுற
engirundhu enge enga irundhu arambam thodakkam start purappadu""")
_ORIGIN_WHEN = _w("""எப்போ எப்ப தேதி தேதியை நாள் eppo eppa epo thethi theti naal date when""")
_ORIGIN_SKIP_FILLER = _w("""நான் என் எனக்கு இப்போ ஊர் இடம் எங்க தெரியல தெரியாது இருந்து அது இது தான் சிட்டி ஊரு போறேன் போவேன் சொல்றேன் கொஞ்சம் வந்து
ப்ளீஸ் விடுங்க இல்ல இல்லை ஆமா சரி இப்போதைக்கு
naan en enakku ippo oor idam enga theriyala theriyaadhu irundhu adhu idhu thaan city ooru poren poven solren konjam vandhu
please vidunga illa illai aama sari ipodhaikku""") + _ORIGIN_START

_ORIGIN_SKIP_PHRASES = _phrases(
    "தெரியல", "தெரியாது", "தெரியலங்க", "எனக்கு தெரியல", "எனக்கு தெரியாது", "ஞாபகம் இல்ல", "விடுங்க", "விட்டுடுங்க", "இப்போ வேண்டாம்",
    "பிறகு பார்க்கலாம்", "ஸ்கிப்", "theriyala", "theriyaadhu", "enakku theriyala", "vidunga", "ippo vendam", "skip")
_CANCEL_PHRASES = _phrases("இப்போ வேண்டாம்", "புக்கிங் ரத்து", "புக்கிங் கேன்சல்", "நிறுத்துங்க", "விடுங்க", "வேண்டாம் விடுங்க",
                           "ippo vendam", "booking raththu", "booking cancel", "niruthunga", "vidunga")
_DECIDE_PHRASES = _phrases("நீங்களே முடிவு பண்ணுங்க", "நீங்களே பாருங்க", "நீங்களே சொல்லுங்க", "எதுவா இருந்தாலும் சரி", "எதுவும் ஓகே",
                           "உங்க இஷ்டம்", "neengale mudivu pannunga", "neengale paarunga", "edhuvaa irundhaalum sari")
_POSITIVE_PHRASES = _phrases("பண்ணிடுங்க", "பண்ணுங்க சரி", "பண்ணி விடுங்க", "ஆரம்பிக்கலாம்", "போகலாம்", "சரி பண்ணுங்க",
                             "pannidunga", "arambikkalam pogalam", "sari pannunga")

# booking words
_AGE_LABELS = _w("""வயசு வயது வயசா vayasu vayadhu""")
_AGE_UNITS = _w("""வயசு வயது வருஷம் வருடம் ஆண்டு vayasu vayadhu varusham varudam aandu""")
_AIRLINE_FILLER = _w("""ஏர்லைன் ஏர்லைன்ஸ் ஏர்வேஸ் ஃப்ளைட் வேணும் வேண்டும் ஏதாவது ஒரு குறிப்பிட்ட ப்ளீஸ் மட்டும் தான் airline airlines airways flight venum edhavadhu oru please mattum thaan""")
_ALL_SERVICES = _w("""எல்லாம் எல்லாமே மூணும் மூன்றும் மூணுமே அனைத்தும் ellam ellame moonum moonrum anaithum""")
_TIMES = {
    "morning": _w("""காலை காலைல காலையில் காலத்தில் அதிகாலை விடியற்காலை kaalai kaalaila kaalaiyil athikaalai vidiyarkaalai morning"""),
    "afternoon": _w("""மதியம் மத்தியானம் மதியத்தில் பகல் madhiyam mathiyaanam mathiyam pagal afternoon"""),
    "evening": _w("""சாயங்காலம் சாயந்திரம் மாலை மாலையில் sayangaalam saayandhiram maalai maalaiyil evening"""),
    "night": _w("""இரவு ராத்திரி இரவில் இரவுல நைட் iravu raathiri iravil iravula night"""),
}
_ALL_TIME = [w for words_ in _TIMES.values() for w in words_]
_BOOK = _w("""புக் புக்கிங் பதிவு book booking""")
_BUDGET = _w("""பட்ஜெட் மலிவு மலிவான குறைவான சீப் budget malivu malivaana kuraivaana cheap""")
_CHEAPEST = _BUDGET
_DECIDE_WORDS = _w("""எதுவும் எதுவானாலும் எதுவா முடிவு decide edhuvum edhuvaanalum""")
_DONT_KNOW = _w("""தெரியல தெரியாது தெரியலங்க theriyala theriyaadhu theriyalanga""")
_FIX_NAME = _w("""பேர் பெயர் நேம் per peyar name""")
_FIX_NEG = _w("""இல்ல இல்லை தப்பு தவறு வேண்டாம் illa illai thappu thavaru vendam""")
_F_AIRLINE = _w("""ஏர்லைன் ஏர்லைன்ஸ் ஏர்வேஸ் airline airlines airways""")
_F_CLASS = _w("""கிளாஸ் கோச் ஸ்லீப்பர் டியர் class coach sleeper tier""")
_F_NUMBER = _w("""நம்பர் எண் number enn""")
_F_PEOPLE = _w("""பயணி பயணிகள் பயணிகளோட பாசஞ்சர் payani payanigal payanigalodu passenger""")
_F_PEOPLE_WITH = _w("""மாத்து மாத்துங்க மாத்தணும் மாற்று பேர் பெயர் வயசு வயது தப்பு தவறு matthu maatrunga per peyar vayasu thappu""")
_F_PHONE = _w("""போன் மொபைல் நம்பர் phone mobile""")
_F_ROOMS = _w("""ரூம் ரூம்கள் அறை அறைகள் room rooms arai araigal""")
_F_TATKAL = _w("""தட்கல் தத்கால் tatkal thatkal""")
_F_TIME = _w("""டைம் நேரம் டைமிங் time neram timing""")
_LEAD_LINK = _w("""ஓட உடைய ஓடைய இன் ova udaiya""")
_LUXURY = _w("""லக்ஷரி லக்சுரி ஆடம்பர பிரீமியம் luxury premium aadambara""")
_NAME_EXTRA = _w("""அண்ணா அக்கா தம்பி தங்கச்சி மட்டும் தான் ஜி anna akka thambi thangachi mattum thaan ji""")
_NAME_FILLER = _w("""என் எனது நான் இரண்டாவது முதல் மூணாவது பேர் பெயர் பயணி குழந்தை பையன் பொண்ணு மகன் மகள் மற்றும் உம் ஆ ஆவது
en enadhu naan irandavadhu mudhal peyar per payani kuzhandhai paiyan ponnu magan magal""")
_NAME_MARKERS = _FIX_NAME
_NOT_OURS = _w("""ஆட்டோ உபர் ஓலா கேப் டேபிள் டாக்சி ரெஸ்டாரண்ட் auto uber ola cab table taxi restaurant""")
_PHONE_FILLER = _w("""என் எனது நம்பர் எண் போன் மொபைல் பிளஸ் ப்ளஸ் மற்றும் தான் en enadhu number enn phone mobile plus""")
_SLEEPER = _w("""ஸ்லீப்பர் sleeper""")
_STAR = _w("""ஸ்டார் நட்சத்திரம் star natchathiram""")
_WHO = _w("""பயணி பயணிகள் payani""")
_YATRI_LIKE = _w("""பயணி பயணிகள் பாசஞ்சர் payani payanigal passenger""")
_YES_EXTRA = _w("""ஆமா ஆமாம் ஆம் சரி சரிங்க ஓகே கண்டிப்பா நிச்சயமா சரிதான் பரவாயில்ல இருக்கலாம் aamaa aamam aam sari saringa ok kandippa nichayama saridhan paravaayila""")
_NO_WORDS = _w("""இல்ல இல்லை வேண்டாம் வேணாம் நோ தப்பு தவறு illa illai vendam venam no thappu thavaru""")

_SERVICE_WORDS = {
    "flight": _w("""ஃப்ளைட் ப்ளைட் விமானம் விமானத்துல ஃப்ளைட்ல flight plane vimanam"""),
    "train": _w("""ட்ரெயின் ரயில் ரயில்ல ட்ரெயின்ல train rail rayil"""),
    "hotel": _w("""ஹோட்டல் ஓட்டல் ஹோட்டல்ல தங்குமிடம் hotel ottal thangumidam"""),
}
_PARTS = {
    "services": _w("""சர்வீஸ் சேவை service seval"""),
    "flight": _SERVICE_WORDS["flight"], "train": _SERVICE_WORDS["train"], "hotel": _SERVICE_WORDS["hotel"],
    "travellers": _w("""பயணி பயணிகள் பேர் வயசு ஆளுங்க payani payanigal per vayasu"""),
    "phone": _w("""போன் நம்பர் மொபைல் phone number mobile"""),
}

# airlines, as people say them in Tamil letters
_AIRLINES = [("இண்டிகோ", "IndiGo"), ("இன்டிகோ", "IndiGo"), ("ஏர் இந்தியா", "Air India"), ("ஏர்இந்தியா", "Air India"),
             ("ஸ்பைஸ் ஜெட்", "SpiceJet"), ("ஸ்பைஸ்ஜெட்", "SpiceJet"), ("விஸ்தாரா", "Vistara"), ("ஆகாசா", "Akasa Air"),
             ("ஆகாஸா", "Akasa Air"), ("ஏர் இந்தியா எக்ஸ்பிரஸ்", "Air India Express"), ("ஸ்டார் ஏர்", "Star Air"),
             ("அலையன்ஸ் ஏர்", "Alliance Air"), ("ஃபிளை பிக்", "Fly Big")]
_AIRLINE_PHRASES = [(tuple(_words(alias)), name) for alias, name in _AIRLINES]

# purpose words (the trip's reason)
_TYPE_WORDS = {
    "event": ("ஹேக்கத்தான்", "ஹாக்கத்தான்", "ஈவென்ட்", "நிகழ்ச்சி", "கான்ஃபரன்ஸ்", "கருத்தரங்கு", "கல்யாணம்", "கல்யாணத்துக்கு",
              "திருமணம்", "ஒர்க்ஷாப்", "இன்டர்வியூ", "பரீட்சை", "தேர்வு", "எக்ஸாம்"),
    "business": ("வேலை", "வேலைக்கு", "வேலையா", "பிசினஸ்", "மீட்டிங்", "ஆபீஸ்", "க்ளையன்ட்", "அலுவலகம்", "தொழில்"),
    "pilgrimage": ("கோயில்", "கோவில்", "கோயிலுக்கு", "கோவிலுக்கு", "தரிசனம்", "யாத்திரை", "புனித", "பூஜை", "சாமி"),
    "leisure": ("சுத்திப்பார்க்க", "சுற்றுலா", "சுற்றிப்பார்க்க", "விடுமுறை", "லீவு", "ஊர்சுத்த", "ஜாலியா", "ஹாலிடே"),
}
_LABELS = {"hackathon": ("ஹேக்கத்தான்", "ஹாக்கத்தான்"), "conference": ("கான்ஃபரன்ஸ்",), "wedding": ("கல்யாணம்", "திருமணம்"),
           "workshop": ("ஒர்க்ஷாப்",), "interview": ("இன்டர்வியூ",), "exam": ("எக்ஸாம்", "பரீட்சை", "தேர்வு"),
           "event": ("ஈவென்ட்",), "work": ("வேலை", "வேலைக்கு", "வேலையா"), "office": ("ஆபீஸ்", "அலுவலகம்"),
           "meeting": ("மீட்டிங்",), "client": ("க்ளையன்ட்",), "business": ("பிசினஸ்", "தொழில்"),
           "seminar": ("கருத்தரங்கு",)}
_SKIP_PURPOSE = ("தெரியல", "தெரியாது", "ஒண்ணும் இல்ல", "ஒன்னுமில்ல", "விடுங்க", "பிறகு", "ஸ்கிப்", "வேண்டாம்")

WORDS = {
    "voice.agent:_CANCEL_FIRST_WORDS": _w("ரத்து கேன்சல் கான்சல் raththu rathu cancel kensal"),
    "voice.agent:_DECLINE_FOLLOWUP_BLOCK": _TRIPISH_BLOCK,
    "voice.agent:_DECLINE_FOLLOWUP_REFS": _REF,
    "voice.agent:_DELETE_WORDS_BN": _DELETE,
    "voice.agent:_NO": _NO_CORE + _NO_FILL,
    "voice.agent:_NO_BN": _NO_CORE + _NO_FILL,
    "voice.agent:_NO_BN_CORE": _NO_CORE,
    "voice.agent:_NO_CORE": _NO_CORE,
    "voice.agent:_ORIGIN_SKIP_FILLER": _ORIGIN_SKIP_FILLER,
    "voice.agent:_ORIGIN_SKIP_PHRASES": _ORIGIN_SKIP_PHRASES,
    "voice.agent:_ORIGIN_START": _ORIGIN_START,
    "voice.agent:_ORIGIN_WHEN": _ORIGIN_WHEN,
    "voice.agent:_PLAN_START": _PLAN_START,
    "voice.agent:_REQUEST_WORDS": _REQUEST,
    "voice.agent:_SAVE_WORDS_BN": _SAVE,
    "voice.agent:_THANKS_WORDS": _THANKS,
    "voice.agent:_TRIP_WORDS_BN": _TRIP_WORDS,
    "voice.agent:_YES": _YES_CORE + _YES_FILL,
    "voice.agent:_YES_BN": _YES_CORE + _YES_FILL,
    "voice.agent:_YES_BN_CORE": _YES_CORE,
    "voice.agent:_YES_CORE": _YES_CORE,
    "voice.bn_words:BN_DAY_WORDS": DAYS,
    "voice.bn_words:BN_MONTH_VARIANTS": MONTH_WORDS,
    "voice.bn_words:BN_MULTIPLIERS": MULTIPLIERS,
    "voice.bn_words:BN_NUMBER_VARIANTS": NUMBER_VARIANTS,
    "voice.bn_words:BN_ZERO_ANSWERS": list(ZERO_ANSWERS),
    "voice.booking_voice:NUMBER_WORDS": NUMBERS,
    "voice.booking_voice:_AC": _w("ஏசி கிளாஸ் டியர் ac class tier"),
    "voice.booking_voice:_AGE_LABELS": _AGE_LABELS,
    "voice.booking_voice:_AGE_UNITS": _AGE_UNITS,
    "voice.booking_voice:_AIRLINE_FILLER": _AIRLINE_FILLER,
    "voice.booking_voice:_AIRLINE_PHRASES": _AIRLINE_PHRASES,
    "voice.booking_voice:_ALL_SERVICES": _ALL_SERVICES,
    "voice.booking_voice:_ALL_TIME_WORDS": _ALL_TIME,
    "voice.booking_voice:_BOOK": _BOOK,
    "voice.booking_voice:_BUDGET": _BUDGET,
    "voice.booking_voice:_CANCEL_PHRASES": _CANCEL_PHRASES,
    "voice.booking_voice:_CANCEL_WORDS": _CANCEL,
    "voice.booking_voice:_CHEAPEST": _CHEAPEST,
    "voice.booking_voice:_CLASS_NUM": {**{w: "1A" for w in _w("முதல் ஒண்ணு ஒன்று ஃபர்ஸ்ட் mudhal onnu ondru first")},
                                       **{w: "2A" for w in _w("இரண்டாம் ரெண்டு இரண்டு செகண்ட் irandaam rendu irandu second")},
                                       **{w: "3A" for w in _w("மூன்றாம் மூணாம் மூணு மூன்று தேர்ட் moonraam moonaam moonu moonru third")}},
    "voice.booking_voice:_CLASS_NUM_STAR": {**{w: 3 for w in _w("மூணு மூன்று த்ரீ moonu moonru three")},
                                            **{w: 4 for w in _w("நாலு நான்கு ஃபோர் naalu naangu four")},
                                            **{w: 5 for w in _w("அஞ்சு ஐந்து ஃபைவ் anju ainthu five")}},
    "voice.booking_voice:_DECIDE_PHRASES": _DECIDE_PHRASES,
    "voice.booking_voice:_DECIDE_WORDS": _DECIDE_WORDS,
    "voice.booking_voice:_DIGIT_WORDS": DIGITS,
    "voice.booking_voice:_DONT_KNOW": _DONT_KNOW,
    "voice.booking_voice:_FIX_NAME": _FIX_NAME,
    "voice.booking_voice:_FIX_NEG": _FIX_NEG,
    "voice.booking_voice:_F_AIRLINE": _F_AIRLINE,
    "voice.booking_voice:_F_CLASS": _F_CLASS,
    "voice.booking_voice:_F_NUMBER": _F_NUMBER,
    "voice.booking_voice:_F_PEOPLE": _F_PEOPLE,
    "voice.booking_voice:_F_PEOPLE_WITH": _F_PEOPLE_WITH,
    "voice.booking_voice:_F_PHONE": _F_PHONE,
    "voice.booking_voice:_F_ROOMS": _F_ROOMS,
    "voice.booking_voice:_F_TATKAL": _F_TATKAL,
    "voice.booking_voice:_F_TIME": _F_TIME,
    "voice.booking_voice:_LEAD_LINK": _LEAD_LINK,
    "voice.booking_voice:_LUXURY": _LUXURY,
    "voice.booking_voice:_NAME_EXTRA_FILLER": _NAME_EXTRA,
    "voice.booking_voice:_NAME_FILLER": _NAME_FILLER,
    "voice.booking_voice:_NAME_MARKERS": _NAME_MARKERS,
    "voice.booking_voice:_NOT_OURS": _NOT_OURS,
    "voice.booking_voice:_NO_WORDS": _NO_WORDS,
    "voice.booking_voice:_BN_AIRLINE_PHRASES": _AIRLINE_PHRASES,
    "voice.booking_voice:_PARTS": _PARTS,
    "voice.booking_voice:_PHONE_FILLER": _PHONE_FILLER,
    "voice.booking_voice:_REPEAT": {**{w: 2 for w in _w("டபுள் இரட்டை dabul irattai")}, **{w: 3 for w in _w("ட்ரிப்பிள் டிரிபிள் tripil triple")}},
    "voice.booking_voice:_SAID_PHRASES": _AIRLINE_PHRASES,
    "voice.booking_voice:_SERVICE_WORDS": _SERVICE_WORDS,
    "voice.booking_voice:_SLEEPER": _SLEEPER,
    "voice.booking_voice:_STAR": _STAR,
    "voice.booking_voice:_TIMES": _TIMES,
    "voice.booking_voice:_WHO": _WHO,
    "voice.booking_voice:_YATRI_LIKE": _YATRI_LIKE,
    "voice.booking_voice:_YES_EXTRA": _YES_EXTRA,
    "voice.confirm_words:_FILLER": _w("""இது இந்த அது அந்த தான் நீங்க நீங்கள் இப்போ அப்புறம் ப்ளீஸ் தயவுசெய்து ட்ரிப் டிரிப் விவரம் நன்றி சூப்பர் செம
கலக்கல் ரொம்ப ஒரு எல்லாம் எல்லாத்தையும் அண்ணா தம்பி சார் idhu indha adhu andha thaan neenga ippo appuram please trip nandri super sema romba oru ellam"""),
    "voice.confirm_words:_NEGATIVE": _NO_CORE + _w("""மாத்து மாத்துங்க மாத்தணும் மாற்று வேற நில்லுங்க நில்லு பொறுங்க நிறுத்தி maathu maathunga maatrunga vera nillunga nillu porunga"""),
    "voice.confirm_words:_POSITIVE": _YES_CORE + _w("""பண்ணுங்க செய்யுங்க போடுங்க ஆக்குங்க உருவாக்குங்க தொடங்குங்க ஆரம்பிங்க போகலாம் பண்ணிடுங்க
pannunga seiyunga podunga aakkunga uruvaakkunga thodangunga arambinga pogalam pannidunga"""),
    "voice.confirm_words:_POSITIVE_PHRASES": _POSITIVE_PHRASES,
    "voice.draft:NOT_A_CITY_WORDS": _w("""நான் என் எனக்கு இப்போ ஊர் இடம் எங்க எங்கே தெரியல தெரியாது இருந்து அது இது தான் சிட்டி சிட்டிக்கு ஒண்ணும் இல்ல இல்லை வேண்டாம்
விடுங்க பிறகு ஸ்கிப் ஏதாவது எதுவும் naan en enakku ippo oor idam enga enge theriyala theriyaadhu irundhu adhu idhu thaan city onnum illa illai vendam vidunga piragu skip"""),
    "voice.languages:AND_WORD": None,       # (tables, below)
    "voice.tools.lookups:DAY_WORDS": DAYS,
    "trip_purpose:_LABELS_BN": _LABELS,
    "trip_purpose:_SKIP_PHRASES_BN": list(_SKIP_PURPOSE),
    "trip_purpose:_TYPE_WORDS_BN": _TYPE_WORDS,
}
del WORDS["voice.languages:AND_WORD"]
# "I want to go out": trip or nearby (voice/nearby_choice.py)
WORDS.update({
    "voice.nearby_choice:_GO_OUT": _w("சுத்த சுத்தணும் சுற்ற சுற்றணும்"),
    "voice.nearby_choice:_GO_OUT_WEAK": _w("வெளிய வெளியே"),
    "voice.nearby_choice:_WISH": _w("போகணும் போலாம் போகலாம் போக ஆசை"),
    "voice.nearby_choice:_FILLER": _w("நான் எனக்கு நாங்க எங்கயாவது எங்கேயாவது கொஞ்சம் இருக்கு தோணுது இன்னைக்கு"),
    "voice.nearby_choice:_NOT_A_STATEMENT": _w("எங்க எங்கே என்ன எப்போ எந்த எப்படி காட்டுங்க திறங்க இடம்"),
    "voice.nearby_choice:_TRIP": _w("ட்ரிப் டிரிப் பயணம் டூர் தூரம்"),
    "voice.nearby_choice:_NEARBY": _w("பக்கத்துல பக்கத்துலயே பக்கத்தில் அருகில் அருகே"),
    "voice.nearby_choice:_NEGATION": _w("இல்ல இல்லை வேண்டாம் வேணாம்"),
    "voice.nearby_choice:_ANSWER_FILLER": _w("போதும் நான் எனக்கு நாங்க எங்கயாவது எங்கேயாவது கொஞ்சம் இருக்கு தோணுது இன்னைக்கு சுத்த சுத்தணும் சுற்ற சுற்றணும் போகணும் போலாம் போகலாம் போக ஆசை"),
    "voice.nearby_choice:_UNCLEAR": _w("இல்ல இல்லை வேண்டாம் வேணாம்") + list(_YES_CORE) + list(_DONT_KNOW),
    "voice.nearby_choice:_HALF": _w("அரை பாதி"),
    "voice.nearby_choice:_FULL": _w("முழு ஃபுல்"),
    "voice.nearby_choice:_DAY_WORD": _w("நாள் நாளா"),
    "voice.nearby_choice:_DAY_FILLER": _w("நாள் நாளா வேணும் போதும்"),
    "voice.nearby_choice:_CITY_FILLER": _w("இருக்கேன் இப்போ ஊர் நான் எனக்கு நாங்க எங்கயாவது எங்கேயாவது கொஞ்சம் இருக்கு தோணுது இன்னைக்கு"),
    "voice.nearby_choice:_OTHER_INTENT": _w("எங்க எங்கே என்ன எப்போ எந்த எப்படி காட்டுங்க திறங்க இடம் ட்ரிப் டிரிப் பயணம் டூர் தூரம் பக்கத்துல பக்கத்துலயே பக்கத்தில் அருகில் அருகே சுத்த சுத்தணும் சுற்ற சுற்றணும் போகணும் போலாம் போகலாம் போக ஆசை இல்ல இல்லை வேண்டாம் வேணாம் வானிலை மழை") + list(_YES_CORE) + list(WORDS["voice.booking_voice:_CANCEL_WORDS"]) + list(WORDS["voice.agent:_CANCEL_FIRST_WORDS"]),
})
WORDS = sanitise(WORDS)

# --------------------------------------------------------------------------------------------------- what Tamil says
_OR = " இல்லன்னா "
_AND = " அப்புறம் "

TABLES = {
    "booking_flow:ALREADY": "உங்க கோரிக்கை {no} ஏற்கனவே சேவ் ஆயிடுச்சு.",
    "booking_flow:CANCELLED": "சரி.",
    "booking_flow:DONE": "இது இப்போதைக்கு சோதனைதான். எதுவும் அனுப்பல.",
    "booking_flow:ERRORS": {
        "services_empty": "ஃப்ளைட், ட்ரெயின், ஹோட்டல் — குறைஞ்சது ஒண்ணு தேர்ந்தெடுங்க.",
        "choice_invalid": "புரியல.",
        "name_invalid": "பேர்ல எழுத்துக்கள் மட்டும் இருக்கணும், 2 முதல் 60 வரை.",
        "name_script": "பேரை தமிழ், ஆங்கிலம் அல்லது இந்தியில எழுதுங்க.",
        "airline_invalid": "ஏர்லைன் பேரை எழுத்துல மட்டும் சொல்லுங்க.",
        "airline_script": "ஏர்லைன் பேரை தமிழ், ஆங்கிலம் அல்லது இந்தியில எழுதுங்க.",
        "airline_name_needed": "எந்த ஏர்லைன்?",
        "age_mismatch": "ட்ரிப்ல இருக்கற பெரியவங்க, குழந்தைங்க வகைக்கு மாறா இருக்கற வயசை சரிபாத்து உறுதி பண்ணுங்க.",
        "age_invalid": "வயசை 0 முதல் 110 வரை முழு எண்ணா சொல்லுங்க.",
        "rooms_invalid": "ரூம் 1 முதல் 9 வரை இருக்கலாம்.",
        "phone_invalid": "அந்த நம்பர் சரியா இல்ல. 6, 7, 8 அல்லது 9-ல தொடங்கற 10 இலக்க மொபைல் நம்பர் சொல்லுங்க.",
        "decide_not_allowed": "இதை நீங்களே சொல்லணும்.",
        "stale": "இந்தக் கேள்வி மாறிடுச்சு.",
        "trip_past": "இந்த ட்ரிப் முடிஞ்சிடுச்சு.",
        "save_failed": "கோரிக்கையை சேவ் பண்ண முடியல. கொஞ்ச நேரம் கழிச்சு திரும்ப முயற்சி பண்ணுங்க.",
        "no_travellers": "இந்த ட்ரிப்ல பயணிகள் யாருமில்ல.",
    },
    "booking_flow:PROMPTS": {
        "services": "ஃப்ளைட், ட்ரெயின், ஹோட்டல் — எது வேணும்? ஒண்ணு அல்லது அதிகமா சொல்லுங்க.",
        "flight_time": "ஃப்ளைட் எந்த நேரம்? காலை, மதியம், சாயங்காலம், இரவு?",
        "flight_airline": "ஏதாவது குறிப்பிட்ட ஏர்லைன் வேணுமா, இல்ல மலிவானது போதுமா?",
        "train_class": "ட்ரெயின்ல எந்த கிளாஸ்? ஸ்லீப்பர், 3AC, 2AC, இல்ல 1AC?",
        "train_time": "ட்ரெயின் எந்த நேரம்? காலை, மதியம், சாயங்காலம், இரவு?",
        "train_tatkal": "தட்கல் ஓகேவா?",
        "hotel_type": "எந்த மாதிரி ஹோட்டல்? பட்ஜெட், 3-ஸ்டார், இல்ல 4-ஸ்டார் அதுக்கு மேல?",
        "hotel_rooms": "எத்தனை ரூம்? 1 முதல் 9 வரை.",
        "name_adult": "{n}-வது பயணியோட பேர் என்ன?",
        "name_child": "{n}-வது குழந்தையோட பேர் என்ன?",
        "travellers_intro": "இப்போ பயணிகளோட பேரும் வயசும் சொல்லுங்க.",
        "age": "{name}-க்கு எத்தனை வயசு?",
        "age_child_check": "{name}-க்கு {age} வயசா? இது குழந்தைக்கான இடம். சரியா?",
        "age_adult_check": "{name}-க்கு {age} வயசா? இது பெரியவங்களுக்கான இடம். சரியா?",
        "phone": "ஒரு மொபைல் நம்பர் சொல்லுங்க, 10 இலக்கம்.",
        "phone_ok": "நம்பர்: {digits}. சரியா?",
        "review": "சரியா?",
        "review_screen": "விவரங்களை பாருங்க.",
        "change": "எதை மாத்தணும்? ஃப்ளைட், ட்ரெயின், ஹோட்டல், பயணிகள், இல்ல போன்?",
    },
    "booking_flow:SAVED": "உங்க கோரிக்கை சேவ் ஆயிடுச்சு: {no}. இது இப்போதைக்கு சோதனைதான், பார்ட்னருக்கு அனுப்பல.",
    "booking_flow:SENDING": "உங்க கோரிக்கை சேவ் ஆயிடுச்சு: {no}. பார்ட்னருக்கு அனுப்பிட்டு இருக்கோம்.",
    "booking_flow:SEND_FAILED": "உங்க கோரிக்கை சேவ் ஆயிடுச்சு ({no}), ஆனா பார்ட்னருக்கு அனுப்ப முடியல. திரும்ப முயற்சி பண்றோம்.",
    "booking_flow:SENT": "உங்க கோரிக்கை சேவ் ஆயிடுச்சு: {no}. பார்ட்னருக்கு அனுப்பியாச்சு, {hours} மணி நேரத்துக்குள்ள உங்களை தொடர்பு கொள்வாங்க.",
    "booking_flow:_SPOKEN": {
        "morning": "காலை", "afternoon": "மதியம்", "evening": "சாயங்காலம்", "night": "இரவு", "any": "எது கிடைக்குதோ அது",
        "SL": "ஸ்லீப்பர்", "3A": "3AC", "2A": "2AC", "1A": "1AC", "budget": "பட்ஜெட்", "3star": "3-ஸ்டார்",
        "4plus": "4-ஸ்டார் அல்லது அதுக்கு மேல", "cheapest": "மலிவானது", "tatkal_yes": "தட்கல் ஓகே", "tatkal_no": "தட்கல் வேண்டாம்",
        "room": "ரூம்", "rooms": "ரூம்", "traveller": "பயணி", "travellers": "பயணிகள்",
        "consent": "விவரங்கள் எங்க புக்கிங் பார்ட்னருக்கு போகும்.",
    },
    "tour_guide_service:VOICE_DECLINE": "நான் உங்க ட்ரிப்புக்கு மட்டும்தான் உதவ முடியும்.",
    "tour_guide_service:VOICE_LANG_RULE": "Reply in natural, simple, colloquial spoken Tamil written in Tamil script (not formal or literary Tamil). Keep it short.",
    "tour_guide_service:VOICE_NOTE": "விவரங்கள் மாறலாம்.",
    "tour_guide_service:VOICE_NO_FACTS": "இப்போ நம்பகமான தகவல் கிடைக்கல.",
    "voice.agent:ACK_REPLY": "சரி.",
    "voice.agent:ANSWER_FAILED": "இப்போ பதில் கிடைக்கல, கொஞ்ச நேரம் கழிச்சு திரும்ப கேளுங்க.",
    "voice.agent:CANCELLED_REPLY": "சரி, ட்ரிப் உருவாக்கல. எதுவும் சேவ் ஆகல.",
    "voice.agent:CONFIRMED_REPLY": "உங்க ட்ரிப்பை உருவாக்கிட்டு இருக்கேன்.",
    "voice.agent:DATE_AGAIN": "சரி, எந்த தேதியில இருந்து எந்த தேதி வரை?",
    "voice.agent:DAYS_LENGTH": ", {n} நாள்",
    "voice.agent:DECLINE_REPLY": "நான் உங்க ட்ரிப்புக்கு மட்டும்தான் உதவ முடியும்.",
    "voice.agent:DELETE_REPLY": "ட்ரிப்பை டெலீட் பண்ண, நீங்களே கவனமா டெலீட் பட்டனை அழுத்துங்க.",
    "voice.agent:EDIT_UNSUPPORTED_REPLY": "இருக்கற ட்ரிப்பை குரல்ல மாத்த இன்னும் முடியாது. ட்ரிப் ஸ்கிரீன்ல ஸ்வாப் அல்லது ஆப்டிமைஸ் டே யூஸ் பண்ணலாம், மேப்ல இருந்து ஒரு இடத்தை இட்டினரில சேர்க்கலாம், இல்லன்னா புது ட்ரிப் பிளான் பண்றேன்.",
    "voice.agent:FALLBACK_BY_LANG": "சாரி, புரியல. திரும்ப சொல்லுங்க.",
    "voice.agent:NOTHING_CHANGED": "சரி, எதுவும் மாறல.",
    "voice.agent:NOTHING_TO_CONFIRM": "இப்போ உறுதி பண்ண எதுவும் இல்ல.",
    "voice.agent:OK_NO_REPLY": "சரி.",
    "voice.agent:ORIGIN_SKIPPED": "சரி, தொடங்கற ஊர் இல்லாம பண்றேன்.",
    "voice.agent:PLAN_ACCEPTED": "சரி, செக் பண்ண பிளான்ல இருந்து ஆரம்பிக்கலாம்.",
    "voice.agent:PLAN_DECLINED": "சரி.",
    "voice.agent:PLAN_OFFER": "{name}-க்கு செக் பண்ண பிளான் ஒண்ணு இருக்கு. அதுல இருந்து ஆரம்பிக்கலாமா?",
    "voice.agent:READY_REPLY": "எல்லா விவரமும் ரிவ்யூ பக்கத்துல இருக்கு. பாத்துட்டு ப்ரொசீட் அழுத்துங்க, இல்லன்னா ஆமான்னு சொல்லுங்க.",
    "voice.agent:REPLACED_NOTE": "முந்தைய ட்ரிப் டிராஃப்டை விட்டுட்டேன்.",
    "voice.agent:TRY_LATER_REPLY": "இப்போ பதில் சொல்ல முடியல, கொஞ்ச நேரம் கழிச்சு திரும்ப முயற்சி பண்ணுங்க.",
    "voice.agent:UNCLEAR_REPLY": "புரியல, திரும்ப சொல்லுங்க.",
    "voice.booking_voice:AGE_GUESS": "வயசு {age} ஆ? சரியா?",
    "voice.booking_voice:AIRLINE_ASK": "{name} ஏர்லைனா? சரியா?",
    "voice.booking_voice:DECIDE_OFFER": "'நீங்களே முடிவு பண்ணுங்க'ன்னு எடுத்துக்கவா?",
    "voice.booking_voice:NAME_UNCLEAR": "பேர் புரியல. திரும்ப சொல்லுங்க, இல்லன்னா ஸ்கிரீன்ல டைப் பண்ணுங்க.",
    "voice.booking_voice:NO_TRIP": "முதல்ல ஒரு ட்ரிப்பை திறங்க.",
    "voice.booking_voice:RESUMED": "புக்கிங்கை தொடர்றேன்:",
    "voice.booking_voice:SAY_NAME": "சரியான பேரை சொல்லுங்க.",
    "voice.booking_voice:SCREEN_HINT": "ஸ்கிரீன்ல இருக்கற பட்டனையும் அழுத்தலாம்.",
    "voice.booking_voice:TYPE_HINT": "ஸ்கிரீன்லயும் டைப் பண்ணலாம்.",
    "voice.booking_voice:TYPE_ONLY": "ஸ்கிரீன்ல டைப் பண்ணுங்க.",
    "voice.booking_voice:UNCLEAR": "புரியல.",
    "voice.draft:AREA_GIVE_UP": "{name}-ம் கிடைக்கல, அதனால ஏரியா இல்லாம பண்றேன்.",
    "voice.draft:AREA_RETRY": "{city} பக்கத்துல {name} கிடைக்கல. ஏரியாவை திரும்ப சொல்லுங்க, இல்லன்னா ஸ்கிப் சொல்லுங்க?",
    "voice.draft:NEAR_AREA": ", {area} பக்கத்துல",
    "voice.draft:ORIGIN_CHECK": "{name}-ல இருந்து தொடங்கறீங்களா? சரியா?",
    "voice.draft:ORIGIN_GIVE_UP": "{name}-ம் கிடைக்கல, அதனால தொடங்கற ஊர் இல்லாம பண்றேன்.",
    "voice.draft:ORIGIN_RETRY": "{name} கிடைக்கல. திரும்ப சொல்லுங்க, இல்லன்னா ஸ்கிப் சொல்லுங்க?",
    "voice.draft:ORIGIN_SUGGEST": "நீங்க இப்போ {city}-ல இருக்கீங்க. {city}-ல இருந்து {destination}-க்கு போறீங்களா?",
    "voice.draft:ORIGIN_SAME": "{name}-ல இருந்து {name}-க்கு போறீங்களா? சரியா?",
    "voice.draft:OWN_PURPOSE": "உங்க {text}-க்காக",
    "voice.draft:PROBLEMS": {
        "place_not_found": "{name} இந்தியால கிடைக்கல. எந்த இடம்?",
        "date_unclear": "தேதி புரியல.",
        "days_range": "ட்ரிப் 1 முதல் 30 நாள் வரை இருக்கலாம்.",
        "past_date": "அந்த தேதி முடிஞ்சு போச்சு. வர்ற தேதியை சொல்லுங்க.",
        "too_far_ahead": "ட்ரிப் அதிகபட்சம் ஒரு வருஷம் முன்னாடிதான் தொடங்கலாம்.",
        "end_before_start": "முடிவு தேதி தொடக்க தேதிக்கு முன்னாடி இருக்கு.",
        "too_long": "ட்ரிப் அதிகபட்சம் 30 நாள்தான்.",
        "start_first": "முதல்ல தொடக்க தேதியை சொல்லுங்க.",
        "adults_min": "குறைஞ்சது ஒரு பெரியவர் வரணும்.",
        "children_unclear": "குழந்தைங்க எண்ணிக்கை புரியல.",
        "too_many": "ஒரு ட்ரிப்புல அதிகபட்சம் {n} பயணிகள்தான்.",
        "budget_unclear": "பட்ஜெட் புரியல.",
        "budget_min": "பட்ஜெட் குறைஞ்சது ₹{n:,} இருக்கணும்.",
        "budget_max": "இந்த ட்ரிப்புக்கு பட்ஜெட் அதிகபட்சம் ₹{n:,} இருக்கலாம்.",
    },
    "voice.draft:PURPOSE_SKIPPED": "",
    "voice.draft:PURPOSE_WORDS": {
        "leisure": "சுற்றுலாவுக்காக", "business": "வேலைக்காக", "event": "ஒரு நிகழ்ச்சிக்காக", "pilgrimage": "யாத்திரைக்காக",
        "other": "நீங்க சொன்ன காரணத்துக்காக",
    },
    "voice.draft:QUESTIONS": {
        "destination": "எங்க போகணும்?",
        "start_date": "எந்த தேதியில இருந்து எந்த தேதி வரை?",
        "end_date": "எந்த தேதி வரை?",
        "adults": "எத்தனை பெரியவங்க போறீங்க?",
        "children": "குழந்தைங்க யாராவது வராங்களா?",
        "budget_inr": "மொத்த பட்ஜெட் எவ்வளவு?",
        "origin_city": "எந்த ஊர்ல இருந்து தொடங்கறீங்க?",
        "purpose": "ட்ரிப் எதுக்கு? சுற்றுலா, வேலை, ஹேக்கத்தான் மாதிரி நிகழ்ச்சி, யாத்திரை, இல்லன்னா வேற ஏதாவதா?",
        "base_area": "நீங்க பெரும்பாலும் எந்த ஏரியால இருப்பீங்க? உதாரணமா எலக்ட்ரானிக் சிட்டி.",
        "day_part": "முழு நாளா, அரை நாளா?",
    },
    "voice.draft:READBACK": "{start} முதல் {end} வரை, {nights}{why}. சரியா?",
    "voice.draft:READBACK_FROM": "{frm}-ல இருந்து {to}-க்கு, {start} முதல் {end} வரை, {nights}, {who}{why}. சரியா?",
    "voice.draft:SUMMARY": "{dest}{origin}, {start} முதல் {end} வரை, {who}, பட்ஜெட் ₹{budget:,}. கன்பார்ம் பண்ணா ரிவ்யூ பக்கத்துல இருக்கற விவரம் சேவ் ஆகும். குரல்ல ட்ரிப்பை திரும்ப எடுக்க முடியாது.",
    "voice.languages:AND_WORD": _AND,
    "voice.languages:OR_WORD": _OR,
    "voice.languages:_RULE_OVERRIDE": "- Always reply in colloquial spoken Tamil (Tamil script, not formal or literary Tamil), whatever language the user speaks. Keep it short.",
    "voice.pages:CONFIRM": {
        "home": "ஹோம் திறந்துட்டேன்.", "my_trips": "உங்க ட்ரிப்களை திறந்துட்டேன்.", "trip": "உங்க ட்ரிப்பை திறந்துட்டேன்.",
        "itinerary": "உங்க இட்டினரியை திறந்துட்டேன்.", "itinerary_day": "நாள் {n}-ஐ திறந்துட்டேன்.", "map": "மேப்பை திறந்துட்டேன்.",
        "food": "சாப்பாடு இடங்களை திறந்துட்டேன்.", "rides": "ரைட்ஸை திறந்துட்டேன்.", "expenses": "உங்க செலவுகளை திறந்துட்டேன்.",
        "explore": "எக்ஸ்ப்ளோரை திறந்துட்டேன்.", "guide": "டூர் கைடை திறந்துட்டேன்.", "saved_places": "நீங்க சேவ் பண்ண இடங்களை திறந்துட்டேன்.",
        "more": "மேலும் ஆப்ஷன்களை திறந்துட்டேன்.", "plan_trip": "புது ட்ரிப்பை திறந்துட்டேன்.",
    },
    "voice.pages:NO_TRIP_REPLY": "எந்த ட்ரிப்பும் திறந்து இல்ல, உங்க ட்ரிப்களை திறக்கறேன்.",
    "voice.pages:WHICH_PAGE_REPLY": "எந்த பக்கத்தை திறக்கணும்?",
    "voice.pipeline:EMPTY_BY_LANG": "எதுவும் கேக்கல. திரும்ப சொல்லுங்க.",
    "voice.tools.actions:AND_WORD": _AND,
    "voice.tools.actions:ASK_WHICH": "எது: {names}?",
    "voice.tools.actions:CATEGORY_WORD": {"food": "சாப்பாடு", "transport": "பயணம்", "stay": "தங்கறது", "shopping": "ஷாப்பிங்",
                                          "tickets": "டிக்கெட்", "other": "மத்தது"},
    "voice.tools.actions:DAY_TAG": "{title} (நாள் {n})",
    "voice.tools.actions:OR_WORD": _OR,
    "voice.tools.actions:T": {
        "no_trip": "எந்த ட்ரிப்ல?",
        "trip_changed": "இப்போ வேற ட்ரிப் திறந்திருக்கு, அதனால எதுவும் மாறல. திரும்ப சொல்லுங்க.",
        "no_itinerary": "இந்த ட்ரிப்போட இட்டினரி இன்னும் தயாராகல.",
        "which_activity": "எந்த ஆக்டிவிட்டி? இட்டினரில அந்த பேர் கிடைக்கல.",
        "no_activity_named": "எந்த ஆக்டிவிட்டி?",
        "no_place": "எந்த இடம்? முதல்ல தேடுங்க இல்லன்னா திறங்க, அப்புறம் சேவ்னு சொல்லுங்க.",
        "not_saved": "அந்த இடம் சேவ் ஆகல.",
        "bad_amount": "எவ்வளவு ஆச்சு, ரூபாயில?",
        "regen_ask": "முழு இட்டினரியையும் திரும்ப உருவாக்கவா? கொஞ்ச நேரம் ஆகும்.",
        "regen_busy": "இட்டினரி ஏற்கனவே உருவாக்கிட்டு இருக்கு, கொஞ்சம் பொறுங்க.",
        "regen_done": "இட்டினரியை திரும்ப உருவாக்கிட்டு இருக்கேன். தயாரானதும் சொல்றேன்.",
        "rate_limited": "இப்போ நிறைய கோரிக்கை வருது, கொஞ்ச நேரம் கழிச்சு முயற்சி பண்ணுங்க.",
        "failed": "அது நடக்கல, திரும்ப முயற்சி பண்ணுங்க.",
        "gone": "அந்த ட்ரிப் இப்போ இல்ல; எதுவும் மாறல.",
    },
    "voice.tools.lookups:AND_WORD": _AND,
    "voice.tools.lookups:DAY_ON": "{day} {mon}-ல",
    "voice.tools.lookups:MAPS_UNAVAILABLE": "மேப் தேடல் இப்போ இல்ல.",
    "voice.tools.lookups:MODE_WORDS": {"drive": "காருல", "two_wheeler": "பைக்குல", "walk": "நடந்து"},
    "voice.tools.lookups:NEARBY_FOUND": "{where} இந்த {Plural} கிடைச்சுது: {names}. மேப்ல காட்டறேன்.",
    "voice.tools.lookups:NEARBY_NONE": "{where} {plural} எதுவும் கிடைக்கல.",
    "voice.tools.lookups:NO_LOCATION": "உங்க லொகேஷன் கிடைக்கல. லொகேஷனை ஆன் பண்ணுங்க.",
    "voice.tools.lookups:NO_SUCH_TRIP": "அந்த மாதிரி ட்ரிப் கிடைக்கல.",
    "voice.tools.lookups:OR_WORD": _OR,
    "voice.tools.lookups:RAIN_CHANCE": "மழை வர {p}% வாய்ப்பு",
    "voice.tools.lookups:ROUTE_NONE_STRAIGHT": "{unavailable} நேர் தூரம் {straight}.",
    "voice.tools.lookups:ROUTE_UNAVAILABLE": "ரூட் இப்போ கிடைக்கல.",
    "voice.tools.lookups:TEMP_HIGH": "அதிகபட்சம் {t}°C",
    "voice.tools.lookups:TRAVEL_REPLY": "{name} உங்க லொகேஷன்ல இருந்து {dist}, {words} {dur} ஆகும்.",
    "voice.tools.lookups:WEATHER_JUDGEMENT": {
        "rain_yes": "ஆமா, மழை வரலாம்.", "rain_maybe": "ஒருவேளை மழை வரலாம்.", "rain_no": "இல்ல, மழை வர வாய்ப்பு கம்மி.",
        "go_fine": "ஆமா, வானிலை நல்லா இருக்கு.", "go_rain": "மழை வர வாய்ப்பு அதிகம்.", "go_hot": "ரொம்ப வெயிலா இருக்கும்.",
        "go_cold": "நல்லா குளிரா இருக்கும்.", "go_okay": "வானிலை பரவாயில்ல.",
    },
    "voice.tools.lookups:WEATHER_REPLY": "{when} {name}-ல {parts}.",
    "voice.tools.lookups:WHERE_HERE": "உங்க பக்கத்துல",
    "voice.tools.lookups:WHERE_NEAR": "{spoken} பக்கத்துல",
    "voice.tools.lookups:WHICH_MONTH": "{mo} மாசத்தது",
    "voice.tools.smart:ONE_STOP": "ஒரு இடம்",
    "voice.tools.save_day:TEXT": {
        "q_arrival": 'நீங்க எத்தனை மணிக்கு வந்து சேருவீங்க?',
        "q_arrival_station": 'நீங்க ஸ்டேஷனுக்கு எத்தனை மணிக்கு வருவீங்க?',
        "q_event_time": '{event} எத்தனை மணிக்கு?',
        "q_place": '{what} எங்க இருக்கு? இடத்தோட பேர் சொல்லுங்க.',
        "q_start": 'நீங்க எங்க இருந்து கிளம்புவீங்க?',
        "no_today": 'இந்த ட்ரிப்ல இன்னைக்கு பிளான் எதுவும் இல்ல.',
        "keep": 'வெச்சுக்கறது: {items}.',
        "move": 'நேரம் மாறுறது: {items}.',
        "skip": 'விடுறது: {items}.',
        "leave": '{event}-க்கு {time}-க்குள்ள கிளம்புங்க.',
        "conditional": '{event} {time}-க்கு இருந்தா மட்டும்தான் இந்த பிளான் சரியா வரும்.',
        "plan_time": '{event} நேரத்தை உங்க பிளான்ல இருந்து எடுத்தேன், உறுதி பண்ணிக்கங்க.',
        "walk": 'ஒரு தடவைக்கு {m} மீட்டருக்கு மேல நடக்க மாட்டீங்கன்னு எடுத்துக்கிட்டேன்.',
        "vehicle": '{places}-க்கு ஆட்டோ இல்ல கேப் எடுங்க.',
        "start_from": 'நீங்க {place}-ல இருந்து கிளம்புவீங்கன்னு எடுத்துக்கிட்டேன்.',
        "arrival_calc": 'தாமதத்தை சேர்த்து வர்ற நேரம் {time}-ன்னு எடுத்தேன்.',
        "unsure": 'பயண நேரம் தோராயம்தான்; படிக்கட்டு, கூட்டம் பத்தி தகவல் இல்ல.',
        "unknown_hours": '{items} எப்போ திறந்திருக்கும்னு தெரியல.',
        "untouched": '{items} அப்படியே இருக்கும்.',
        "hotel_after": '{event}-க்கு முன்னாடி ஹோட்டல் முடியாது, அதனால ஹோட்டல் அப்புறம்.',
        "hotel_dropped": 'இன்னைக்கு பிளான்ல ஹோட்டல் செக்-இன் பொருந்தல.',
        "tight": 'நேரம் குறைவு: நேரா {event}-க்கு போங்க, {time}-க்கு சேருவீங்க.',
        "missed": '{event} ஆரம்பிக்கறதுக்குள்ள போக முடியாது: நேரா போனா {time}-க்கு சேருவீங்க.',
        "cant": '{event}-க்கு வழி கிடைக்கல, பிளான் ஆகல.',
        "apply_q": 'செயல்படுத்தவா?',
        "leave_short": '{event} {at} எனக் கொண்டு {time}-க்குள் கிளம்புங்கள்; நேரம் தோராயம்.',
        "unsure_short": 'நேரம் தோராயம்.',
        "applied": 'முடிஞ்சுது, இன்னைக்கு பிளானை மாத்திட்டேன்.',
        "no_change": 'இட்டினரியில எதுவும் மாத்த வேண்டியதில்ல.',
    },
    "voice.tools.smart:TEXT": {
        "no_trip": "முதல்ல ஒரு ட்ரிப்பை திறங்க.",
        "no_itinerary": "உங்க இட்டினரி இன்னும் தயாராகல.",
        "not_found": "அந்த ட்ரிப் கிடைக்கல.",
        "need_day": "எந்த நாள்? நாள் எண்ணை சொல்லுங்க, இல்லன்னா இன்னைக்கு, நாளைக்குன்னு சொல்லுங்க.",
        "outside_trip": "ட்ரிப் {start} முதல் {end} வரை. எந்த நாள்?",
        "past_day": "அந்த நாள் முடிஞ்சு போச்சு.",
        "too_far": "அவ்ளோ தூரத்துக்கு இன்னும் வானிலை கணிப்பு இல்ல.",
        "forecast_unavailable": "இப்போ வானிலை கிடைக்கல.",
        "no_bad_weather_day": "{when} வானிலை நல்லா இருக்கு, பிளானை மாத்த தேவையில்ல.",
        "no_bad_weather_trip": "உங்க ட்ரிப்புக்கு வானிலை நல்லா இருக்கு, பிளானை மாத்த தேவையில்ல.",
        "no_indoor_needed": "வானிலை மோசம், ஆனா உங்க பிளான்ல எதையும் மாத்த தேவையில்ல.",
        "rate_limited": "கொஞ்ச நேரம் கழிச்சு முயற்சி பண்ணுங்க.",
        "failed": "இப்போ பிளானை மாத்த முடியல, கொஞ்ச நேரம் கழிச்சு முயற்சி பண்ணுங்க.",
        "need_budget": "முதல்ல பட்ஜெட் சொல்லுங்க. எவ்வளவு?",
        "budget_low": "பட்ஜெட் குறைஞ்சது {min} ரூபாய் இருக்கணும். எவ்வளவு?",
        "budget_high": "பட்ஜெட் அதிகபட்சம் {max} ரூபாய்தான். எவ்வளவு?",
        "within_budget": "உங்க பிளான் ஏற்கனவே பட்ஜெட்டுக்குள்ள இருக்கு.",
        "no_savings": "மலிவான ஆப்ஷன் கிடைக்கல.",
        "no_activities": "அந்த நாள்ல எந்த ஆக்டிவிட்டியும் இல்ல.",
        "stale": "பிளான் ஏற்கனவே மாறிடுச்சு, அதனால எதுவும் மாத்தல.",
        "weather_q": "{when} {cond}ன்னு கணிப்பு இருக்கு. {what}?",
        "budget_q": "{saving} மிச்சப்படுத்த {what}?",
        "day_q_MINIMIZE_TRAVEL_TIME": "பயண நேரத்தை குறைக்க நாள் {n}-ஐ மாத்தி அமைக்கவா?",
        "day_q_RELAXED": "நாள் {n}-ஐ நிதானமா ஆக்கவா?",
        "day_q_MORE_SIGHTS": "அதிக இடங்கள் பாக்க நாள் {n}-ஐ மாத்தி அமைக்கவா?",
        "applied": "முடிஞ்சுது. {what}",
        "day_applied": "நாள் {n} இப்போ இப்படி: {titles}.",
        "cancelled": "சரி, எதுவும் மாத்தல.",
        "budget_ask_amount": "பட்ஜெட் எவ்வளவு வைக்கணும்?",
        "budget_same": "பட்ஜெட் ஏற்கனவே {amount} தான்.",
        "budget_change_q": "ட்ரிப் பட்ஜெட்டை {old}-ல இருந்து {new}-க்கு மாத்தவா?",
        "budget_set_q": "ட்ரிப் பட்ஜெட்டை {new}-ஆ வைக்கவா?",
        "budget_set_done": "முடிஞ்சுது. இப்போ பட்ஜெட் {new}.",
        "budget_cut_q": "{budget} பட்ஜெட்டுக்குள்ள கொண்டு வர {what}? {saving} மிச்சமாகும், மொத்தம் {total} ஆகும்.",
        "budget_up_q": "{budget} பட்ஜெட்டை பயன்படுத்த {what}? {extra} கூடுதலாகும், மொத்தம் {total} ஆகும்.",
        "budget_no_upgrade_save_q": "பொருந்தற மாற்றம் கிடைக்கல. ட்ரிப் பட்ஜெட்டை {new}-ஆ வைக்கவா?",
        "budget_shortfall": "அப்பவும் பிளான் {short} அதிகமாத்தான் இருக்கும்.",
        "budget_refit_hint": "பிளான் இப்போ {planned} ஆகுது. பட்ஜெட்டுக்கு ஏத்த மாதிரி மாத்த 'பட்ஜெட்டுக்குள்ள கொண்டு வா'ன்னு சொல்லுங்க.",
    },
}

# What the inline replies say; {fields} are the ones each call passes (tests/test_voice_lang_complete.py).
STRINGS = {
    "actions.add_expense.1": "{trip_label} ட்ரிப்ல {word} கணக்குல {title}-க்கு ₹{amount:,} சேர்க்கவா?",
    "actions.add_expense.2": "{word} கணக்குல {title}-க்கு ₹{amount:,} சேர்க்கவா?",
    "actions.mark_activity_done.1": "{trip_label} ட்ரிப்ல ",
    "actions.mark_activity_done.2": "{where}{act_title} முடிஞ்சதுன்னு குறிச்சிட்டேன்.",
    "actions.mark_activity_done.3": "{where}{act_title} முடிஞ்சது குறியை எடுத்துட்டேன்.",
    "actions.regenerate_itinerary.1": "{trip_label} ட்ரிப்போட முழு இட்டினரியையும் திரும்ப உருவாக்கவா? கொஞ்ச நேரம் ஆகும்.",
    "actions.run_add_expense.1": "{word} கணக்குல ₹{amount:,} சேர்த்துட்டேன்.",
    "actions.save_place.1": "{name} ஏற்கனவே சேவ் ஆகியிருக்கு.",
    "actions.save_place.2": "{name}-ஐ சேவ் பண்ணிட்டேன்.",
    "actions.swap_activity.1": "{act_title}-க்கு பதிலா சில ஆப்ஷன்களை காட்டறேன். பிடிச்சதை தேர்ந்தெடுங்க.",
    "actions.unsave_place.1": "எது: {names}?",
    "actions.unsave_place.2": "{name}-ஐ சேவ் லிஸ்ட்ல இருந்து எடுத்துட்டேன்.",
    "agent.run_agent.1": "{name}-ஐ மேப்ல காட்டிட்டேன்.",
    "booking_flow.person_label.1": "குழந்தை {n}",
    "booking_flow.person_label.2": "பயணி {n}",
    "booking_flow.spoken_review.1": "மலிவான ஃப்ளைட்",
    "draft.question_for.1": "எந்த தேதியில இருந்து போகணும்?",
    "agent.nearby_choice.1": "டிரிப் போகணுமா, இல்ல பக்கத்துலயே சுத்தணுமா?",
    "agent.nearby_city.1": "நீங்க எந்த ஊர்ல இருக்கீங்க?",
    "lookups.choice_reply.1": "{joined}-ன்னு சொல்றீங்களா?",
    "lookups.days.1": "{n} நாள்",
    "lookups.get_travel_time.1": "எந்த இடத்துக்கு தூரம்?",
    "lookups.get_travel_time.2": "அந்த இடம் கிடைக்கல.",
    "lookups.get_travel_time.3": "நீங்க {name}-லயே இருக்கீங்க.",
    "lookups.get_travel_time.4": "நீங்க {name}-ல இருந்து தூரமா இருக்கீங்க, நேர் தூரம் {km} கி.மீ.",
    "lookups.get_travel_time.5": "அங்க போக ரூட் கிடைக்கல. நேர் தூரம் {straight}.",
    "lookups.get_weather.1": "எந்த நாளுக்கு வானிலை?",
    "lookups.get_weather.2": "அவ்ளோ தூரத்துக்கு இன்னும் வானிலை கணிப்பு இல்ல.",
    "lookups.get_weather.3": "அந்த இடம் கிடைக்கல.",
    "lookups.get_weather.4": "எந்த இடத்து வானிலை சொல்லணும்?",
    "lookups.get_weather.5": "இப்போ வானிலை கிடைக்கல.",
    "lookups.get_weather.6": "இப்போ வானிலை கிடைக்கல.",
    "lookups.list_my_trips.1": "உங்களுக்கு பழைய ட்ரிப் எதுவும் இல்ல.",
    "lookups.list_my_trips.2": "இப்போ உங்களுக்கு ட்ரிப் எதுவும் இல்ல. புது ட்ரிப் பிளான் பண்ணவா?",
    "lookups.open_trip.1": "இப்போ உங்களுக்கு ட்ரிப் எதுவும் இல்ல.",
    "lookups.open_trip.2": "{short_name} ட்ரிப்பை திறந்துட்டேன்.",
    "lookups.rough_distance.1": "கிட்டத்தட்ட {m} மீட்டர்",
    "lookups.rough_distance.2": "கிட்டத்தட்ட {txt} கிலோமீட்டர்",
    "lookups.search_nearby.1": "என்ன தேடணும்? ரெஸ்டாரண்ட், கஃபே, இல்லன்னா ஹோட்டல்?",
    "lookups.search_nearby.2": "எந்த இடத்துக்கு பக்கத்துல தேடணும்?",
    "lookups.search_place.1": "எந்த இடம்?",
    "lookups.search_place.2": "அந்த இடம் கிடைக்கல.",
    "lookups.search_place.3": "{label}-ஐ மேப்ல காட்டிட்டேன்.",
    "lookups.search_place.4": "{name} {where}-ல இருக்கு. மேப்ல காட்டவா?",
    "lookups.search_place.5": "{name} கிடைச்சுது. மேப்ல காட்டவா?",
    "lookups.when.1": "{day}-ல இருந்து",
}

DATA = {"lookups.day_words.1": {0: "இன்னைக்கு", 1: "நாளைக்கு", 2: "நாளன்னைக்கு"}}

# ---------------------------------------------------------------------------------------------------------- helpers


def _say_date(d) -> str:
    return f"{d.day} {MONTHS[d.month - 1]}"


def _nights_words(n: int) -> str:
    return f"{n} இரவு"


def _people_words(adults: int, children: int) -> str:
    return f"{adults} பெரியவங்க" + (f", {children} குழந்தைங்க" if children else "")


def _month_name(month: int) -> str:
    return MONTHS[month - 1]


def _spoken_duration(mins: int, h: int, m: int) -> str:
    return f"{mins} நிமிஷம்" if not h else f"{h} மணி நேரம்" + (f" {m} நிமிஷம்" if m else "")


def _list_trips_head_tail(n: int, include_past: bool, more: bool):
    return f"உங்களுக்கு {n} {'பழைய ' if include_past else ''}ட்ரிப் இருக்கு: ", (", இன்னும் இருக்கு." if more else ".")


def _which_trip_question(name, count: int, options: str) -> str:
    return (f"{name} ட்ரிப் {count} இருக்கு: " if name else f"{count} ட்ரிப் கிடைச்சுது: ") + options + "?"


def _summarize_replacements(parts, more: int, past: bool) -> str:
    body = _AND.join(f"{old}-க்கு பதிலா {new}" for old, new in parts) + (f", இன்னும் {more}" if more > 0 else "")
    return f"{body} வெச்சாச்சு" if past else f"{body} வெச்சிடவா"


def _partner_notes(n: int, age: int) -> str:
    """For the booking partner: plain English (a person at a travel desk reads it, not the traveller)."""
    traveler = "traveler is" if n == 1 else "travelers are"
    return f"{n} {traveler} aged {age} or older. Please look for a ground-floor room or a hotel with an elevator."


FUNCS = {
    "booking_flow.partner_notes": _partner_notes,
    "draft.nights_words": _nights_words,
    "draft.people_words": _people_words,
    "draft.say_date": _say_date,
    "lookups.list_trips_head_tail": _list_trips_head_tail,
    "lookups.month_name": _month_name,
    "lookups.spoken_duration": _spoken_duration,
    "lookups.which_trip_question": _which_trip_question,
    "smart.summarize_replacements": _summarize_replacements,
}

# the pre-made lines (livekit_voice/acks.py): the ack after a slow turn and the three failure lines; made ONCE with Sarvam
ACK = "ஒரு நிமிஷம்."
LINES = {
    "stt_failed": "மன்னிக்கணும், சரியா கேக்கல. ஒரு தடவை திரும்ப சொல்லுங்க.",
    "backend_failed": "மன்னிக்கணும், இப்போ பதில் கிடைக்கல. கொஞ்ச நேரம் கழிச்சு திரும்ப முயற்சி பண்ணுங்க.",
    "stt_limit": "இந்த செஷனோட வரம்பு முடிஞ்சிடுச்சு, அதனால மைக் ஆஃப் ஆகுது. கொஞ்ச நேரம் கழிச்சு திரும்ப தொடங்குங்க.",
}

# caches that were built from the Bengali lists the first time they were used
RESET = ("voice.bn_words:_NUM", "voice.bn_words:_MON")


def AFTER() -> None:
    """The airline phrase lists are matched longest phrase first: sort them again with the Tamil ones in."""
    from voice import booking_voice
    for name in ("_AIRLINE_PHRASES", "_SAID_PHRASES"):
        phrases = getattr(booking_voice, name)
        phrases.sort(key=lambda item: -len(item[0]))

# the spoken test set: (kind, text, expected) for scripts/check_lang_roundtrip.py; (kind, meaning, text) for the review
ROUNDTRIP = [("yes", "ஆமா, சரி.", None), ("no", "இல்ல, வேண்டாம்.", None), ("cancel", "புக்கிங் ரத்து பண்ணுங்க.", None),
             ("number", "ஐந்து பேர்.", 5), ("date", "இருபத்தைந்து டிசம்பர்.", (25, 12)),
             ("travel", "ஜெய்ப்பூருக்கு ஒரு ட்ரிப் பிளான் பண்ணுங்க.", None)]
SPEAK = [("travel", "Plan a trip to Jaipur", "ஜெய்ப்பூருக்கு ஒரு ட்ரிப் பிளான் பண்ணுங்க"),
         ("date", "25 December to 2 January", "டிசம்பர் இருபத்தைந்து முதல் ஜனவரி ரெண்டு வரை"),
         ("people", "Two adults, no children", "ரெண்டு பெரியவங்க, குழந்தைங்க யாரும் இல்ல"),
         ("budget", "Budget fifty thousand", "பட்ஜெட் ஐம்பது ஆயிரம்"), ("yes", "Yes, okay", "ஆமா, சரி"),
         ("no", "No, don't", "இல்ல, வேண்டாம்"), ("weather", "Will it rain tomorrow?", "நாளைக்கு மழை வருமா"),
         ("nearby", "Is there a good restaurant nearby?", "பக்கத்துல நல்ல ரெஸ்டாரண்ட் இருக்கா"),
         ("map", "Show it on the map", "மேப்ல காட்டுங்க"), ("cancel", "Cancel the booking", "புக்கிங் ரத்து பண்ணுங்க"),
         ("unclear", "I don't get this (should be asked again)", "எனக்கு புரியல இது")]
