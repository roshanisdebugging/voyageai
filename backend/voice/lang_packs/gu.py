"""Language pack: Gujarati (gu-IN). Colloquial spoken Gujarati, short polite sentences, no gendered first person.
NOT reviewed by a native speaker (docs/lang_review/gu.md). A beta language (voice/languages.beta_enabled).
Structure: voice/lang_packs/_build.py."""
from voice.lang_packs._build import build, numbers_table

_TEXT = """
or = કે
and = અને
dw.0 = આજે
dw.1 = કાલે
dw.2 = પરમ દિવસે
ok = સારું.
decline = હું ફક્ત તમારી ટ્રિપ માટે મદદ કરી શકું.
note = વિગતો બદલાઈ શકે છે.
no_facts = અત્યારે ભરોસાપાત્ર માહિતી મળી નથી.
already = તમારી રિક્વેસ્ટ {no} પહેલેથી સેવ છે.
bk.cancelled = સારું.
bk.done = આ હમણાં ફક્ત ટેસ્ટ છે. કશું મોકલ્યું નથી.
saved = તમારી રિક્વેસ્ટ સેવ થઈ ગઈ: {no}. આ હમણાં ટેસ્ટ છે, પાર્ટનરને મોકલી નથી.
sending = તમારી રિક્વેસ્ટ સેવ થઈ ગઈ: {no}. પાર્ટનરને મોકલી રહ્યા છીએ.
send_failed = તમારી રિક્વેસ્ટ સેવ થઈ ({no}), પણ પાર્ટનરને મોકલી શકાઈ નથી. ફરી પ્રયત્ન કરીશું.
sent = તમારી રિક્વેસ્ટ સેવ થઈ: {no}. પાર્ટનરને મોકલી દીધી, {hours} કલાકમાં એ લોકો કોલ કરશે.
answer_failed = અત્યારે જવાબ મળ્યો નથી, થોડી વાર પછી પૂછો.
trip_cancelled = સારું, ટ્રિપ નથી બનાવતા. કશું સેવ થયું નથી.
confirmed = તમારી ટ્રિપ બનાવી રહ્યા છીએ.
date_again = સારું, કઈ તારીખથી કઈ તારીખ સુધી?
days_length = , {n} દિવસ
delete = ટ્રિપ ડિલીટ કરવા, જોઈને ડિલીટ બટન તમે જ દબાવો.
edit_unsupported = હાલની ટ્રિપ અવાજથી હજી બદલી શકાતી નથી. ટ્રિપ સ્ક્રીન પર સ્વેપ અથવા ઓપ્ટિમાઇઝ ડે વાપરો, મેપ પરથી જગ્યા ઉમેરો, નહીં તો નવી ટ્રિપ પ્લાન કરીએ.
fallback = સોરી, સમજાયું નહીં. ફરી કહો.
nothing_changed = સારું, કશું બદલ્યું નથી.
nothing_confirm = અત્યારે કન્ફર્મ કરવા જેવું કશું નથી.
origin_skipped = સારું, નીકળવાનું શહેર લીધા વગર કરું છું.
plan_accepted = સારું, ચેક કરેલા પ્લાનથી શરૂ કરીએ.
plan_offer = {name} માટે ચેક કરેલો એક પ્લાન છે. એનાથી શરૂ કરું?
ready = બધી વિગતો રિવ્યૂ પેજ પર છે. જોઈને પ્રોસીડ દબાવો, અથવા હા કહો.
replaced = જૂનો ટ્રિપ ડ્રાફ્ટ કાઢી નાખ્યો.
try_later = અત્યારે કહી શકાતું નથી, થોડી વાર પછી પ્રયત્ન કરો.
unclear = સમજાયું નહીં, ફરી કહો.
err.services_empty = ફ્લાઇટ, ટ્રેન, હોટેલ: ઓછામાં ઓછું એક પસંદ કરો.
err.choice_invalid = સમજાયું નહીં.
err.name_invalid = નામમાં ફક્ત અક્ષરો હોવા જોઈએ, 2 થી 60.
err.name_script = નામ ગુજરાતી, અંગ્રેજી કે હિન્દીમાં લખો.
err.airline_invalid = એરલાઇનનું નામ ફક્ત અક્ષરોમાં કહો.
err.airline_script = એરલાઇનનું નામ ગુજરાતી, અંગ્રેજી કે હિન્દીમાં લખો.
err.airline_name_needed = કઈ એરલાઇન?
err.age_mismatch = ટ્રિપના મોટા અને બાળકોની સંખ્યા સાથે ન મળતી ઉંમરો તપાસીને કન્ફર્મ કરો.
err.age_invalid = ઉંમર 0 થી 110 વચ્ચેની પૂરી સંખ્યામાં કહો.
err.rooms_invalid = રૂમ 1 થી 9 હોઈ શકે.
err.phone_invalid = એ નંબર બરાબર નથી. 6, 7, 8 કે 9 થી શરૂ થતો 10 આંકડાનો મોબાઇલ નંબર કહો.
err.decide_not_allowed = આ તમારે જ કહેવું પડશે.
err.stale = આ પ્રશ્ન બદલાઈ ગયો છે.
err.trip_past = આ ટ્રિપ પૂરી થઈ ગઈ છે.
err.save_failed = રિક્વેસ્ટ સેવ ન થઈ. થોડી વાર પછી ફરી પ્રયત્ન કરો.
err.no_travellers = આ ટ્રિપમાં કોઈ મુસાફર નથી.
ask.services = ફ્લાઇટ, ટ્રેન, હોટેલ: શું જોઈએ? એક કે વધારે કહો.
ask.flight_time = ફ્લાઇટ કયા સમયે? સવારે, બપોરે, સાંજે, રાત્રે?
ask.flight_airline = કોઈ ખાસ એરલાઇન જોઈએ, કે સૌથી સસ્તી ચાલશે?
ask.train_class = ટ્રેનમાં કયો ક્લાસ? સ્લીપર, 3AC, 2AC, કે 1AC?
ask.train_time = ટ્રેન કયા સમયે? સવારે, બપોરે, સાંજે, રાત્રે?
ask.train_tatkal = તત્કાલ ચાલશે?
ask.hotel_type = કેવી હોટેલ? બજેટ, 3-સ્ટાર, કે 4-સ્ટાર અને ઉપર?
ask.hotel_rooms = કેટલા રૂમ? 1 થી 9.
ask.name_adult = મુસાફર {n} નું નામ શું છે?
ask.name_child = બાળક {n} નું નામ શું છે?
ask.travellers_intro = હવે મુસાફરોનાં નામ અને ઉંમર કહો.
ask.age = {name} ની ઉંમર કેટલી?
ask.age_child_check = {name} ની ઉંમર {age} છે? આ બાળકની સીટ છે. બરાબર?
ask.age_adult_check = {name} ની ઉંમર {age} છે? આ મોટાની સીટ છે. બરાબર?
ask.phone = 10 આંકડાનો મોબાઇલ નંબર કહો.
ask.phone_ok = નંબર: {digits}. બરાબર?
ask.review = બરાબર છે?
ask.review_screen = વિગતો જુઓ.
ask.change = શું બદલવું છે? ફ્લાઇટ, ટ્રેન, હોટેલ, મુસાફરો, કે ફોન?
sp.morning = સવારે
sp.afternoon = બપોરે
sp.evening = સાંજે
sp.night = રાત્રે
sp.any = ગમે ત્યારે
sp.SL = સ્લીપર
sp.3A = 3AC
sp.2A = 2AC
sp.1A = 1AC
sp.budget = બજેટ
sp.3star = 3-સ્ટાર
sp.4plus = 4-સ્ટાર કે ઉપર
sp.cheapest = સૌથી સસ્તી
sp.tatkal_yes = તત્કાલ ચાલશે
sp.tatkal_no = તત્કાલ નહીં
sp.room = રૂમ
sp.rooms = રૂમ
sp.traveller = મુસાફર
sp.travellers = મુસાફરો
sp.consent = વિગતો અમારા બુકિંગ પાર્ટનરને જશે.
bv.age_guess = ઉંમર {age}?
bv.airline_ask = {name} એરલાઇન?
bv.decide_offer = 'તમે જ નક્કી કરો' એમ ગણું?
bv.name_unclear = નામ સમજાયું નહીં. ફરી કહો, નહીં તો સ્ક્રીન પર ટાઇપ કરો.
bv.no_trip = પહેલાં એક ટ્રિપ ખોલો.
bv.resumed = બુકિંગ આગળ ચલાવું છું:
bv.say_name = સાચું નામ કહો.
bv.screen_hint = સ્ક્રીન પરનું બટન પણ દબાવી શકો.
bv.type_hint = સ્ક્રીન પર ટાઇપ પણ કરી શકો.
bv.type_only = સ્ક્રીન પર ટાઇપ કરો.
bv.unclear = સમજાયું નહીં.
d.area_give_up = {name} પણ ન મળ્યું, એટલે એરિયા વગર કરું છું.
d.area_retry = {city} પાસે {name} ન મળ્યું. એરિયા ફરી કહો, કે સ્કિપ કહો?
d.near_area = , {area} પાસે
d.origin_check = {name} થી નીકળો છો?
d.origin_give_up = {name} પણ ન મળ્યું, એટલે નીકળવાનું શહેર લીધા વગર કરું છું.
d.origin_retry = {name} ન મળ્યું. ફરી કહો, કે સ્કિપ કહો?
d.origin_same = {name} થી {name} જ જવું છે?
d.origin_suggest = તમે અત્યારે {city} માં છો. {city} થી {destination} જવું છે?
d.own_purpose = તમારા {text} માટે
d.readback = {start} થી {end}, {nights}{why}. બરાબર?
d.readback_from = {frm} થી {to}, {start} થી {end}, {nights}, {who}{why}. બરાબર?
d.summary = {dest}{origin}, {start} થી {end}, {who}, બજેટ ₹{budget:,}. કન્ફર્મ કરશો તો રિવ્યૂ પેજની વિગતો સેવ થશે. અવાજથી ટ્રિપ પાછી લઈ શકાશે નહીં.
pb.place_not_found = {name} ભારતમાં ન મળ્યું. કઈ જગ્યા?
pb.date_unclear = તારીખ સમજાઈ નહીં.
pb.days_range = ટ્રિપ 1 થી 30 દિવસની હોઈ શકે.
pb.past_date = એ તારીખ જતી રહી. આવનારી તારીખ કહો.
pb.too_far_ahead = ટ્રિપ વધુમાં વધુ એક વર્ષ પહેલાં પ્લાન કરી શકાય.
pb.end_before_start = છેલ્લી તારીખ શરૂઆતની તારીખ પહેલાંની છે.
pb.too_long = ટ્રિપ વધુમાં વધુ 30 દિવસની.
pb.start_first = પહેલાં શરૂઆતની તારીખ કહો.
pb.adults_min = ઓછામાં ઓછી એક મોટી વ્યક્તિ જોઈએ.
pb.children_unclear = બાળકોની સંખ્યા સમજાઈ નહીં.
pb.too_many = એક ટ્રિપમાં વધુમાં વધુ {n} મુસાફરો.
pb.budget_unclear = બજેટ સમજાયું નહીં.
pb.budget_min = બજેટ ઓછામાં ઓછું ₹{n:,} જોઈએ.
pb.budget_max = આ ટ્રિપ માટે બજેટ વધુમાં વધુ ₹{n:,} હોઈ શકે.
pw.leisure = ફરવા માટે
pw.business = કામ માટે
pw.event = એક કાર્યક્રમ માટે
pw.pilgrimage = દર્શન માટે
pw.other = તમે કહ્યું એ કામ માટે
q.destination = ક્યાં જવું છે?
q.start_date = કઈ તારીખથી કઈ તારીખ સુધી?
q.end_date = કઈ તારીખ સુધી?
q.adults = કેટલા મોટા લોકો?
q.children = બાળકો સાથે છે?
q.budget_inr = કુલ બજેટ કેટલું?
q.origin_city = કયા શહેરથી નીકળશો?
q.purpose = ટ્રિપ શેના માટે? ફરવા, કામ, હેકેથોન જેવો કાર્યક્રમ, દર્શન, કે બીજું કંઈ?
q.base_area = મોટા ભાગે કયા એરિયામાં રહેશો? જેમ કે ઇલેક્ટ્રોનિક સિટી.
q.day_part = આખો દિવસ કે અડધો દિવસ?
pg.home = હોમ ખોલ્યું.
pg.my_trips = તમારી ટ્રિપ્સ ખોલી.
pg.trip = તમારી ટ્રિપ ખોલી.
pg.itinerary = ઇટિનરરી ખોલી.
pg.itinerary_day = દિવસ {n} ખોલ્યો.
pg.map = મેપ ખોલ્યો.
pg.food = ખાવાની જગ્યાઓ ખોલી.
pg.rides = રાઇડ્સ ખોલી.
pg.expenses = ખર્ચા ખોલ્યા.
pg.explore = એક્સપ્લોર ખોલ્યું.
pg.guide = ટૂર ગાઇડ ખોલ્યો.
pg.saved_places = સેવ કરેલી જગ્યાઓ ખોલી.
pg.more = વધુ ઓપ્શન ખોલ્યા.
pg.plan_trip = નવી ટ્રિપ ખોલી.
pg.no_trip = કોઈ ટ્રિપ ખુલ્લી નથી, તમારી ટ્રિપ્સ ખોલું છું.
pg.which = કયું પેજ ખોલું?
empty = કશું સંભળાયું નહીં. ફરી કહો.
act.ask_which = કયું: {names}?
act.day_tag = {title} (દિવસ {n})
cat.food = ખાવાનું
cat.transport = મુસાફરી
cat.stay = રહેવાનું
cat.shopping = શોપિંગ
cat.tickets = ટિકિટ
cat.other = બીજું
t.no_trip = કઈ ટ્રિપમાં?
t.trip_changed = હવે બીજી ટ્રિપ ખુલ્લી છે, એટલે કશું બદલ્યું નથી. ફરી કહો.
t.no_itinerary = આ ટ્રિપની ઇટિનરરી હજી તૈયાર નથી.
t.which_activity = કઈ એક્ટિવિટી? ઇટિનરરીમાં એ નામ ન દેખાયું.
t.no_activity_named = કઈ એક્ટિવિટી?
t.no_place = કઈ જગ્યા? પહેલાં શોધો કે ખોલો, પછી સેવ કહો.
t.not_saved = એ જગ્યા સેવ નથી.
t.bad_amount = કેટલા રૂપિયા થયા?
t.regen_ask = આખી ઇટિનરરી ફરી બનાવું? થોડો સમય લાગશે.
t.regen_busy = ઇટિનરરી બની રહી છે, થોડી રાહ જુઓ.
t.regen_done = ઇટિનરરી ફરી બનાવી રહ્યા છીએ. તૈયાર થાય એટલે કહીશું.
t.rate_limited = અત્યારે ઘણી રિક્વેસ્ટ આવે છે, થોડી વાર પછી પ્રયત્ન કરો.
t.failed = એ ન થયું, ફરી પ્રયત્ન કરો.
t.gone = એ ટ્રિપ હવે નથી; કશું બદલ્યું નથી.
lk.day_on = {day} {mon} એ
lk.maps_unavailable = મેપ સર્ચ અત્યારે ઉપલબ્ધ નથી.
lk.nearby_found = {where} આ {Plural} મળ્યાં: {names}. મેપ પર બતાવું છું.
lk.nearby_none = {where} કોઈ {plural} ન મળ્યાં.
lk.no_location = તમારું લોકેશન ન મળ્યું. લોકેશન ચાલુ કરો.
lk.no_such_trip = એવી ટ્રિપ ન દેખાઈ.
lk.rain_chance = વરસાદની શક્યતા {p}%
lk.route_none_straight = {unavailable} સીધું અંતર {straight}.
lk.route_unavailable = રૂટ અત્યારે મળતો નથી.
lk.temp_high = વધુમાં વધુ તાપમાન {t}°C
lk.travel_reply = {name} તમારા લોકેશનથી {dist}, {words} {dur} લાગશે.
lk.weather_reply = {when} {name} માં {parts}.
lk.where_here = તમારી આસપાસ
lk.where_near = {spoken} પાસે
lk.which_month = {mo} મહિનાવાળી
mode.drive = ગાડીમાં
mode.two_wheeler = બાઇક પર
mode.walk = ચાલીને
wj.rain_yes = હા, વરસાદ પડી શકે.
wj.rain_maybe = કદાચ વરસાદ પડે.
wj.rain_no = ના, વરસાદની શક્યતા ઓછી છે.
wj.go_fine = હા, હવામાન સરસ છે.
wj.go_rain = વરસાદની શક્યતા વધારે છે.
wj.go_hot = બહુ ગરમી હશે.
wj.go_cold = સારી એવી ઠંડી હશે.
wj.go_okay = હવામાન ઠીકઠાક છે.
one_stop = એક જગ્યા
sm.no_trip = પહેલાં એક ટ્રિપ ખોલો.
sm.no_itinerary = ઇટિનરરી હજી તૈયાર નથી.
sm.not_found = એ ટ્રિપ ન દેખાઈ.
sm.need_day = કયો દિવસ? દિવસનો નંબર કહો, કે આજે, કાલે કહો.
sm.outside_trip = ટ્રિપ {start} થી {end} સુધી છે. કયો દિવસ?
sm.past_day = એ દિવસ જતો રહ્યો.
sm.too_far = એટલા આગળની હવામાન આગાહી હજી નથી.
sm.forecast_unavailable = અત્યારે હવામાન મળતું નથી.
sm.no_bad_weather_day = {when} હવામાન સરસ છે, પ્લાન બદલવાની જરૂર નથી.
sm.no_bad_weather_trip = તમારી ટ્રિપ માટે હવામાન સરસ છે, પ્લાન બદલવાની જરૂર નથી.
sm.no_indoor_needed = હવામાન ખરાબ છે, પણ પ્લાનમાં કશું બદલવાની જરૂર નથી.
sm.rate_limited = થોડી વાર પછી પ્રયત્ન કરો.
sm.failed = અત્યારે પ્લાન બદલી શકાયો નહીં, થોડી વાર પછી પ્રયત્ન કરો.
sm.need_budget = પહેલાં બજેટ કહો. કેટલું?
sm.budget_low = બજેટ ઓછામાં ઓછું {min} રૂપિયા જોઈએ. કેટલું?
sm.budget_high = બજેટ વધુમાં વધુ {max} રૂપિયા. કેટલું?
sm.within_budget = તમારો પ્લાન પહેલેથી બજેટમાં છે.
sm.no_savings = આનાથી સસ્તો ઓપ્શન ન મળ્યો.
sm.no_activities = એ દિવસે કોઈ એક્ટિવિટી નથી.
sm.stale = પ્લાન વચ્ચે બદલાઈ ગયો, એટલે કશું બદલ્યું નથી.
sm.weather_q = {when} {cond} ની આગાહી છે. {what}?
sm.budget_q = {saving} બચાવવા {what}?
sm.day_q_MINIMIZE_TRAVEL_TIME = મુસાફરીનો સમય ઘટાડવા દિવસ {n} ફરી ગોઠવું?
sm.day_q_RELAXED = દિવસ {n} થોડો હળવો કરું?
sm.day_q_MORE_SIGHTS = વધુ જગ્યાઓ જોવા દિવસ {n} બદલું?
sm.applied = થઈ ગયું. {what}
sm.day_applied = દિવસ {n} હવે આમ છે: {titles}.
sm.cancelled = સારું, કશું બદલતા નથી.
sm.budget_ask_amount = બજેટ કેટલું રાખું?
sm.budget_same = બજેટ પહેલેથી {amount} છે.
sm.budget_change_q = ટ્રિપનું બજેટ {old} થી {new} કરું?
sm.budget_set_q = ટ્રિપનું બજેટ {new} રાખું?
sd.q_arrival = તમે કેટલા વાગે પહોંચશો?
sd.q_arrival_station = તમે સ્ટેશન કેટલા વાગે પહોંચશો?
sd.q_event_time = {event} કેટલા વાગે છે?
sd.q_place = {what} ક્યાં છે? જગ્યાનું નામ કહો.
sd.q_start = તમે ક્યાંથી શરૂ કરશો?
sd.no_today = આ ટ્રિપમાં આજનો કોઈ પ્લાન નથી.
sd.keep = રાખીશું: {items}.
sd.move = સમય બદલીશું: {items}.
sd.skip = છોડીશું: {items}.
sd.leave = {event} માટે {time} સુધીમાં નીકળી જાવ.
sd.conditional = આ પ્લાન {event} {time} વાગે હોય તો જ ચાલશે.
sd.plan_time = {event} નો સમય તમારા પ્લાનમાંથી લીધો છે, ખાતરી કરી લો.
sd.walk = મેં માન્યું છે કે એક વારમાં {m} મીટરથી વધુ ચાલવું નહીં.
sd.vehicle = {places} જવા ઓટો કે કેબ લો.
sd.start_from = માન્યું છે કે તમે {place} થી નીકળશો.
sd.arrival_calc = મોડું ગણીને પહોંચવાનો સમય {time} માન્યો છે.
sd.unsure = રસ્તાના સમય અંદાજ છે; પગથિયાં કે ભીડની માહિતી નથી.
sd.unknown_hours = {items} ક્યારે ખુલ્લું હોય તે ખબર નથી.
sd.untouched = {items} જેમ છે તેમ રહેશે.
sd.hotel_after = {event} પહેલાં હોટેલ નહીં થાય, એટલે હોટેલ પછી.
sd.hotel_dropped = આજના પ્લાનમાં હોટેલ ચેક-ઇન બેસતું નથી.
sd.tight = સમય ઓછો છે: સીધા {event} જાવ, {time} વાગે પહોંચશો.
sd.missed = {event} શરૂ થાય ત્યાં સુધી નહીં પહોંચાય: સીધા જાવ તો {time} વાગે પહોંચશો.
sd.cant = {event} સુધીનો રસ્તો ન મળ્યો, પ્લાન ન બન્યો.
sd.apply_q = લાગુ કરું?
sd.leave_short = {event} {at} માનીને {time} સુધીમાં નીકળો; સમય અંદાજ છે.
sd.unsure_short = સમય અંદાજ છે.
sd.applied = થઈ ગયું, આજનો પ્લાન બદલી દીધો.
sd.no_change = ઇટિનરરીમાં કંઈ બદલવાની જરૂર નથી.
sm.budget_set_done = થઈ ગયું. બજેટ હવે {new}.
sm.budget_cut_q = {budget} ના બજેટમાં લાવવા {what}? {saving} બચશે, કુલ {total} થશે.
sm.budget_up_q = {budget} નું બજેટ વાપરવા {what}? {extra} વધુ લાગશે, કુલ {total} થશે.
sm.budget_no_upgrade_save_q = બંધબેસતો કોઈ ફેરફાર ન મળ્યો. ટ્રિપનું બજેટ {new} કરું?
sm.budget_shortfall = તો પણ પ્લાન {short} વધુ રહેશે.
sm.budget_refit_hint = પ્લાન અત્યારે {planned} નો છે. બજેટ પ્રમાણે બદલવા 'બજેટમાં ફિટ કરો' કહો.
s.actions.add_expense.1 = {trip_label} ટ્રિપમાં {word} ખાતે {title} માટે ₹{amount:,} ઉમેરું?
s.actions.add_expense.2 = {word} ખાતે {title} માટે ₹{amount:,} ઉમેરું?
s.actions.mark_activity_done.1 = {trip_label} ટ્રિપમાં
s.actions.mark_activity_done.2 = {where} {act_title} પૂરું થયું એમ નિશાન કર્યું.
s.actions.mark_activity_done.3 = {where} {act_title} પરથી પૂરું થયાનું નિશાન કાઢ્યું.
s.actions.regenerate_itinerary.1 = {trip_label} ટ્રિપની આખી ઇટિનરરી ફરી બનાવું? થોડો સમય લાગશે.
s.actions.run_add_expense.1 = {word} ખાતે ₹{amount:,} ઉમેર્યા.
s.actions.save_place.1 = {name} પહેલેથી સેવ છે.
s.actions.save_place.2 = {name} સેવ કર્યું.
s.actions.swap_activity.1 = {act_title} ને બદલે થોડા ઓપ્શન બતાવું છું. ગમે તે પસંદ કરો.
s.actions.unsave_place.1 = કયું: {names}?
s.actions.unsave_place.2 = {name} સેવ લિસ્ટમાંથી કાઢ્યું.
s.agent.run_agent.1 = {name} મેપ પર બતાવ્યું.
s.booking_flow.person_label.1 = બાળક {n}
s.booking_flow.person_label.2 = મુસાફર {n}
s.booking_flow.spoken_review.1 = સૌથી સસ્તી ફ્લાઇટ
s.draft.question_for.1 = કઈ તારીખથી જવું છે?
s.agent.nearby_choice.1 = ટ્રિપ પર જવું છે કે આસપાસ ફરવું છે?
s.agent.nearby_city.1 = તમે કયા શહેરમાં છો?
s.lookups.choice_reply.1 = તમે {joined} કહો છો?
s.lookups.days.1 = {n} દિવસ
s.lookups.get_travel_time.1 = કઈ જગ્યાનું અંતર?
s.lookups.get_travel_time.2 = એ જગ્યા ન મળી.
s.lookups.get_travel_time.3 = તમે {name} પર જ છો.
s.lookups.get_travel_time.4 = તમે {name} થી દૂર છો, સીધું અંતર {km} કિ.મી.
s.lookups.get_travel_time.5 = ત્યાં જવાનો રૂટ ન મળ્યો. સીધું અંતર {straight}.
s.lookups.get_weather.1 = કયા દિવસનું હવામાન?
s.lookups.get_weather.2 = એટલા આગળની હવામાન આગાહી હજી નથી.
s.lookups.get_weather.3 = એ જગ્યા ન મળી.
s.lookups.get_weather.4 = કઈ જગ્યાનું હવામાન કહું?
s.lookups.get_weather.5 = અત્યારે હવામાન મળતું નથી.
s.lookups.get_weather.6 = અત્યારે હવામાન મળતું નથી.
s.lookups.list_my_trips.1 = તમારી કોઈ જૂની ટ્રિપ નથી.
s.lookups.list_my_trips.2 = અત્યારે તમારી કોઈ ટ્રિપ નથી. નવી પ્લાન કરું?
s.lookups.open_trip.1 = અત્યારે તમારી કોઈ ટ્રિપ નથી.
s.lookups.open_trip.2 = {short_name} ટ્રિપ ખોલી.
s.lookups.rough_distance.1 = આશરે {m} મીટર
s.lookups.rough_distance.2 = આશરે {txt} કિલોમીટર
s.lookups.search_nearby.1 = શું શોધું? રેસ્ટોરન્ટ, કેફે, કે હોટેલ?
s.lookups.search_nearby.2 = શેની પાસે જોઉં?
s.lookups.search_place.1 = કઈ જગ્યા?
s.lookups.search_place.2 = એ જગ્યા ન મળી.
s.lookups.search_place.3 = {label} મેપ પર બતાવ્યું.
s.lookups.search_place.4 = {name} {where} માં છે. મેપ પર બતાવું?
s.lookups.search_place.5 = {name} મળ્યું. મેપ પર બતાવું?
s.lookups.when.1 = {day} થી
fn.nights = {n} રાત
fn.adults = {n} મોટા
fn.children = {n} બાળકો
fn.min = {n} મિનિટ
fn.hour = {n} કલાક
fn.trips = તમારી {n} ટ્રિપ છે:
fn.past_trips = તમારી {n} જૂની ટ્રિપ છે:
fn.more_tail = , હજી બીજી છે.
fn.which_named = {name} ની {count} ટ્રિપ છે:
fn.which = {count} ટ્રિપ મળી:
fn.replace = {old} ને બદલે {new}
fn.more_n = બીજાં {n}
fn.done_past = {body} મૂક્યું
fn.do_q = {body} મૂકું
line.ack = એક મિનિટ.
line.stt_failed = સોરી, બરાબર સંભળાયું નહીં. એક વાર ફરી કહો.
line.backend_failed = સોરી, અત્યારે જવાબ મળતો નથી. થોડી વાર પછી ફરી પ્રયત્ન કરો.
line.stt_limit = આ સેશનની લિમિટ પૂરી થઈ, એટલે માઇક બંધ થાય છે. થોડી વાર પછી ફરી શરૂ કરો.
"""

_WORDS = """
yes = હા હાં હાજી જી બરાબર સારું ઠીક ઓકે ભલે ચાલશે ચોક્કસ પાક્કું કન્ફર્મ બતાવો બતાવ haa haji barabar saaru chalshe chokkas pakku batavo
yes_fill = કરો કરી દો દો નાખો આપો છે પ્લીઝ ને karo karidyo aapo please
no = ના નાં નહીં નહિ નથી નો ખોટું ભૂલ રદ કેન્સલ બંધ રહેવા nahi nathi khotu bhul bandh rehva
no_fill = કરશો નહીં કરતા જરૂર આભાર થેન્ક્સ ટ્રિપ પ્લીઝ karsho jarur aabhar
cancel = રદ કેન્સલ કેન્સેલ બંધ રહેવાદો cancel rad rehvado
cancel_first = રદ કેન્સલ કેન્સેલ cancel
thanks = આભાર થેન્ક્સ સુપર સરસ મસ્ત સારું ઓકે ભાઈ બેન સર એટલું જ થઈ ગયું aabhar saras mast
thanks_only = આભાર થેન્ક્સ સુપર aabhar
trip = ટ્રિપ પ્રવાસ મુસાફરી પ્લાન ઇટિનરરી pravas musafari
delete = ડિલીટ કાઢો કાઢી ભૂંસો delete kadho kadhi
save = સેવ સેવ્ડ
ref = આ આને આના તે એ એને એના aane ene
block = હોટેલ જમવાનું ટિકિટ મેપ જગ્યા બજેટ બસ ટ્રેન ટેક્સી ઓટો બીચ વિમાન એરપોર્ટ વરસાદ હવામાન ખોલો બતાવો બુક આજે કાલે jamvanu varsad
request = કરો કરીએ બનાવો પ્લાન બુક બુકિંગ કન્ફર્મ શરૂ banavo
start = શરૂ સ્ટાર્ટ એનાથી આનાથી કરો કરીએ પ્લાન સારું પ્લીઝ sharu karie
origin_start = ક્યાંથી ક્યાં થી શરૂઆત સ્ટાર્ટ નીકળવાનું kyanthi kyan
when = ક્યારે તારીખ દિવસ kyare tarikh divas
skip_filler = હું મારું મને અત્યારે શહેર જગ્યા ખબર એ આ સિટી જાઉં કહું થોડું રહેવા નથી સારું maru mane atyare khabar
skip_phrases+ = ખબર નથી; મને ખબર નથી; યાદ નથી; રહેવા દો; અત્યારે નહીં; પછી જોઈશું; સ્કિપ; khabar nathi; rehva do
zero+ = કોઈ નથી; કોઈ નહીં; બાળકો નથી; નથી; ના; koi nathi; balko nathi
cancel_phrases+ = અત્યારે નહીં; બુકિંગ રદ; બુકિંગ કેન્સલ; બંધ કરો; રહેવા દો; booking cancel; rehva do; bandh karo
decide_phrases+ = તમે જ નક્કી કરો; તમે જ જુઓ; કંઈ પણ ચાલશે; ગમે તે ચાલશે; તમારી મરજી; tame j nakki karo; game te chalshe
positive_phrases+ = કરી દો; શરૂ કરીએ; જઈએ; હા કરો; kari do; jaiye
do = કરો કરીએ નાખો બનાવો જઈએ karo banavo jaiye
change = બદલો બદલવું ફેરફાર badlo badalvu
wait = બીજું ઊભા થોભો bijun thobho
go_out = ફરવા ફરવું ફરવાનું
go_out_weak = બહાર
wish = જવું જવા જઈએ જવાની મન ઇચ્છા
go_filler = હું મને મારે અમે અમને ક્યાંક થોડું છે થાય થયું ની નું નો ચાલો આજે
go_question = ક્યાં કેમ ક્યારે કયું શું કેવી બતાવો બતાવ ખોલો જગ્યા
nb_trip = ટ્રિપ પ્રવાસ મુસાફરી ટૂર દૂર
nb_near = આસપાસ નજીક નજીકમાં પાસે પાસેમાં
nb_no = ના નહીં નહિ નથી
nb_filler = પર જ તો
half = અડધો અડધા
full = આખો આખા પૂરો
day = દિવસ
day_filler = માટે જ જોઈએ
city_filler = છું માં અત્યારે શહેર
other_intent = હવામાન વરસાદ
filler = આ એ તે તમે અત્યારે પછી પ્લીઝ મહેરબાની વિગત બધું બધા ને tame atyare pachi
ac = એસી ક્લાસ ટિયર
age = ઉંમર ઉમર વય
year = વર્ષ વરસ varsh varas
airline_filler = એરલાઇન એરલાઇન્સ ફ્લાઇટ જોઈએ કોઈ પણ ફક્ત joie
all = બધું બધા ત્રણેય badhu trane
morning = સવારે સવાર વહેલી savare savar
afternoon = બપોરે બપોર bapore
evening = સાંજે સાંજ sanje saanj
night = રાત્રે રાત નાઇટ ratre
book = બુક બુકિંગ
cheap = બજેટ ચીપ સસ્તું સસ્તી ઓછા sastu sasti
decide = ગમે કંઈ નક્કી
dont_know = ખબર khabar
name = નામ નેમ
airline = એરલાઇન એરલાઇન્સ
class = ક્લાસ કોચ સ્લીપર ટિયર
number = નંબર
passenger = મુસાફર મુસાફરો મુસાફરોનાં પેસેન્જર musafar
phone = ફોન મોબાઇલ
room = રૂમ ઓરડો ઓરડા ordo
tatkal = તત્કાલ તત્કાળ
time = સમય ટાઇમ samay
lead_link = નું ના ની
luxury = લક્ઝરી આલીશાન પ્રીમિયમ
name_extra = ભાઈ બેન ફક્ત
name_filler = મારું મારો હું પહેલો બીજો નામ મુસાફર બાળક દીકરો દીકરી છે
not_ours = ઓટો ઉબર ઓલા કેબ ટેબલ ટેક્સી રેસ્ટોરન્ટ
double = ડબલ
triple = ટ્રિપલ
sleeper = સ્લીપર
star = સ્ટાર
first = ફર્સ્ટ પહેલો એક pahelo
second = સેકન્ડ બીજો બે bijo
third = થર્ડ ત્રીજો ત્રણ trijo
three = ત્રણ થ્રી tran
four = ચાર ફોર
five = પાંચ ફાઇવ paanch
flight = ફ્લાઇટ વિમાન viman
train = ટ્રેન રેલગાડી
hotel = હોટેલ રહેવાનું
services = સર્વિસ સેવા
travellers = મુસાફરો નામ ઉંમર લોકો musafaro loko
purpose+ = event: હેકેથોન ઇવેન્ટ કાર્યક્રમ કોન્ફરન્સ સેમિનાર લગ્ન લગ્નમાં વર્કશોપ ઇન્ટરવ્યૂ પરીક્ષા એક્ઝામ; business: કામ કામથી ધંધો બિઝનેસ મીટિંગ ઓફિસ ક્લાયન્ટ; pilgrimage: મંદિર દર્શન યાત્રા જાત્રા પૂજા; leisure: ફરવા રજા ટૂર હોલિડે
labels+ = hackathon: હેકેથોન; conference: કોન્ફરન્સ; wedding: લગ્ન લગ્નમાં; workshop: વર્કશોપ; interview: ઇન્ટરવ્યૂ; exam: પરીક્ષા એક્ઝામ; event: ઇવેન્ટ; work: કામ કામથી; office: ઓફિસ; meeting: મીટિંગ; client: ક્લાયન્ટ; business: બિઝનેસ ધંધો; seminar: સેમિનાર
purpose_skip+ = ખબર નથી; કંઈ નહીં; રહેવા દો; પછી; સ્કિપ; ના
"""

_NUMBER_LIST = (
    "શૂન્ય એક બે ત્રણ ચાર પાંચ છ સાત આઠ નવ દસ અગિયાર બાર તેર ચૌદ પંદર સોળ સત્તર અઢાર ઓગણીસ વીસ "
    "એકવીસ બાવીસ ત્રેવીસ ચોવીસ પચ્ચીસ છવ્વીસ સત્તાવીસ અઠ્ઠાવીસ ઓગણત્રીસ ત્રીસ એકત્રીસ બત્રીસ તેત્રીસ ચોત્રીસ પાંત્રીસ છત્રીસ સાડત્રીસ આડત્રીસ ઓગણચાલીસ ચાલીસ "
    "એકતાલીસ બેતાલીસ ત્રેતાલીસ ચુંમાલીસ પિસ્તાલીસ છેતાલીસ સુડતાલીસ અડતાલીસ ઓગણપચાસ પચાસ "
    "એકાવન બાવન ત્રેપન ચોપન પંચાવન છપ્પન સત્તાવન અઠ્ઠાવન ઓગણસાઠ સાઠ એકસઠ બાસઠ ત્રેસઠ ચોસઠ પાંસઠ છાસઠ સડસઠ અડસઠ અગણોસિત્તેર સિત્તેર "
    "એકોતેર બોતેર તોતેર ચુમોતેર પંચોતેર છોતેર સિત્યોતેર ઇઠ્યોતેર ઓગણાએંસી એંસી એક્યાસી બ્યાસી ત્યાસી ચોર્યાસી પંચાસી છ્યાસી સત્યાસી અઠ્યાસી નેવ્યાસી નેવું "
    "એકાણું બાણું ત્રાણું ચોરાણું પંચાણું છન્નું સત્તાણું અઠ્ઠાણું નવ્વાણું સો").split()
_NUMBERS = "\n".join(f"{n} = {w}" for n, w in enumerate(_NUMBER_LIST))
_ROMAN = {2: "be_", 3: "tran", 5: "paanch", 10: "das_", 11: "agiyar", 15: "pandar", 20: "vees", 25: "pachchis",
          50: "pachas_", 100: "so_"}


def _numbers() -> dict:
    out = numbers_table(_NUMBERS)
    out.update({w: n for n, w in _ROMAN.items() if not w.endswith("_")})
    return out


globals().update(build(
    "gu", _TEXT, _WORDS, _numbers(), lang_name="Gujarati",
    months="જાન્યુઆરી, ફેબ્રુઆરી, માર્ચ, એપ્રિલ, મે, જૂન, જુલાઈ, ઓગસ્ટ, સપ્ટેમ્બર, ઓક્ટોબર, નવેમ્બર, ડિસેમ્બર",
    month_words="""
1 = janyuari
2 = februari
6 = જુન
8 = ઑગસ્ટ ઓગષ્ટ
10 = ઑક્ટોબર
12 = disembar
""",
    days="""
0 = આજે આજ aaje
1 = કાલે આવતીકાલે kale aavtikale
2 = પરમદિવસે paramdivase
""",
    multipliers="""
1000 = હજાર hajar
100000 = લાખ
10000000 = કરોડ karod
""",
    airlines="IndiGo: ઇન્ડિગો; Air India: એર ઇન્ડિયા; SpiceJet: સ્પાઇસજેટ; Vistara: વિસ્તારા; Akasa Air: આકાસા એર; "
             "Air India Express: એર ઇન્ડિયા એક્સપ્રેસ; Alliance Air: એલાયન્સ એર",
))

ROUNDTRIP = [("yes", "હા, ચાલશે.", None), ("no", "ના, નહીં.", None), ("cancel", "બુકિંગ કેન્સલ કરો.", None),
             ("number", "પાંચ જણ.", 5), ("date", "પચ્ચીસ ડિસેમ્બર.", (25, 12)),
             ("travel", "જયપુરની એક ટ્રિપ પ્લાન કરો.", None)]
SPEAK = [("travel", "Plan a trip to Jaipur", "જયપુરની એક ટ્રિપ પ્લાન કરો"),
         ("date", "25 December to 2 January", "પચ્ચીસ ડિસેમ્બરથી બે જાન્યુઆરી"),
         ("people", "Two adults, no children", "બે મોટા, બાળકો નથી"),
         ("budget", "Budget fifty thousand", "બજેટ પચાસ હજાર"), ("yes", "Yes, fine", "હા, ચાલશે"),
         ("no", "No", "ના, નહીં"), ("weather", "Will it rain tomorrow?", "કાલે વરસાદ પડશે"),
         ("nearby", "Is there a good restaurant nearby?", "પાસે કોઈ સારી રેસ્ટોરન્ટ છે"),
         ("map", "Show it on the map", "મેપ પર બતાવો"), ("cancel", "Cancel the booking", "બુકિંગ કેન્સલ કરો"),
         ("unclear", "I don't get this (should be asked again)", "મને આ સમજાયું નહીં")]
CHECKS = {
    "yes": ["હા", "ચાલશે", "બરાબર", "હા ચાલશે", "haa", "chalshe", "ચોક્કસ"],
    "no": ["ના", "નહીં", "નથી", "ના નહીં", "nathi", "નહિ"],
    "cancel": ["કેન્સલ", "રદ", "બુકિંગ કેન્સલ કરો"],
    "unknown": ["શું કહો છો", "વરસાદ પડશે", "blah blah"],
    "numbers": [("પાંચ", 5), ("દસ", 10), ("પચ્ચીસ", 25), ("ત્રણ", 3), ("સો", 100)],
    "budget": [("50 હજાર", 50000), ("2 લાખ", 200000), ("પચાસ હજાર", 50000)],
    "months": [("ડિસેમ્બર", 12), ("જાન્યુઆરી", 1), ("માર્ચ", 3)],
    "days": [("આજે", 0), ("કાલે", 1), ("પરમદિવસે", 2)],
    "zero": "કોઈ નથી", "not_city": "ખબર નથી",
}
