"""Language pack: Odia (od-IN). Colloquial spoken Odia, short polite sentences, no gendered first person.
NOT reviewed by a native speaker (docs/lang_review/od.md). A beta language (voice/languages.beta_enabled).
Structure: voice/lang_packs/_build.py."""
from voice.lang_packs._build import build, numbers_table

_TEXT = """
or = ନା
and = ଆଉ
dw.0 = ଆଜି
dw.1 = କାଲି
dw.2 = ପହରଦିନ
ok = ହଉ।
decline = ମୁଁ କେବଳ ଆପଣଙ୍କ ଟ୍ରିପରେ ସାହାଯ୍ୟ କରିପାରିବି।
note = ବିବରଣୀ ବଦଳିପାରେ।
no_facts = ଏବେ ପକ୍କା ଖବର ମିଳିଲା ନାହିଁ।
already = ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ {no} ଆଗରୁ ସେଭ ଅଛି।
bk.cancelled = ହଉ।
bk.done = ଏହା ଏବେ କେବଳ ଟେଷ୍ଟ। କିଛି ପଠାଯାଇନାହିଁ।
saved = ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ ସେଭ ହୋଇଗଲା: {no}। ଏହା ଏବେ ଟେଷ୍ଟ, ପାର୍ଟନରଙ୍କୁ ପଠାଯାଇନାହିଁ।
sending = ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ ସେଭ ହୋଇଗଲା: {no}। ପାର୍ଟନରଙ୍କୁ ପଠାଉଛୁ।
send_failed = ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ ସେଭ ହେଲା ({no}), କିନ୍ତୁ ପାର୍ଟନରଙ୍କୁ ପଠାଇହେଲା ନାହିଁ। ପୁଣି ଚେଷ୍ଟା କରିବୁ।
sent = ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ ସେଭ ହେଲା: {no}। ପାର୍ଟନରଙ୍କୁ ପଠାଇଦେଲୁ, {hours} ଘଣ୍ଟା ଭିତରେ ସେମାନେ କଲ କରିବେ।
answer_failed = ଏବେ ଉତ୍ତର ମିଳିଲା ନାହିଁ, ଟିକେ ପରେ ପଚାରନ୍ତୁ।
trip_cancelled = ହଉ, ଟ୍ରିପ ବନାଉନାହୁଁ। କିଛି ସେଭ ହୋଇନାହିଁ।
confirmed = ଆପଣଙ୍କ ଟ୍ରିପ ବନାଉଛୁ।
date_again = ହଉ, କେଉଁ ତାରିଖରୁ କେଉଁ ତାରିଖ ଯାଏଁ?
days_length = , {n} ଦିନ
delete = ଟ୍ରିପ ଡିଲିଟ କରିବାକୁ, ଦେଖି ଡିଲିଟ ବଟନ ଆପଣ ନିଜେ ଦବାନ୍ତୁ।
edit_unsupported = ଥିବା ଟ୍ରିପ ଏବେ ଭଏସରେ ବଦଳାଇହେବ ନାହିଁ। ଟ୍ରିପ ସ୍କ୍ରିନରେ ସ୍ୱାପ କିମ୍ବା ଅପ୍ଟିମାଇଜ ଡେ ବ୍ୟବହାର କରନ୍ତୁ, ମ୍ୟାପରୁ ଜାଗା ଯୋଡନ୍ତୁ, ନହେଲେ ନୂଆ ଟ୍ରିପ ପ୍ଲାନ କରିବା।
fallback = ସରି, ବୁଝିପାରିଲି ନାହିଁ। ପୁଣି କୁହନ୍ତୁ।
nothing_changed = ହଉ, କିଛି ବଦଳାଇନାହୁଁ।
nothing_confirm = ଏବେ କନଫର୍ମ କରିବା ଭଳି କିଛି ନାହିଁ।
origin_skipped = ହଉ, ବାହାରିବା ସହର ନନେଇ କରୁଛୁ।
plan_accepted = ହଉ, ଚେକ ହୋଇଥିବା ପ୍ଲାନରୁ ଆରମ୍ଭ କରିବା।
plan_offer = {name} ପାଇଁ ଗୋଟେ ଚେକ ହୋଇଥିବା ପ୍ଲାନ ଅଛି। ସେଥିରୁ ଆରମ୍ଭ କରିବା?
ready = ସବୁ ବିବରଣୀ ରିଭ୍ୟୁ ପେଜରେ ଅଛି। ଦେଖି ପ୍ରୋସିଡ ଦବାନ୍ତୁ, ନହେଲେ ହଁ କୁହନ୍ତୁ।
replaced = ପୁରୁଣା ଟ୍ରିପ ଡ୍ରାଫ୍ଟ ହଟାଇଦେଲୁ।
try_later = ଏବେ କହିହେବ ନାହିଁ, ଟିକେ ପରେ ଚେଷ୍ଟା କରନ୍ତୁ।
unclear = ବୁଝିପାରିଲି ନାହିଁ, ପୁଣି କୁହନ୍ତୁ।
err.services_empty = ଫ୍ଲାଇଟ, ଟ୍ରେନ, ହୋଟେଲ: ଅତି କମରେ ଗୋଟେ ବାଛନ୍ତୁ।
err.choice_invalid = ବୁଝିପାରିଲି ନାହିଁ।
err.name_invalid = ନାଁରେ କେବଳ ଅକ୍ଷର ରହିବ, 2 ରୁ 60।
err.name_script = ନାଁ ଓଡ଼ିଆ, ଇଂରାଜୀ କିମ୍ବା ହିନ୍ଦୀରେ ଲେଖନ୍ତୁ।
err.airline_invalid = ଏୟାରଲାଇନ ନାଁ କେବଳ ଅକ୍ଷରରେ କୁହନ୍ତୁ।
err.airline_script = ଏୟାରଲାଇନ ନାଁ ଓଡ଼ିଆ, ଇଂରାଜୀ କିମ୍ବା ହିନ୍ଦୀରେ ଲେଖନ୍ତୁ।
err.airline_name_needed = କେଉଁ ଏୟାରଲାଇନ?
err.age_mismatch = ଟ୍ରିପର ବଡ ଓ ପିଲାଙ୍କ ସଂଖ୍ୟା ସହ ମେଳ ଖାଉନଥିବା ବୟସ ଦେଖି କନଫର୍ମ କରନ୍ତୁ।
err.age_invalid = ବୟସ 0 ରୁ 110 ଭିତରେ ପୂରା ସଂଖ୍ୟାରେ କୁହନ୍ତୁ।
err.rooms_invalid = ରୁମ 1 ରୁ 9 ହୋଇପାରେ।
err.phone_invalid = ସେ ନମ୍ବର ଠିକ ନୁହେଁ। 6, 7, 8 କିମ୍ବା 9 ରୁ ଆରମ୍ଭ ହେଉଥିବା 10 ଅଙ୍କର ମୋବାଇଲ ନମ୍ବର କୁହନ୍ତୁ।
err.decide_not_allowed = ଏହା ଆପଣଙ୍କୁ ହିଁ କହିବାକୁ ପଡିବ।
err.stale = ସେ ପ୍ରଶ୍ନ ବଦଳିଗଲାଣି।
err.trip_past = ଏ ଟ୍ରିପ ସରିଗଲାଣି।
err.save_failed = ରିକ୍ୱେଷ୍ଟ ସେଭ ହେଲା ନାହିଁ। ଟିକେ ପରେ ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ।
err.no_travellers = ଏ ଟ୍ରିପରେ କେହି ଯାତ୍ରୀ ନାହାନ୍ତି।
ask.services = ଫ୍ଲାଇଟ, ଟ୍ରେନ, ହୋଟେଲ: କଣ ଦରକାର? ଗୋଟେ କିମ୍ବା ଅଧିକ କୁହନ୍ତୁ।
ask.flight_time = ଫ୍ଲାଇଟ କେତେବେଳେ? ସକାଳେ, ଖରାବେଳେ, ସନ୍ଧ୍ୟାରେ, ରାତିରେ?
ask.flight_airline = କୌଣସି ଖାସ ଏୟାରଲାଇନ ଦରକାର, ନା ସବୁଠୁ ଶସ୍ତା ଚଳିବ?
ask.train_class = ଟ୍ରେନରେ କେଉଁ କ୍ଲାସ? ସ୍ଲିପର, 3AC, 2AC, ନା 1AC?
ask.train_time = ଟ୍ରେନ କେତେବେଳେ? ସକାଳେ, ଖରାବେଳେ, ସନ୍ଧ୍ୟାରେ, ରାତିରେ?
ask.train_tatkal = ତତ୍କାଳ ଚଳିବ?
ask.hotel_type = କେଉଁଭଳି ହୋଟେଲ? ବଜେଟ, 3-ଷ୍ଟାର, ନା 4-ଷ୍ଟାର ଓ ଉପର?
ask.hotel_rooms = କେତେଟା ରୁମ? 1 ରୁ 9।
ask.name_adult = ଯାତ୍ରୀ {n} ଙ୍କ ନାଁ କଣ?
ask.name_child = ପିଲା {n} ର ନାଁ କଣ?
ask.travellers_intro = ଏବେ ଯାତ୍ରୀମାନଙ୍କ ନାଁ ଓ ବୟସ କୁହନ୍ତୁ।
ask.age = {name} ଙ୍କ ବୟସ କେତେ?
ask.age_child_check = {name} ଙ୍କ ବୟସ {age}? ଏହା ପିଲାଙ୍କ ସିଟ। ଠିକ?
ask.age_adult_check = {name} ଙ୍କ ବୟସ {age}? ଏହା ବଡଙ୍କ ସିଟ। ଠିକ?
ask.phone = 10 ଅଙ୍କର ମୋବାଇଲ ନମ୍ବର କୁହନ୍ତୁ।
ask.phone_ok = ନମ୍ବର: {digits}। ଠିକ ଅଛି?
ask.review = ଠିକ ଅଛି ତ?
ask.review_screen = ବିବରଣୀ ଦେଖନ୍ତୁ।
ask.change = କଣ ବଦଳାଇବେ? ଫ୍ଲାଇଟ, ଟ୍ରେନ, ହୋଟେଲ, ଯାତ୍ରୀ, ନା ଫୋନ?
sp.morning = ସକାଳେ
sp.afternoon = ଖରାବେଳେ
sp.evening = ସନ୍ଧ୍ୟାରେ
sp.night = ରାତିରେ
sp.any = ଯେକୌଣସି ସମୟରେ
sp.SL = ସ୍ଲିପର
sp.3A = 3AC
sp.2A = 2AC
sp.1A = 1AC
sp.budget = ବଜେଟ
sp.3star = 3-ଷ୍ଟାର
sp.4plus = 4-ଷ୍ଟାର କିମ୍ବା ଉପର
sp.cheapest = ସବୁଠୁ ଶସ୍ତା
sp.tatkal_yes = ତତ୍କାଳ ଚଳିବ
sp.tatkal_no = ତତ୍କାଳ ନୁହେଁ
sp.room = ରୁମ
sp.rooms = ରୁମ
sp.traveller = ଯାତ୍ରୀ
sp.travellers = ଯାତ୍ରୀ
sp.consent = ବିବରଣୀ ଆମ ବୁକିଂ ପାର୍ଟନରଙ୍କୁ ଯିବ।
bv.age_guess = ବୟସ {age}?
bv.airline_ask = {name} ଏୟାରଲାଇନ?
bv.decide_offer = ଏହାକୁ 'ଆପଣ ହିଁ ଠିକ କରନ୍ତୁ' ବୋଲି ଧରିବୁ?
bv.name_unclear = ନାଁ ବୁଝିପାରିଲି ନାହିଁ। ପୁଣି କୁହନ୍ତୁ, ନହେଲେ ସ୍କ୍ରିନରେ ଟାଇପ କରନ୍ତୁ।
bv.no_trip = ଆଗେ ଗୋଟେ ଟ୍ରିପ ଖୋଲନ୍ତୁ।
bv.resumed = ବୁକିଂ ଆଗକୁ ଚଲାଉଛୁ:
bv.say_name = ଠିକ ନାଁ କୁହନ୍ତୁ।
bv.screen_hint = ସ୍କ୍ରିନର ବଟନ ବି ଦବାଇପାରିବେ।
bv.type_hint = ସ୍କ୍ରିନରେ ଟାଇପ ବି କରିପାରିବେ।
bv.type_only = ସ୍କ୍ରିନରେ ଟାଇପ କରନ୍ତୁ।
bv.unclear = ବୁଝିପାରିଲି ନାହିଁ।
d.area_give_up = {name} ବି ମିଳିଲା ନାହିଁ, ତେଣୁ ଏରିଆ ଛାଡି କରୁଛୁ।
d.area_retry = {city} ପାଖରେ {name} ମିଳିଲା ନାହିଁ। ଏରିଆ ପୁଣି କୁହନ୍ତୁ, ନା ସ୍କିପ କହିବେ?
d.near_area = , {area} ପାଖରେ
d.origin_check = {name} ରୁ ବାହାରୁଛନ୍ତି?
d.origin_give_up = {name} ବି ମିଳିଲା ନାହିଁ, ତେଣୁ ବାହାରିବା ସହର ଛାଡି କରୁଛୁ।
d.origin_retry = {name} ମିଳିଲା ନାହିଁ। ପୁଣି କୁହନ୍ତୁ, ନା ସ୍କିପ କହିବେ?
d.origin_same = {name} ରୁ {name} କୁ ହିଁ ଯିବେ?
d.origin_suggest = ଆପଣ ଏବେ {city} ରେ ଅଛନ୍ତି। {city} ରୁ {destination} ଯିବେ?
d.own_purpose = ଆପଣଙ୍କ {text} ପାଇଁ
d.readback = {start} ରୁ {end}, {nights}{why}। ଠିକ ଅଛି?
d.readback_from = {frm} ରୁ {to}, {start} ରୁ {end}, {nights}, {who}{why}। ଠିକ ଅଛି?
d.summary = {dest}{origin}, {start} ରୁ {end}, {who}, ବଜେଟ ₹{budget:,}। କନଫର୍ମ କଲେ ରିଭ୍ୟୁ ପେଜର ବିବରଣୀ ସେଭ ହେବ। ଭଏସରେ ଟ୍ରିପ ଫେରାଇହେବ ନାହିଁ।
pb.place_not_found = {name} ଭାରତରେ ମିଳିଲା ନାହିଁ। କେଉଁ ଜାଗା?
pb.date_unclear = ତାରିଖ ବୁଝିପାରିଲି ନାହିଁ।
pb.days_range = ଟ୍ରିପ 1 ରୁ 30 ଦିନର ହୋଇପାରେ।
pb.past_date = ସେ ତାରିଖ ଚାଲିଗଲାଣି। ଆଗାମୀ ତାରିଖ କୁହନ୍ତୁ।
pb.too_far_ahead = ଟ୍ରିପ ସର୍ବାଧିକ ଗୋଟେ ବର୍ଷ ଆଗରୁ ପ୍ଲାନ ହୋଇପାରିବ।
pb.end_before_start = ଶେଷ ତାରିଖ ଆରମ୍ଭ ତାରିଖ ଆଗରୁ ପଡୁଛି।
pb.too_long = ଟ୍ରିପ ସର୍ବାଧିକ 30 ଦିନର।
pb.start_first = ଆଗେ ଆରମ୍ଭ ତାରିଖ କୁହନ୍ତୁ।
pb.adults_min = ଅତି କମରେ ଜଣେ ବଡ ଲୋକ ଦରକାର।
pb.children_unclear = ପିଲାଙ୍କ ସଂଖ୍ୟା ବୁଝିପାରିଲି ନାହିଁ।
pb.too_many = ଗୋଟେ ଟ୍ରିପରେ ସର୍ବାଧିକ {n} ଯାତ୍ରୀ।
pb.budget_unclear = ବଜେଟ ବୁଝିପାରିଲି ନାହିଁ।
pb.budget_min = ବଜେଟ ଅତି କମରେ ₹{n:,} ଦରକାର।
pb.budget_max = ଏହି ଟ୍ରିପ ପାଇଁ ବଜେଟ ସର୍ବାଧିକ ₹{n:,} ହୋଇପାରେ।
pw.leisure = ବୁଲିବା ପାଇଁ
pw.business = କାମ ପାଇଁ
pw.event = ଗୋଟେ କାର୍ଯ୍ୟକ୍ରମ ପାଇଁ
pw.pilgrimage = ଦର୍ଶନ ପାଇଁ
pw.other = ଆପଣ କହିଥିବା କାମ ପାଇଁ
q.destination = କେଉଁଠିକୁ ଯିବେ?
q.start_date = କେଉଁ ତାରିଖରୁ କେଉଁ ତାରିଖ ଯାଏଁ?
q.end_date = କେଉଁ ତାରିଖ ଯାଏଁ?
q.adults = କେତେ ଜଣ ବଡ ଲୋକ?
q.children = ପିଲା ସାଙ୍ଗରେ ଅଛନ୍ତି?
q.budget_inr = ମୋଟ ବଜେଟ କେତେ?
q.origin_city = କେଉଁ ସହରରୁ ବାହାରିବେ?
q.purpose = ଟ୍ରିପ କାହିଁକି? ବୁଲିବା, କାମ, ହ୍ୟାକାଥନ ଭଳି କାର୍ଯ୍ୟକ୍ରମ, ଦର୍ଶନ, ନା ଅନ୍ୟ କିଛି?
q.base_area = ଅଧିକ ସମୟ କେଉଁ ଏରିଆରେ ରହିବେ? ଯେମିତି ଇଲେକ୍ଟ୍ରୋନିକ ସିଟି।
q.day_part = ପୂରା ଦିନ ନା ଅଧା ଦିନ?
pg.home = ହୋମ ଖୋଲିଦେଲୁ।
pg.my_trips = ଆପଣଙ୍କ ଟ୍ରିପଗୁଡିକ ଖୋଲିଦେଲୁ।
pg.trip = ଆପଣଙ୍କ ଟ୍ରିପ ଖୋଲିଦେଲୁ।
pg.itinerary = ଇଟିନେରାରି ଖୋଲିଦେଲୁ।
pg.itinerary_day = ଦିନ {n} ଖୋଲିଦେଲୁ।
pg.map = ମ୍ୟାପ ଖୋଲିଦେଲୁ।
pg.food = ଖାଇବା ଜାଗା ଖୋଲିଦେଲୁ।
pg.rides = ରାଇଡ ଖୋଲିଦେଲୁ।
pg.expenses = ଖର୍ଚ୍ଚ ଖୋଲିଦେଲୁ।
pg.explore = ଏକ୍ସପ୍ଲୋର ଖୋଲିଦେଲୁ।
pg.guide = ଟୁର ଗାଇଡ ଖୋଲିଦେଲୁ।
pg.saved_places = ସେଭ ଜାଗାଗୁଡିକ ଖୋଲିଦେଲୁ।
pg.more = ଅଧିକ ଅପସନ ଖୋଲିଦେଲୁ।
pg.plan_trip = ନୂଆ ଟ୍ରିପ ଖୋଲିଦେଲୁ।
pg.no_trip = କୌଣସି ଟ୍ରିପ ଖୋଲା ନାହିଁ, ଆପଣଙ୍କ ଟ୍ରିପଗୁଡିକ ଖୋଲୁଛୁ।
pg.which = କେଉଁ ପେଜ ଖୋଲିବୁ?
empty = କିଛି ଶୁଣାଗଲା ନାହିଁ। ପୁଣି କୁହନ୍ତୁ।
act.ask_which = କେଉଁଟା: {names}?
act.day_tag = {title} (ଦିନ {n})
cat.food = ଖାଇବା
cat.transport = ଯାତାୟାତ
cat.stay = ରହିବା
cat.shopping = ସପିଂ
cat.tickets = ଟିକେଟ
cat.other = ଅନ୍ୟ
t.no_trip = କେଉଁ ଟ୍ରିପରେ?
t.trip_changed = ଏବେ ଅନ୍ୟ ଟ୍ରିପ ଖୋଲା ଅଛି, ତେଣୁ କିଛି ବଦଳାଇନାହୁଁ। ପୁଣି କୁହନ୍ତୁ।
t.no_itinerary = ଏ ଟ୍ରିପର ଇଟିନେରାରି ଏଯାଏଁ ତିଆରି ହୋଇନାହିଁ।
t.which_activity = କେଉଁ ଆକ୍ଟିଭିଟି? ଇଟିନେରାରିରେ ସେ ନାଁ ଦେଖାଗଲା ନାହିଁ।
t.no_activity_named = କେଉଁ ଆକ୍ଟିଭିଟି?
t.no_place = କେଉଁ ଜାଗା? ଆଗେ ଖୋଜନ୍ତୁ କିମ୍ବା ଖୋଲନ୍ତୁ, ପରେ ସେଭ କୁହନ୍ତୁ।
t.not_saved = ସେ ଜାଗା ସେଭ ହୋଇନାହିଁ।
t.bad_amount = କେତେ ଟଙ୍କା ହେଲା?
t.regen_ask = ପୂରା ଇଟିନେରାରି ପୁଣି ବନାଇବୁ? ଟିକେ ସମୟ ଲାଗିବ।
t.regen_busy = ଇଟିନେରାରି ତିଆରି ହେଉଛି, ଟିକେ ଅପେକ୍ଷା କରନ୍ତୁ।
t.regen_done = ଇଟିନେରାରି ପୁଣି ବନାଉଛୁ। ତିଆରି ହେଲେ ଜଣାଇବୁ।
t.rate_limited = ଏବେ ବହୁତ ରିକ୍ୱେଷ୍ଟ ଆସୁଛି, ଟିକେ ପରେ ଚେଷ୍ଟା କରନ୍ତୁ।
t.failed = ସେଇଟା ହେଲା ନାହିଁ, ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ।
t.gone = ସେ ଟ୍ରିପ ଆଉ ନାହିଁ; କିଛି ବଦଳାଇନାହୁଁ।
lk.day_on = {day} {mon} ରେ
lk.maps_unavailable = ମ୍ୟାପ ସର୍ଚ୍ଚ ଏବେ ଉପଲବ୍ଧ ନାହିଁ।
lk.nearby_found = {where} ଏହି {Plural} ମିଳିଲା: {names}। ମ୍ୟାପରେ ଦେଖାଉଛୁ।
lk.nearby_none = {where} କୌଣସି {plural} ମିଳିଲା ନାହିଁ।
lk.no_location = ଆପଣଙ୍କ ଲୋକେସନ ମିଳିଲା ନାହିଁ। ଲୋକେସନ ଅନ କରନ୍ତୁ।
lk.no_such_trip = ସେଭଳି ଟ୍ରିପ ଦେଖାଗଲା ନାହିଁ।
lk.rain_chance = ବର୍ଷା ସମ୍ଭାବନା {p}%
lk.route_none_straight = {unavailable} ସିଧା ଦୂରତା {straight}।
lk.route_unavailable = ରୁଟ ଏବେ ମିଳୁନାହିଁ।
lk.temp_high = ସର୍ବାଧିକ ତାପମାତ୍ରା {t}°C
lk.travel_reply = {name} ଆପଣଙ୍କ ଲୋକେସନରୁ {dist}, {words} {dur} ଲାଗିବ।
lk.weather_reply = {when} {name} ରେ {parts}।
lk.where_here = ଆପଣଙ୍କ ଆଖପାଖରେ
lk.where_near = {spoken} ପାଖରେ
lk.which_month = {mo} ମାସର
mode.drive = ଗାଡିରେ
mode.two_wheeler = ବାଇକରେ
mode.walk = ଚାଲିକି
wj.rain_yes = ହଁ, ବର୍ଷା ହୋଇପାରେ।
wj.rain_maybe = ବୋଧେ ବର୍ଷା ହେବ।
wj.rain_no = ନା, ବର୍ଷା ସମ୍ଭାବନା କମ।
wj.go_fine = ହଁ, ପାଗ ଭଲ ଅଛି।
wj.go_rain = ବର୍ଷା ସମ୍ଭାବନା ଅଧିକ।
wj.go_hot = ବହୁତ ଗରମ ହେବ।
wj.go_cold = ଭଲ ଥଣ୍ଡା ହେବ।
wj.go_okay = ପାଗ ଠିକଠାକ ଅଛି।
one_stop = ଗୋଟେ ଜାଗା
sm.no_trip = ଆଗେ ଗୋଟେ ଟ୍ରିପ ଖୋଲନ୍ତୁ।
sm.no_itinerary = ଇଟିନେରାରି ଏଯାଏଁ ତିଆରି ହୋଇନାହିଁ।
sm.not_found = ସେ ଟ୍ରିପ ଦେଖାଗଲା ନାହିଁ।
sm.need_day = କେଉଁ ଦିନ? ଦିନ ନମ୍ବର କୁହନ୍ତୁ, କିମ୍ବା ଆଜି, କାଲି କୁହନ୍ତୁ।
sm.outside_trip = ଟ୍ରିପ {start} ରୁ {end} ଯାଏଁ। କେଉଁ ଦିନ?
sm.past_day = ସେ ଦିନ ଚାଲିଗଲାଣି।
sm.too_far = ଏତେ ଆଗର ପାଗ ଖବର ଏବେ ନାହିଁ।
sm.forecast_unavailable = ଏବେ ପାଗ ଖବର ମିଳୁନାହିଁ।
sm.no_bad_weather_day = {when} ପାଗ ଭଲ ଅଛି, ପ୍ଲାନ ବଦଳାଇବା ଦରକାର ନାହିଁ।
sm.no_bad_weather_trip = ଆପଣଙ୍କ ଟ୍ରିପ ପାଇଁ ପାଗ ଭଲ ଅଛି, ପ୍ଲାନ ବଦଳାଇବା ଦରକାର ନାହିଁ।
sm.no_indoor_needed = ପାଗ ଖରାପ, କିନ୍ତୁ ପ୍ଲାନରେ କିଛି ବଦଳାଇବା ଦରକାର ନାହିଁ।
sm.rate_limited = ଟିକେ ପରେ ଚେଷ୍ଟା କରନ୍ତୁ।
sm.failed = ଏବେ ପ୍ଲାନ ବଦଳାଇହେଲା ନାହିଁ, ଟିକେ ପରେ ଚେଷ୍ଟା କରନ୍ତୁ।
sm.need_budget = ଆଗେ ବଜେଟ କୁହନ୍ତୁ। କେତେ?
sm.budget_low = ବଜେଟ ଅତି କମରେ {min} ଟଙ୍କା ଦରକାର। କେତେ?
sm.budget_high = ବଜେଟ ସର୍ବାଧିକ {max} ଟଙ୍କା। କେତେ?
sm.within_budget = ଆପଣଙ୍କ ପ୍ଲାନ ଆଗରୁ ବଜେଟ ଭିତରେ ଅଛି।
sm.no_savings = ଏହାଠୁ ଶସ୍ତା ଅପସନ ମିଳିଲା ନାହିଁ।
sm.no_activities = ସେ ଦିନ କୌଣସି ଆକ୍ଟିଭିଟି ନାହିଁ।
sm.stale = ପ୍ଲାନ ଇତିମଧ୍ୟରେ ବଦଳିଗଲା, ତେଣୁ କିଛି ବଦଳାଇନାହୁଁ।
sm.weather_q = {when} {cond} ସମ୍ଭାବନା ଅଛି। {what}?
sm.budget_q = {saving} ବଞ୍ଚାଇବାକୁ {what}?
sm.day_q_MINIMIZE_TRAVEL_TIME = ଯାତାୟାତ ସମୟ କମାଇବାକୁ ଦିନ {n} ପୁଣି ସଜାଇବୁ?
sm.day_q_RELAXED = ଦିନ {n} ଟିକେ ହାଲୁକା କରିବୁ?
sm.day_q_MORE_SIGHTS = ଅଧିକ ଜାଗା ଦେଖିବାକୁ ଦିନ {n} ବଦଳାଇବୁ?
sm.applied = ହୋଇଗଲା। {what}
sm.day_applied = ଦିନ {n} ଏବେ ଏମିତି: {titles}।
sm.cancelled = ହଉ, କିଛି ବଦଳାଉନାହୁଁ।
sm.budget_ask_amount = ବଜେଟ କେତେ ରଖିବୁ?
sm.budget_same = ବଜେଟ ଆଗରୁ {amount} ଅଛି।
sm.budget_change_q = ଟ୍ରିପ ବଜେଟ {old} ରୁ {new} କରିବୁ?
sm.budget_set_q = ଟ୍ରିପ ବଜେଟ {new} ରଖିବୁ?
sd.q_arrival = ଆପଣ କେତେଟାରେ ପହଞ୍ଚିବେ?
sd.q_arrival_station = ଆପଣ ଷ୍ଟେସନରେ କେତେଟାରେ ପହଞ୍ଚିବେ?
sd.q_event_time = {event} କେତେଟାରେ?
sd.q_place = {what} କେଉଁଠି? ଜାଗାର ନାଁ କୁହନ୍ତୁ।
sd.q_start = ଆପଣ କେଉଁଠାରୁ ଆରମ୍ଭ କରିବେ?
sd.no_today = ଏହି ଟ୍ରିପରେ ଆଜି କୌଣସି ପ୍ଲାନ ନାହିଁ।
sd.keep = ରହିବ: {items}।
sd.move = ସମୟ ବଦଳିବ: {items}।
sd.skip = ଛଡ଼ାଯିବ: {items}।
sd.leave = {event} ପାଇଁ {time} ସୁଦ୍ଧା ବାହାରନ୍ତୁ।
sd.conditional = {event} {time}ରେ ହେଲେ ହିଁ ଏହି ପ୍ଲାନ ଠିକ।
sd.plan_time = {event}ର ସମୟ ଆପଣଙ୍କ ପ୍ଲାନରୁ ନିଆଯାଇଛି, ନିଶ୍ଚିତ କରନ୍ତୁ।
sd.walk = ଥରକେ {m} ମିଟରରୁ ଅଧିକ ଚାଲିବେ ନାହିଁ ବୋଲି ଧରିଛି।
sd.vehicle = {places} ଯିବାକୁ ଅଟୋ କିମ୍ବା କ୍ୟାବ ନିଅନ୍ତୁ।
sd.start_from = ଆପଣ {place}ରୁ ବାହାରିବେ ବୋଲି ଧରିଛି।
sd.arrival_calc = ବିଳମ୍ବ ମିଶାଇ ପହଞ୍ଚିବା ସମୟ {time} ଧରିଛି।
sd.unsure = ଯାତ୍ରା ସମୟ ଆନୁମାନିକ; ପାହାଚ କିମ୍ବା ଭିଡ଼ର ସୂଚନା ନାହିଁ।
sd.unknown_hours = {items} କେବେ ଖୋଲା ରହେ ଜଣା ନାହିଁ।
sd.untouched = {items} ଯେମିତି ଅଛି ସେମିତି ରହିବ।
sd.hotel_after = {event} ପୂର୍ବରୁ ହୋଟେଲ ହୋଇପାରିବ ନାହିଁ, ତେଣୁ ହୋଟେଲ ପରେ।
sd.hotel_dropped = ଆଜିର ପ୍ଲାନରେ ହୋଟେଲ ଚେକ-ଇନ ଖାପ ଖାଉନାହିଁ।
sd.tight = ସମୟ କମ: ସିଧା {event}କୁ ଯାଆନ୍ତୁ, {time}ରେ ପହଞ୍ଚିବେ।
sd.missed = {event} ଆରମ୍ଭ ସୁଦ୍ଧା ପହଞ୍ଚିପାରିବେ ନାହିଁ: ସିଧା ଗଲେ {time}ରେ ପହଞ୍ଚିବେ।
sd.cant = {event} ପର୍ଯ୍ୟନ୍ତ ରାସ୍ତା ମିଳିଲା ନାହିଁ, ପ୍ଲାନ ହେଲା ନାହିଁ।
sd.apply_q = ଲାଗୁ କରିବି?
sd.leave_short = {event} {at} ଧରି {time} ସୁଦ୍ଧା ବାହାରନ୍ତୁ; ସମୟ ଆନୁମାନିକ।
sd.unsure_short = ସମୟ ଆନୁମାନିକ।
sd.applied = ହୋଇଗଲା, ଆଜିର ପ୍ଲାନ ବଦଳାଇଦେଲି।
sd.no_change = ଇଟିନେରାରିରେ କିଛି ବଦଳାଇବା ଦରକାର ନାହିଁ।
sm.budget_set_done = ହୋଇଗଲା। ବଜେଟ ଏବେ {new}।
sm.budget_cut_q = {budget} ବଜେଟ ଭିତରକୁ ଆଣିବାକୁ {what}? {saving} ବଞ୍ଚିବ, ମୋଟ {total} ହେବ।
sm.budget_up_q = {budget} ବଜେଟ କାମରେ ଲଗାଇବାକୁ {what}? {extra} ଅଧିକ ଲାଗିବ, ମୋଟ {total} ହେବ।
sm.budget_no_upgrade_save_q = ମେଳ ଖାଉଥିବା କୌଣସି ବଦଳ ମିଳିଲା ନାହିଁ। ଟ୍ରିପ ବଜେଟ {new} କରିବୁ?
sm.budget_shortfall = ତଥାପି ପ୍ଲାନ {short} ଅଧିକ ରହିବ।
sm.budget_refit_hint = ପ୍ଲାନ ଏବେ {planned} ର ଅଛି। ବଜେଟ ଅନୁସାରେ ବଦଳାଇବାକୁ 'ବଜେଟରେ ଫିଟ କରନ୍ତୁ' କୁହନ୍ତୁ।
s.actions.add_expense.1 = {trip_label} ଟ୍ରିପରେ {word} ରେ {title} ପାଇଁ ₹{amount:,} ଯୋଡିବୁ?
s.actions.add_expense.2 = {word} ରେ {title} ପାଇଁ ₹{amount:,} ଯୋଡିବୁ?
s.actions.mark_activity_done.1 = {trip_label} ଟ୍ରିପରେ
s.actions.mark_activity_done.2 = {where} {act_title} ସରିଛି ବୋଲି ଚିହ୍ନ ଦେଲୁ।
s.actions.mark_activity_done.3 = {where} {act_title} ରୁ ସରିବା ଚିହ୍ନ ହଟାଇଦେଲୁ।
s.actions.regenerate_itinerary.1 = {trip_label} ଟ୍ରିପର ପୂରା ଇଟିନେରାରି ପୁଣି ବନାଇବୁ? ଟିକେ ସମୟ ଲାଗିବ।
s.actions.run_add_expense.1 = {word} ରେ ₹{amount:,} ଯୋଡିଦେଲୁ।
s.actions.save_place.1 = {name} ଆଗରୁ ସେଭ ଅଛି।
s.actions.save_place.2 = {name} ସେଭ କରିଦେଲୁ।
s.actions.swap_activity.1 = {act_title} ବଦଳରେ କିଛି ଅପସନ ଦେଖାଉଛୁ। ଯେଉଁଟା ଭଲ ଲାଗୁଛି ବାଛନ୍ତୁ।
s.actions.unsave_place.1 = କେଉଁଟା: {names}?
s.actions.unsave_place.2 = {name} ସେଭ ଲିଷ୍ଟରୁ ହଟାଇଦେଲୁ।
s.agent.run_agent.1 = {name} ମ୍ୟାପରେ ଦେଖାଇଦେଲୁ।
s.booking_flow.person_label.1 = ପିଲା {n}
s.booking_flow.person_label.2 = ଯାତ୍ରୀ {n}
s.booking_flow.spoken_review.1 = ସବୁଠୁ ଶସ୍ତା ଫ୍ଲାଇଟ
s.draft.question_for.1 = କେଉଁ ତାରିଖରୁ ଯିବେ?
s.agent.nearby_choice.1 = ଟ୍ରିପ୍‌କୁ ଯିବେ ନା ଆଖପାଖରେ ବୁଲିବେ?
s.agent.nearby_city.1 = ଆପଣ କେଉଁ ସହରରେ ଅଛନ୍ତି?
s.lookups.choice_reply.1 = ଆପଣ {joined} କହୁଛନ୍ତି?
s.lookups.days.1 = {n} ଦିନ
s.lookups.get_travel_time.1 = କେଉଁ ଜାଗାର ଦୂରତା?
s.lookups.get_travel_time.2 = ସେ ଜାଗା ମିଳିଲା ନାହିଁ।
s.lookups.get_travel_time.3 = ଆପଣ {name} ରେ ହିଁ ଅଛନ୍ତି।
s.lookups.get_travel_time.4 = ଆପଣ {name} ରୁ ଦୂରରେ ଅଛନ୍ତି, ସିଧା ଦୂରତା {km} କି.ମି.
s.lookups.get_travel_time.5 = ସେଠିକୁ ରୁଟ ମିଳିଲା ନାହିଁ। ସିଧା ଦୂରତା {straight}।
s.lookups.get_weather.1 = କେଉଁ ଦିନର ପାଗ?
s.lookups.get_weather.2 = ଏତେ ଆଗର ପାଗ ଖବର ଏବେ ନାହିଁ।
s.lookups.get_weather.3 = ସେ ଜାଗା ମିଳିଲା ନାହିଁ।
s.lookups.get_weather.4 = କେଉଁ ଜାଗାର ପାଗ କହିବି?
s.lookups.get_weather.5 = ଏବେ ପାଗ ଖବର ମିଳୁନାହିଁ।
s.lookups.get_weather.6 = ଏବେ ପାଗ ଖବର ମିଳୁନାହିଁ।
s.lookups.list_my_trips.1 = ଆପଣଙ୍କର କୌଣସି ପୁରୁଣା ଟ୍ରିପ ନାହିଁ।
s.lookups.list_my_trips.2 = ଏବେ ଆପଣଙ୍କର କୌଣସି ଟ୍ରିପ ନାହିଁ। ନୂଆ ପ୍ଲାନ କରିବା?
s.lookups.open_trip.1 = ଏବେ ଆପଣଙ୍କର କୌଣସି ଟ୍ରିପ ନାହିଁ।
s.lookups.open_trip.2 = {short_name} ଟ୍ରିପ ଖୋଲିଦେଲୁ।
s.lookups.rough_distance.1 = ପ୍ରାୟ {m} ମିଟର
s.lookups.rough_distance.2 = ପ୍ରାୟ {txt} କିଲୋମିଟର
s.lookups.search_nearby.1 = କଣ ଖୋଜିବୁ? ରେଷ୍ଟୁରାଣ୍ଟ, କ୍ୟାଫେ, ନା ହୋଟେଲ?
s.lookups.search_nearby.2 = କାହା ପାଖରେ ଦେଖିବୁ?
s.lookups.search_place.1 = କେଉଁ ଜାଗା?
s.lookups.search_place.2 = ସେ ଜାଗା ମିଳିଲା ନାହିଁ।
s.lookups.search_place.3 = {label} ମ୍ୟାପରେ ଦେଖାଇଦେଲୁ।
s.lookups.search_place.4 = {name} {where} ରେ ଅଛି। ମ୍ୟାପରେ ଦେଖାଇବୁ?
s.lookups.search_place.5 = {name} ମିଳିଗଲା। ମ୍ୟାପରେ ଦେଖାଇବୁ?
s.lookups.when.1 = {day} ରୁ
fn.nights = {n} ରାତି
fn.adults = {n} ଜଣ ବଡ
fn.children = {n} ଜଣ ପିଲା
fn.min = {n} ମିନିଟ
fn.hour = {n} ଘଣ୍ଟା
fn.trips = ଆପଣଙ୍କର {n}ଟା ଟ୍ରିପ ଅଛି:
fn.past_trips = ଆପଣଙ୍କର {n}ଟା ପୁରୁଣା ଟ୍ରିପ ଅଛି:
fn.more_tail = , ଆଉ ମଧ୍ୟ ଅଛି।
fn.which_named = {name} ର {count}ଟା ଟ୍ରିପ ଅଛି:
fn.which = {count}ଟା ଟ୍ରିପ ମିଳିଲା:
fn.replace = {old} ବଦଳରେ {new}
fn.more_n = ଆଉ {n}ଟା
fn.done_past = {body} ରଖିଲୁ
fn.do_q = {body} ରଖିବୁ
line.ack = ଗୋଟେ ମିନିଟ।
line.stt_failed = ସରି, ଠିକରେ ଶୁଣାଗଲା ନାହିଁ। ଆଉଥରେ କୁହନ୍ତୁ।
line.backend_failed = ସରି, ଏବେ ଉତ୍ତର ମିଳୁନାହିଁ। ଟିକେ ପରେ ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ।
line.stt_limit = ଏ ସେସନର ଲିମିଟ ସରିଗଲା, ତେଣୁ ମାଇକ ବନ୍ଦ ହେଉଛି। ଟିକେ ପରେ ପୁଣି ଆରମ୍ଭ କରନ୍ତୁ।
"""

_WORDS = """
yes = ହଁ ହଉ ହେଉ ଆଜ୍ଞା ଠିକ ଠିକ୍ ସହି ଚଳିବ ନିଶ୍ଚୟ ପକ୍କା ଓକେ କନଫର୍ମ ଦେଖାନ୍ତୁ ଦେଖାଅ hau agyan chaliba nischaya
yes_fill = କରନ୍ତୁ କର ଦିଅନ୍ତୁ ଦିଅ ଅଛି ଆଜ୍ଞା ପ୍ଲିଜ karantu diantu achhi
no = ନା ନାହିଁ ନାଇଁ ନାହି ନୁହେଁ ଭୁଲ ରଦ୍ଦ କ୍ୟାନସଲ ବନ୍ଦ ଥାଉ ନୋ nuhen bhul thau
no_fill = କରନ୍ତୁ ଦରକାର ଧନ୍ୟବାଦ ଥ୍ୟାଙ୍କସ ଟ୍ରିପ ଆଜ୍ଞା ପ୍ଲିଜ darkar dhanyabad
cancel = କ୍ୟାନସଲ କ୍ୟାନ୍ସଲ ରଦ୍ଦ ବନ୍ଦ ଥାଉ cancel raddo thau
cancel_first = କ୍ୟାନସଲ କ୍ୟାନ୍ସଲ ରଦ୍ଦ cancel
thanks = ଧନ୍ୟବାଦ ଥ୍ୟାଙ୍କସ ସୁପର ବଢିଆ ଭଲ ଓକେ ଭାଇ ଭଉଣୀ ସାର ବାସ ଏତିକି ହୋଇଗଲା dhanyabad badhia
thanks_only = ଧନ୍ୟବାଦ ଥ୍ୟାଙ୍କସ ସୁପର dhanyabad
trip = ଟ୍ରିପ ଯାତ୍ରା ବୁଲା ପ୍ଲାନ ଇଟିନେରାରି jatra
delete = ଡିଲିଟ ହଟାନ୍ତୁ ହଟାଅ ଲିଭାନ୍ତୁ delete
save = ସେଭ
ref = ଏହା ଏହାକୁ ଏଇଟା ଏଇଟାକୁ ସେହା ସେଇଟା ସେଇଟାକୁ ଏହାର eita seita
block = ହୋଟେଲ ଖାଇବା ଟିକେଟ ମ୍ୟାପ ଜାଗା ବଜେଟ ବସ ଟ୍ରେନ ଟ୍ୟାକ୍ସି ଅଟୋ ବିଚ ବିମାନ ଏୟାରପୋର୍ଟ ବର୍ଷା ପାଗ ଖୋଲନ୍ତୁ ଦେଖାନ୍ତୁ ବୁକ ଆଜି କାଲି barsha
request = କରନ୍ତୁ କରିବା ବନାନ୍ତୁ ପ୍ଲାନ ବୁକ ବୁକିଂ କନଫର୍ମ ଆରମ୍ଭ banantu
start = ଆରମ୍ଭ ଷ୍ଟାର୍ଟ ସେଥିରୁ ଏଥିରୁ କରନ୍ତୁ କରିବା ପ୍ଲାନ ଭଲ ପ୍ଲିଜ kariba
origin_start = କେଉଁଠୁ କୋଉଠୁ ଆରମ୍ଭ ଷ୍ଟାର୍ଟ ବାହାରିବା keunthu
when = କେବେ ତାରିଖ ଦିନ kebe
skip_filler = ମୁଁ ମୋର ମତେ ଏବେ ସହର ଜାଗା ଜଣା ଏହା ସେହା ସିଟି ଯିବି କହିବି ଟିକେ ଥାଉ ନାହିଁ ଠିକ mate ebe
skip_phrases+ = ଜଣା ନାହିଁ; ମତେ ଜଣା ନାହିଁ; ମନେ ନାହିଁ; ଥାଉ ଥାଉ; ଏବେ ନୁହେଁ; ପରେ ଦେଖିବା; ସ୍କିପ; jana nahin; thau ebe
zero+ = କେହି ନାହାନ୍ତି; ପିଲା ନାହାନ୍ତି; କେହି ନାହିଁ; ନାହାନ୍ତି; ନା; kehi nahanti
cancel_phrases+ = ଏବେ ନୁହେଁ; ବୁକିଂ ରଦ୍ଦ; ବୁକିଂ କ୍ୟାନସଲ; ବନ୍ଦ କରନ୍ତୁ; ଥାଉ ଥାଉ; booking cancel; banda karantu
decide_phrases+ = ଆପଣ ହିଁ ଠିକ କରନ୍ତୁ; ଆପଣ ଦେଖନ୍ତୁ; ଯାହା ବି ଚଳିବ; ଯେକୌଣସି ଚଳିବ; ଆପଣଙ୍କ ଇଚ୍ଛା; jaha bi chaliba; apananka ichha
positive_phrases+ = କରିଦିଅନ୍ତୁ; ଆରମ୍ଭ କରିବା; ଚାଲ ଯିବା; ହଁ କରନ୍ତୁ; karidiantu; chala jiba
do = କରନ୍ତୁ କରିବା ରଖନ୍ତୁ ବନାନ୍ତୁ ଯିବା banantu jiba
change = ବଦଳାନ୍ତୁ ବଦଳାଅ ପରିବର୍ତ୍ତନ badalantu
wait = ଆଉ ରୁହନ୍ତୁ ରୁହ ruhantu
go_out = ବୁଲିବାକୁ ବୁଲିବା ବୁଲିଯିବା
go_out_weak = ବାହାରକୁ ବାହାରେ
wish = ଯିବାକୁ ଯିବା ଯିବି ମନ ଇଚ୍ଛା
go_filler = ମୁଁ ମୋର ମତେ ଆମେ କୁଆଡେ କୌଣସିଠାକୁ ଟିକେ ହେଉଛି ଅଛି ଚାହୁଁଛି ଆଜି
go_question = କେଉଁଠି କେଉଁଠାକୁ କଣ କେବେ କେଉଁ କେମିତି ଦେଖାନ୍ତୁ ଖୋଲନ୍ତୁ ଜାଗା
nb_trip = ଟ୍ରିପ ଯାତ୍ରା ଟୁର ଦୂର ଦୂରକୁ
nb_near = ପାଖରେ ପାଖାପାଖି ନିକଟରେ ପାଖ
nb_no = ନା ନାହିଁ ନୁହେଁ
nb_filler = ହିଁ
half = ଅଧା
full = ପୁରା ସାରା
day = ଦିନ
day_filler = ଦରକାର
city_filler = ଅଛି ଏବେ ସହର ରେ
other_intent = ପାଣିପାଗ ବର୍ଷା
filler = ଏହା ସେହା ଆପଣ ଏବେ ପରେ ପ୍ଲିଜ ଦୟାକରି ବିବରଣୀ ସବୁ କୁ apana
ac = ଏସି କ୍ଲାସ ଟାୟାର
age = ବୟସ
year = ବର୍ଷ
airline_filler = ଏୟାରଲାଇନ ଫ୍ଲାଇଟ ଦରକାର ଯେକୌଣସି କେବଳ darkar
all = ସବୁ ତିନୋଟିଯାକ sabu
morning = ସକାଳେ ସକାଳ ଭୋର sakale bhor
afternoon = ଖରାବେଳେ ଖରାବେଳ ଦିନବେଳା kharabele
evening = ସନ୍ଧ୍ୟାରେ ସନ୍ଧ୍ୟା ସଞ୍ଜ sandhyare sanja
night = ରାତିରେ ରାତି ନାଇଟ ratire
book = ବୁକ ବୁକିଂ
cheap = ବଜେଟ ଚିପ ଶସ୍ତା କମ shasta
decide = ଇଚ୍ଛା ଯାହା ଠିକ
dont_know = ଜଣା jana
name = ନାଁ ନାମ ନେମ
airline = ଏୟାରଲାଇନ
class = କ୍ଲାସ କୋଚ ସ୍ଲିପର ଟାୟାର
number = ନମ୍ବର
passenger = ଯାତ୍ରୀ ଯାତ୍ରୀମାନଙ୍କ ପାସେଞ୍ଜର jatri
phone = ଫୋନ ମୋବାଇଲ
room = ରୁମ ବଖରା କୋଠରୀ bakhara
tatkal = ତତ୍କାଳ
time = ସମୟ ଟାଇମ samaya
lead_link = ର ଙ୍କ ଙ୍କର
luxury = ଲକ୍ଜରୀ ଆଳିଶାନ ପ୍ରିମିୟମ
name_extra = ଭାଇ ଭଉଣୀ କେବଳ
name_filler = ମୋର ମୁଁ ପ୍ରଥମ ଦ୍ୱିତୀୟ ନାଁ ଯାତ୍ରୀ ପିଲା ପୁଅ ଝିଅ ଅଟେ
not_ours = ଅଟୋ ଉବର ଓଲା କ୍ୟାବ ଟେବୁଲ ଟ୍ୟାକ୍ସି ରେଷ୍ଟୁରାଣ୍ଟ
double = ଡବଲ
triple = ଟ୍ରିପଲ
sleeper = ସ୍ଲିପର
star = ଷ୍ଟାର
first = ଫାଷ୍ଟ ପ୍ରଥମ ଏକ prathama
second = ସେକେଣ୍ଡ ଦ୍ୱିତୀୟ ଦୁଇ dwitiya
third = ଥାର୍ଡ ତୃତୀୟ ତିନି trutiya
three = ତିନି ଥ୍ରୀ tini
four = ଚାରି ଫୋର
five = ପାଞ୍ଚ ଫାଇଭ
flight = ଫ୍ଲାଇଟ ବିମାନ ଉଡାଜାହାଜ bimana
train = ଟ୍ରେନ ରେଳଗାଡି
hotel = ହୋଟେଲ ରହିବା
services = ସର୍ଭିସ ସେବା
travellers = ଯାତ୍ରୀ ନାଁ ବୟସ ଲୋକ jatri
purpose+ = event: ହ୍ୟାକାଥନ ଇଭେଣ୍ଟ କାର୍ଯ୍ୟକ୍ରମ କନଫରେନ୍ସ ସେମିନାର ବାହାଘର ବିବାହ ୱର୍କସପ ଇଣ୍ଟରଭ୍ୟୁ ପରୀକ୍ଷା; business: କାମ ବିଜନେସ ବେପାର ମିଟିଂ ଅଫିସ କ୍ଲାଏଣ୍ଟ; pilgrimage: ମନ୍ଦିର ଦର୍ଶନ ତୀର୍ଥ ପୂଜା; leisure: ବୁଲିବା ବୁଲି ଛୁଟି ଟୁର ହଲିଡେ
labels+ = hackathon: ହ୍ୟାକାଥନ; conference: କନଫରେନ୍ସ; wedding: ବାହାଘର ବିବାହ; workshop: ୱର୍କସପ; interview: ଇଣ୍ଟରଭ୍ୟୁ; exam: ପରୀକ୍ଷା; event: ଇଭେଣ୍ଟ; work: କାମ; office: ଅଫିସ; meeting: ମିଟିଂ; client: କ୍ଲାଏଣ୍ଟ; business: ବିଜନେସ ବେପାର; seminar: ସେମିନାର
purpose_skip+ = ଜଣା ନାହିଁ; କିଛି ନାହିଁ; ଥାଉ; ପରେ; ସ୍କିପ; ନା
"""

_NUMBER_LIST = (
    "ଶୂନ ଏକ ଦୁଇ ତିନି ଚାରି ପାଞ୍ଚ ଛଅ ସାତ ଆଠ ନଅ ଦଶ ଏଗାର ବାର ତେର ଚଉଦ ପନ୍ଦର ଷୋହଳ ସତର ଅଠର ଉଣେଇଶ କୋଡ଼ିଏ "
    "ଏକୋଇଶ ବାଇଶ ତେଇଶ ଚବିଶ ପଚିଶ ଛବିଶ ସତେଇଶ ଅଠେଇଶ ଅଣତିରିଶ ତିରିଶ ଏକତିରିଶ ବତିଶ ତେତିଶ ଚଉତିରିଶ ପଞ୍ଚତିରିଶ ଛତିଶ ସଇଁତିରିଶ ଅଠତିରିଶ ଅଣଚାଳିଶ ଚାଳିଶ "
    "ଏକଚାଳିଶ ବୟାଳିଶ ତେୟାଳିଶ ଚଉରାଳିଶ ପଇଁଚାଳିଶ ଛୟାଳିଶ ସତଚାଳିଶ ଅଠଚାଳିଶ ଅଣଚାଶ ପଚାଶ "
    "ଏକାବନ ବାଉନ ତେପନ ଚଉବନ ପଞ୍ଚାବନ ଛପନ ସତାବନ ଅଠାବନ ଅଣଷଠି ଷାଠିଏ ଏକଷଠି ବାଷଠି ତେଷଠି ଚଉଷଠି ପଞ୍ଚଷଠି ଛଅଷଠି ସତଷଠି ଅଠଷଠି ଅଣସ୍ତରି ସତୁରି "
    "ଏକସ୍ତରି ବାସ୍ତରି ତେସ୍ତରି ଚଉସ୍ତରି ପଞ୍ଚସ୍ତରି ଛଅସ୍ତରି ସତସ୍ତରି ଅଠସ୍ତରି ଅଣାଅଶୀ ଅଶୀ ଏକାଅଶୀ ବୟାଅଶୀ ତେୟାଅଶୀ ଚଉରାଅଶୀ ପଞ୍ଚାଅଶୀ ଛୟାଅଶୀ ସତାଅଶୀ ଅଠାଅଶୀ ଅଣାନବେ ନବେ "
    "ଏକାନବେ ବୟାନବେ ତେୟାନବେ ଚଉରାନବେ ପଞ୍ଚାନବେ ଛୟାନବେ ସତାନବେ ଅଠାନବେ ଅନେଶ୍ୱତ ଶହେ").split()
_NUMBERS = "\n".join(f"{n} = {w}" for n, w in enumerate(_NUMBER_LIST))


def _numbers() -> dict:
    out = numbers_table(_NUMBERS)
    out.update({"କୋଡିଏ": 20, "tini": 3, "pancha": 5, "pandara": 15, "kodie": 20, "pachisha": 25, "pachasha": 50})
    return out


globals().update(build(
    "od", _TEXT, _WORDS, _numbers(), lang_name="Odia",
    months="ଜାନୁଆରୀ, ଫେବୃଆରୀ, ମାର୍ଚ୍ଚ, ଅପ୍ରେଲ, ମଇ, ଜୁନ, ଜୁଲାଇ, ଅଗଷ୍ଟ, ସେପ୍ଟେମ୍ବର, ଅକ୍ଟୋବର, ନଭେମ୍ବର, ଡିସେମ୍ବର",
    month_words="""
1 = ଜାନୁୟାରୀ
2 = ଫେବୃୟାରୀ
3 = ମାର୍ଚ
4 = ଏପ୍ରିଲ
""",
    days="""
0 = ଆଜି aji
1 = କାଲି
2 = ପହରଦିନ paharadina
""",
    multipliers="""
1000 = ହଜାର
100000 = ଲକ୍ଷ ଲାଖ lakhya
10000000 = କୋଟି
""",
    airlines="IndiGo: ଇଣ୍ଡିଗୋ; Air India: ଏୟାର ଇଣ୍ଡିଆ; SpiceJet: ସ୍ପାଇସଜେଟ; Vistara: ଭିସ୍ତାରା; Akasa Air: ଆକାସା ଏୟାର; "
             "Air India Express: ଏୟାର ଇଣ୍ଡିଆ ଏକ୍ସପ୍ରେସ; Alliance Air: ଆଲାଏନ୍ସ ଏୟାର",
))

ROUNDTRIP = [("yes", "ହଁ, ଠିକ ଅଛି।", None), ("no", "ନା, ନାହିଁ।", None), ("cancel", "ବୁକିଂ କ୍ୟାନସଲ କରନ୍ତୁ।", None),
             ("number", "ପାଞ୍ଚ ଜଣ।", 5), ("date", "ପଚିଶ ଡିସେମ୍ବର।", (25, 12)),
             ("travel", "ଜୟପୁରକୁ ଗୋଟେ ଟ୍ରିପ ପ୍ଲାନ କରନ୍ତୁ।", None)]
SPEAK = [("travel", "Plan a trip to Jaipur", "ଜୟପୁରକୁ ଗୋଟେ ଟ୍ରିପ ପ୍ଲାନ କରନ୍ତୁ"),
         ("date", "25 December to 2 January", "ପଚିଶ ଡିସେମ୍ବରରୁ ଦୁଇ ଜାନୁଆରୀ"),
         ("people", "Two adults, no children", "ଦୁଇ ଜଣ ବଡ, ପିଲା ନାହାନ୍ତି"),
         ("budget", "Budget fifty thousand", "ବଜେଟ ପଚାଶ ହଜାର"), ("yes", "Yes, fine", "ହଁ, ଠିକ ଅଛି"),
         ("no", "No", "ନା, ନାହିଁ"), ("weather", "Will it rain tomorrow?", "କାଲି ବର୍ଷା ହେବ କି"),
         ("nearby", "Is there a good restaurant nearby?", "ପାଖରେ କୌଣସି ଭଲ ରେଷ୍ଟୁରାଣ୍ଟ ଅଛି କି"),
         ("map", "Show it on the map", "ମ୍ୟାପରେ ଦେଖାନ୍ତୁ"), ("cancel", "Cancel the booking", "ବୁକିଂ କ୍ୟାନସଲ କରନ୍ତୁ"),
         ("unclear", "I don't get this (should be asked again)", "ମୁଁ ଏହା ବୁଝିପାରିଲି ନାହିଁ")]
CHECKS = {
    "yes": ["ହଁ", "ହଉ", "ଠିକ", "ହଁ ଠିକ ଅଛି", "ଆଜ୍ଞା", "chaliba", "ନିଶ୍ଚୟ"],
    "no": ["ନା", "ନାହିଁ", "ନୁହେଁ", "ନା ନାହିଁ", "nuhen"],
    "cancel": ["କ୍ୟାନସଲ", "ରଦ୍ଦ", "ବୁକିଂ କ୍ୟାନସଲ କରନ୍ତୁ"],
    "unknown": ["କଣ କହୁଛନ୍ତି", "ବର୍ଷା ହେବ କି", "blah blah"],
    "numbers": [("ପାଞ୍ଚ", 5), ("ଦଶ", 10), ("ପଚିଶ", 25), ("ତିନି", 3), ("ଶହେ", 100)],
    "budget": [("50 ହଜାର", 50000), ("2 ଲକ୍ଷ", 200000), ("ପଚାଶ ହଜାର", 50000)],
    "months": [("ଡିସେମ୍ବର", 12), ("ଜାନୁଆରୀ", 1), ("ମାର୍ଚ୍ଚ", 3)],
    "days": [("ଆଜି", 0), ("କାଲି", 1), ("ପହରଦିନ", 2)],
    "zero": "କେହି ନାହାନ୍ତି", "not_city": "ଜଣା ନାହିଁ",
}
