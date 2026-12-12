"""Language pack: Punjabi (pa-IN, Gurmukhi). Colloquial spoken Punjabi, short polite sentences, no gendered first person.
NOT reviewed by a native speaker (docs/lang_review/pa.md). A beta language (voice/languages.beta_enabled).
Structure: voice/lang_packs/_build.py."""
from voice.lang_packs._build import build, numbers_table

_TEXT = """
or = ਜਾਂ
and = ਤੇ
dw.0 = ਅੱਜ
dw.1 = ਭਲਕੇ
dw.2 = ਪਰਸੋਂ
ok = ਠੀਕ ਹੈ।
decline = ਮੈਂ ਸਿਰਫ਼ ਤੁਹਾਡੀ ਟ੍ਰਿਪ ਵਿੱਚ ਮਦਦ ਕਰ ਸਕਦੇ ਆਂ।
note = ਵੇਰਵੇ ਬਦਲ ਸਕਦੇ ਨੇ।
no_facts = ਹਾਲੇ ਪੱਕੀ ਜਾਣਕਾਰੀ ਨਹੀਂ ਮਿਲੀ।
already = ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ {no} ਪਹਿਲਾਂ ਹੀ ਸੇਵ ਹੈ।
bk.cancelled = ਠੀਕ ਹੈ।
bk.done = ਇਹ ਹਾਲੇ ਸਿਰਫ਼ ਟੈਸਟ ਹੈ। ਕੁਝ ਨਹੀਂ ਭੇਜਿਆ।
saved = ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ ਸੇਵ ਹੋ ਗਈ: {no}। ਇਹ ਹਾਲੇ ਟੈਸਟ ਹੈ, ਪਾਰਟਨਰ ਨੂੰ ਨਹੀਂ ਭੇਜੀ।
sending = ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ ਸੇਵ ਹੋ ਗਈ: {no}। ਪਾਰਟਨਰ ਨੂੰ ਭੇਜ ਰਹੇ ਆਂ।
send_failed = ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ ਸੇਵ ਹੋ ਗਈ ({no}), ਪਰ ਪਾਰਟਨਰ ਨੂੰ ਨਹੀਂ ਭੇਜੀ ਜਾ ਸਕੀ। ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰਾਂਗੇ।
sent = ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ ਸੇਵ ਹੋ ਗਈ: {no}। ਪਾਰਟਨਰ ਨੂੰ ਭੇਜ ਦਿੱਤੀ, {hours} ਘੰਟਿਆਂ ਵਿੱਚ ਉਹ ਕਾਲ ਕਰਨਗੇ।
answer_failed = ਹਾਲੇ ਜਵਾਬ ਨਹੀਂ ਮਿਲਿਆ, ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਪੁੱਛੋ।
trip_cancelled = ਠੀਕ ਹੈ, ਟ੍ਰਿਪ ਨਹੀਂ ਬਣਾਉਂਦੇ। ਕੁਝ ਸੇਵ ਨਹੀਂ ਹੋਇਆ।
confirmed = ਤੁਹਾਡੀ ਟ੍ਰਿਪ ਬਣਾ ਰਹੇ ਆਂ।
date_again = ਠੀਕ ਹੈ, ਕਿਹੜੀ ਤਰੀਕ ਤੋਂ ਕਿਹੜੀ ਤਰੀਕ ਤੱਕ?
days_length = , {n} ਦਿਨ
delete = ਟ੍ਰਿਪ ਡਿਲੀਟ ਕਰਨ ਲਈ, ਦੇਖ ਕੇ ਡਿਲੀਟ ਬਟਨ ਤੁਸੀਂ ਆਪ ਦਬਾਓ।
edit_unsupported = ਮੌਜੂਦਾ ਟ੍ਰਿਪ ਹਾਲੇ ਆਵਾਜ਼ ਨਾਲ ਨਹੀਂ ਬਦਲੀ ਜਾ ਸਕਦੀ। ਟ੍ਰਿਪ ਸਕ੍ਰੀਨ 'ਤੇ ਸਵੈਪ ਜਾਂ ਓਪਟੀਮਾਈਜ਼ ਡੇ ਵਰਤੋ, ਮੈਪ ਤੋਂ ਥਾਂ ਜੋੜੋ, ਜਾਂ ਨਵੀਂ ਟ੍ਰਿਪ ਪਲਾਨ ਕਰੀਏ।
fallback = ਸੌਰੀ, ਸਮਝ ਨਹੀਂ ਆਇਆ। ਦੁਬਾਰਾ ਦੱਸੋ।
nothing_changed = ਠੀਕ ਹੈ, ਕੁਝ ਨਹੀਂ ਬਦਲਿਆ।
nothing_confirm = ਹਾਲੇ ਕਨਫ਼ਰਮ ਕਰਨ ਵਾਲਾ ਕੁਝ ਨਹੀਂ।
origin_skipped = ਠੀਕ ਹੈ, ਚੱਲਣ ਵਾਲਾ ਸ਼ਹਿਰ ਲਏ ਬਿਨਾਂ ਕਰਦੇ ਆਂ।
plan_accepted = ਠੀਕ ਹੈ, ਚੈੱਕ ਕੀਤੇ ਪਲਾਨ ਤੋਂ ਸ਼ੁਰੂ ਕਰੀਏ।
plan_offer = {name} ਲਈ ਇੱਕ ਚੈੱਕ ਕੀਤਾ ਪਲਾਨ ਹੈ। ਉਸ ਤੋਂ ਸ਼ੁਰੂ ਕਰੀਏ?
ready = ਸਾਰੇ ਵੇਰਵੇ ਰਿਵਿਊ ਪੇਜ 'ਤੇ ਨੇ। ਦੇਖ ਕੇ ਪ੍ਰੋਸੀਡ ਦਬਾਓ, ਜਾਂ ਹਾਂ ਕਹੋ।
replaced = ਪੁਰਾਣਾ ਟ੍ਰਿਪ ਡ੍ਰਾਫ਼ਟ ਹਟਾ ਦਿੱਤਾ।
try_later = ਹਾਲੇ ਨਹੀਂ ਦੱਸ ਸਕਦੇ, ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਕੋਸ਼ਿਸ਼ ਕਰੋ।
unclear = ਸਮਝ ਨਹੀਂ ਆਇਆ, ਦੁਬਾਰਾ ਦੱਸੋ।
err.services_empty = ਫ਼ਲਾਈਟ, ਟ੍ਰੇਨ, ਹੋਟਲ: ਘੱਟੋ-ਘੱਟ ਇੱਕ ਚੁਣੋ।
err.choice_invalid = ਸਮਝ ਨਹੀਂ ਆਇਆ।
err.name_invalid = ਨਾਂ ਵਿੱਚ ਸਿਰਫ਼ ਅੱਖਰ ਹੋਣ, 2 ਤੋਂ 60।
err.name_script = ਨਾਂ ਪੰਜਾਬੀ, ਅੰਗਰੇਜ਼ੀ ਜਾਂ ਹਿੰਦੀ ਵਿੱਚ ਲਿਖੋ।
err.airline_invalid = ਏਅਰਲਾਈਨ ਦਾ ਨਾਂ ਸਿਰਫ਼ ਅੱਖਰਾਂ ਵਿੱਚ ਦੱਸੋ।
err.airline_script = ਏਅਰਲਾਈਨ ਦਾ ਨਾਂ ਪੰਜਾਬੀ, ਅੰਗਰੇਜ਼ੀ ਜਾਂ ਹਿੰਦੀ ਵਿੱਚ ਲਿਖੋ।
err.airline_name_needed = ਕਿਹੜੀ ਏਅਰਲਾਈਨ?
err.age_mismatch = ਟ੍ਰਿਪ ਦੇ ਵੱਡਿਆਂ ਤੇ ਬੱਚਿਆਂ ਦੀ ਗਿਣਤੀ ਨਾਲ ਨਾ ਮਿਲਦੀਆਂ ਉਮਰਾਂ ਦੇਖ ਕੇ ਕਨਫ਼ਰਮ ਕਰੋ।
err.age_invalid = ਉਮਰ 0 ਤੋਂ 110 ਵਿਚਕਾਰ ਪੂਰੀ ਗਿਣਤੀ ਵਿੱਚ ਦੱਸੋ।
err.rooms_invalid = ਕਮਰੇ 1 ਤੋਂ 9 ਹੋ ਸਕਦੇ ਨੇ।
err.phone_invalid = ਇਹ ਨੰਬਰ ਠੀਕ ਨਹੀਂ। 6, 7, 8 ਜਾਂ 9 ਨਾਲ ਸ਼ੁਰੂ ਹੁੰਦਾ 10 ਅੰਕਾਂ ਦਾ ਮੋਬਾਈਲ ਨੰਬਰ ਦੱਸੋ।
err.decide_not_allowed = ਇਹ ਤੁਹਾਨੂੰ ਹੀ ਦੱਸਣਾ ਪਵੇਗਾ।
err.stale = ਇਹ ਸਵਾਲ ਬਦਲ ਗਿਆ ਹੈ।
err.trip_past = ਇਹ ਟ੍ਰਿਪ ਖ਼ਤਮ ਹੋ ਚੁੱਕੀ ਹੈ।
err.save_failed = ਰਿਕੁਐਸਟ ਸੇਵ ਨਹੀਂ ਹੋਈ। ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ।
err.no_travellers = ਇਸ ਟ੍ਰਿਪ ਵਿੱਚ ਕੋਈ ਮੁਸਾਫ਼ਰ ਨਹੀਂ।
ask.services = ਫ਼ਲਾਈਟ, ਟ੍ਰੇਨ, ਹੋਟਲ: ਕੀ ਚਾਹੀਦਾ? ਇੱਕ ਜਾਂ ਵੱਧ ਦੱਸੋ।
ask.flight_time = ਫ਼ਲਾਈਟ ਕਿਹੜੇ ਵੇਲੇ? ਸਵੇਰੇ, ਦੁਪਹਿਰੇ, ਸ਼ਾਮੀਂ, ਰਾਤੀਂ?
ask.flight_airline = ਕੋਈ ਖ਼ਾਸ ਏਅਰਲਾਈਨ ਚਾਹੀਦੀ, ਜਾਂ ਸਭ ਤੋਂ ਸਸਤੀ ਚੱਲੇਗੀ?
ask.train_class = ਟ੍ਰੇਨ ਵਿੱਚ ਕਿਹੜੀ ਕਲਾਸ? ਸਲੀਪਰ, 3AC, 2AC, ਜਾਂ 1AC?
ask.train_time = ਟ੍ਰੇਨ ਕਿਹੜੇ ਵੇਲੇ? ਸਵੇਰੇ, ਦੁਪਹਿਰੇ, ਸ਼ਾਮੀਂ, ਰਾਤੀਂ?
ask.train_tatkal = ਤਤਕਾਲ ਚੱਲੇਗਾ?
ask.hotel_type = ਕਿਹੋ ਜਿਹਾ ਹੋਟਲ? ਬਜਟ, 3-ਸਟਾਰ, ਜਾਂ 4-ਸਟਾਰ ਤੇ ਉੱਤੇ?
ask.hotel_rooms = ਕਿੰਨੇ ਕਮਰੇ? 1 ਤੋਂ 9।
ask.name_adult = ਮੁਸਾਫ਼ਰ {n} ਦਾ ਨਾਂ ਕੀ ਹੈ?
ask.name_child = ਬੱਚੇ {n} ਦਾ ਨਾਂ ਕੀ ਹੈ?
ask.travellers_intro = ਹੁਣ ਮੁਸਾਫ਼ਰਾਂ ਦੇ ਨਾਂ ਤੇ ਉਮਰ ਦੱਸੋ।
ask.age = {name} ਦੀ ਉਮਰ ਕਿੰਨੀ?
ask.age_child_check = {name} ਦੀ ਉਮਰ {age} ਹੈ? ਇਹ ਬੱਚੇ ਦੀ ਸੀਟ ਹੈ। ਠੀਕ?
ask.age_adult_check = {name} ਦੀ ਉਮਰ {age} ਹੈ? ਇਹ ਵੱਡੇ ਦੀ ਸੀਟ ਹੈ। ਠੀਕ?
ask.phone = 10 ਅੰਕਾਂ ਦਾ ਮੋਬਾਈਲ ਨੰਬਰ ਦੱਸੋ।
ask.phone_ok = ਨੰਬਰ: {digits}। ਠੀਕ ਹੈ?
ask.review = ਠੀਕ ਹੈ ਨਾ?
ask.review_screen = ਵੇਰਵੇ ਦੇਖੋ।
ask.change = ਕੀ ਬਦਲਣਾ ਹੈ? ਫ਼ਲਾਈਟ, ਟ੍ਰੇਨ, ਹੋਟਲ, ਮੁਸਾਫ਼ਰ, ਜਾਂ ਫ਼ੋਨ?
sp.morning = ਸਵੇਰੇ
sp.afternoon = ਦੁਪਹਿਰੇ
sp.evening = ਸ਼ਾਮੀਂ
sp.night = ਰਾਤੀਂ
sp.any = ਕਿਸੇ ਵੀ ਵੇਲੇ
sp.SL = ਸਲੀਪਰ
sp.3A = 3AC
sp.2A = 2AC
sp.1A = 1AC
sp.budget = ਬਜਟ
sp.3star = 3-ਸਟਾਰ
sp.4plus = 4-ਸਟਾਰ ਜਾਂ ਉੱਤੇ
sp.cheapest = ਸਭ ਤੋਂ ਸਸਤੀ
sp.tatkal_yes = ਤਤਕਾਲ ਚੱਲੇਗਾ
sp.tatkal_no = ਤਤਕਾਲ ਨਹੀਂ
sp.room = ਕਮਰਾ
sp.rooms = ਕਮਰੇ
sp.traveller = ਮੁਸਾਫ਼ਰ
sp.travellers = ਮੁਸਾਫ਼ਰ
sp.consent = ਵੇਰਵੇ ਸਾਡੇ ਬੁਕਿੰਗ ਪਾਰਟਨਰ ਨੂੰ ਜਾਣਗੇ।
bv.age_guess = ਉਮਰ {age}?
bv.airline_ask = {name} ਏਅਰਲਾਈਨ?
bv.decide_offer = ਇਸਨੂੰ 'ਤੁਸੀਂ ਹੀ ਦੇਖ ਲਓ' ਮੰਨ ਲਈਏ?
bv.name_unclear = ਨਾਂ ਸਮਝ ਨਹੀਂ ਆਇਆ। ਦੁਬਾਰਾ ਦੱਸੋ, ਜਾਂ ਸਕ੍ਰੀਨ 'ਤੇ ਟਾਈਪ ਕਰੋ।
bv.no_trip = ਪਹਿਲਾਂ ਕੋਈ ਟ੍ਰਿਪ ਖੋਲ੍ਹੋ।
bv.resumed = ਬੁਕਿੰਗ ਅੱਗੇ ਚਲਾਉਂਦੇ ਆਂ:
bv.say_name = ਸਹੀ ਨਾਂ ਦੱਸੋ।
bv.screen_hint = ਸਕ੍ਰੀਨ ਵਾਲਾ ਬਟਨ ਵੀ ਦਬਾ ਸਕਦੇ ਓ।
bv.type_hint = ਸਕ੍ਰੀਨ 'ਤੇ ਟਾਈਪ ਵੀ ਕਰ ਸਕਦੇ ਓ।
bv.type_only = ਸਕ੍ਰੀਨ 'ਤੇ ਟਾਈਪ ਕਰੋ।
bv.unclear = ਸਮਝ ਨਹੀਂ ਆਇਆ।
d.area_give_up = {name} ਵੀ ਨਹੀਂ ਲੱਭਿਆ, ਇਸ ਲਈ ਏਰੀਆ ਛੱਡ ਕੇ ਕਰਦੇ ਆਂ।
d.area_retry = {city} ਨੇੜੇ {name} ਨਹੀਂ ਲੱਭਿਆ। ਏਰੀਆ ਦੁਬਾਰਾ ਦੱਸੋ, ਜਾਂ ਸਕਿੱਪ ਕਹੋ?
d.near_area = , {area} ਦੇ ਨੇੜੇ
d.origin_check = {name} ਤੋਂ ਚੱਲਣਾ ਹੈ?
d.origin_give_up = {name} ਵੀ ਨਹੀਂ ਲੱਭਿਆ, ਇਸ ਲਈ ਚੱਲਣ ਵਾਲਾ ਸ਼ਹਿਰ ਛੱਡ ਕੇ ਕਰਦੇ ਆਂ।
d.origin_retry = {name} ਨਹੀਂ ਲੱਭਿਆ। ਦੁਬਾਰਾ ਦੱਸੋ, ਜਾਂ ਸਕਿੱਪ ਕਹੋ?
d.origin_same = {name} ਤੋਂ {name} ਹੀ ਜਾਣਾ ਹੈ?
d.origin_suggest = ਤੁਸੀਂ ਹੁਣ {city} ਵਿੱਚ ਹੋ। {city} ਤੋਂ {destination} ਜਾਣਾ ਹੈ?
d.own_purpose = ਤੁਹਾਡੇ {text} ਲਈ
d.readback = {start} ਤੋਂ {end}, {nights}{why}। ਠੀਕ ਹੈ?
d.readback_from = {frm} ਤੋਂ {to}, {start} ਤੋਂ {end}, {nights}, {who}{why}। ਠੀਕ ਹੈ?
d.summary = {dest}{origin}, {start} ਤੋਂ {end}, {who}, ਬਜਟ ₹{budget:,}। ਕਨਫ਼ਰਮ ਕਰੋਗੇ ਤਾਂ ਰਿਵਿਊ ਪੇਜ ਵਾਲੇ ਵੇਰਵੇ ਸੇਵ ਹੋਣਗੇ। ਆਵਾਜ਼ ਨਾਲ ਟ੍ਰਿਪ ਵਾਪਸ ਨਹੀਂ ਲਈ ਜਾ ਸਕਦੀ।
pb.place_not_found = {name} ਭਾਰਤ ਵਿੱਚ ਨਹੀਂ ਲੱਭਿਆ। ਕਿਹੜੀ ਥਾਂ?
pb.date_unclear = ਤਰੀਕ ਸਮਝ ਨਹੀਂ ਆਈ।
pb.days_range = ਟ੍ਰਿਪ 1 ਤੋਂ 30 ਦਿਨਾਂ ਦੀ ਹੋ ਸਕਦੀ ਹੈ।
pb.past_date = ਉਹ ਤਰੀਕ ਲੰਘ ਗਈ। ਆਉਣ ਵਾਲੀ ਤਰੀਕ ਦੱਸੋ।
pb.too_far_ahead = ਟ੍ਰਿਪ ਵੱਧ ਤੋਂ ਵੱਧ ਇੱਕ ਸਾਲ ਪਹਿਲਾਂ ਪਲਾਨ ਹੋ ਸਕਦੀ ਹੈ।
pb.end_before_start = ਆਖ਼ਰੀ ਤਰੀਕ ਸ਼ੁਰੂ ਵਾਲੀ ਤਰੀਕ ਤੋਂ ਪਹਿਲਾਂ ਦੀ ਹੈ।
pb.too_long = ਟ੍ਰਿਪ ਵੱਧ ਤੋਂ ਵੱਧ 30 ਦਿਨਾਂ ਦੀ।
pb.start_first = ਪਹਿਲਾਂ ਸ਼ੁਰੂ ਵਾਲੀ ਤਰੀਕ ਦੱਸੋ।
pb.adults_min = ਘੱਟੋ-ਘੱਟ ਇੱਕ ਵੱਡਾ ਬੰਦਾ ਚਾਹੀਦਾ।
pb.children_unclear = ਬੱਚਿਆਂ ਦੀ ਗਿਣਤੀ ਸਮਝ ਨਹੀਂ ਆਈ।
pb.too_many = ਇੱਕ ਟ੍ਰਿਪ ਵਿੱਚ ਵੱਧ ਤੋਂ ਵੱਧ {n} ਮੁਸਾਫ਼ਰ।
pb.budget_unclear = ਬਜਟ ਸਮਝ ਨਹੀਂ ਆਇਆ।
pb.budget_min = ਬਜਟ ਘੱਟੋ-ਘੱਟ ₹{n:,} ਚਾਹੀਦਾ।
pb.budget_max = ਇਸ ਟ੍ਰਿਪ ਲਈ ਬਜਟ ਵੱਧ ਤੋਂ ਵੱਧ ₹{n:,} ਹੋ ਸਕਦਾ।
pw.leisure = ਘੁੰਮਣ ਲਈ
pw.business = ਕੰਮ ਲਈ
pw.event = ਇੱਕ ਪ੍ਰੋਗਰਾਮ ਲਈ
pw.pilgrimage = ਦਰਸ਼ਨ ਲਈ
pw.other = ਤੁਹਾਡੇ ਦੱਸੇ ਕੰਮ ਲਈ
q.destination = ਕਿੱਥੇ ਜਾਣਾ ਹੈ?
q.start_date = ਕਿਹੜੀ ਤਰੀਕ ਤੋਂ ਕਿਹੜੀ ਤਰੀਕ ਤੱਕ?
q.end_date = ਕਿਹੜੀ ਤਰੀਕ ਤੱਕ?
q.adults = ਕਿੰਨੇ ਵੱਡੇ ਬੰਦੇ?
q.children = ਬੱਚੇ ਨਾਲ ਨੇ?
q.budget_inr = ਕੁੱਲ ਬਜਟ ਕਿੰਨਾ?
q.origin_city = ਕਿਹੜੇ ਸ਼ਹਿਰ ਤੋਂ ਚੱਲੋਗੇ?
q.purpose = ਟ੍ਰਿਪ ਕਾਹਦੇ ਲਈ? ਘੁੰਮਣ, ਕੰਮ, ਹੈਕਾਥਾਨ ਵਰਗਾ ਪ੍ਰੋਗਰਾਮ, ਦਰਸ਼ਨ, ਜਾਂ ਹੋਰ ਕੁਝ?
q.base_area = ਜ਼ਿਆਦਾ ਕਿਹੜੇ ਏਰੀਆ ਵਿੱਚ ਰਹੋਗੇ? ਜਿਵੇਂ ਇਲੈਕਟ੍ਰਾਨਿਕ ਸਿਟੀ।
q.day_part = ਪੂਰਾ ਦਿਨ ਜਾਂ ਅੱਧਾ ਦਿਨ?
pg.home = ਹੋਮ ਖੋਲ੍ਹ ਦਿੱਤਾ।
pg.my_trips = ਤੁਹਾਡੀਆਂ ਟ੍ਰਿਪਾਂ ਖੋਲ੍ਹ ਦਿੱਤੀਆਂ।
pg.trip = ਤੁਹਾਡੀ ਟ੍ਰਿਪ ਖੋਲ੍ਹ ਦਿੱਤੀ।
pg.itinerary = ਇਟਿਨਰਰੀ ਖੋਲ੍ਹ ਦਿੱਤੀ।
pg.itinerary_day = ਦਿਨ {n} ਖੋਲ੍ਹ ਦਿੱਤਾ।
pg.map = ਮੈਪ ਖੋਲ੍ਹ ਦਿੱਤਾ।
pg.food = ਖਾਣ ਵਾਲੀਆਂ ਥਾਵਾਂ ਖੋਲ੍ਹ ਦਿੱਤੀਆਂ।
pg.rides = ਰਾਈਡਾਂ ਖੋਲ੍ਹ ਦਿੱਤੀਆਂ।
pg.expenses = ਖ਼ਰਚੇ ਖੋਲ੍ਹ ਦਿੱਤੇ।
pg.explore = ਐਕਸਪਲੋਰ ਖੋਲ੍ਹ ਦਿੱਤਾ।
pg.guide = ਟੂਰ ਗਾਈਡ ਖੋਲ੍ਹ ਦਿੱਤਾ।
pg.saved_places = ਸੇਵ ਕੀਤੀਆਂ ਥਾਵਾਂ ਖੋਲ੍ਹ ਦਿੱਤੀਆਂ।
pg.more = ਹੋਰ ਆਪਸ਼ਨ ਖੋਲ੍ਹ ਦਿੱਤੇ।
pg.plan_trip = ਨਵੀਂ ਟ੍ਰਿਪ ਖੋਲ੍ਹ ਦਿੱਤੀ।
pg.no_trip = ਕੋਈ ਟ੍ਰਿਪ ਖੁੱਲ੍ਹੀ ਨਹੀਂ, ਤੁਹਾਡੀਆਂ ਟ੍ਰਿਪਾਂ ਖੋਲ੍ਹਦੇ ਆਂ।
pg.which = ਕਿਹੜਾ ਪੇਜ ਖੋਲ੍ਹੀਏ?
empty = ਕੁਝ ਸੁਣਿਆ ਨਹੀਂ। ਦੁਬਾਰਾ ਦੱਸੋ।
act.ask_which = ਕਿਹੜਾ: {names}?
act.day_tag = {title} (ਦਿਨ {n})
cat.food = ਖਾਣਾ
cat.transport = ਸਫ਼ਰ
cat.stay = ਰਹਿਣਾ
cat.shopping = ਸ਼ਾਪਿੰਗ
cat.tickets = ਟਿਕਟ
cat.other = ਹੋਰ
t.no_trip = ਕਿਹੜੀ ਟ੍ਰਿਪ ਵਿੱਚ?
t.trip_changed = ਹੁਣ ਹੋਰ ਟ੍ਰਿਪ ਖੁੱਲ੍ਹੀ ਹੈ, ਇਸ ਲਈ ਕੁਝ ਨਹੀਂ ਬਦਲਿਆ। ਦੁਬਾਰਾ ਦੱਸੋ।
t.no_itinerary = ਇਸ ਟ੍ਰਿਪ ਦੀ ਇਟਿਨਰਰੀ ਹਾਲੇ ਤਿਆਰ ਨਹੀਂ।
t.which_activity = ਕਿਹੜੀ ਐਕਟੀਵਿਟੀ? ਇਟਿਨਰਰੀ ਵਿੱਚ ਉਹ ਨਾਂ ਨਹੀਂ ਦਿਸਿਆ।
t.no_activity_named = ਕਿਹੜੀ ਐਕਟੀਵਿਟੀ?
t.no_place = ਕਿਹੜੀ ਥਾਂ? ਪਹਿਲਾਂ ਲੱਭੋ ਜਾਂ ਖੋਲ੍ਹੋ, ਫਿਰ ਸੇਵ ਕਹੋ।
t.not_saved = ਉਹ ਥਾਂ ਸੇਵ ਨਹੀਂ ਹੈ।
t.bad_amount = ਕਿੰਨੇ ਰੁਪਏ ਲੱਗੇ?
t.regen_ask = ਸਾਰੀ ਇਟਿਨਰਰੀ ਦੁਬਾਰਾ ਬਣਾਈਏ? ਥੋੜ੍ਹਾ ਟਾਈਮ ਲੱਗੇਗਾ।
t.regen_busy = ਇਟਿਨਰਰੀ ਬਣ ਰਹੀ ਹੈ, ਥੋੜ੍ਹਾ ਰੁਕੋ।
t.regen_done = ਇਟਿਨਰਰੀ ਦੁਬਾਰਾ ਬਣਾ ਰਹੇ ਆਂ। ਤਿਆਰ ਹੋਣ 'ਤੇ ਦੱਸਾਂਗੇ।
t.rate_limited = ਹਾਲੇ ਬਹੁਤ ਰਿਕੁਐਸਟਾਂ ਆ ਰਹੀਆਂ ਨੇ, ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਕੋਸ਼ਿਸ਼ ਕਰੋ।
t.failed = ਉਹ ਨਹੀਂ ਹੋਇਆ, ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ।
t.gone = ਉਹ ਟ੍ਰਿਪ ਹੁਣ ਨਹੀਂ ਹੈ; ਕੁਝ ਨਹੀਂ ਬਦਲਿਆ।
lk.day_on = {day} {mon} ਨੂੰ
lk.maps_unavailable = ਮੈਪ ਸਰਚ ਹਾਲੇ ਉਪਲਬਧ ਨਹੀਂ।
lk.nearby_found = {where} ਇਹ {Plural} ਲੱਭੇ: {names}। ਮੈਪ 'ਤੇ ਦਿਖਾ ਰਹੇ ਆਂ।
lk.nearby_none = {where} ਕੋਈ {plural} ਨਹੀਂ ਲੱਭੇ।
lk.no_location = ਤੁਹਾਡੀ ਲੋਕੇਸ਼ਨ ਨਹੀਂ ਮਿਲੀ। ਲੋਕੇਸ਼ਨ ਚਾਲੂ ਕਰੋ।
lk.no_such_trip = ਇਹੋ ਜਿਹੀ ਟ੍ਰਿਪ ਨਹੀਂ ਦਿਸੀ।
lk.rain_chance = ਮੀਂਹ ਦੇ ਆਸਾਰ {p}%
lk.route_none_straight = {unavailable} ਸਿੱਧੀ ਦੂਰੀ {straight}।
lk.route_unavailable = ਰੂਟ ਹਾਲੇ ਨਹੀਂ ਮਿਲ ਰਿਹਾ।
lk.temp_high = ਵੱਧ ਤੋਂ ਵੱਧ ਤਾਪਮਾਨ {t}°C
lk.travel_reply = {name} ਤੁਹਾਡੀ ਲੋਕੇਸ਼ਨ ਤੋਂ {dist}, {words} {dur} ਲੱਗਣਗੇ।
lk.weather_reply = {when} {name} ਵਿੱਚ {parts}।
lk.where_here = ਤੁਹਾਡੇ ਆਸੇ-ਪਾਸੇ
lk.where_near = {spoken} ਦੇ ਨੇੜੇ
lk.which_month = {mo} ਮਹੀਨੇ ਵਾਲੀ
mode.drive = ਗੱਡੀ ਰਾਹੀਂ
mode.two_wheeler = ਬਾਈਕ 'ਤੇ
mode.walk = ਪੈਦਲ
wj.rain_yes = ਹਾਂ, ਮੀਂਹ ਪੈ ਸਕਦਾ।
wj.rain_maybe = ਸ਼ਾਇਦ ਮੀਂਹ ਪਵੇ।
wj.rain_no = ਨਹੀਂ, ਮੀਂਹ ਦੇ ਆਸਾਰ ਘੱਟ ਨੇ।
wj.go_fine = ਹਾਂ, ਮੌਸਮ ਵਧੀਆ ਹੈ।
wj.go_rain = ਮੀਂਹ ਦੇ ਆਸਾਰ ਜ਼ਿਆਦਾ ਨੇ।
wj.go_hot = ਬਹੁਤ ਗਰਮੀ ਹੋਵੇਗੀ।
wj.go_cold = ਚੰਗੀ ਠੰਢ ਹੋਵੇਗੀ।
wj.go_okay = ਮੌਸਮ ਠੀਕ-ਠਾਕ ਹੈ।
one_stop = ਇੱਕ ਥਾਂ
sm.no_trip = ਪਹਿਲਾਂ ਕੋਈ ਟ੍ਰਿਪ ਖੋਲ੍ਹੋ।
sm.no_itinerary = ਇਟਿਨਰਰੀ ਹਾਲੇ ਤਿਆਰ ਨਹੀਂ।
sm.not_found = ਉਹ ਟ੍ਰਿਪ ਨਹੀਂ ਦਿਸੀ।
sm.need_day = ਕਿਹੜਾ ਦਿਨ? ਦਿਨ ਦਾ ਨੰਬਰ ਦੱਸੋ, ਜਾਂ ਅੱਜ, ਭਲਕੇ ਕਹੋ।
sm.outside_trip = ਟ੍ਰਿਪ {start} ਤੋਂ {end} ਤੱਕ ਹੈ। ਕਿਹੜਾ ਦਿਨ?
sm.past_day = ਉਹ ਦਿਨ ਲੰਘ ਗਿਆ।
sm.too_far = ਇੰਨੀ ਅੱਗੇ ਦਾ ਮੌਸਮ ਹਾਲੇ ਨਹੀਂ ਪਤਾ।
sm.forecast_unavailable = ਹਾਲੇ ਮੌਸਮ ਨਹੀਂ ਮਿਲ ਰਿਹਾ।
sm.no_bad_weather_day = {when} ਮੌਸਮ ਵਧੀਆ ਹੈ, ਪਲਾਨ ਬਦਲਣ ਦੀ ਲੋੜ ਨਹੀਂ।
sm.no_bad_weather_trip = ਤੁਹਾਡੀ ਟ੍ਰਿਪ ਲਈ ਮੌਸਮ ਵਧੀਆ ਹੈ, ਪਲਾਨ ਬਦਲਣ ਦੀ ਲੋੜ ਨਹੀਂ।
sm.no_indoor_needed = ਮੌਸਮ ਖ਼ਰਾਬ ਹੈ, ਪਰ ਪਲਾਨ ਵਿੱਚ ਕੁਝ ਬਦਲਣ ਦੀ ਲੋੜ ਨਹੀਂ।
sm.rate_limited = ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਕੋਸ਼ਿਸ਼ ਕਰੋ।
sm.failed = ਹਾਲੇ ਪਲਾਨ ਨਹੀਂ ਬਦਲਿਆ ਗਿਆ, ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਕੋਸ਼ਿਸ਼ ਕਰੋ।
sm.need_budget = ਪਹਿਲਾਂ ਬਜਟ ਦੱਸੋ। ਕਿੰਨਾ?
sm.budget_low = ਬਜਟ ਘੱਟੋ-ਘੱਟ {min} ਰੁਪਏ ਚਾਹੀਦਾ। ਕਿੰਨਾ?
sm.budget_high = ਬਜਟ ਵੱਧ ਤੋਂ ਵੱਧ {max} ਰੁਪਏ। ਕਿੰਨਾ?
sm.within_budget = ਤੁਹਾਡਾ ਪਲਾਨ ਪਹਿਲਾਂ ਹੀ ਬਜਟ ਵਿੱਚ ਹੈ।
sm.no_savings = ਇਸ ਤੋਂ ਸਸਤਾ ਆਪਸ਼ਨ ਨਹੀਂ ਲੱਭਿਆ।
sm.no_activities = ਉਸ ਦਿਨ ਕੋਈ ਐਕਟੀਵਿਟੀ ਨਹੀਂ।
sm.stale = ਪਲਾਨ ਵਿੱਚੋਂ ਹੀ ਬਦਲ ਗਿਆ, ਇਸ ਲਈ ਕੁਝ ਨਹੀਂ ਬਦਲਿਆ।
sm.weather_q = {when} {cond} ਦੇ ਆਸਾਰ ਨੇ। {what}?
sm.budget_q = {saving} ਬਚਾਉਣ ਲਈ {what}?
sm.day_q_MINIMIZE_TRAVEL_TIME = ਸਫ਼ਰ ਦਾ ਟਾਈਮ ਘਟਾਉਣ ਲਈ ਦਿਨ {n} ਦੁਬਾਰਾ ਸੈੱਟ ਕਰੀਏ?
sm.day_q_RELAXED = ਦਿਨ {n} ਥੋੜ੍ਹਾ ਹਲਕਾ ਕਰੀਏ?
sm.day_q_MORE_SIGHTS = ਹੋਰ ਥਾਵਾਂ ਦੇਖਣ ਲਈ ਦਿਨ {n} ਬਦਲੀਏ?
sm.applied = ਹੋ ਗਿਆ। {what}
sm.day_applied = ਦਿਨ {n} ਹੁਣ ਇੰਜ ਹੈ: {titles}।
sm.cancelled = ਠੀਕ ਹੈ, ਕੁਝ ਨਹੀਂ ਬਦਲਦੇ।
sm.budget_ask_amount = ਬਜਟ ਕਿੰਨਾ ਰੱਖੀਏ?
sm.budget_same = ਬਜਟ ਪਹਿਲਾਂ ਹੀ {amount} ਹੈ।
sm.budget_change_q = ਟ੍ਰਿਪ ਦਾ ਬਜਟ {old} ਤੋਂ {new} ਕਰੀਏ?
sm.budget_set_q = ਟ੍ਰਿਪ ਦਾ ਬਜਟ {new} ਰੱਖੀਏ?
sd.q_arrival = ਤੁਸੀਂ ਕਿੰਨੇ ਵਜੇ ਪਹੁੰਚੋਗੇ?
sd.q_arrival_station = ਤੁਸੀਂ ਸਟੇਸ਼ਨ ਕਿੰਨੇ ਵਜੇ ਪਹੁੰਚੋਗੇ?
sd.q_event_time = {event} ਕਿੰਨੇ ਵਜੇ ਹੈ?
sd.q_place = {what} ਕਿੱਥੇ ਹੈ? ਥਾਂ ਦਾ ਨਾਂ ਦੱਸੋ।
sd.q_start = ਤੁਸੀਂ ਕਿੱਥੋਂ ਸ਼ੁਰੂ ਕਰੋਗੇ?
sd.no_today = ਇਸ ਟ੍ਰਿਪ ਵਿੱਚ ਅੱਜ ਦਾ ਕੋਈ ਪਲਾਨ ਨਹੀਂ।
sd.keep = ਰੱਖਾਂਗੇ: {items}।
sd.move = ਸਮਾਂ ਬਦਲਾਂਗੇ: {items}।
sd.skip = ਛੱਡਾਂਗੇ: {items}।
sd.leave = {event} ਲਈ {time} ਤੱਕ ਨਿਕਲ ਜਾਓ।
sd.conditional = ਇਹ ਪਲਾਨ ਤਾਂ ਹੀ ਚੱਲੇਗਾ ਜੇ {event} {time} ਵਜੇ ਹੋਵੇ।
sd.plan_time = {event} ਦਾ ਸਮਾਂ ਤੁਹਾਡੇ ਪਲਾਨ ਤੋਂ ਲਿਆ ਹੈ, ਪੱਕਾ ਕਰ ਲਓ।
sd.walk = ਮੈਂ ਮੰਨਿਆ ਹੈ ਕਿ ਇੱਕ ਵਾਰ ਵਿੱਚ {m} ਮੀਟਰ ਤੋਂ ਵੱਧ ਤੁਰਨਾ ਨਹੀਂ।
sd.vehicle = {places} ਜਾਣ ਲਈ ਆਟੋ ਜਾਂ ਕੈਬ ਲਓ।
sd.start_from = ਮੰਨਿਆ ਹੈ ਕਿ ਤੁਸੀਂ {place} ਤੋਂ ਚੱਲੋਗੇ।
sd.arrival_calc = ਦੇਰੀ ਜੋੜ ਕੇ ਪਹੁੰਚਣ ਦਾ ਸਮਾਂ {time} ਮੰਨਿਆ ਹੈ।
sd.unsure = ਸਫ਼ਰ ਦੇ ਸਮੇਂ ਅੰਦਾਜ਼ੇ ਨੇ; ਪੌੜੀਆਂ ਜਾਂ ਭੀੜ ਦੀ ਜਾਣਕਾਰੀ ਨਹੀਂ।
sd.unknown_hours = {items} ਕਦੋਂ ਖੁੱਲ੍ਹਦਾ ਹੈ ਪਤਾ ਨਹੀਂ।
sd.untouched = {items} ਉਵੇਂ ਹੀ ਰਹੇਗਾ।
sd.hotel_after = {event} ਤੋਂ ਪਹਿਲਾਂ ਹੋਟਲ ਨਹੀਂ ਹੋ ਸਕੇਗਾ, ਇਸ ਲਈ ਹੋਟਲ ਬਾਅਦ ਵਿੱਚ।
sd.hotel_dropped = ਅੱਜ ਦੇ ਪਲਾਨ ਵਿੱਚ ਹੋਟਲ ਚੈੱਕ-ਇਨ ਨਹੀਂ ਬੈਠਦਾ।
sd.tight = ਸਮਾਂ ਘੱਟ ਹੈ: ਸਿੱਧੇ {event} ਜਾਓ, {time} ਵਜੇ ਪਹੁੰਚੋਗੇ।
sd.missed = {event} ਸ਼ੁਰੂ ਹੋਣ ਤੱਕ ਨਹੀਂ ਪਹੁੰਚ ਸਕੋਗੇ: ਸਿੱਧੇ ਜਾਓ ਤਾਂ {time} ਵਜੇ ਪਹੁੰਚੋਗੇ।
sd.cant = {event} ਤੱਕ ਰਸਤਾ ਨਹੀਂ ਲੱਭਿਆ, ਪਲਾਨ ਨਹੀਂ ਬਣਿਆ।
sd.apply_q = ਲਾਗੂ ਕਰਾਂ?
sd.leave_short = {event} {at} ਮੰਨ ਕੇ {time} ਤੱਕ ਨਿਕਲੋ; ਸਮੇਂ ਅੰਦਾਜ਼ੇ ਨੇ।
sd.unsure_short = ਸਮੇਂ ਅੰਦਾਜ਼ੇ ਨੇ।
sd.applied = ਹੋ ਗਿਆ, ਅੱਜ ਦਾ ਪਲਾਨ ਬਦਲ ਦਿੱਤਾ।
sd.no_change = ਇਟਿਨਰਰੀ ਵਿੱਚ ਕੁਝ ਬਦਲਣ ਦੀ ਲੋੜ ਨਹੀਂ।
sm.budget_set_done = ਹੋ ਗਿਆ। ਬਜਟ ਹੁਣ {new}।
sm.budget_cut_q = {budget} ਦੇ ਬਜਟ ਵਿੱਚ ਲਿਆਉਣ ਲਈ {what}? {saving} ਬਚਣਗੇ, ਕੁੱਲ {total} ਹੋਵੇਗਾ।
sm.budget_up_q = {budget} ਦਾ ਬਜਟ ਵਰਤਣ ਲਈ {what}? {extra} ਵੱਧ ਲੱਗਣਗੇ, ਕੁੱਲ {total} ਹੋਵੇਗਾ।
sm.budget_no_upgrade_save_q = ਕੋਈ ਢੁਕਵੀਂ ਤਬਦੀਲੀ ਨਹੀਂ ਲੱਭੀ। ਟ੍ਰਿਪ ਦਾ ਬਜਟ {new} ਕਰੀਏ?
sm.budget_shortfall = ਫਿਰ ਵੀ ਪਲਾਨ {short} ਵੱਧ ਰਹੇਗਾ।
sm.budget_refit_hint = ਪਲਾਨ ਹੁਣ {planned} ਦਾ ਹੈ। ਬਜਟ ਮੁਤਾਬਕ ਬਦਲਣ ਲਈ 'ਬਜਟ ਵਿੱਚ ਫਿੱਟ ਕਰੋ' ਕਹੋ।
s.actions.add_expense.1 = {trip_label} ਟ੍ਰਿਪ ਵਿੱਚ {word} ਹੇਠ {title} ਲਈ ₹{amount:,} ਜੋੜੀਏ?
s.actions.add_expense.2 = {word} ਹੇਠ {title} ਲਈ ₹{amount:,} ਜੋੜੀਏ?
s.actions.mark_activity_done.1 = {trip_label} ਟ੍ਰਿਪ ਵਿੱਚ
s.actions.mark_activity_done.2 = {where} {act_title} ਪੂਰਾ ਹੋਇਆ ਲਗਾ ਦਿੱਤਾ।
s.actions.mark_activity_done.3 = {where} {act_title} ਤੋਂ ਪੂਰੇ ਦਾ ਨਿਸ਼ਾਨ ਹਟਾ ਦਿੱਤਾ।
s.actions.regenerate_itinerary.1 = {trip_label} ਟ੍ਰਿਪ ਦੀ ਸਾਰੀ ਇਟਿਨਰਰੀ ਦੁਬਾਰਾ ਬਣਾਈਏ? ਥੋੜ੍ਹਾ ਟਾਈਮ ਲੱਗੇਗਾ।
s.actions.run_add_expense.1 = {word} ਹੇਠ ₹{amount:,} ਜੋੜ ਦਿੱਤੇ।
s.actions.save_place.1 = {name} ਪਹਿਲਾਂ ਹੀ ਸੇਵ ਹੈ।
s.actions.save_place.2 = {name} ਸੇਵ ਕਰ ਦਿੱਤਾ।
s.actions.swap_activity.1 = {act_title} ਦੀ ਥਾਂ ਕੁਝ ਆਪਸ਼ਨ ਦਿਖਾ ਰਹੇ ਆਂ। ਜੋ ਚੰਗਾ ਲੱਗੇ ਚੁਣੋ।
s.actions.unsave_place.1 = ਕਿਹੜਾ: {names}?
s.actions.unsave_place.2 = {name} ਸੇਵ ਲਿਸਟ ਤੋਂ ਹਟਾ ਦਿੱਤਾ।
s.agent.run_agent.1 = {name} ਮੈਪ 'ਤੇ ਦਿਖਾ ਦਿੱਤਾ।
s.booking_flow.person_label.1 = ਬੱਚਾ {n}
s.booking_flow.person_label.2 = ਮੁਸਾਫ਼ਰ {n}
s.booking_flow.spoken_review.1 = ਸਭ ਤੋਂ ਸਸਤੀ ਫ਼ਲਾਈਟ
s.draft.question_for.1 = ਕਿਹੜੀ ਤਰੀਕ ਤੋਂ ਜਾਣਾ ਹੈ?
s.agent.nearby_choice.1 = ਟ੍ਰਿਪ 'ਤੇ ਜਾਣਾ ਹੈ ਜਾਂ ਆਸ-ਪਾਸ ਘੁੰਮਣਾ ਹੈ?
s.agent.nearby_city.1 = ਤੁਸੀਂ ਕਿਸ ਸ਼ਹਿਰ ਵਿੱਚ ਹੋ?
s.lookups.choice_reply.1 = ਤੁਹਾਡਾ ਮਤਲਬ {joined}?
s.lookups.days.1 = {n} ਦਿਨ
s.lookups.get_travel_time.1 = ਕਿਹੜੀ ਥਾਂ ਦੀ ਦੂਰੀ?
s.lookups.get_travel_time.2 = ਉਹ ਥਾਂ ਨਹੀਂ ਲੱਭੀ।
s.lookups.get_travel_time.3 = ਤੁਸੀਂ {name} 'ਤੇ ਹੀ ਓ।
s.lookups.get_travel_time.4 = ਤੁਸੀਂ {name} ਤੋਂ ਦੂਰ ਓ, ਸਿੱਧੀ ਦੂਰੀ {km} ਕਿ.ਮੀ.
s.lookups.get_travel_time.5 = ਉੱਥੇ ਜਾਣ ਦਾ ਰੂਟ ਨਹੀਂ ਲੱਭਿਆ। ਸਿੱਧੀ ਦੂਰੀ {straight}।
s.lookups.get_weather.1 = ਕਿਹੜੇ ਦਿਨ ਦਾ ਮੌਸਮ?
s.lookups.get_weather.2 = ਇੰਨੀ ਅੱਗੇ ਦਾ ਮੌਸਮ ਹਾਲੇ ਨਹੀਂ ਪਤਾ।
s.lookups.get_weather.3 = ਉਹ ਥਾਂ ਨਹੀਂ ਲੱਭੀ।
s.lookups.get_weather.4 = ਕਿਹੜੀ ਥਾਂ ਦਾ ਮੌਸਮ ਦੱਸੀਏ?
s.lookups.get_weather.5 = ਹਾਲੇ ਮੌਸਮ ਨਹੀਂ ਮਿਲ ਰਿਹਾ।
s.lookups.get_weather.6 = ਹਾਲੇ ਮੌਸਮ ਨਹੀਂ ਮਿਲ ਰਿਹਾ।
s.lookups.list_my_trips.1 = ਤੁਹਾਡੀ ਕੋਈ ਪੁਰਾਣੀ ਟ੍ਰਿਪ ਨਹੀਂ।
s.lookups.list_my_trips.2 = ਹਾਲੇ ਤੁਹਾਡੀ ਕੋਈ ਟ੍ਰਿਪ ਨਹੀਂ। ਨਵੀਂ ਪਲਾਨ ਕਰੀਏ?
s.lookups.open_trip.1 = ਹਾਲੇ ਤੁਹਾਡੀ ਕੋਈ ਟ੍ਰਿਪ ਨਹੀਂ।
s.lookups.open_trip.2 = {short_name} ਟ੍ਰਿਪ ਖੋਲ੍ਹ ਦਿੱਤੀ।
s.lookups.rough_distance.1 = ਲਗਭਗ {m} ਮੀਟਰ
s.lookups.rough_distance.2 = ਲਗਭਗ {txt} ਕਿਲੋਮੀਟਰ
s.lookups.search_nearby.1 = ਕੀ ਲੱਭੀਏ? ਰੈਸਟੋਰੈਂਟ, ਕੈਫ਼ੇ, ਜਾਂ ਹੋਟਲ?
s.lookups.search_nearby.2 = ਕਿਸ ਦੇ ਨੇੜੇ ਦੇਖੀਏ?
s.lookups.search_place.1 = ਕਿਹੜੀ ਥਾਂ?
s.lookups.search_place.2 = ਉਹ ਥਾਂ ਨਹੀਂ ਲੱਭੀ।
s.lookups.search_place.3 = {label} ਮੈਪ 'ਤੇ ਦਿਖਾ ਦਿੱਤਾ।
s.lookups.search_place.4 = {name} {where} ਵਿੱਚ ਹੈ। ਮੈਪ 'ਤੇ ਦਿਖਾਈਏ?
s.lookups.search_place.5 = {name} ਲੱਭ ਗਿਆ। ਮੈਪ 'ਤੇ ਦਿਖਾਈਏ?
s.lookups.when.1 = {day} ਤੋਂ
fn.nights = {n} ਰਾਤਾਂ
fn.adults = {n} ਵੱਡੇ
fn.children = {n} ਬੱਚੇ
fn.min = {n} ਮਿੰਟ
fn.hour = {n} ਘੰਟੇ
fn.trips = ਤੁਹਾਡੀਆਂ {n} ਟ੍ਰਿਪਾਂ ਨੇ:
fn.past_trips = ਤੁਹਾਡੀਆਂ {n} ਪੁਰਾਣੀਆਂ ਟ੍ਰਿਪਾਂ ਨੇ:
fn.more_tail = , ਹੋਰ ਵੀ ਨੇ।
fn.which_named = {name} ਦੀਆਂ {count} ਟ੍ਰਿਪਾਂ ਨੇ:
fn.which = {count} ਟ੍ਰਿਪਾਂ ਲੱਭੀਆਂ:
fn.replace = {old} ਦੀ ਥਾਂ {new}
fn.more_n = ਹੋਰ {n}
fn.done_past = {body} ਪਾ ਦਿੱਤਾ
fn.do_q = {body} ਪਾਈਏ
line.ack = ਇੱਕ ਮਿੰਟ।
line.stt_failed = ਸੌਰੀ, ਠੀਕ ਤਰ੍ਹਾਂ ਸੁਣਿਆ ਨਹੀਂ। ਇੱਕ ਵਾਰ ਫਿਰ ਦੱਸੋ।
line.backend_failed = ਸੌਰੀ, ਹਾਲੇ ਜਵਾਬ ਨਹੀਂ ਮਿਲ ਰਿਹਾ। ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ।
line.stt_limit = ਇਸ ਸੈਸ਼ਨ ਦੀ ਲਿਮਟ ਪੂਰੀ ਹੋ ਗਈ, ਇਸ ਲਈ ਮਾਈਕ ਬੰਦ ਹੋ ਰਿਹਾ। ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਦੁਬਾਰਾ ਸ਼ੁਰੂ ਕਰੋ।
"""

_WORDS = """
yes = ਹਾਂ ਹਾਂਜੀ ਆਹੋ ਜੀ ਠੀਕ ਸਹੀ ਚੰਗਾ ਚੱਲੇਗਾ ਬਿਲਕੁਲ ਪੱਕਾ ਓਕੇ ਕਨਫ਼ਰਮ ਕਨਫਰਮ ਦਿਖਾਓ ਦਿਖਾ haanji aaho challega
yes_fill = ਕਰੋ ਕਰ ਦਿਓ ਦਿਉ ਜੀ ਹੈ ਪਲੀਜ਼ kardo kardio
no = ਨਹੀਂ ਨਹੀ ਨਾ ਨਾਂਹ ਗਲਤ ਗ਼ਲਤ ਰੱਦ ਕੈਂਸਲ ਬੰਦ ਰਹਿਣ ਨੋ galat rehan
no_fill = ਕਰੋ ਲੋੜ ਧੰਨਵਾਦ ਥੈਂਕਸ ਟ੍ਰਿਪ ਜੀ ਪਲੀਜ਼ lor dhanvaad
cancel = ਕੈਂਸਲ ਰੱਦ ਬੰਦ ਰਹਿਣਦਿਓ cancel
cancel_first = ਕੈਂਸਲ ਰੱਦ cancel
thanks = ਧੰਨਵਾਦ ਸ਼ੁਕਰੀਆ ਥੈਂਕਸ ਸੁਪਰ ਵਧੀਆ ਚੰਗਾ ਓਕੇ ਬਾਈ ਭੈਣ ਸਰ ਬੱਸ ਏਨਾ ਹੋ ਗਿਆ dhanvaad vadhiya
thanks_only = ਧੰਨਵਾਦ ਸ਼ੁਕਰੀਆ ਥੈਂਕਸ dhanvaad
trip = ਟ੍ਰਿਪ ਸਫ਼ਰ ਸਫਰ ਘੁੰਮਣ ਪਲਾਨ ਇਟਿਨਰਰੀ ghumman
delete = ਡਿਲੀਟ ਹਟਾਓ ਹਟਾ ਮਿਟਾਓ delete
save = ਸੇਵ ਸੇਵਡ
ref = ਇਹ ਇਸ ਇਹਨੂੰ ਇਸਨੂੰ ਉਹ ਉਸ ਉਹਨੂੰ ਉਸਨੂੰ ohnu ehnu
block = ਹੋਟਲ ਖਾਣਾ ਟਿਕਟ ਮੈਪ ਥਾਂ ਬਜਟ ਬੱਸ ਟ੍ਰੇਨ ਟੈਕਸੀ ਆਟੋ ਬੀਚ ਜਹਾਜ਼ ਏਅਰਪੋਰਟ ਮੀਂਹ ਮੌਸਮ ਖੋਲ੍ਹੋ ਦਿਖਾਓ ਬੁੱਕ ਅੱਜ ਭਲਕੇ meenh
request = ਕਰੋ ਕਰੀਏ ਬਣਾਓ ਪਲਾਨ ਬੁੱਕ ਬੁਕਿੰਗ ਕਨਫ਼ਰਮ ਸ਼ੁਰੂ banao
start = ਸ਼ੁਰੂ ਸਟਾਰਟ ਉਸ ਇਸ ਤੋਂ ਕਰੋ ਕਰੀਏ ਪਲਾਨ ਚੰਗਾ ਪਲੀਜ਼ karie
origin_start = ਕਿੱਥੋਂ ਕਿਥੋਂ ਸ਼ੁਰੂਆਤ ਸਟਾਰਟ ਚੱਲਣਾ kithon
when = ਕਦੋਂ ਤਰੀਕ ਦਿਨ kadon
skip_filler = ਮੈਨੂੰ ਮੇਰਾ ਹਾਲੇ ਸ਼ਹਿਰ ਥਾਂ ਪਤਾ ਇਹ ਉਹ ਸਿਟੀ ਜਾਵਾਂ ਦੱਸਾਂ ਥੋੜ੍ਹਾ ਰਹਿਣ ਨਹੀਂ ਠੀਕ mainu haale
skip_phrases+ = ਪਤਾ ਨਹੀਂ; ਮੈਨੂੰ ਪਤਾ ਨਹੀਂ; ਯਾਦ ਨਹੀਂ; ਰਹਿਣ ਦਿਓ; ਹਾਲੇ ਨਹੀਂ; ਬਾਅਦ ਵਿੱਚ ਦੇਖਾਂਗੇ; ਸਕਿੱਪ; pata nahin ji; rehan dio
zero+ = ਕੋਈ ਨਹੀਂ; ਬੱਚੇ ਨਹੀਂ; ਨਹੀਂ ਹੈ; ਕੋਈ ਵੀ ਨਹੀਂ; bachche nahin ne
cancel_phrases+ = ਹਾਲੇ ਨਹੀਂ; ਬੁਕਿੰਗ ਰੱਦ; ਬੁਕਿੰਗ ਕੈਂਸਲ; ਬੰਦ ਕਰੋ; ਰਹਿਣ ਦਿਓ; booking cancel; rehan dio; band karo ji
decide_phrases+ = ਤੁਸੀਂ ਹੀ ਦੇਖ ਲਓ; ਤੁਸੀਂ ਦੱਸੋ; ਕੁਝ ਵੀ ਚੱਲੇਗਾ; ਕੋਈ ਵੀ ਚੱਲੇਗਾ; ਤੁਹਾਡੀ ਮਰਜ਼ੀ; tusi hi dekh lao; kujh vi challega
positive_phrases+ = ਕਰ ਦਿਓ; ਸ਼ੁਰੂ ਕਰੀਏ; ਚਲੋ ਚੱਲੀਏ; ਹਾਂ ਕਰੋ; kar dio; chalo challiye
do = ਕਰੋ ਕਰੀਏ ਪਾਓ ਬਣਾਓ ਚੱਲੀਏ banao challiye
change = ਬਦਲੋ ਬਦਲਣਾ ਬਦਲਾਅ badlo badalna
wait = ਹੋਰ ਰੁਕੋ ਠਹਿਰੋ ruko thehro
go_out = ਘੁੰਮਣ ਘੁੰਮਣਾ
go_out_weak = ਬਾਹਰ
wish = ਜਾਣਾ ਜਾਣ ਚੱਲੀਏ ਚੱਲਦੇ ਮਨ ਦਿਲ
go_filler = ਮੈਂ ਮੈਨੂੰ ਅਸੀਂ ਸਾਨੂੰ ਕਿਤੇ ਥੋੜ੍ਹਾ ਹੈ ਕਰ ਰਿਹਾ ਕਰਦਾ ਨੂੰ ਦਾ ਅੱਜ
go_question = ਕਿੱਥੇ ਕੀ ਕਦੋਂ ਕਿਹੜਾ ਕਿਵੇਂ ਦਿਖਾਓ ਖੋਲ੍ਹੋ ਜਗ੍ਹਾ ਥਾਂ
nb_trip = ਟ੍ਰਿਪ ਸਫ਼ਰ ਸਫਰ ਯਾਤਰਾ ਟੂਰ ਦੂਰ
nb_near = ਨੇੜੇ ਕੋਲ ਆਸਪਾਸ ਲਾਗੇ
nb_no = ਨਹੀਂ ਨਹੀ ਨਾ
nb_filler = ਹੀ
half = ਅੱਧਾ ਅੱਧੇ
full = ਪੂਰਾ ਸਾਰਾ
day = ਦਿਨ
day_filler = ਚਾਹੀਦਾ
city_filler = ਹਾਂ ਵਿੱਚ ਹੁਣ ਸ਼ਹਿਰ
other_intent = ਮੌਸਮ ਮੀਂਹ
filler = ਇਹ ਉਹ ਤੁਸੀਂ ਹਾਲੇ ਫਿਰ ਪਲੀਜ਼ ਕਿਰਪਾ ਵੇਰਵਾ ਸਾਰਾ ਸਾਰੇ ਨੂੰ tusi
ac = ਏਸੀ ਕਲਾਸ ਟਿਅਰ
age = ਉਮਰ
year = ਸਾਲ ਵਰ੍ਹੇ
airline_filler = ਏਅਰਲਾਈਨ ਏਅਰਲਾਈਨਜ਼ ਫ਼ਲਾਈਟ ਚਾਹੀਦੀ ਕੋਈ ਵੀ ਸਿਰਫ਼ chahidi
all = ਸਾਰੇ ਸਾਰਾ ਤਿੰਨੋਂ sare tinno
morning = ਸਵੇਰੇ ਸਵੇਰ ਤੜਕੇ savere tadke
afternoon = ਦੁਪਹਿਰੇ ਦੁਪਹਿਰ dupehre
evening = ਸ਼ਾਮੀਂ ਸ਼ਾਮ shamin
night = ਰਾਤੀਂ ਰਾਤ ਨਾਈਟ ratin
book = ਬੁੱਕ ਬੁਕਿੰਗ
cheap = ਬਜਟ ਚੀਪ ਸਸਤਾ ਸਸਤੀ ਘੱਟ
decide = ਮਰਜ਼ੀ ਕੁਝ ਦੇਖ
dont_know = ਪਤਾ
name = ਨਾਂ ਨਾਮ ਨੇਮ
airline = ਏਅਰਲਾਈਨ ਏਅਰਲਾਈਨਜ਼
class = ਕਲਾਸ ਕੋਚ ਸਲੀਪਰ ਟਿਅਰ
number = ਨੰਬਰ
passenger = ਮੁਸਾਫ਼ਰ ਮੁਸਾਫ਼ਰਾਂ ਪੈਸੰਜਰ ਸਵਾਰੀ ਸਵਾਰੀਆਂ swari
phone = ਫ਼ੋਨ ਫੋਨ ਮੋਬਾਈਲ
room = ਕਮਰਾ ਕਮਰੇ ਰੂਮ
tatkal = ਤਤਕਾਲ
time = ਟਾਈਮ ਵੇਲਾ ਸਮਾਂ vela
lead_link = ਦਾ ਦੀ ਦੇ
luxury = ਲਗਜ਼ਰੀ ਆਲੀਸ਼ਾਨ ਪ੍ਰੀਮੀਅਮ
name_extra = ਬਾਈ ਭੈਣ ਸਿਰਫ਼
name_filler = ਮੇਰਾ ਮੇਰੀ ਪਹਿਲਾ ਦੂਜਾ ਨਾਂ ਮੁਸਾਫ਼ਰ ਬੱਚਾ ਮੁੰਡਾ ਕੁੜੀ ਹੈ
not_ours = ਆਟੋ ਉਬਰ ਓਲਾ ਕੈਬ ਟੇਬਲ ਟੈਕਸੀ ਰੈਸਟੋਰੈਂਟ
double = ਡਬਲ
triple = ਟ੍ਰਿਪਲ
sleeper = ਸਲੀਪਰ
star = ਸਟਾਰ
first = ਫ਼ਸਟ ਪਹਿਲਾ ਇੱਕ pehla
second = ਸੈਕੰਡ ਦੂਜਾ ਦੋ dooja
third = ਥਰਡ ਤੀਜਾ ਤਿੰਨ teeja
three = ਤਿੰਨ ਥ੍ਰੀ tinn
four = ਚਾਰ ਫ਼ੋਰ
five = ਪੰਜ ਫ਼ਾਈਵ panj
flight = ਫ਼ਲਾਈਟ ਫਲਾਈਟ ਜਹਾਜ਼ jahaz
train = ਟ੍ਰੇਨ ਰੇਲ ਗੱਡੀ
hotel = ਹੋਟਲ ਰਹਿਣਾ
services = ਸਰਵਿਸ ਸੇਵਾ
travellers = ਮੁਸਾਫ਼ਰ ਨਾਂ ਉਮਰ ਬੰਦੇ bande
purpose+ = event: ਹੈਕਾਥਾਨ ਇਵੈਂਟ ਪ੍ਰੋਗਰਾਮ ਕਾਨਫ਼ਰੰਸ ਸੈਮੀਨਾਰ ਵਿਆਹ ਵਰਕਸ਼ਾਪ ਇੰਟਰਵਿਊ ਪੇਪਰ ਇਮਤਿਹਾਨ; business: ਕੰਮ ਬਿਜ਼ਨਸ ਕਾਰੋਬਾਰ ਮੀਟਿੰਗ ਦਫ਼ਤਰ ਕਲਾਇੰਟ; pilgrimage: ਗੁਰਦੁਆਰਾ ਮੰਦਰ ਦਰਸ਼ਨ ਯਾਤਰਾ ਮੱਥਾ; leisure: ਘੁੰਮਣ ਛੁੱਟੀਆਂ ਟੂਰ ਹਾਲੀਡੇ
labels+ = hackathon: ਹੈਕਾਥਾਨ; conference: ਕਾਨਫ਼ਰੰਸ; wedding: ਵਿਆਹ; workshop: ਵਰਕਸ਼ਾਪ; interview: ਇੰਟਰਵਿਊ; exam: ਪੇਪਰ ਇਮਤਿਹਾਨ; event: ਇਵੈਂਟ; work: ਕੰਮ; office: ਦਫ਼ਤਰ; meeting: ਮੀਟਿੰਗ; client: ਕਲਾਇੰਟ; business: ਬਿਜ਼ਨਸ ਕਾਰੋਬਾਰ; seminar: ਸੈਮੀਨਾਰ
purpose_skip+ = ਪਤਾ ਨਹੀਂ; ਕੁਝ ਨਹੀਂ; ਰਹਿਣ ਦਿਓ; ਬਾਅਦ ਵਿੱਚ; ਸਕਿੱਪ; ਨਹੀਂ
"""

_NUMBER_LIST = (
    "ਸਿਫ਼ਰ ਇੱਕ ਦੋ ਤਿੰਨ ਚਾਰ ਪੰਜ ਛੇ ਸੱਤ ਅੱਠ ਨੌਂ ਦਸ ਗਿਆਰਾਂ ਬਾਰਾਂ ਤੇਰਾਂ ਚੌਦਾਂ ਪੰਦਰਾਂ ਸੋਲਾਂ ਸਤਾਰਾਂ ਅਠਾਰਾਂ ਉੱਨੀ ਵੀਹ "
    "ਇੱਕੀ ਬਾਈ ਤੇਈ ਚੌਵੀ ਪੱਚੀ ਛੱਬੀ ਸਤਾਈ ਅਠਾਈ ਉਣੱਤੀ ਤੀਹ ਇਕੱਤੀ ਬੱਤੀ ਤੇਤੀ ਚੌਂਤੀ ਪੈਂਤੀ ਛੱਤੀ ਸੈਂਤੀ ਅਠੱਤੀ ਉਣਤਾਲੀ ਚਾਲੀ "
    "ਇਕਤਾਲੀ ਬਿਆਲੀ ਤਰਤਾਲੀ ਚੁਤਾਲੀ ਪੰਤਾਲੀ ਛਿਆਲੀ ਸੰਤਾਲੀ ਅਠਤਾਲੀ ਉਣੰਜਾ ਪੰਜਾਹ "
    "ਇਕਵੰਜਾ ਬਵੰਜਾ ਤਰਵੰਜਾ ਚੁਰੰਜਾ ਪਚਵੰਜਾ ਛਪੰਜਾ ਸਤਵੰਜਾ ਅਠਵੰਜਾ ਉਣਾਹਠ ਸੱਠ ਇਕਾਹਠ ਬਾਹਠ ਤਰੇਂਹਠ ਚੌਂਹਠ ਪੈਂਹਠ ਛਿਆਹਠ ਸਤਾਹਠ ਅਠਾਹਠ ਉਣੱਤਰ ਸੱਤਰ "
    "ਇਕਹੱਤਰ ਬਹੱਤਰ ਤਿਹੱਤਰ ਚੁਹੱਤਰ ਪੰਝੱਤਰ ਛਿਹੱਤਰ ਸਤੱਤਰ ਅਠੱਤਰ ਉਣਾਸੀ ਅੱਸੀ ਇਕਾਸੀ ਬਿਆਸੀ ਤਿਰਾਸੀ ਚੁਰਾਸੀ ਪਚਾਸੀ ਛਿਆਸੀ ਸਤਾਸੀ ਅਠਾਸੀ ਉਣਾਨਵੇਂ ਨੱਬੇ "
    "ਇਕਾਨਵੇਂ ਬਾਨਵੇਂ ਤਿਰਾਨਵੇਂ ਚੁਰਾਨਵੇਂ ਪਚਾਨਵੇਂ ਛਿਆਨਵੇਂ ਸਤਾਨਵੇਂ ਅਠਾਨਵੇਂ ਨੜਿੰਨਵੇਂ ਸੌ").split()
_NUMBERS = "\n".join(f"{n} = {w}" for n, w in enumerate(_NUMBER_LIST))


def _numbers() -> dict:
    out = numbers_table(_NUMBERS)
    out.update({"ਇਕ": 1, "tinn": 3, "panj": 5, "giaran": 11, "pandran": 15, "veeh": 20, "pachchi": 25, "panjah": 50})
    return out


globals().update(build(
    "pa", _TEXT, _WORDS, _numbers(), lang_name="Punjabi",
    months="ਜਨਵਰੀ, ਫ਼ਰਵਰੀ, ਮਾਰਚ, ਅਪ੍ਰੈਲ, ਮਈ, ਜੂਨ, ਜੁਲਾਈ, ਅਗਸਤ, ਸਤੰਬਰ, ਅਕਤੂਬਰ, ਨਵੰਬਰ, ਦਸੰਬਰ",
    month_words="""
2 = ਫਰਵਰੀ
4 = ਅਪਰੈਲ
12 = ਦਿਸੰਬਰ
""",
    days="""
0 = ਅੱਜ ajj
1 = ਭਲਕੇ ਕੱਲ੍ਹ ਕੱਲ bhalke
2 = ਪਰਸੋਂ
""",
    multipliers="""
1000 = ਹਜ਼ਾਰ ਹਜਾਰ
100000 = ਲੱਖ lakkh
10000000 = ਕਰੋੜ
""",
    airlines="IndiGo: ਇੰਡੀਗੋ; Air India: ਏਅਰ ਇੰਡੀਆ; SpiceJet: ਸਪਾਈਸਜੈੱਟ; Vistara: ਵਿਸਤਾਰਾ; Akasa Air: ਅਕਾਸਾ ਏਅਰ; "
             "Air India Express: ਏਅਰ ਇੰਡੀਆ ਐਕਸਪ੍ਰੈੱਸ; Alliance Air: ਅਲਾਇੰਸ ਏਅਰ",
))

ROUNDTRIP = [("yes", "ਹਾਂ ਜੀ, ਠੀਕ ਹੈ।", None), ("no", "ਨਹੀਂ ਜੀ।", None), ("cancel", "ਬੁਕਿੰਗ ਕੈਂਸਲ ਕਰੋ।", None),
             ("number", "ਪੰਜ ਬੰਦੇ।", 5), ("date", "ਪੱਚੀ ਦਸੰਬਰ।", (25, 12)),
             ("travel", "ਜੈਪੁਰ ਦੀ ਇੱਕ ਟ੍ਰਿਪ ਪਲਾਨ ਕਰੋ।", None)]
SPEAK = [("travel", "Plan a trip to Jaipur", "ਜੈਪੁਰ ਦੀ ਇੱਕ ਟ੍ਰਿਪ ਪਲਾਨ ਕਰੋ"),
         ("date", "25 December to 2 January", "ਪੱਚੀ ਦਸੰਬਰ ਤੋਂ ਦੋ ਜਨਵਰੀ"),
         ("people", "Two adults, no children", "ਦੋ ਵੱਡੇ, ਬੱਚੇ ਨਹੀਂ"),
         ("budget", "Budget fifty thousand", "ਬਜਟ ਪੰਜਾਹ ਹਜ਼ਾਰ"), ("yes", "Yes, fine", "ਹਾਂ ਜੀ, ਠੀਕ ਹੈ"),
         ("no", "No", "ਨਹੀਂ ਜੀ"), ("weather", "Will it rain tomorrow?", "ਭਲਕੇ ਮੀਂਹ ਪਵੇਗਾ"),
         ("nearby", "Is there a good restaurant nearby?", "ਨੇੜੇ ਕੋਈ ਵਧੀਆ ਰੈਸਟੋਰੈਂਟ ਹੈ"),
         ("map", "Show it on the map", "ਮੈਪ 'ਤੇ ਦਿਖਾਓ"), ("cancel", "Cancel the booking", "ਬੁਕਿੰਗ ਕੈਂਸਲ ਕਰੋ"),
         ("unclear", "I don't get this (should be asked again)", "ਮੈਨੂੰ ਇਹ ਸਮਝ ਨਹੀਂ ਆਇਆ")]
CHECKS = {
    "yes": ["ਹਾਂ", "ਹਾਂਜੀ", "ਠੀਕ", "ਹਾਂ ਜੀ", "ਆਹੋ", "challega", "ਬਿਲਕੁਲ"],
    "no": ["ਨਹੀਂ", "ਨਾ", "ਨਹੀਂ ਜੀ", "ਗਲਤ", "galat"],
    "cancel": ["ਕੈਂਸਲ", "ਰੱਦ", "ਬੁਕਿੰਗ ਕੈਂਸਲ ਕਰੋ"],
    "unknown": ["ਕੀ ਕਹਿੰਦੇ ਓ", "ਮੀਂਹ ਪਵੇਗਾ", "blah blah"],
    "numbers": [("ਪੰਜ", 5), ("ਦਸ", 10), ("ਪੱਚੀ", 25), ("ਤਿੰਨ", 3), ("ਸੌ", 100)],
    "budget": [("50 ਹਜ਼ਾਰ", 50000), ("2 ਲੱਖ", 200000), ("ਪੰਜਾਹ ਹਜ਼ਾਰ", 50000)],
    "months": [("ਦਸੰਬਰ", 12), ("ਜਨਵਰੀ", 1), ("ਮਾਰਚ", 3)],
    "days": [("ਅੱਜ", 0), ("ਭਲਕੇ", 1), ("ਪਰਸੋਂ", 2)],
    "zero": "ਕੋਈ ਨਹੀਂ", "not_city": "ਪਤਾ ਨਹੀਂ",
}
