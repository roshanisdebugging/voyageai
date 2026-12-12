"""Language pack: Marathi (mr-IN). Colloquial spoken Marathi, short polite "-ा" sentences, no gendered first person.
NOT reviewed by a native speaker (docs/lang_review/mr.md). A beta language (voice/languages.beta_enabled).
Marathi shares Devanagari with Hindi: words that mean something else in Hindi are NOT in the word lists (see ALIASES;
tests/test_voice_lang_leak.py). Structure: voice/lang_packs/_build.py."""
from voice.lang_packs._build import build, numbers_table
from voice.text_utils import words as _split

_TEXT = """
or = की
and = आणि
dw.0 = आज
dw.1 = उद्या
dw.2 = परवा
ok = बरं.
decline = मी फक्त तुमच्या ट्रिपसाठी मदत करू शकतो.
note = माहिती बदलू शकते.
no_facts = आत्ता खात्रीची माहिती मिळाली नाही.
already = तुमची रिक्वेस्ट {no} आधीच सेव्ह आहे.
bk.cancelled = बरं.
bk.done = हे सध्या फक्त टेस्ट आहे. काहीही पाठवलं नाही.
saved = तुमची रिक्वेस्ट सेव्ह झाली: {no}. हे सध्या टेस्ट आहे, पार्टनरला पाठवलं नाही.
sending = तुमची रिक्वेस्ट सेव्ह झाली: {no}. पार्टनरला पाठवत आहोत.
send_failed = तुमची रिक्वेस्ट सेव्ह झाली ({no}), पण पार्टनरला पाठवता आली नाही. पुन्हा प्रयत्न करू.
sent = तुमची रिक्वेस्ट सेव्ह झाली: {no}. पार्टनरला पाठवली, {hours} तासांत ते कॉल करतील.
answer_failed = आत्ता उत्तर मिळालं नाही, थोड्या वेळाने विचारा.
trip_cancelled = बरं, ट्रिप बनवत नाही. काहीही सेव्ह झालं नाही.
confirmed = तुमची ट्रिप बनवत आहे.
date_again = बरं, कोणत्या तारखेपासून कोणत्या तारखेपर्यंत?
days_length = , {n} दिवस
delete = ट्रिप डिलीट करायला, बघून डिलीट बटण तुम्हीच दाबा.
edit_unsupported = आहे ती ट्रिप आवाजाने बदलता येत नाही अजून. ट्रिप स्क्रीनवर स्वॅप किंवा ऑप्टिमाइझ डे वापरा, मॅपवरून जागा जोडा, नाहीतर नवीन ट्रिप प्लॅन करू.
fallback = सॉरी, समजलं नाही. पुन्हा सांगा.
nothing_changed = बरं, काहीही बदललं नाही.
nothing_confirm = आत्ता कन्फर्म करायला काही नाही.
origin_skipped = बरं, निघायचं शहर न घेता करतो.
plan_accepted = बरं, तपासलेल्या प्लॅनपासून सुरू करू.
plan_offer = {name} साठी तपासलेला एक प्लॅन आहे. त्यापासून सुरू करू का?
ready = सगळी माहिती रिव्ह्यू पेजवर आहे. बघून प्रोसीड दाबा, किंवा होय म्हणा.
replaced = जुना ट्रिप ड्राफ्ट काढला.
try_later = आत्ता सांगता येत नाही, थोड्या वेळाने प्रयत्न करा.
unclear = समजलं नाही, पुन्हा सांगा.
err.services_empty = फ्लाइट, ट्रेन, हॉटेल: किमान एक निवडा.
err.choice_invalid = समजलं नाही.
err.name_invalid = नावात फक्त अक्षरं हवीत, 2 ते 60.
err.name_script = नाव मराठी, इंग्रजी किंवा हिंदीत लिहा.
err.airline_invalid = एअरलाइनचं नाव फक्त अक्षरांत सांगा.
err.airline_script = एअरलाइनचं नाव मराठी, इंग्रजी किंवा हिंदीत लिहा.
err.airline_name_needed = कोणती एअरलाइन?
err.age_mismatch = ट्रिपमधल्या मोठ्या आणि लहानांच्या संख्येशी न जुळणारी वयं तपासून कन्फर्म करा.
err.age_invalid = वय 0 ते 110 मधली पूर्ण संख्या सांगा.
err.rooms_invalid = रूम 1 ते 9 असू शकतात.
err.phone_invalid = तो नंबर बरोबर नाही. 6, 7, 8 किंवा 9 ने सुरू होणारा 10 अंकी मोबाइल नंबर सांगा.
err.decide_not_allowed = हे तुम्हीच सांगायला हवं.
err.stale = हा प्रश्न बदलला आहे.
err.trip_past = ही ट्रिप संपली आहे.
err.save_failed = रिक्वेस्ट सेव्ह झाली नाही. थोड्या वेळाने पुन्हा प्रयत्न करा.
err.no_travellers = या ट्रिपमध्ये कोणी प्रवासी नाही.
ask.services = फ्लाइट, ट्रेन, हॉटेल: काय हवं? एक किंवा जास्त सांगा.
ask.flight_time = फ्लाइट कोणत्या वेळी? सकाळी, दुपारी, संध्याकाळी, रात्री?
ask.flight_airline = ठराविक एअरलाइन हवी, की सगळ्यात स्वस्त चालेल?
ask.train_class = ट्रेनमध्ये कोणता क्लास? स्लीपर, 3AC, 2AC, की 1AC?
ask.train_time = ट्रेन कोणत्या वेळी? सकाळी, दुपारी, संध्याकाळी, रात्री?
ask.train_tatkal = तत्काळ चालेल का?
ask.hotel_type = कसं हॉटेल? बजेट, 3-स्टार, की 4-स्टार आणि वर?
ask.hotel_rooms = किती रूम? 1 ते 9.
ask.name_adult = प्रवासी {n} चं नाव काय?
ask.name_child = मूल {n} चं नाव काय?
ask.travellers_intro = आता प्रवाशांची नावं आणि वयं सांगा.
ask.age = {name} चं वय किती?
ask.age_child_check = {name} चं वय {age} आहे का? ही लहान मुलाची सीट आहे. बरोबर?
ask.age_adult_check = {name} चं वय {age} आहे का? ही मोठ्यांची सीट आहे. बरोबर?
ask.phone = 10 अंकी मोबाइल नंबर सांगा.
ask.phone_ok = नंबर: {digits}. बरोबर?
ask.review = बरोबर आहे का?
ask.review_screen = माहिती बघा.
ask.change = काय बदलायचं? फ्लाइट, ट्रेन, हॉटेल, प्रवासी, की फोन?
sp.morning = सकाळी
sp.afternoon = दुपारी
sp.evening = संध्याकाळी
sp.night = रात्री
sp.any = कधीही चालेल
sp.SL = स्लीपर
sp.3A = 3AC
sp.2A = 2AC
sp.1A = 1AC
sp.budget = बजेट
sp.3star = 3-स्टार
sp.4plus = 4-स्टार किंवा वर
sp.cheapest = सगळ्यात स्वस्त
sp.tatkal_yes = तत्काळ चालेल
sp.tatkal_no = तत्काळ नको
sp.room = रूम
sp.rooms = रूम
sp.traveller = प्रवासी
sp.travellers = प्रवासी
sp.consent = माहिती आमच्या बुकिंग पार्टनरकडे जाईल.
bv.age_guess = वय {age} का?
bv.airline_ask = {name} एअरलाइन का?
bv.decide_offer = 'तुम्हीच ठरवा' असं धरू का?
bv.name_unclear = नाव समजलं नाही. पुन्हा सांगा, नाहीतर स्क्रीनवर टाइप करा.
bv.no_trip = आधी एक ट्रिप उघडा.
bv.resumed = बुकिंग पुढे सुरू करतो:
bv.say_name = बरोबर नाव सांगा.
bv.screen_hint = स्क्रीनवरचं बटणही दाबू शकता.
bv.type_hint = स्क्रीनवर टाइपही करू शकता.
bv.type_only = स्क्रीनवर टाइप करा.
bv.unclear = समजलं नाही.
d.area_give_up = {name} पण सापडलं नाही, म्हणून एरिया न घेता करतो.
d.area_retry = {city} जवळ {name} सापडलं नाही. एरिया पुन्हा सांगा, किंवा स्किप म्हणा?
d.near_area = , {area} जवळ
d.origin_check = {name} मधून निघताय का?
d.origin_give_up = {name} पण सापडलं नाही, म्हणून निघायचं शहर न घेता करतो.
d.origin_retry = {name} सापडलं नाही. पुन्हा सांगा, किंवा स्किप म्हणा?
d.origin_same = {name} मधून {name} लाच जाताय का?
d.origin_suggest = तुम्ही आत्ता {city} मध्ये आहात. {city} मधून {destination} ला जायचं आहे का?
d.own_purpose = तुमच्या {text} साठी
d.readback = {start} ते {end}, {nights}{why}. बरोबर?
d.readback_from = {frm} हून {to} ला, {start} ते {end}, {nights}, {who}{why}. बरोबर?
d.summary = {dest}{origin}, {start} ते {end}, {who}, बजेट ₹{budget:,}. कन्फर्म केल्यावर रिव्ह्यू पेजवरची माहिती सेव्ह होईल. आवाजाने ट्रिप परत घेता येणार नाही.
pb.place_not_found = {name} भारतात सापडलं नाही. कोणती जागा?
pb.date_unclear = तारीख समजली नाही.
pb.days_range = ट्रिप 1 ते 30 दिवसांची असू शकते.
pb.past_date = ती तारीख होऊन गेली. पुढची तारीख सांगा.
pb.too_far_ahead = ट्रिप जास्तीत जास्त एक वर्ष आधी प्लॅन करता येते.
pb.end_before_start = शेवटची तारीख सुरुवातीच्या तारखेआधी आहे.
pb.too_long = ट्रिप जास्तीत जास्त 30 दिवसांची.
pb.start_first = आधी सुरुवातीची तारीख सांगा.
pb.adults_min = किमान एक मोठी व्यक्ती हवी.
pb.children_unclear = मुलांची संख्या समजली नाही.
pb.too_many = एका ट्रिपमध्ये जास्तीत जास्त {n} प्रवासी.
pb.budget_unclear = बजेट समजलं नाही.
pb.budget_min = बजेट किमान ₹{n:,} हवं.
pb.budget_max = या ट्रिपसाठी बजेट जास्तीत जास्त ₹{n:,} असू शकतं.
pw.leisure = फिरायला
pw.business = कामासाठी
pw.event = एका कार्यक्रमासाठी
pw.pilgrimage = देवदर्शनासाठी
pw.other = तुम्ही सांगितलेल्या कामासाठी
q.destination = कुठे जायचं आहे?
q.start_date = कोणत्या तारखेपासून कोणत्या तारखेपर्यंत?
q.end_date = कोणत्या तारखेपर्यंत?
q.adults = किती मोठी माणसं?
q.children = सोबत लहान मुलं आहेत का?
q.budget_inr = एकूण बजेट किती?
q.origin_city = कोणत्या शहरातून निघणार?
q.purpose = ट्रिप कशासाठी? फिरायला, काम, हॅकेथॉनसारखा कार्यक्रम, देवदर्शन, की आणखी काही?
q.base_area = जास्त वेळ कोणत्या एरियात असणार? उदाहरणार्थ इलेक्ट्रॉनिक सिटी.
q.day_part = पूर्ण दिवस की अर्धा दिवस?
pg.home = होम उघडलं.
pg.my_trips = तुमच्या ट्रिप्स उघडल्या.
pg.trip = तुमची ट्रिप उघडली.
pg.itinerary = इटिनररी उघडली.
pg.itinerary_day = दिवस {n} उघडला.
pg.map = मॅप उघडला.
pg.food = खाण्याच्या जागा उघडल्या.
pg.rides = राइड्स उघडल्या.
pg.expenses = खर्च उघडले.
pg.explore = एक्सप्लोर उघडलं.
pg.guide = टूर गाइड उघडला.
pg.saved_places = सेव्ह केलेल्या जागा उघडल्या.
pg.more = आणखी पर्याय उघडले.
pg.plan_trip = नवीन ट्रिप उघडली.
pg.no_trip = कोणतीही ट्रिप उघडी नाही, तुमच्या ट्रिप्स उघडतो.
pg.which = कोणतं पेज उघडू?
empty = काहीच ऐकू आलं नाही. पुन्हा सांगा.
act.ask_which = कोणतं: {names}?
act.day_tag = {title} (दिवस {n})
cat.food = खाणं
cat.transport = प्रवास
cat.stay = राहणं
cat.shopping = खरेदी
cat.tickets = तिकीट
cat.other = इतर
t.no_trip = कोणत्या ट्रिपमध्ये?
t.trip_changed = आता दुसरी ट्रिप उघडी आहे, म्हणून काही बदललं नाही. पुन्हा सांगा.
t.no_itinerary = या ट्रिपची इटिनररी अजून तयार नाही.
t.which_activity = कोणती ॲक्टिव्हिटी? इटिनररीत ते नाव दिसलं नाही.
t.no_activity_named = कोणती ॲक्टिव्हिटी?
t.no_place = कोणती जागा? आधी शोधा किंवा उघडा, मग सेव्ह म्हणा.
t.not_saved = ती जागा सेव्ह नाही.
t.bad_amount = किती रुपये झाले?
t.regen_ask = पूर्ण इटिनररी पुन्हा बनवू का? थोडा वेळ लागेल.
t.regen_busy = इटिनररी बनत आहे, थोडं थांबा.
t.regen_done = इटिनररी पुन्हा बनवत आहे. तयार झाली की सांगतो.
t.rate_limited = आता खूप रिक्वेस्ट येत आहेत, थोड्या वेळाने प्रयत्न करा.
t.failed = ते झालं नाही, पुन्हा प्रयत्न करा.
t.gone = ती ट्रिप आता नाही; काही बदललं नाही.
lk.day_on = {day} {mon} ला
lk.maps_unavailable = मॅप सर्च आत्ता उपलब्ध नाही.
lk.nearby_found = {where} हे {Plural} सापडले: {names}. मॅपवर दाखवतो.
lk.nearby_none = {where} कोणतेही {plural} सापडले नाहीत.
lk.no_location = तुमचं लोकेशन मिळालं नाही. लोकेशन चालू करा.
lk.no_such_trip = अशी ट्रिप दिसली नाही.
lk.rain_chance = पावसाची शक्यता {p}%
lk.route_none_straight = {unavailable} सरळ अंतर {straight}.
lk.route_unavailable = रूट आत्ता मिळत नाही.
lk.temp_high = जास्तीत जास्त तापमान {t}°C
lk.travel_reply = {name} तुमच्या लोकेशनपासून {dist}, {words} {dur} लागतील.
lk.weather_reply = {when} {name} मध्ये {parts}.
lk.where_here = तुमच्या जवळ
lk.where_near = {spoken} जवळ
lk.which_month = {mo} महिन्यातली
mode.drive = गाडीने
mode.two_wheeler = बाइकने
mode.walk = चालत
wj.rain_yes = होय, पाऊस पडू शकतो.
wj.rain_maybe = कदाचित पाऊस पडेल.
wj.rain_no = नाही, पावसाची शक्यता कमी आहे.
wj.go_fine = होय, हवामान छान आहे.
wj.go_rain = पावसाची शक्यता जास्त आहे.
wj.go_hot = खूप गरम असेल.
wj.go_cold = चांगलीच थंडी असेल.
wj.go_okay = हवामान ठीक आहे.
one_stop = एक जागा
sm.no_trip = आधी एक ट्रिप उघडा.
sm.no_itinerary = इटिनररी अजून तयार नाही.
sm.not_found = ती ट्रिप दिसली नाही.
sm.need_day = कोणता दिवस? दिवसाचा नंबर सांगा, किंवा आज, उद्या म्हणा.
sm.outside_trip = ट्रिप {start} ते {end} आहे. कोणता दिवस?
sm.past_day = तो दिवस होऊन गेला.
sm.too_far = इतक्या पुढचा हवामान अंदाज अजून नाही.
sm.forecast_unavailable = आत्ता हवामान मिळत नाही.
sm.no_bad_weather_day = {when} हवामान छान आहे, प्लॅन बदलायची गरज नाही.
sm.no_bad_weather_trip = तुमच्या ट्रिपसाठी हवामान छान आहे, प्लॅन बदलायची गरज नाही.
sm.no_indoor_needed = हवामान खराब आहे, पण प्लॅनमध्ये काही बदलायला नको.
sm.rate_limited = थोड्या वेळाने प्रयत्न करा.
sm.failed = आत्ता प्लॅन बदलता आला नाही, थोड्या वेळाने प्रयत्न करा.
sm.need_budget = आधी बजेट सांगा. किती?
sm.budget_low = बजेट किमान {min} रुपये हवं. किती?
sm.budget_high = बजेट जास्तीत जास्त {max} रुपये. किती?
sm.within_budget = तुमचा प्लॅन आधीच बजेटमध्ये आहे.
sm.no_savings = याहून स्वस्त पर्याय सापडला नाही.
sm.no_activities = त्या दिवशी कोणतीही ॲक्टिव्हिटी नाही.
sm.stale = प्लॅन दरम्यान बदलला, म्हणून काही बदललं नाही.
sm.weather_q = {when} {cond} चा अंदाज आहे. {what}?
sm.budget_q = {saving} वाचवायला {what}?
sm.day_q_MINIMIZE_TRAVEL_TIME = प्रवासाचा वेळ कमी करायला दिवस {n} पुन्हा लावू का?
sm.day_q_RELAXED = दिवस {n} थोडा निवांत करू का?
sm.day_q_MORE_SIGHTS = जास्त जागा बघायला दिवस {n} बदलू का?
sm.applied = झालं. {what}
sm.day_applied = दिवस {n} आता असा: {titles}.
sm.cancelled = बरं, काही बदलत नाही.
sm.budget_ask_amount = बजेट किती ठेवू?
sm.budget_same = बजेट आधीच {amount} आहे.
sm.budget_change_q = ट्रिपचं बजेट {old} वरून {new} करू का?
sm.budget_set_q = ट्रिपचं बजेट {new} ठेवू का?
sd.q_arrival = तुम्ही किती वाजता पोहोचाल?
sd.q_arrival_station = तुम्ही स्टेशनला किती वाजता पोहोचाल?
sd.q_event_time = {event} किती वाजता आहे?
sd.q_place = {what} कुठे आहे? जागेचं नाव सांगा.
sd.q_start = तुम्ही कुठून सुरू कराल?
sd.no_today = या ट्रिपमध्ये आजचा कोणताही प्लॅन नाही.
sd.keep = ठेवणार: {items}.
sd.move = वेळ बदलणार: {items}.
sd.skip = वगळणार: {items}.
sd.leave = {event}साठी {time}पर्यंत निघा.
sd.conditional = {event} {time} वाजता असेल तरच हा प्लॅन बसतो.
sd.plan_time = {event}ची वेळ तुमच्या प्लॅनमधून घेतली आहे, खात्री करा.
sd.walk = एका वेळी {m} मीटरपेक्षा जास्त चालणं नाही असं धरलं आहे.
sd.vehicle = {places}ला ऑटो किंवा कॅब घ्या.
sd.start_from = तुम्ही {place}पासून निघाल असं धरलं आहे.
sd.arrival_calc = उशीर धरून पोहोचण्याची वेळ {time} धरली आहे.
sd.unsure = प्रवासाच्या वेळा अंदाजे आहेत; पायऱ्या किंवा गर्दीची माहिती नाही.
sd.unknown_hours = {items} कधी उघडं असतं ते माहीत नाही.
sd.untouched = {items} आहे तसंच राहील.
sd.hotel_after = {event}आधी हॉटेल जमणार नाही, म्हणून हॉटेल नंतर.
sd.hotel_dropped = आजच्या प्लॅनमध्ये हॉटेल चेक-इन बसत नाही.
sd.tight = वेळ कमी आहे: थेट {event}ला जा, {time} वाजता पोहोचाल.
sd.missed = {event} सुरू होईपर्यंत पोहोचता येणार नाही: थेट गेलात तर {time} वाजता पोहोचाल.
sd.cant = {event}पर्यंत रस्ता सापडला नाही, प्लॅन झाला नाही.
sd.apply_q = लागू करू का?
sd.leave_short = {event} {at} धरून {time} पर्यंत निघा; वेळा अंदाजे आहेत.
sd.unsure_short = वेळा अंदाजे आहेत.
sd.applied = झालं, आजचा प्लॅन बदलला.
sd.no_change = इटिनररीमध्ये काही बदलायची गरज नाही.
sm.budget_set_done = झालं. बजेट आता {new}.
sm.budget_cut_q = {budget} च्या बजेटमध्ये आणायला {what}? {saving} वाचतील, एकूण {total} होईल.
sm.budget_up_q = {budget} चं बजेट वापरायला {what}? {extra} जास्त लागतील, एकूण {total} होईल.
sm.budget_no_upgrade_save_q = बसणारा कोणताही बदल सापडला नाही. ट्रिपचं बजेट {new} करू का?
sm.budget_shortfall = तरीही प्लॅन {short} जास्त राहील.
sm.budget_refit_hint = प्लॅन सध्या {planned} चा आहे. बजेटनुसार बदलायला 'बजेटमध्ये बसवा' म्हणा.
s.actions.add_expense.1 = {trip_label} ट्रिपमध्ये {word} खाली {title} साठी ₹{amount:,} जोडू का?
s.actions.add_expense.2 = {word} खाली {title} साठी ₹{amount:,} जोडू का?
s.actions.mark_activity_done.1 = {trip_label} ट्रिपमध्ये
s.actions.mark_activity_done.2 = {where} {act_title} झालं म्हणून खूण केली.
s.actions.mark_activity_done.3 = {where} {act_title} वरची झालं ही खूण काढली.
s.actions.regenerate_itinerary.1 = {trip_label} ट्रिपची पूर्ण इटिनररी पुन्हा बनवू का? थोडा वेळ लागेल.
s.actions.run_add_expense.1 = {word} खाली ₹{amount:,} जोडले.
s.actions.save_place.1 = {name} आधीच सेव्ह आहे.
s.actions.save_place.2 = {name} सेव्ह केलं.
s.actions.swap_activity.1 = {act_title} ऐवजी काही पर्याय दाखवतो. आवडेल तो निवडा.
s.actions.unsave_place.1 = कोणतं: {names}?
s.actions.unsave_place.2 = {name} सेव्ह यादीतून काढलं.
s.agent.run_agent.1 = {name} मॅपवर दाखवलं.
s.booking_flow.person_label.1 = मूल {n}
s.booking_flow.person_label.2 = प्रवासी {n}
s.booking_flow.spoken_review.1 = सगळ्यात स्वस्त फ्लाइट
s.draft.question_for.1 = कोणत्या तारखेपासून जायचं?
s.agent.nearby_choice.1 = ट्रिपला जायचंय की आजूबाजूला फिरायचंय?
s.agent.nearby_city.1 = तुम्ही कोणत्या शहरात आहात?
s.lookups.choice_reply.1 = तुम्हाला {joined} म्हणायचं आहे का?
s.lookups.days.1 = {n} दिवस
s.lookups.get_travel_time.1 = कोणत्या जागेचं अंतर?
s.lookups.get_travel_time.2 = ती जागा सापडली नाही.
s.lookups.get_travel_time.3 = तुम्ही {name} लाच आहात.
s.lookups.get_travel_time.4 = तुम्ही {name} पासून लांब आहात, सरळ अंतर {km} कि.मी.
s.lookups.get_travel_time.5 = तिथे जायला रूट मिळाला नाही. सरळ अंतर {straight}.
s.lookups.get_weather.1 = कोणत्या दिवसाचं हवामान?
s.lookups.get_weather.2 = इतक्या पुढचा हवामान अंदाज अजून नाही.
s.lookups.get_weather.3 = ती जागा सापडली नाही.
s.lookups.get_weather.4 = कोणत्या जागेचं हवामान सांगू?
s.lookups.get_weather.5 = आत्ता हवामान मिळत नाही.
s.lookups.get_weather.6 = आत्ता हवामान मिळत नाही.
s.lookups.list_my_trips.1 = तुमची कोणतीही जुनी ट्रिप नाही.
s.lookups.list_my_trips.2 = आत्ता तुमची कोणतीही ट्रिप नाही. नवीन प्लॅन करू का?
s.lookups.open_trip.1 = आत्ता तुमची कोणतीही ट्रिप नाही.
s.lookups.open_trip.2 = {short_name} ट्रिप उघडली.
s.lookups.rough_distance.1 = साधारण {m} मीटर
s.lookups.rough_distance.2 = साधारण {txt} किलोमीटर
s.lookups.search_nearby.1 = काय शोधू? रेस्टॉरंट, कॅफे, की हॉटेल?
s.lookups.search_nearby.2 = कशाच्या जवळ बघू?
s.lookups.search_place.1 = कोणती जागा?
s.lookups.search_place.2 = ती जागा सापडली नाही.
s.lookups.search_place.3 = {label} मॅपवर दाखवलं.
s.lookups.search_place.4 = {name} {where} मध्ये आहे. मॅपवर दाखवू का?
s.lookups.search_place.5 = {name} सापडलं. मॅपवर दाखवू का?
s.lookups.when.1 = {day} पासून
fn.nights = {n} रात्री
fn.adults = {n} मोठे
fn.children = {n} मुलं
fn.min = {n} मिनिटं
fn.hour = {n} तास
fn.trips = तुमच्या {n} ट्रिप आहेत:
fn.past_trips = तुमच्या {n} जुन्या ट्रिप आहेत:
fn.more_tail = , आणखी आहेत.
fn.which_named = {name} च्या {count} ट्रिप आहेत:
fn.which = {count} ट्रिप सापडल्या:
fn.replace = {old} ऐवजी {new}
fn.more_n = आणखी {n}
fn.done_past = {body} ठेवलं
fn.do_q = {body} ठेवू का
line.ack = एक मिनिट.
line.stt_failed = सॉरी, नीट ऐकू आलं नाही. एकदा पुन्हा सांगा.
line.backend_failed = सॉरी, आत्ता उत्तर मिळत नाही. थोड्या वेळाने पुन्हा प्रयत्न करा.
line.stt_limit = या सेशनची मर्यादा संपली, म्हणून माइक बंद होत आहे. थोड्या वेळाने पुन्हा सुरू करा.
"""

_WORDS = """
yes = होय होयच हां बरं बरोबर चालेल ठीकए ओके नक्की नक्कीच कन्फर्म दाखवा दाखव hoy barobar chalel nakki dakhva
yes_fill = करूया करून द्या टाका आहे प्लीज की karuya takaa aahe please
no = नाही नाय नको नकोय नकोच नो चूक चुकीचं थांबवा पुरे रद्द कॅन्सल nahi naahi nako nakoy chuk thambva pure
no_fill = करू नका नका गरज धन्यवाद थँक्स ट्रिप प्लीज naka garaj dhanyavad
cancel = रद्द कॅन्सल कॅन्सेल थांबवा सोडा cancel thambva sodaa
cancel_first = रद्द कॅन्सल कॅन्सेल cancel
thanks = धन्यवाद थँक्स सुपर छान भारी मस्त बरं ओके दादा ताई सर पुरे एवढंच झालं dhanyavad chhaan bhaari mast
thanks_only = धन्यवाद थँक्स सुपर dhanyavad
trip = ट्रिप सहल प्रवास प्लॅन इटिनररी sahal pravas
delete = डिलीट हटवा काढून काढा पुसा delete hatva pusaa
save = सेव्ह सेव्हड
ref = हे ह्याला याला ते त्याला त्याचं ह्याचं hyala tyala
block = हॉटेल जेवण तिकीट मॅप जागा बजेट बस ट्रेन टॅक्सी ऑटो बीच विमान एअरपोर्ट पाऊस हवामान उघडा दाखवा बुक उद्या jevan paaus
request = करूया बनवा प्लॅन बुक बुकिंग कन्फर्म सुरू banva
start = सुरू स्टार्ट त्यापासून ह्यापासून करूया प्लॅन बरं प्लीज suru karuya
origin_start = कुठून कुठे पासून मधून सुरुवात निघणार kuthun kuthe suruvat
when = कधी तारीख दिवस kadhi tarikh divas
skip_filler = मी माझं मला आत्ता शहर जागा माहित माहीत ठाऊक ते हे सिटी जातोय सांगतो थोडं राहू नाही बरं majha mala aatta mahit
skip_phrases+ = माहित नाही; माहीत नाही; मला माहित नाही; आठवत नाही; राहू द्या; सोडा; आत्ता नको; नंतर बघू; स्किप; mahit nahi; rahu dya; aatta nako
zero+ = कोणी नाही; कोणीच नाही; मुलं नाहीत; मुलं नाही; नाही; नको; koni nahi; mula nahit
cancel_phrases+ = आत्ता नको; बुकिंग रद्द; बुकिंग कॅन्सल; थांबवा; नको राहू द्या; राहू द्या; aatta nako; booking cancel; rahu dya
decide_phrases+ = तुम्हीच ठरवा; तुम्हीच बघा; काहीही चालेल; कोणतंही चालेल; तुमची मर्जी; tumhich tharva; kahihi chalel
positive_phrases+ = करून टाका; सुरू करूया; जाऊया; बरं करा; karun taka; jauya
do = करूया टाका बनवा जाऊया karuya banva jauya
change = बदला बदलायचं बदल badla badlaycha
wait = दुसरं थांबा वेगळं dusra thamba
go_out = फिरायला फिरायचं भटकायला भटकायचं
go_out_weak = बाहेर
wish = जायचं जायचंय जाऊया जायला इच्छा
go_filler = मला आम्हाला कुठेतरी थोडं आहे होतंय वाटतंय
go_question = कुठे काय कधी कोणता कसं दाखवा उघडा जागा ठिकाण
nb_trip = ट्रिप सहल प्रवास टूर लांब
nb_near = जवळ जवळपास आसपास जवळच
nb_no = नाही नको नकोय
nb_filler = पुरे चालेल
half = अर्धा अर्ध्या
full = पूर्ण अख्खा
day = दिवस
day_filler = हवा हवाय पुरे
city_filler = आहे सध्या शहर
other_intent = हवामान पाऊस
filler = हे ही ते त्या तुम्ही आत्ता नंतर प्लीज कृपया माहिती सगळं सगळे tumhi aatta nantar
ac = एसी क्लास टियर
age = वय वयाचं vay
year = वर्ष वर्षं वर्षांचा varsha
airline_filler = एअरलाइन एअरलाइन्स फ्लाइट हवी हवं पाहिजे कोणतीही फक्त pahije havi
all = सगळं सगळे तिन्ही sagla tinhi
morning = सकाळी सकाळ पहाटे sakali pahate
afternoon = दुपारी दुपार dupari
evening = संध्याकाळी संध्याकाळ सायंकाळी sandhyakali
night = रात्री रात्रीचं नाईट ratri
book = बुक बुकिंग
cheap = बजेट चीप स्वस्त कमी swast
decide = काहीही कोणतंही ठरवा tharva
dont_know = माहित माहीत ठाऊक mahit
name = नाव नेम naav
airline = एअरलाइन एअरलाइन्स
class = क्लास कोच स्लीपर टियर
number = नंबर क्रमांक
passenger = प्रवासी प्रवाशांची प्रवाशाचं पॅसेंजर pravasi
phone = फोन मोबाइल
room = रूम खोली खोल्या kholi
tatkal = तत्काळ तत्काल
time = वेळ टाइम vel
lead_link = चं चा ची
luxury = लक्झरी आलिशान प्रीमियम
name_extra = दादा ताई राव फक्त
name_filler = माझं माझा मी पहिला दुसरा नाव प्रवासी मूल मुलगा मुलगी आहे
not_ours = ऑटो उबर ओला कॅब टेबल टॅक्सी रेस्टॉरंट
double = डबल
triple = ट्रिपल
sleeper = स्लीपर
star = स्टार तारांकित
first = फर्स्ट पहिला पहिलं pahila
second = सेकंड दुसरा दोन dusra
third = थर्ड तिसरा tisra
three = तीन थ्री
four = चार फोर
five = पाच फाइव्ह paach
flight = फ्लाइट विमान viman
train = ट्रेन रेल्वे आगगाडी railway
hotel = हॉटेल राहण्याची
services = सर्व्हिस सेवा
travellers = प्रवासी नावं वय माणसं pravasi mansa
purpose+ = event: हॅकेथॉन इव्हेंट कार्यक्रम कॉन्फरन्स सेमिनार लग्न लग्नाला वर्कशॉप इंटरव्ह्यू परीक्षा एक्झाम; business: काम कामासाठी कामानिमित्त बिझनेस मीटिंग ऑफिस क्लायंट; pilgrimage: देऊळ मंदिर देवदर्शन दर्शन यात्रा पूजा; leisure: फिरायला सुट्टी सहल टूर हॉलिडे
labels+ = hackathon: हॅकेथॉन; conference: कॉन्फरन्स; wedding: लग्न लग्नाला; workshop: वर्कशॉप; interview: इंटरव्ह्यू; exam: परीक्षा एक्झाम; event: इव्हेंट; work: कामासाठी; office: ऑफिस; meeting: मीटिंग; client: क्लायंट; business: बिझनेस; seminar: सेमिनार
purpose_skip+ = माहित नाही; काही नाही; राहू द्या; नंतर; स्किप; नको
"""

_NUMBER_LIST = (
    "शून्य एक दोन तीन चार पाच सहा सात आठ नऊ दहा अकरा बारा तेरा चौदा पंधरा सोळा सतरा अठरा एकोणीस वीस "
    "एकवीस बावीस तेवीस चोवीस पंचवीस सव्वीस सत्तावीस अठ्ठावीस एकोणतीस तीस एकतीस बत्तीस तेहतीस चौतीस पस्तीस छत्तीस सदतीस अडतीस एकोणचाळीस चाळीस "
    "एक्केचाळीस बेचाळीस त्रेचाळीस चव्वेचाळीस पंचेचाळीस सेहेचाळीस सत्तेचाळीस अठ्ठेचाळीस एकोणपन्नास पन्नास "
    "एक्कावन्न बावन्न त्रेपन्न चोपन्न पंचावन्न छप्पन्न सत्तावन्न अठ्ठावन्न एकोणसाठ साठ एकसष्ट बासष्ट त्रेसष्ट चौसष्ट पासष्ट सहासष्ट सदुसष्ट अडुसष्ट एकोणसत्तर सत्तर "
    "एक्काहत्तर बाहत्तर त्र्याहत्तर चौऱ्याहत्तर पंच्याहत्तर शहात्तर सत्त्याहत्तर अठ्ठ्याहत्तर एकोणऐंशी ऐंशी एक्क्याऐंशी ब्याऐंशी त्र्याऐंशी चौऱ्याऐंशी पंच्याऐंशी शहाऐंशी सत्त्याऐंशी अठ्ठ्याऐंशी एकोणनव्वद नव्वद "
    "एक्क्याण्णव ब्याण्णव त्र्याण्णव चौऱ्याण्णव पंच्याण्णव शहाण्णव सत्त्याण्णव अठ्ठ्याण्णव नव्व्याण्णव शंभर").split()
_NUMBERS = "\n".join(f"{n} = {w}" for n, w in enumerate(_NUMBER_LIST))
_ROMAN = {0: "shunya", 5: "paach", 6: "saha", 9: "nau_", 10: "daha", 11: "akra", 12: "bara_", 15: "pandhra",
          20: "vees", 25: "panchvees", 30: "tees_", 50: "pannas", 100: "shambhar"}


def _numbers() -> dict:
    out = numbers_table(_NUMBERS)
    out.update({w: n for n, w in _ROMAN.items() if not w.endswith("_")})
    return out


globals().update(build(
    "mr", _TEXT, _WORDS, _numbers(), lang_name="Marathi",
    months="जानेवारी, फेब्रुवारी, मार्च, एप्रिल, मे, जून, जुलै, ऑगस्ट, सप्टेंबर, ऑक्टोबर, नोव्हेंबर, डिसेंबर",
    month_words="""
1 = janevari
2 = februvari
8 = ऑगष्ट
9 = सप्टेम्बर
12 = डिसेम्बर disembar
""",
    days="""
1 = उद्या उद्याचा udya
2 = परवा parva
""",
    multipliers="""
1000 = हजार हज्जार
100000 = लाख लक्ष
10000000 = कोटी
""",
    airlines="IndiGo: इंडिगो; Air India: एअर इंडिया; SpiceJet: स्पाइसजेट; Vistara: विस्तारा; Akasa Air: आकासा एअर; "
             "Air India Express: एअर इंडिया एक्सप्रेस; Alliance Air: अलायन्स एअर",
))

# Marathi "हो" (yes) is an ordinary Hindi word: read as a yes on Marathi turns only (voice/lang_packs/__init__.py alias)
ALIASES = {word: "होय" for word in _split("हो होहो ho करा")}

ROUNDTRIP = [("yes", "हो, चालेल.", None), ("no", "नाही, नको.", None), ("cancel", "बुकिंग कॅन्सल करा.", None),
             ("number", "पाच जण.", 5), ("date", "पंचवीस डिसेंबर.", (25, 12)),
             ("travel", "जयपूरची एक ट्रिप प्लॅन करा.", None)]
SPEAK = [("travel", "Plan a trip to Jaipur", "जयपूरची एक ट्रिप प्लॅन करा"),
         ("date", "25 December to 2 January", "पंचवीस डिसेंबर ते दोन जानेवारी"),
         ("people", "Two adults, no children", "दोन मोठी माणसं, मुलं नाहीत"),
         ("budget", "Budget fifty thousand", "बजेट पन्नास हजार"), ("yes", "Yes, fine", "हो, चालेल"),
         ("no", "No, don't", "नाही, नको"), ("weather", "Will it rain tomorrow?", "उद्या पाऊस पडेल का"),
         ("nearby", "Is there a good restaurant nearby?", "जवळ चांगलं रेस्टॉरंट आहे का"),
         ("map", "Show it on the map", "मॅपवर दाखवा"), ("cancel", "Cancel the booking", "बुकिंग कॅन्सल करा"),
         ("unclear", "I don't get this (should be asked again)", "मला हे समजलं नाही")]
CHECKS = {
    "yes": ["होय", "चालेल", "बरोबर", "होय चालेल", "hoy", "chalel", "नक्की"],
    "no": ["नाही", "नको", "नकोय", "नाही नको", "nako", "nahi"],
    "cancel": ["कॅन्सल", "रद्द", "बुकिंग कॅन्सल करा"],
    "unknown": ["काय म्हणताय", "पाऊस पडेल का", "blah blah"],
    "numbers": [("पाच", 5), ("दहा", 10), ("पंचवीस", 25), ("दोन", 2), ("शंभर", 100)],
    "budget": [("50 हजार", 50000), ("2 लाख", 200000), ("पन्नास हजार", 50000)],
    "months": [("डिसेंबर", 12), ("जानेवारी", 1), ("मार्च", 3)],
    "days": [("उद्या", 1)],
    "zero": "कोणी नाही", "not_city": "माहित नाही", "alias_yes": ["हो", "हो चालेल"],
}
