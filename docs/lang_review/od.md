# Odia (od) strings for review

From `backend/voice/lang_packs/od.py`. **Not reviewed by a native speaker.** Voice: `aayan_hi_conversational`.
Please check: is it the way people speak (not bookish), is it short, and do the word lists have the words you
would say? The Roman column is a letter-by-letter reading aid. `{x}` is filled in while the app runs.

## Fixed replies

| key | English meaning | Odia | Roman (approx.) |
|---|---|---|---|
| booking_flow:ALREADY | Your request {no} is already saved. | ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ {no} ଆଗରୁ ସେଭ ଅଛି। | aapanangka rikeshta {no} aagaru sebha achhi |
| booking_flow:CANCELLED | Okay. | ହଉ। | hau |
| booking_flow:DONE | This is a test for now. Nothing was sent. | ଏହା ଏବେ କେବଳ ଟେଷ୍ଟ। କିଛି ପଠାଯାଇନାହିଁ। | ehaa ebe kebala teshta kichhi pathaayaainaahin |
| booking_flow:SAVED | Your request is saved: {no}. This is a test for now; it was not sent to the partner. | ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ ସେଭ ହୋଇଗଲା: {no}। ଏହା ଏବେ ଟେଷ୍ଟ, ପାର୍ଟନରଙ୍କୁ ପଠାଯାଇନାହିଁ। | aapanangka rikeshta sebha hoigalaa: {no} ehaa ebe teshta, paartanarangku pathaayaainaahin |
| booking_flow:SENDING | Your request is saved: {no}. We are sending it to the partner. | ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ ସେଭ ହୋଇଗଲା: {no}। ପାର୍ଟନରଙ୍କୁ ପଠାଉଛୁ। | aapanangka rikeshta sebha hoigalaa: {no} paartanarangku pathaauchhu |
| booking_flow:SEND_FAILED | Your request is saved ({no}), but sending it to the partner failed. We will try again. | ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ ସେଭ ହେଲା ({no}), କିନ୍ତୁ ପାର୍ଟନରଙ୍କୁ ପଠାଇହେଲା ନାହିଁ। ପୁଣି ଚେଷ୍ଟା କରିବୁ। | aapanangka rikeshta sebha helaa ({no}), kintu paartanarangku pathaaihelaa naahin puni cheshtaa karibu |
| booking_flow:SENT | Your request is saved: {no}. It has been sent to the partner; they will contact you within {hours} hours. | ଆପଣଙ୍କ ରିକ୍ୱେଷ୍ଟ ସେଭ ହେଲା: {no}। ପାର୍ଟନରଙ୍କୁ ପଠାଇଦେଲୁ, {hours} ଘଣ୍ଟା ଭିତରେ ସେମାନେ କଲ କରିବେ। | aapanangka rikeshta sebha helaa: {no} paartanarangku pathaaidelu, {hours} ghantaa bhitare semaane kala karibe |
| voice.agent:DECLINE_REPLY | I can only help with your trip. | ମୁଁ କେବଳ ଆପଣଙ୍କ ଟ୍ରିପରେ ସାହାଯ୍ୟ କରିପାରିବି। | mun kebala aapanangka tripare saahaay karipaaribi |
| tour_guide_service:VOICE_NOTE | Details may vary. | ବିବରଣୀ ବଦଳିପାରେ। | bibaranee badalipaare |
| tour_guide_service:VOICE_NO_FACTS | I couldn't find reliable info right now. | ଏବେ ପକ୍କା ଖବର ମିଳିଲା ନାହିଁ। | ebe pakkaa khabara mililaa naahin |
| voice.agent:ACK_REPLY | Okay. | ହଉ। | hau |
| voice.agent:ANSWER_FAILED | I couldn't get an answer right now, please ask again in a moment. | ଏବେ ଉତ୍ତର ମିଳିଲା ନାହିଁ, ଟିକେ ପରେ ପଚାରନ୍ତୁ। | ebe uttara mililaa naahin, tike pare pachaarantu |
| voice.agent:CANCELLED_REPLY | Okay, no trip was created. Nothing was saved. | ହଉ, ଟ୍ରିପ ବନାଉନାହୁଁ। କିଛି ସେଭ ହୋଇନାହିଁ। | hau, tripa banaaunaahun kichhi sebha hoinaahin |
| voice.agent:CONFIRMED_REPLY | Creating your trip. | ଆପଣଙ୍କ ଟ୍ରିପ ବନାଉଛୁ। | aapanangka tripa banaauchhu |
| voice.agent:DATE_AGAIN | Okay, from which date to which date? | ହଉ, କେଉଁ ତାରିଖରୁ କେଉଁ ତାରିଖ ଯାଏଁ? | hau, keun taarikharu keun taarikha yaaen? |
| voice.agent:DAYS_LENGTH | , {n} days | , {n} ଦିନ | , {n} dina |
| voice.agent:DELETE_REPLY | To delete a trip, please tap the delete button yourself, carefully. | ଟ୍ରିପ ଡିଲିଟ କରିବାକୁ, ଦେଖି ଡିଲିଟ ବଟନ ଆପଣ ନିଜେ ଦବାନ୍ତୁ। | tripa dilita karibaaku, dekhi dilita batana aapana nije dabaantu |
| voice.agent:EDIT_UNSUPPORTED_REPLY | I can't change an existing trip by voice yet. You can edit it on the trip screen with Swap or Optimize Day, add a place from the map with Add to Itinerary, or I can plan a new trip. | ଥିବା ଟ୍ରିପ ଏବେ ଭଏସରେ ବଦଳାଇହେବ ନାହିଁ। ଟ୍ରିପ ସ୍କ୍ରିନରେ ସ୍ୱାପ କିମ୍ବା ଅପ୍ଟିମାଇଜ ଡେ ବ୍ୟବହାର କରନ୍ତୁ, ମ୍ୟାପରୁ ଜାଗା ଯୋଡନ୍ତୁ, ନହେଲେ ନୂଆ ଟ୍ରିପ ପ୍ଲାନ କରିବା। | thibaa tripa ebe bhaesare badalaaiheba naahin tripa skrinare saapa kimbaa aptimaaija de bbahaara karantu, maaparu jaagaa yodantu, nahele nooaa tripa plaana karibaa |
| voice.agent:FALLBACK_BY_LANG | Sorry, I didn't get that. Please say it again. | ସରି, ବୁଝିପାରିଲି ନାହିଁ। ପୁଣି କୁହନ୍ତୁ। | sari, bujhipaarili naahin puni kuhantu |
| voice.agent:NOTHING_CHANGED | Okay, nothing changed. | ହଉ, କିଛି ବଦଳାଇନାହୁଁ। | hau, kichhi badalaainaahun |
| voice.agent:NOTHING_TO_CONFIRM | There's nothing to confirm right now. | ଏବେ କନଫର୍ମ କରିବା ଭଳି କିଛି ନାହିଁ। | ebe kanapharma karibaa bhali kichhi naahin |
| voice.agent:ORIGIN_SKIPPED | Okay, without a starting city. | ହଉ, ବାହାରିବା ସହର ନନେଇ କରୁଛୁ। | hau, baahaaribaa sahara nanei karuchhu |
| voice.agent:PLAN_ACCEPTED | Okay, we'll start from the checked plan. | ହଉ, ଚେକ ହୋଇଥିବା ପ୍ଲାନରୁ ଆରମ୍ଭ କରିବା। | hau, cheka hoithibaa plaanaru aarambha karibaa |
| voice.agent:PLAN_OFFER | There's a checked plan for {name}. Shall we start with it? | {name} ପାଇଁ ଗୋଟେ ଚେକ ହୋଇଥିବା ପ୍ଲାନ ଅଛି। ସେଥିରୁ ଆରମ୍ଭ କରିବା? | {name} paain gote cheka hoithibaa plaana achhi sethiru aarambha karibaa? |
| voice.agent:READY_REPLY | All details are on the review page. Check them and tap Proceed, or say yes. | ସବୁ ବିବରଣୀ ରିଭ୍ୟୁ ପେଜରେ ଅଛି। ଦେଖି ପ୍ରୋସିଡ ଦବାନ୍ତୁ, ନହେଲେ ହଁ କୁହନ୍ତୁ। | sabu bibaranee ribhu pejare achhi dekhi prosida dabaantu, nahele han kuhantu |
| voice.agent:REPLACED_NOTE | I dropped the previous trip draft. | ପୁରୁଣା ଟ୍ରିପ ଡ୍ରାଫ୍ଟ ହଟାଇଦେଲୁ। | purunaa tripa draaphta hataaidelu |
| voice.agent:TRY_LATER_REPLY | I can't answer right now, please try again in a little while. | ଏବେ କହିହେବ ନାହିଁ, ଟିକେ ପରେ ଚେଷ୍ଟା କରନ୍ତୁ। | ebe kahiheba naahin, tike pare cheshtaa karantu |
| voice.agent:UNCLEAR_REPLY | Samajh nahi aaya, phir se boliye. | ବୁଝିପାରିଲି ନାହିଁ, ପୁଣି କୁହନ୍ତୁ। | bujhipaarili naahin, puni kuhantu |
| voice.booking_voice:AGE_GUESS | Is the age {age}? Is that right? | ବୟସ {age}? | basa {age}? |
| voice.booking_voice:AIRLINE_ASK | {name} airline? Is that right? | {name} ଏୟାରଲାଇନ? | {name} eaaralaaina? |
| voice.booking_voice:DECIDE_OFFER | Shall I take it as 'you decide'? | ଏହାକୁ 'ଆପଣ ହିଁ ଠିକ କରନ୍ତୁ' ବୋଲି ଧରିବୁ? | ehaaku 'aapana hin thika karantu' boli dharibu? |
| voice.booking_voice:NAME_UNCLEAR | I didn't get the name. Please say it again, or type it on the screen. | ନାଁ ବୁଝିପାରିଲି ନାହିଁ। ପୁଣି କୁହନ୍ତୁ, ନହେଲେ ସ୍କ୍ରିନରେ ଟାଇପ କରନ୍ତୁ। | naan bujhipaarili naahin puni kuhantu, nahele skrinare taaipa karantu |
| voice.booking_voice:NO_TRIP | Please open a trip first. | ଆଗେ ଗୋଟେ ଟ୍ରିପ ଖୋଲନ୍ତୁ। | aage gote tripa kholantu |
| voice.booking_voice:RESUMED | Continuing the booking: | ବୁକିଂ ଆଗକୁ ଚଲାଉଛୁ: | bukim aagaku chalaauchhu: |
| voice.booking_voice:SAY_NAME | Please say the correct name. | ଠିକ ନାଁ କୁହନ୍ତୁ। | thika naan kuhantu |
| voice.booking_voice:SCREEN_HINT | You can also tap a button on the screen. | ସ୍କ୍ରିନର ବଟନ ବି ଦବାଇପାରିବେ। | skrinara batana bi dabaaipaaribe |
| voice.booking_voice:TYPE_HINT | You can also type it on the screen. | ସ୍କ୍ରିନରେ ଟାଇପ ବି କରିପାରିବେ। | skrinare taaipa bi karipaaribe |
| voice.booking_voice:TYPE_ONLY | Please type it on the screen. | ସ୍କ୍ରିନରେ ଟାଇପ କରନ୍ତୁ। | skrinare taaipa karantu |
| voice.booking_voice:UNCLEAR | I didn't get that. | ବୁଝିପାରିଲି ନାହିଁ। | bujhipaarili naahin |
| voice.draft:AREA_GIVE_UP | I couldn't find {name} either, so we'll go on without an area. | {name} ବି ମିଳିଲା ନାହିଁ, ତେଣୁ ଏରିଆ ଛାଡି କରୁଛୁ। | {name} bi mililaa naahin, tenu eriaa chhaadi karuchhu |
| voice.draft:AREA_RETRY | I couldn't find {name} near {city}. Say the area again, or say skip? | {city} ପାଖରେ {name} ମିଳିଲା ନାହିଁ। ଏରିଆ ପୁଣି କୁହନ୍ତୁ, ନା ସ୍କିପ କହିବେ? | {city} paakhare {name} mililaa naahin eriaa puni kuhantu, naa skipa kahibe? |
| voice.draft:NEAR_AREA | , near {area} | , {area} ପାଖରେ | , {area} paakhare |
| voice.draft:ORIGIN_CHECK | Starting from {name}? Is that right? | {name} ରୁ ବାହାରୁଛନ୍ତି? | {name} ru baahaaruchhanti? |
| voice.draft:ORIGIN_GIVE_UP | I couldn't find {name} either, so we'll go on without a starting city. | {name} ବି ମିଳିଲା ନାହିଁ, ତେଣୁ ବାହାରିବା ସହର ଛାଡି କରୁଛୁ। | {name} bi mililaa naahin, tenu baahaaribaa sahara chhaadi karuchhu |
| voice.draft:ORIGIN_RETRY | I couldn't find {name}. Say it again, or say skip? | {name} ମିଳିଲା ନାହିଁ। ପୁଣି କୁହନ୍ତୁ, ନା ସ୍କିପ କହିବେ? | {name} mililaa naahin puni kuhantu, naa skipa kahibe? |
| voice.draft:ORIGIN_SAME | Starting from {name} and going to {name}? Is that right? | {name} ରୁ {name} କୁ ହିଁ ଯିବେ? | {name} ru {name} ku hin yibe? |
| voice.draft:OWN_PURPOSE | for your {text} | ଆପଣଙ୍କ {text} ପାଇଁ | aapanangka {text} paain |
| voice.draft:READBACK | {start} to {end}, {nights}{why}. Is that right? | {start} ରୁ {end}, {nights}{why}। ଠିକ ଅଛି? | {start} ru {end}, {nights}{why} thika achhi? |
| voice.draft:READBACK_FROM | {frm} to {to}, {start} to {end}, {nights}, {who}{why}. Is that right? | {frm} ରୁ {to}, {start} ରୁ {end}, {nights}, {who}{why}। ଠିକ ଅଛି? | {frm} ru {to}, {start} ru {end}, {nights}, {who}{why} thika achhi? |
| voice.draft:SUMMARY | {dest}{origin}, {start} to {end}, {who}, budget ₹{budget:,}. Confirm saves what's on the review page. A trip can't be undone by voice. | {dest}{origin}, {start} ରୁ {end}, {who}, ବଜେଟ ₹{budget:,}। କନଫର୍ମ କଲେ ରିଭ୍ୟୁ ପେଜର ବିବରଣୀ ସେଭ ହେବ। ଭଏସରେ ଟ୍ରିପ ଫେରାଇହେବ ନାହିଁ। | {dest}{origin}, {start} ru {end}, {who}, bajeta ₹{budget:,} kanapharma kale ribhu pejara bibaranee sebha heba bhaesare tripa pheraaiheba naahin |
| voice.pages:NO_TRIP_REPLY | No trip is open, opening your trips. | କୌଣସି ଟ୍ରିପ ଖୋଲା ନାହିଁ, ଆପଣଙ୍କ ଟ୍ରିପଗୁଡିକ ଖୋଲୁଛୁ। | kaunasi tripa kholaa naahin, aapanangka tripagudika kholuchhu |
| voice.pages:WHICH_PAGE_REPLY | Which page should I open? | କେଉଁ ପେଜ ଖୋଲିବୁ? | keun peja kholibu? |
| voice.pipeline:EMPTY_BY_LANG | I didn't hear anything. Please say it again. | କିଛି ଶୁଣାଗଲା ନାହିଁ। ପୁଣି କୁହନ୍ତୁ। | kichhi shunaagalaa naahin puni kuhantu |
| voice.tools.actions:ASK_WHICH | Which one: {names}? | କେଉଁଟା: {names}? | keuntaa: {names}? |
| voice.tools.actions:DAY_TAG | {title} (day {n}) | {title} (ଦିନ {n}) | {title} (dina {n}) |
| voice.tools.lookups:DAY_ON | On {day} {mon} | {day} {mon} ରେ | {day} {mon} re |
| voice.tools.lookups:MAPS_UNAVAILABLE | Map search isn't available right now. | ମ୍ୟାପ ସର୍ଚ୍ଚ ଏବେ ଉପଲବ୍ଧ ନାହିଁ। | maapa sarchcha ebe upalabdha naahin |
| voice.tools.lookups:NEARBY_FOUND | {Plural} {where}: {names}. Showing them on the map. | {where} ଏହି {Plural} ମିଳିଲା: {names}। ମ୍ୟାପରେ ଦେଖାଉଛୁ। | {where} ehi {Plural} mililaa: {names} maapare dekhaauchhu |
| voice.tools.lookups:NEARBY_NONE | I couldn't find {plural} {where}. | {where} କୌଣସି {plural} ମିଳିଲା ନାହିଁ। | {where} kaunasi {plural} mililaa naahin |
| voice.tools.lookups:NO_LOCATION | I couldn't get your location. Please turn location on. | ଆପଣଙ୍କ ଲୋକେସନ ମିଳିଲା ନାହିଁ। ଲୋକେସନ ଅନ କରନ୍ତୁ। | aapanangka lokesana mililaa naahin lokesana ana karantu |
| voice.tools.lookups:NO_SUCH_TRIP | I couldn't find a trip like that. | ସେଭଳି ଟ୍ରିପ ଦେଖାଗଲା ନାହିଁ। | sebhali tripa dekhaagalaa naahin |
| voice.tools.lookups:RAIN_CHANCE | {p}% chance of rain | ବର୍ଷା ସମ୍ଭାବନା {p}% | barshaa sambhaabanaa {p}% |
| voice.tools.lookups:ROUTE_NONE_STRAIGHT | {unavailable} In a straight line it's {straight}. | {unavailable} ସିଧା ଦୂରତା {straight}। | {unavailable} sidhaa doorataa {straight} |
| voice.tools.lookups:ROUTE_UNAVAILABLE | Routes aren't available right now. | ରୁଟ ଏବେ ମିଳୁନାହିଁ। | ruta ebe milunaahin |
| voice.tools.lookups:TEMP_HIGH | high {t}°C | ସର୍ବାଧିକ ତାପମାତ୍ରା {t}°C | sarbaadhika taapamaatraa {t}°C |
| voice.tools.lookups:TRAVEL_REPLY | {name} is {dist} from your location, {dur} {words}. | {name} ଆପଣଙ୍କ ଲୋକେସନରୁ {dist}, {words} {dur} ଲାଗିବ। | {name} aapanangka lokesanaru {dist}, {words} {dur} laagiba |
| voice.tools.lookups:WEATHER_REPLY | {when} in {name}: {parts}. | {when} {name} ରେ {parts}। | {when} {name} re {parts} |
| voice.tools.lookups:WHERE_HERE | around you | ଆପଣଙ୍କ ଆଖପାଖରେ | aapanangka aakhapaakhare |
| voice.tools.lookups:WHERE_NEAR | near {spoken} | {spoken} ପାଖରେ | {spoken} paakhare |
| voice.tools.lookups:WHICH_MONTH | the {mo} one | {mo} ମାସର | {mo} maasara |
| voice.tools.smart:ONE_STOP | one stop | ଗୋଟେ ଜାଗା | gote jaagaa |
| booking_flow:ERRORS[services_empty] | Pick at least one: flight, train or hotel. | ଫ୍ଲାଇଟ, ଟ୍ରେନ, ହୋଟେଲ: ଅତି କମରେ ଗୋଟେ ବାଛନ୍ତୁ। | phlaaita, trena, hotela: ati kamare gote baachhantu |
| booking_flow:ERRORS[choice_invalid] | I didn't get that. | ବୁଝିପାରିଲି ନାହିଁ। | bujhipaarili naahin |
| booking_flow:ERRORS[name_invalid] | A name can only have letters, 2 to 60 of them. | ନାଁରେ କେବଳ ଅକ୍ଷର ରହିବ, 2 ରୁ 60। | naanre kebala akshara rahiba, 2 ru 60 |
| booking_flow:ERRORS[name_script] | Please write the name in English or Hindi. | ନାଁ ଓଡ଼ିଆ, ଇଂରାଜୀ କିମ୍ବା ହିନ୍ଦୀରେ ଲେଖନ୍ତୁ। | naan odiaa, imraajee kimbaa hindeere lekhantu |
| booking_flow:ERRORS[airline_invalid] | Please say the airline's name in letters only. | ଏୟାରଲାଇନ ନାଁ କେବଳ ଅକ୍ଷରରେ କୁହନ୍ତୁ। | eaaralaaina naan kebala aksharare kuhantu |
| booking_flow:ERRORS[airline_script] | Please write the airline's name in English or Hindi. | ଏୟାରଲାଇନ ନାଁ ଓଡ଼ିଆ, ଇଂରାଜୀ କିମ୍ବା ହିନ୍ଦୀରେ ଲେଖନ୍ତୁ। | eaaralaaina naan odiaa, imraajee kimbaa hindeere lekhantu |
| booking_flow:ERRORS[airline_name_needed] | Which airline? | କେଉଁ ଏୟାରଲାଇନ? | keun eaaralaaina? |
| booking_flow:ERRORS[age_mismatch] | Check and confirm ages that differ from the trip’s adult and child categories. | ଟ୍ରିପର ବଡ ଓ ପିଲାଙ୍କ ସଂଖ୍ୟା ସହ ମେଳ ଖାଉନଥିବା ବୟସ ଦେଖି କନଫର୍ମ କରନ୍ତୁ। | tripara bada o pilaangka samkhaa saha mela khaaunathibaa basa dekhi kanapharma karantu |
| booking_flow:ERRORS[age_invalid] | Please give an age as a whole number from 0 to 110. | ବୟସ 0 ରୁ 110 ଭିତରେ ପୂରା ସଂଖ୍ୟାରେ କୁହନ୍ତୁ। | basa 0 ru 110 bhitare pooraa samkhaare kuhantu |
| booking_flow:ERRORS[rooms_invalid] | Rooms can be 1 to 9. | ରୁମ 1 ରୁ 9 ହୋଇପାରେ। | ruma 1 ru 9 hoipaare |
| booking_flow:ERRORS[phone_invalid] | That number doesn't look right. Please give a 10-digit mobile number starting with 6, 7, 8 or 9. | ସେ ନମ୍ବର ଠିକ ନୁହେଁ। 6, 7, 8 କିମ୍ବା 9 ରୁ ଆରମ୍ଭ ହେଉଥିବା 10 ଅଙ୍କର ମୋବାଇଲ ନମ୍ବର କୁହନ୍ତୁ। | se nambara thika nuhen 6, 7, 8 kimbaa 9 ru aarambha heuthibaa 10 angkara mobaaila nambara kuhantu |
| booking_flow:ERRORS[decide_not_allowed] | I need this one from you. | ଏହା ଆପଣଙ୍କୁ ହିଁ କହିବାକୁ ପଡିବ। | ehaa aapanangku hin kahibaaku padiba |
| booking_flow:ERRORS[stale] | This question has changed. | ସେ ପ୍ରଶ୍ନ ବଦଳିଗଲାଣି। | se prashna badaligalaani |
| booking_flow:ERRORS[trip_past] | This trip is already over. | ଏ ଟ୍ରିପ ସରିଗଲାଣି। | e tripa sarigalaani |
| booking_flow:ERRORS[save_failed] | The request couldn't be saved. Please try again in a little while. | ରିକ୍ୱେଷ୍ଟ ସେଭ ହେଲା ନାହିଁ। ଟିକେ ପରେ ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ। | rikeshta sebha helaa naahin tike pare puni cheshtaa karantu |
| booking_flow:ERRORS[no_travellers] | This trip has no travellers. | ଏ ଟ୍ରିପରେ କେହି ଯାତ୍ରୀ ନାହାନ୍ତି। | e tripare kehi yaatree naahaanti |
| booking_flow:PROMPTS[services] | Flight, train or hotel? Pick one or more. | ଫ୍ଲାଇଟ, ଟ୍ରେନ, ହୋଟେଲ: କଣ ଦରକାର? ଗୋଟେ କିମ୍ବା ଅଧିକ କୁହନ୍ତୁ। | phlaaita, trena, hotela: kana darakaara? gote kimbaa adhika kuhantu |
| booking_flow:PROMPTS[flight_time] | What time for the flight? Morning, afternoon, evening or night? | ଫ୍ଲାଇଟ କେତେବେଳେ? ସକାଳେ, ଖରାବେଳେ, ସନ୍ଧ୍ୟାରେ, ରାତିରେ? | phlaaita ketebele? sakaale, kharaabele, sandhaare, raatire? |
| booking_flow:PROMPTS[flight_airline] | Any particular airline, or the cheapest? | କୌଣସି ଖାସ ଏୟାରଲାଇନ ଦରକାର, ନା ସବୁଠୁ ଶସ୍ତା ଚଳିବ? | kaunasi khaasa eaaralaaina darakaara, naa sabuthu shastaa chaliba? |
| booking_flow:PROMPTS[train_class] | Which train class? Sleeper, 3AC, 2AC or 1AC? | ଟ୍ରେନରେ କେଉଁ କ୍ଲାସ? ସ୍ଲିପର, 3AC, 2AC, ନା 1AC? | trenare keun klaasa? slipara, 3AC, 2AC, naa 1AC? |
| booking_flow:PROMPTS[train_time] | What time for the train? Morning, afternoon, evening or night? | ଟ୍ରେନ କେତେବେଳେ? ସକାଳେ, ଖରାବେଳେ, ସନ୍ଧ୍ୟାରେ, ରାତିରେ? | trena ketebele? sakaale, kharaabele, sandhaare, raatire? |
| booking_flow:PROMPTS[train_tatkal] | Is Tatkal okay? | ତତ୍କାଳ ଚଳିବ? | tatkaala chaliba? |
| booking_flow:PROMPTS[hotel_type] | What kind of hotel? Budget, 3-star or 4-star and above? | କେଉଁଭଳି ହୋଟେଲ? ବଜେଟ, 3-ଷ୍ଟାର, ନା 4-ଷ୍ଟାର ଓ ଉପର? | keunbhali hotela? bajeta, 3-shtaara, naa 4-shtaara o upara? |
| booking_flow:PROMPTS[hotel_rooms] | How many rooms? 1 to 9. | କେତେଟା ରୁମ? 1 ରୁ 9। | ketetaa ruma? 1 ru 9 |
| booking_flow:PROMPTS[name_adult] | Traveller {n}'s name? | ଯାତ୍ରୀ {n} ଙ୍କ ନାଁ କଣ? | yaatree {n} ngka naan kana? |
| booking_flow:PROMPTS[name_child] | Child {n}'s name? | ପିଲା {n} ର ନାଁ କଣ? | pilaa {n} ra naan kana? |
| booking_flow:PROMPTS[travellers_intro] | Now the travellers' names and ages. | ଏବେ ଯାତ୍ରୀମାନଙ୍କ ନାଁ ଓ ବୟସ କୁହନ୍ତୁ। | ebe yaatreemaanangka naan o basa kuhantu |
| booking_flow:PROMPTS[age] | How old is {name}? | {name} ଙ୍କ ବୟସ କେତେ? | {name} ngka basa kete? |
| booking_flow:PROMPTS[age_child_check] | {name} is {age}? This is a child's place. Is that right? | {name} ଙ୍କ ବୟସ {age}? ଏହା ପିଲାଙ୍କ ସିଟ। ଠିକ? | {name} ngka basa {age}? ehaa pilaangka sita thika? |
| booking_flow:PROMPTS[age_adult_check] | {name} is {age}? This is an adult's place. Is that right? | {name} ଙ୍କ ବୟସ {age}? ଏହା ବଡଙ୍କ ସିଟ। ଠିକ? | {name} ngka basa {age}? ehaa badangka sita thika? |
| booking_flow:PROMPTS[phone] | Please give one mobile number, 10 digits. | 10 ଅଙ୍କର ମୋବାଇଲ ନମ୍ବର କୁହନ୍ତୁ। | 10 angkara mobaaila nambara kuhantu |
| booking_flow:PROMPTS[phone_ok] | Number: {digits}. Is that right? | ନମ୍ବର: {digits}। ଠିକ ଅଛି? | nambara: {digits} thika achhi? |
| booking_flow:PROMPTS[review] | Is that right? | ଠିକ ଅଛି ତ? | thika achhi ta? |
| booking_flow:PROMPTS[review_screen] | Please check the details. | ବିବରଣୀ ଦେଖନ୍ତୁ। | bibaranee dekhantu |
| booking_flow:PROMPTS[change] | What should I change? Flight, train, hotel, travellers or phone? | କଣ ବଦଳାଇବେ? ଫ୍ଲାଇଟ, ଟ୍ରେନ, ହୋଟେଲ, ଯାତ୍ରୀ, ନା ଫୋନ? | kana badalaaibe? phlaaita, trena, hotela, yaatree, naa phona? |
| booking_flow:_SPOKEN[morning] | morning | ସକାଳେ | sakaale |
| booking_flow:_SPOKEN[afternoon] | afternoon | ଖରାବେଳେ | kharaabele |
| booking_flow:_SPOKEN[evening] | evening | ସନ୍ଧ୍ୟାରେ | sandhaare |
| booking_flow:_SPOKEN[night] | night | ରାତିରେ | raatire |
| booking_flow:_SPOKEN[any] | any | ଯେକୌଣସି ସମୟରେ | yekaunasi samare |
| booking_flow:_SPOKEN[SL] | sleeper | ସ୍ଲିପର | slipara |
| booking_flow:_SPOKEN[3A] | 3AC | 3AC | 3AC |
| booking_flow:_SPOKEN[2A] | 2AC | 2AC | 2AC |
| booking_flow:_SPOKEN[1A] | 1AC | 1AC | 1AC |
| booking_flow:_SPOKEN[budget] | budget | ବଜେଟ | bajeta |
| booking_flow:_SPOKEN[3star] | 3-star | 3-ଷ୍ଟାର | 3-shtaara |
| booking_flow:_SPOKEN[4plus] | 4-star or above | 4-ଷ୍ଟାର କିମ୍ବା ଉପର | 4-shtaara kimbaa upara |
| booking_flow:_SPOKEN[cheapest] | cheapest | ସବୁଠୁ ଶସ୍ତା | sabuthu shastaa |
| booking_flow:_SPOKEN[tatkal_yes] | Tatkal okay | ତତ୍କାଳ ଚଳିବ | tatkaala chaliba |
| booking_flow:_SPOKEN[tatkal_no] | no Tatkal | ତତ୍କାଳ ନୁହେଁ | tatkaala nuhen |
| booking_flow:_SPOKEN[room] | room | ରୁମ | ruma |
| booking_flow:_SPOKEN[rooms] | rooms | ରୁମ | ruma |
| booking_flow:_SPOKEN[traveller] | traveller | ଯାତ୍ରୀ | yaatree |
| booking_flow:_SPOKEN[travellers] | travellers | ଯାତ୍ରୀ | yaatree |
| booking_flow:_SPOKEN[consent] | Details go to our booking partner. | ବିବରଣୀ ଆମ ବୁକିଂ ପାର୍ଟନରଙ୍କୁ ଯିବ। | bibaranee aama bukim paartanarangku yiba |
| voice.draft:PROBLEMS[place_not_found] | I couldn't find {name} in India. Which place? | {name} ଭାରତରେ ମିଳିଲା ନାହିଁ। କେଉଁ ଜାଗା? | {name} bhaaratare mililaa naahin keun jaagaa? |
| voice.draft:PROBLEMS[date_unclear] | I didn't get the date. | ତାରିଖ ବୁଝିପାରିଲି ନାହିଁ। | taarikha bujhipaarili naahin |
| voice.draft:PROBLEMS[days_range] | A trip can be 1 to 30 days. | ଟ୍ରିପ 1 ରୁ 30 ଦିନର ହୋଇପାରେ। | tripa 1 ru 30 dinara hoipaare |
| voice.draft:PROBLEMS[past_date] | That date has passed. Please say a future date. | ସେ ତାରିଖ ଚାଲିଗଲାଣି। ଆଗାମୀ ତାରିଖ କୁହନ୍ତୁ। | se taarikha chaaligalaani aagaamee taarikha kuhantu |
| voice.draft:PROBLEMS[too_far_ahead] | Trips can start at most a year ahead. | ଟ୍ରିପ ସର୍ବାଧିକ ଗୋଟେ ବର୍ଷ ଆଗରୁ ପ୍ଲାନ ହୋଇପାରିବ। | tripa sarbaadhika gote barsha aagaru plaana hoipaariba |
| voice.draft:PROBLEMS[end_before_start] | The end date is before the start date. | ଶେଷ ତାରିଖ ଆରମ୍ଭ ତାରିଖ ଆଗରୁ ପଡୁଛି। | shesha taarikha aarambha taarikha aagaru paduchhi |
| voice.draft:PROBLEMS[too_long] | A trip can be at most 30 days. | ଟ୍ରିପ ସର୍ବାଧିକ 30 ଦିନର। | tripa sarbaadhika 30 dinara |
| voice.draft:PROBLEMS[start_first] | Please tell me the start date first. | ଆଗେ ଆରମ୍ଭ ତାରିଖ କୁହନ୍ତୁ। | aage aarambha taarikha kuhantu |
| voice.draft:PROBLEMS[adults_min] | At least one adult must travel. | ଅତି କମରେ ଜଣେ ବଡ ଲୋକ ଦରକାର। | ati kamare jane bada loka darakaara |
| voice.draft:PROBLEMS[children_unclear] | I didn't get the number of children. | ପିଲାଙ୍କ ସଂଖ୍ୟା ବୁଝିପାରିଲି ନାହିଁ। | pilaangka samkhaa bujhipaarili naahin |
| voice.draft:PROBLEMS[too_many] | A trip can have at most {n} travelers. | ଗୋଟେ ଟ୍ରିପରେ ସର୍ବାଧିକ {n} ଯାତ୍ରୀ। | gote tripare sarbaadhika {n} yaatree |
| voice.draft:PROBLEMS[budget_unclear] | I didn't get the budget. | ବଜେଟ ବୁଝିପାରିଲି ନାହିଁ। | bajeta bujhipaarili naahin |
| voice.draft:PROBLEMS[budget_min] | The budget must be at least ₹{n:,}. | ବଜେଟ ଅତି କମରେ ₹{n:,} ଦରକାର। | bajeta ati kamare ₹{n:,} darakaara |
| voice.draft:PURPOSE_WORDS[leisure] | for a holiday | ବୁଲିବା ପାଇଁ | bulibaa paain |
| voice.draft:PURPOSE_WORDS[business] | for work | କାମ ପାଇଁ | kaama paain |
| voice.draft:PURPOSE_WORDS[event] | for an event | ଗୋଟେ କାର୍ଯ୍ୟକ୍ରମ ପାଇଁ | gote kaarykrama paain |
| voice.draft:PURPOSE_WORDS[pilgrimage] | for a pilgrimage | ଦର୍ଶନ ପାଇଁ | darshana paain |
| voice.draft:PURPOSE_WORDS[other] | for the reason you gave | ଆପଣ କହିଥିବା କାମ ପାଇଁ | aapana kahithibaa kaama paain |
| voice.draft:QUESTIONS[destination] | Where do you want to go? | କେଉଁଠିକୁ ଯିବେ? | keunthiku yibe? |
| voice.draft:QUESTIONS[start_date] | From which date to which date? | କେଉଁ ତାରିଖରୁ କେଉଁ ତାରିଖ ଯାଏଁ? | keun taarikharu keun taarikha yaaen? |
| voice.draft:QUESTIONS[end_date] | Until which date? | କେଉଁ ତାରିଖ ଯାଏଁ? | keun taarikha yaaen? |
| voice.draft:QUESTIONS[adults] | How many adults are going? | କେତେ ଜଣ ବଡ ଲୋକ? | kete jana bada loka? |
| voice.draft:QUESTIONS[children] | Any children coming along? | ପିଲା ସାଙ୍ଗରେ ଅଛନ୍ତି? | pilaa saanggare achhanti? |
| voice.draft:QUESTIONS[budget_inr] | What's the total budget? | ମୋଟ ବଜେଟ କେତେ? | mota bajeta kete? |
| voice.draft:QUESTIONS[origin_city] | Where are you starting from? | କେଉଁ ସହରରୁ ବାହାରିବେ? | keun sahararu baahaaribe? |
| voice.draft:QUESTIONS[purpose] | What's the trip for? A holiday, work or business, an event like a hackathon, a pilgrimage, or something else? | ଟ୍ରିପ କାହିଁକି? ବୁଲିବା, କାମ, ହ୍ୟାକାଥନ ଭଳି କାର୍ଯ୍ୟକ୍ରମ, ଦର୍ଶନ, ନା ଅନ୍ୟ କିଛି? | tripa kaahinki? bulibaa, kaama, haakaathana bhali kaarykrama, darshana, naa an kichhi? |
| voice.draft:QUESTIONS[base_area] | Which area will you mostly be in? For example Electronic City. | ଅଧିକ ସମୟ କେଉଁ ଏରିଆରେ ରହିବେ? ଯେମିତି ଇଲେକ୍ଟ୍ରୋନିକ ସିଟି। | adhika sama keun eriaare rahibe? yemiti ilektronika siti |
| voice.pages:CONFIRM[home] | Opened home. | ହୋମ ଖୋଲିଦେଲୁ। | homa kholidelu |
| voice.pages:CONFIRM[my_trips] | Opened your trips. | ଆପଣଙ୍କ ଟ୍ରିପଗୁଡିକ ଖୋଲିଦେଲୁ। | aapanangka tripagudika kholidelu |
| voice.pages:CONFIRM[trip] | Opened your trip. | ଆପଣଙ୍କ ଟ୍ରିପ ଖୋଲିଦେଲୁ। | aapanangka tripa kholidelu |
| voice.pages:CONFIRM[itinerary] | Opened your itinerary. | ଇଟିନେରାରି ଖୋଲିଦେଲୁ। | itineraari kholidelu |
| voice.pages:CONFIRM[itinerary_day] | Opened day {n}. | ଦିନ {n} ଖୋଲିଦେଲୁ। | dina {n} kholidelu |
| voice.pages:CONFIRM[map] | Opened the map. | ମ୍ୟାପ ଖୋଲିଦେଲୁ। | maapa kholidelu |
| voice.pages:CONFIRM[food] | Opened food places. | ଖାଇବା ଜାଗା ଖୋଲିଦେଲୁ। | khaaibaa jaagaa kholidelu |
| voice.pages:CONFIRM[rides] | Opened rides. | ରାଇଡ ଖୋଲିଦେଲୁ। | raaida kholidelu |
| voice.pages:CONFIRM[expenses] | Opened your expenses. | ଖର୍ଚ୍ଚ ଖୋଲିଦେଲୁ। | kharchcha kholidelu |
| voice.pages:CONFIRM[explore] | Opened explore. | ଏକ୍ସପ୍ଲୋର ଖୋଲିଦେଲୁ। | eksaplora kholidelu |
| voice.pages:CONFIRM[guide] | Opened the tour guide. | ଟୁର ଗାଇଡ ଖୋଲିଦେଲୁ। | tura gaaida kholidelu |
| voice.pages:CONFIRM[saved_places] | Opened your saved places. | ସେଭ ଜାଗାଗୁଡିକ ଖୋଲିଦେଲୁ। | sebha jaagaagudika kholidelu |
| voice.pages:CONFIRM[more] | Opened more options. | ଅଧିକ ଅପସନ ଖୋଲିଦେଲୁ। | adhika apasana kholidelu |
| voice.pages:CONFIRM[plan_trip] | Opened a new trip. | ନୂଆ ଟ୍ରିପ ଖୋଲିଦେଲୁ। | nooaa tripa kholidelu |
| voice.tools.actions:CATEGORY_WORD[food] | food | ଖାଇବା | khaaibaa |
| voice.tools.actions:CATEGORY_WORD[transport] | transport | ଯାତାୟାତ | yaataaaata |
| voice.tools.actions:CATEGORY_WORD[stay] | stay | ରହିବା | rahibaa |
| voice.tools.actions:CATEGORY_WORD[shopping] | shopping | ସପିଂ | sapim |
| voice.tools.actions:CATEGORY_WORD[tickets] | tickets | ଟିକେଟ | tiketa |
| voice.tools.actions:CATEGORY_WORD[other] | other | ଅନ୍ୟ | an |
| voice.tools.actions:T[no_trip] | Which trip? | କେଉଁ ଟ୍ରିପରେ? | keun tripare? |
| voice.tools.actions:T[trip_changed] | A different trip is open now, so nothing changed. Please say it again. | ଏବେ ଅନ୍ୟ ଟ୍ରିପ ଖୋଲା ଅଛି, ତେଣୁ କିଛି ବଦଳାଇନାହୁଁ। ପୁଣି କୁହନ୍ତୁ। | ebe an tripa kholaa achhi, tenu kichhi badalaainaahun puni kuhantu |
| voice.tools.actions:T[no_itinerary] | This trip's itinerary isn't ready yet. | ଏ ଟ୍ରିପର ଇଟିନେରାରି ଏଯାଏଁ ତିଆରି ହୋଇନାହିଁ। | e tripara itineraari eyaaen tiaari hoinaahin |
| voice.tools.actions:T[which_activity] | Which activity? I couldn't find that name in the itinerary. | କେଉଁ ଆକ୍ଟିଭିଟି? ଇଟିନେରାରିରେ ସେ ନାଁ ଦେଖାଗଲା ନାହିଁ। | keun aaktibhiti? itineraarire se naan dekhaagalaa naahin |
| voice.tools.actions:T[no_activity_named] | Which activity? | କେଉଁ ଆକ୍ଟିଭିଟି? | keun aaktibhiti? |
| voice.tools.actions:T[no_place] | Which place? Search for it or open it first, then say save. | କେଉଁ ଜାଗା? ଆଗେ ଖୋଜନ୍ତୁ କିମ୍ବା ଖୋଲନ୍ତୁ, ପରେ ସେଭ କୁହନ୍ତୁ। | keun jaagaa? aage khojantu kimbaa kholantu, pare sebha kuhantu |
| voice.tools.actions:T[not_saved] | That place isn't saved. | ସେ ଜାଗା ସେଭ ହୋଇନାହିଁ। | se jaagaa sebha hoinaahin |
| voice.tools.actions:T[bad_amount] | How much was it, in rupees? | କେତେ ଟଙ୍କା ହେଲା? | kete tangkaa helaa? |
| voice.tools.actions:T[regen_ask] | Rebuild the whole itinerary? It will take a little time. | ପୂରା ଇଟିନେରାରି ପୁଣି ବନାଇବୁ? ଟିକେ ସମୟ ଲାଗିବ। | pooraa itineraari puni banaaibu? tike sama laagiba |
| voice.tools.actions:T[regen_busy] | The itinerary is already being rebuilt, please wait. | ଇଟିନେରାରି ତିଆରି ହେଉଛି, ଟିକେ ଅପେକ୍ଷା କରନ୍ତୁ। | itineraari tiaari heuchhi, tike apekshaa karantu |
| voice.tools.actions:T[regen_done] | Rebuilding the itinerary. I'll tell you when it's ready. | ଇଟିନେରାରି ପୁଣି ବନାଉଛୁ। ତିଆରି ହେଲେ ଜଣାଇବୁ। | itineraari puni banaauchhu tiaari hele janaaibu |
| voice.tools.actions:T[rate_limited] | Too many requests right now, please try again in a bit. | ଏବେ ବହୁତ ରିକ୍ୱେଷ୍ଟ ଆସୁଛି, ଟିକେ ପରେ ଚେଷ୍ଟା କରନ୍ତୁ। | ebe bahuta rikeshta aasuchhi, tike pare cheshtaa karantu |
| voice.tools.actions:T[failed] | That didn't work, please try again. | ସେଇଟା ହେଲା ନାହିଁ, ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ। | seitaa helaa naahin, puni cheshtaa karantu |
| voice.tools.actions:T[gone] | That trip isn't available any more; nothing changed. | ସେ ଟ୍ରିପ ଆଉ ନାହିଁ; କିଛି ବଦଳାଇନାହୁଁ। | se tripa aau naahin; kichhi badalaainaahun |
| voice.tools.lookups:MODE_WORDS[drive] | by car | ଗାଡିରେ | gaadire |
| voice.tools.lookups:MODE_WORDS[two_wheeler] | by bike | ବାଇକରେ | baaikare |
| voice.tools.lookups:MODE_WORDS[walk] | on foot | ଚାଲିକି | chaaliki |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_yes] | Yes, rain is likely. | ହଁ, ବର୍ଷା ହୋଇପାରେ। | han, barshaa hoipaare |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_maybe] | Maybe, it could rain. | ବୋଧେ ବର୍ଷା ହେବ। | bodhe barshaa heba |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_no] | No, rain is unlikely. | ନା, ବର୍ଷା ସମ୍ଭାବନା କମ। | naa, barshaa sambhaabanaa kama |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_fine] | Yes, the weather looks fine. | ହଁ, ପାଗ ଭଲ ଅଛି। | han, paaga bhala achhi |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_rain] | There's a high chance of rain. | ବର୍ଷା ସମ୍ଭାବନା ଅଧିକ। | barshaa sambhaabanaa adhika |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_hot] | It will be very hot. | ବହୁତ ଗରମ ହେବ। | bahuta garama heba |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_cold] | It will be quite cold. | ଭଲ ଥଣ୍ଡା ହେବ। | bhala thandaa heba |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_okay] | The weather is okay. | ପାଗ ଠିକଠାକ ଅଛି। | paaga thikathaaka achhi |
| voice.tools.smart:TEXT[no_trip] | Open a trip first. | ଆଗେ ଗୋଟେ ଟ୍ରିପ ଖୋଲନ୍ତୁ। | aage gote tripa kholantu |
| voice.tools.smart:TEXT[no_itinerary] | Your itinerary isn't ready yet. | ଇଟିନେରାରି ଏଯାଏଁ ତିଆରି ହୋଇନାହିଁ। | itineraari eyaaen tiaari hoinaahin |
| voice.tools.smart:TEXT[not_found] | I couldn't find that trip. | ସେ ଟ୍ରିପ ଦେଖାଗଲା ନାହିଁ। | se tripa dekhaagalaa naahin |
| voice.tools.smart:TEXT[need_day] | Which day? Say the day number, or today or tomorrow. | କେଉଁ ଦିନ? ଦିନ ନମ୍ବର କୁହନ୍ତୁ, କିମ୍ବା ଆଜି, କାଲି କୁହନ୍ତୁ। | keun dina? dina nambara kuhantu, kimbaa aaji, kaali kuhantu |
| voice.tools.smart:TEXT[outside_trip] | The trip runs from {start} to {end}. Which day? | ଟ୍ରିପ {start} ରୁ {end} ଯାଏଁ। କେଉଁ ଦିନ? | tripa {start} ru {end} yaaen keun dina? |
| voice.tools.smart:TEXT[past_day] | That day has already passed. | ସେ ଦିନ ଚାଲିଗଲାଣି। | se dina chaaligalaani |
| voice.tools.smart:TEXT[too_far] | There's no forecast that far ahead yet. | ଏତେ ଆଗର ପାଗ ଖବର ଏବେ ନାହିଁ। | ete aagara paaga khabara ebe naahin |
| voice.tools.smart:TEXT[forecast_unavailable] | I couldn't get the weather right now. | ଏବେ ପାଗ ଖବର ମିଳୁନାହିଁ। | ebe paaga khabara milunaahin |
| voice.tools.smart:TEXT[no_bad_weather_day] | {when}, the weather looks fine, so there's no need to change the plan. | {when} ପାଗ ଭଲ ଅଛି, ପ୍ଲାନ ବଦଳାଇବା ଦରକାର ନାହିଁ। | {when} paaga bhala achhi, plaana badalaaibaa darakaara naahin |
| voice.tools.smart:TEXT[no_bad_weather_trip] | The weather looks fine for your trip, so there's no need to change the plan. | ଆପଣଙ୍କ ଟ୍ରିପ ପାଇଁ ପାଗ ଭଲ ଅଛି, ପ୍ଲାନ ବଦଳାଇବା ଦରକାର ନାହିଁ। | aapanangka tripa paain paaga bhala achhi, plaana badalaaibaa darakaara naahin |
| voice.tools.smart:TEXT[no_indoor_needed] | The weather is bad, but none of your plans need changing. | ପାଗ ଖରାପ, କିନ୍ତୁ ପ୍ଲାନରେ କିଛି ବଦଳାଇବା ଦରକାର ନାହିଁ। | paaga kharaapa, kintu plaanare kichhi badalaaibaa darakaara naahin |
| voice.tools.smart:TEXT[rate_limited] | Please try again in a little while. | ଟିକେ ପରେ ଚେଷ୍ଟା କରନ୍ତୁ। | tike pare cheshtaa karantu |
| voice.tools.smart:TEXT[failed] | I couldn't change the plan right now, please try again in a bit. | ଏବେ ପ୍ଲାନ ବଦଳାଇହେଲା ନାହିଁ, ଟିକେ ପରେ ଚେଷ୍ଟା କରନ୍ତୁ। | ebe plaana badalaaihelaa naahin, tike pare cheshtaa karantu |
| voice.tools.smart:TEXT[need_budget] | First tell me your budget. How much is it? | ଆଗେ ବଜେଟ କୁହନ୍ତୁ। କେତେ? | aage bajeta kuhantu kete? |
| voice.tools.smart:TEXT[budget_low] | The budget must be at least {min} rupees. How much is it? | ବଜେଟ ଅତି କମରେ {min} ଟଙ୍କା ଦରକାର। କେତେ? | bajeta ati kamare {min} tangkaa darakaara kete? |
| voice.tools.smart:TEXT[budget_high] | The budget can be at most {max} rupees. How much is it? | ବଜେଟ ସର୍ବାଧିକ {max} ଟଙ୍କା। କେତେ? | bajeta sarbaadhika {max} tangkaa kete? |
| voice.tools.smart:TEXT[within_budget] | Your plan is already within budget. | ଆପଣଙ୍କ ପ୍ଲାନ ଆଗରୁ ବଜେଟ ଭିତରେ ଅଛି। | aapanangka plaana aagaru bajeta bhitare achhi |
| voice.tools.smart:TEXT[no_savings] | I couldn't find cheaper options. | ଏହାଠୁ ଶସ୍ତା ଅପସନ ମିଳିଲା ନାହିଁ। | ehaathu shastaa apasana mililaa naahin |
| voice.tools.smart:TEXT[no_activities] | There are no activities on that day. | ସେ ଦିନ କୌଣସି ଆକ୍ଟିଭିଟି ନାହିଁ। | se dina kaunasi aaktibhiti naahin |
| voice.tools.smart:TEXT[stale] | The plan had already changed, so nothing was changed. | ପ୍ଲାନ ଇତିମଧ୍ୟରେ ବଦଳିଗଲା, ତେଣୁ କିଛି ବଦଳାଇନାହୁଁ। | plaana itimadhre badaligalaa, tenu kichhi badalaainaahun |
| voice.tools.smart:TEXT[weather_q] | {when} the forecast is {cond}. Shall I {what}? | {when} {cond} ସମ୍ଭାବନା ଅଛି। {what}? | {when} {cond} sambhaabanaa achhi {what}? |
| voice.tools.smart:TEXT[budget_q] | To save {saving}, shall I {what}? | {saving} ବଞ୍ଚାଇବାକୁ {what}? | {saving} banjchaaibaaku {what}? |
| voice.tools.smart:TEXT[day_q_MINIMIZE_TRAVEL_TIME] | Shall I reorder day {n} to cut travel time? | ଯାତାୟାତ ସମୟ କମାଇବାକୁ ଦିନ {n} ପୁଣି ସଜାଇବୁ? | yaataaaata sama kamaaibaaku dina {n} puni sajaaibu? |
| voice.tools.smart:TEXT[day_q_RELAXED] | Shall I make day {n} more relaxed? | ଦିନ {n} ଟିକେ ହାଲୁକା କରିବୁ? | dina {n} tike haalukaa karibu? |
| voice.tools.smart:TEXT[day_q_MORE_SIGHTS] | Shall I reorder day {n} to fit in more sights? | ଅଧିକ ଜାଗା ଦେଖିବାକୁ ଦିନ {n} ବଦଳାଇବୁ? | adhika jaagaa dekhibaaku dina {n} badalaaibu? |
| voice.tools.smart:TEXT[applied] | Done. {what} | ହୋଇଗଲା। {what} | hoigalaa {what} |
| voice.tools.smart:TEXT[day_applied] | Day {n} is now: {titles}. | ଦିନ {n} ଏବେ ଏମିତି: {titles}। | dina {n} ebe emiti: {titles} |
| voice.tools.smart:TEXT[cancelled] | Okay, nothing was changed. | ହଉ, କିଛି ବଦଳାଉନାହୁଁ। | hau, kichhi badalaaunaahun |
| voice.tools.smart:TEXT[budget_ask_amount] | What should the budget be? | ବଜେଟ କେତେ ରଖିବୁ? | bajeta kete rakhibu? |
| voice.tools.smart:TEXT[budget_same] | The budget is already {amount}. | ବଜେଟ ଆଗରୁ {amount} ଅଛି। | bajeta aagaru {amount} achhi |
| voice.tools.smart:TEXT[budget_change_q] | Change the trip budget from {old} to {new}? | ଟ୍ରିପ ବଜେଟ {old} ରୁ {new} କରିବୁ? | tripa bajeta {old} ru {new} karibu? |
| voice.tools.smart:TEXT[budget_set_q] | Set the trip budget to {new}? | ଟ୍ରିପ ବଜେଟ {new} ରଖିବୁ? | tripa bajeta {new} rakhibu? |
| voice.tools.smart:TEXT[budget_set_done] | Done. The budget is now {new}. | ହୋଇଗଲା। ବଜେଟ ଏବେ {new}। | hoigalaa bajeta ebe {new} |
| tour_guide_service:VOICE_DECLINE | I can only help with your trip. | ମୁଁ କେବଳ ଆପଣଙ୍କ ଟ୍ରିପରେ ସାହାଯ୍ୟ କରିପାରିବି। | mun kebala aapanangka tripare saahaay karipaaribi |
| tour_guide_service:VOICE_LANG_RULE | Reply in simple English. | Reply in natural, simple, colloquial spoken Odia written in its own script (not formal or literary). Keep it short. | Reply in natural, simple, colloquial spoken Odia written in its own script (not formal or literary). Keep it short. |
| voice.agent:OK_NO_REPLY | Okay. | ହଉ। | hau |
| voice.agent:PLAN_DECLINED | Okay. | ହଉ। | hau |
| voice.languages:OR_WORD |  or  |  ନା  |  naa  |
| voice.languages:AND_WORD |  and  |  ଆଉ  |  aau  |
| voice.tools.actions:OR_WORD |  or  |  ନା  |  naa  |
| voice.tools.actions:AND_WORD |  and  |  ଆଉ  |  aau  |
| voice.tools.lookups:OR_WORD |  or  |  ନା  |  naa  |
| voice.tools.lookups:AND_WORD |  and  |  ଆଉ  |  aau  |
| voice.languages:_RULE_OVERRIDE |  | - Always reply in colloquial spoken Odia (its own script, not formal or literary), whatever language the user speaks. Keep it short. | - Always reply in colloquial spoken Odia (its own script, not formal or literary), whatever language the user speaks. Keep it short. |

## Inline replies

| key | English meaning | Odia | Roman (approx.) |
|---|---|---|---|
| actions.add_expense.1 | Add ₹{amount} for {title} under {word} to your {trip_label(ctx)} trip? | {trip_label} ଟ୍ରିପରେ {word} ରେ {title} ପାଇଁ ₹{amount:,} ଯୋଡିବୁ? | {trip_label} tripare {word} re {title} paain ₹{amount:,} yodibu? |
| actions.add_expense.2 | Add ₹{amount} for {title} under {word}? | {word} ରେ {title} ପାଇଁ ₹{amount:,} ଯୋଡିବୁ? | {word} re {title} paain ₹{amount:,} yodibu? |
| actions.mark_activity_done.1 | In your {trip_label(ctx)} trip,  | {trip_label} ଟ୍ରିପରେ | {trip_label} tripare |
| actions.mark_activity_done.2 | {where}marked {act.title} as done. | {where} {act_title} ସରିଛି ବୋଲି ଚିହ୍ନ ଦେଲୁ। | {where} {act_title} sarichhi boli chihna delu |
| actions.mark_activity_done.3 | {where}{act.title} is no longer marked done. | {where} {act_title} ରୁ ସରିବା ଚିହ୍ନ ହଟାଇଦେଲୁ। | {where} {act_title} ru saribaa chihna hataaidelu |
| actions.regenerate_itinerary.1 | Rebuild your {trip_label(ctx)} trip's whole itinerary? It will take a little time. | {trip_label} ଟ୍ରିପର ପୂରା ଇଟିନେରାରି ପୁଣି ବନାଇବୁ? ଟିକେ ସମୟ ଲାଗିବ। | {trip_label} tripara pooraa itineraari puni banaaibu? tike sama laagiba |
| actions.run_add_expense.1 | Added ₹{amount} under {word}. | {word} ରେ ₹{amount:,} ଯୋଡିଦେଲୁ। | {word} re ₹{amount:,} yodidelu |
| actions.save_place.1 | {name} is already saved. | {name} ଆଗରୁ ସେଭ ଅଛି। | {name} aagaru sebha achhi |
| actions.save_place.2 | Saved {name}. | {name} ସେଭ କରିଦେଲୁ। | {name} sebha karidelu |
| actions.swap_activity.1 | Here are options instead of {act.title}. Pick one. | {act_title} ବଦଳରେ କିଛି ଅପସନ ଦେଖାଉଛୁ। ଯେଉଁଟା ଭଲ ଲାଗୁଛି ବାଛନ୍ତୁ। | {act_title} badalare kichhi apasana dekhaauchhu yeuntaa bhala laaguchhi baachhantu |
| actions.unsave_place.1 | Which one: {names}? | କେଉଁଟା: {names}? | keuntaa: {names}? |
| actions.unsave_place.2 | Removed {name} from saved places. | {name} ସେଭ ଲିଷ୍ଟରୁ ହଟାଇଦେଲୁ। | {name} sebha lishtaru hataaidelu |
| agent.run_agent.1 | Showing {name} on the map. | {name} ମ୍ୟାପରେ ଦେଖାଇଦେଲୁ। | {name} maapare dekhaaidelu |
| booking_flow.person_label.1 | Child {n} | ପିଲା {n} | pilaa {n} |
| booking_flow.person_label.2 | Traveller {n} | ଯାତ୍ରୀ {n} | yaatree {n} |
| booking_flow.spoken_review.1 | Cheapest flight | ସବୁଠୁ ଶସ୍ତା ଫ୍ଲାଇଟ | sabuthu shastaa phlaaita |
| draft.question_for.1 | From which date? | କେଉଁ ତାରିଖରୁ ଯିବେ? | keun taarikharu yibe? |
| lookups.choice_reply.1 | Did you mean {joined}? | ଆପଣ {joined} କହୁଛନ୍ତି? | aapana {joined} kahuchhanti? |
| lookups.days.1 | {n} days | {n} ଦିନ | {n} dina |
| lookups.get_travel_time.1 | Distance to which place? | କେଉଁ ଜାଗାର ଦୂରତା? | keun jaagaara doorataa? |
| lookups.get_travel_time.2 | I couldn't find that place. | ସେ ଜାଗା ମିଳିଲା ନାହିଁ। | se jaagaa mililaa naahin |
| lookups.get_travel_time.3 | You're at {name}. | ଆପଣ {name} ରେ ହିଁ ଅଛନ୍ତି। | aapana {name} re hin achhanti |
| lookups.get_travel_time.4 | You're far from {name}: {km} km in a straight line. | ଆପଣ {name} ରୁ ଦୂରରେ ଅଛନ୍ତି, ସିଧା ଦୂରତା {km} କି.ମି. | aapana {name} ru doorare achhanti, sidhaa doorataa {km} ki.mi. |
| lookups.get_travel_time.5 | I couldn't find a route there. In a straight line it's {straight}. | ସେଠିକୁ ରୁଟ ମିଳିଲା ନାହିଁ। ସିଧା ଦୂରତା {straight}। | sethiku ruta mililaa naahin sidhaa doorataa {straight} |
| lookups.get_weather.1 | For which day? | କେଉଁ ଦିନର ପାଗ? | keun dinara paaga? |
| lookups.get_weather.2 | There's no forecast that far ahead yet. | ଏତେ ଆଗର ପାଗ ଖବର ଏବେ ନାହିଁ। | ete aagara paaga khabara ebe naahin |
| lookups.get_weather.3 | I couldn't find that place. | ସେ ଜାଗା ମିଳିଲା ନାହିଁ। | se jaagaa mililaa naahin |
| lookups.get_weather.4 | Weather for which place? | କେଉଁ ଜାଗାର ପାଗ କହିବି? | keun jaagaara paaga kahibi? |
| lookups.get_weather.5 | I couldn't get the weather right now. | ଏବେ ପାଗ ଖବର ମିଳୁନାହିଁ। | ebe paaga khabara milunaahin |
| lookups.get_weather.6 | I couldn't get the weather right now. | ଏବେ ପାଗ ଖବର ମିଳୁନାହିଁ। | ebe paaga khabara milunaahin |
| lookups.list_my_trips.1 | You have no past trips. | ଆପଣଙ୍କର କୌଣସି ପୁରୁଣା ଟ୍ରିପ ନାହିଁ। | aapanangkara kaunasi purunaa tripa naahin |
| lookups.list_my_trips.2 | You don't have any trips yet. Want to plan one? | ଏବେ ଆପଣଙ୍କର କୌଣସି ଟ୍ରିପ ନାହିଁ। ନୂଆ ପ୍ଲାନ କରିବା? | ebe aapanangkara kaunasi tripa naahin nooaa plaana karibaa? |
| lookups.open_trip.1 | You don't have any trips yet. | ଏବେ ଆପଣଙ୍କର କୌଣସି ଟ୍ରିପ ନାହିଁ। | ebe aapanangkara kaunasi tripa naahin |
| lookups.open_trip.2 | Opened your {_short_name(t)} trip. | {short_name} ଟ୍ରିପ ଖୋଲିଦେଲୁ। | {short_name} tripa kholidelu |
| lookups.rough_distance.1 | about {m} metres | ପ୍ରାୟ {m} ମିଟର | praa {m} mitara |
| lookups.rough_distance.2 | about {txt} km | ପ୍ରାୟ {txt} କିଲୋମିଟର | praa {txt} kilomitara |
| lookups.search_nearby.1 | What should I look for? A restaurant, cafe or hotel? | କଣ ଖୋଜିବୁ? ରେଷ୍ଟୁରାଣ୍ଟ, କ୍ୟାଫେ, ନା ହୋଟେଲ? | kana khojibu? reshturaanta, kaaphe, naa hotela? |
| lookups.search_nearby.2 | Near which place should I look? | କାହା ପାଖରେ ଦେଖିବୁ? | kaahaa paakhare dekhibu? |
| lookups.search_place.1 | Which place? | କେଉଁ ଜାଗା? | keun jaagaa? |
| lookups.search_place.2 | I couldn't find that place. | ସେ ଜାଗା ମିଳିଲା ନାହିଁ। | se jaagaa mililaa naahin |
| lookups.search_place.3 | Showing {label} on the map. | {label} ମ୍ୟାପରେ ଦେଖାଇଦେଲୁ। | {label} maapare dekhaaidelu |
| lookups.search_place.4 | {name} is in {where}. Shall I show it on the map? | {name} {where} ରେ ଅଛି। ମ୍ୟାପରେ ଦେଖାଇବୁ? | {name} {where} re achhi maapare dekhaaibu? |
| lookups.search_place.5 | I found {name}. Shall I show it on the map? | {name} ମିଳିଗଲା। ମ୍ୟାପରେ ଦେଖାଇବୁ? | {name} miligalaa maapare dekhaaibu? |
| lookups.when.1 | from {day} | {day} ରୁ | {day} ru |

## Day words and months

| key | English meaning | Odia | Roman (approx.) |
|---|---|---|---|
| day 0 | today | ଆଜି | aaji |
| day 1 | tomorrow | କାଲି | kaali |
| day 2 | day after tomorrow | ପହରଦିନ | paharadina |
| month 1 | 1 | ଜାନୁଆରୀ | jaanuaaree |
| month 2 | 2 | ଫେବୃଆରୀ | phebriaaree |
| month 3 | 3 | ମାର୍ଚ୍ଚ | maarchcha |
| month 4 | 4 | ଅପ୍ରେଲ | aprela |
| month 5 | 5 | ମଇ | mai |
| month 6 | 6 | ଜୁନ | juna |
| month 7 | 7 | ଜୁଲାଇ | julaai |
| month 8 | 8 | ଅଗଷ୍ଟ | agashta |
| month 9 | 9 | ସେପ୍ଟେମ୍ବର | septembara |
| month 10 | 10 | ଅକ୍ଟୋବର | aktobara |
| month 11 | 11 | ନଭେମ୍ବର | nabhembara |
| month 12 | 12 | ଡିସେମ୍ବର | disembara |

## Pre-made audio lines (make_acks.py)

| key | English meaning | Odia | Roman (approx.) |
|---|---|---|---|
| ack | One second. (after a slow turn) | ଗୋଟେ ମିନିଟ। | gote minita |
| stt_failed | Sorry, I didn't catch that. | ସରି, ଠିକରେ ଶୁଣାଗଲା ନାହିଁ। ଆଉଥରେ କୁହନ୍ତୁ। | sari, thikare shunaagalaa naahin aauthare kuhantu |
| backend_failed | Sorry, no answer right now. Try again shortly. | ସରି, ଏବେ ଉତ୍ତର ମିଳୁନାହିଁ। ଟିକେ ପରେ ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ। | sari, ebe uttara milunaahin tike pare puni cheshtaa karantu |
| stt_limit | This voice session reached its limit; the mic is turning off. | ଏ ସେସନର ଲିମିଟ ସରିଗଲା, ତେଣୁ ମାଇକ ବନ୍ଦ ହେଉଛି। ଟିକେ ପରେ ପୁଣି ଆରମ୍ଭ କରନ୍ତୁ। | e sesanara limita sarigalaa, tenu maaika banda heuchhi tike pare puni aarambha karantu |

## Phrases to speak when testing

| key | English meaning | Odia | Roman (approx.) |
|---|---|---|---|
| travel | Plan a trip to Jaipur | ଜୟପୁରକୁ ଗୋଟେ ଟ୍ରିପ ପ୍ଲାନ କରନ୍ତୁ | japuraku gote tripa plaana karantu |
| date | 25 December to 2 January | ପଚିଶ ଡିସେମ୍ବରରୁ ଦୁଇ ଜାନୁଆରୀ | pachisha disembararu dui jaanuaaree |
| people | Two adults, no children | ଦୁଇ ଜଣ ବଡ, ପିଲା ନାହାନ୍ତି | dui jana bada, pilaa naahaanti |
| budget | Budget fifty thousand | ବଜେଟ ପଚାଶ ହଜାର | bajeta pachaasha hajaara |
| yes | Yes, fine | ହଁ, ଠିକ ଅଛି | han, thika achhi |
| no | No | ନା, ନାହିଁ | naa, naahin |
| weather | Will it rain tomorrow? | କାଲି ବର୍ଷା ହେବ କି | kaali barshaa heba ki |
| nearby | Is there a good restaurant nearby? | ପାଖରେ କୌଣସି ଭଲ ରେଷ୍ଟୁରାଣ୍ଟ ଅଛି କି | paakhare kaunasi bhala reshturaanta achhi ki |
| map | Show it on the map | ମ୍ୟାପରେ ଦେଖାନ୍ତୁ | maapare dekhaantu |
| cancel | Cancel the booking | ବୁକିଂ କ୍ୟାନସଲ କରନ୍ତୁ | bukim kaanasala karantu |
| unclear | I don't get this (should be asked again) | ମୁଁ ଏହା ବୁଝିପାରିଲି ନାହିଁ | mun ehaa bujhipaarili naahin |

## Word lists (what the app listens for)

The key names the list in the code. Long number lists are cut.

| list | words |
|---|---|
| voice.agent:_CANCEL_FIRST_WORDS | କ୍ୟାନସଲ କ୍ୟାନ୍ସଲ ରଦ୍ଦ |
| voice.agent:_DECLINE_FOLLOWUP_BLOCK | ହୋଟେଲ ଖାଇବା ଟିକେଟ ମ୍ୟାପ ଜାଗା ବଜେଟ ବସ ଟ୍ରେନ ଟ୍ୟାକ୍ସି ଅଟୋ ବିଚ ବିମାନ ଏୟାରପୋର୍ଟ ବର୍ଷା ପାଗ ଖୋଲନ୍ତୁ ଦେଖାନ୍ତୁ ବୁକ ଆଜି କାଲି barsha ଟ୍ରିପ ଯାତ୍ରା ବୁଲା ପ୍ଲାନ ଇଟିନେରାରି jatra |
| voice.agent:_DECLINE_FOLLOWUP_REFS | ଏହା ଏହାକୁ ଏଇଟା ଏଇଟାକୁ ସେହା ସେଇଟା ସେଇଟାକୁ ଏହାର eita seita |
| voice.agent:_DELETE_WORDS_BN | ଡିଲିଟ ହଟାନ୍ତୁ ହଟାଅ ଲିଭାନ୍ତୁ delete |
| voice.agent:_NO | ନା ନାହିଁ ନାଇଁ ନାହି ନୁହେଁ ଭୁଲ ରଦ୍ଦ କ୍ୟାନସଲ ବନ୍ଦ ଥାଉ ନୋ nuhen bhul thau କରନ୍ତୁ ଦରକାର ଧନ୍ୟବାଦ ଥ୍ୟାଙ୍କସ ଟ୍ରିପ ଆଜ୍ଞା ପ୍ଲିଜ darkar dhanyabad |
| voice.agent:_NO_BN | ନା ନାହିଁ ନାଇଁ ନାହି ନୁହେଁ ଭୁଲ ରଦ୍ଦ କ୍ୟାନସଲ ବନ୍ଦ ଥାଉ ନୋ nuhen bhul thau କରନ୍ତୁ ଦରକାର ଧନ୍ୟବାଦ ଥ୍ୟାଙ୍କସ ଟ୍ରିପ ଆଜ୍ଞା ପ୍ଲିଜ darkar dhanyabad |
| voice.agent:_NO_BN_CORE | ନା ନାହିଁ ନାଇଁ ନାହି ନୁହେଁ ଭୁଲ ରଦ୍ଦ କ୍ୟାନସଲ ବନ୍ଦ ଥାଉ ନୋ nuhen bhul thau |
| voice.agent:_NO_CORE | ନା ନାହିଁ ନାଇଁ ନାହି ନୁହେଁ ଭୁଲ ରଦ୍ଦ କ୍ୟାନସଲ ବନ୍ଦ ଥାଉ ନୋ nuhen bhul thau |
| voice.agent:_ORIGIN_SKIP_FILLER | ମୁଁ ମୋର ମତେ ଏବେ ସହର ଜାଗା ଜଣା ଏହା ସେହା ସିଟି ଯିବି କହିବି ଟିକେ ଥାଉ ନାହିଁ ଠିକ mate ebe କେଉଁଠୁ କୋଉଠୁ ଆରମ୍ଭ ଷ୍ଟାର୍ଟ ବାହାରିବା keunthu |
| voice.agent:_ORIGIN_SKIP_PHRASES | (ଜଣା ନାହିଁ) (ମତେ ଜଣା ନାହିଁ) (ମନେ ନାହିଁ) (ଥାଉ ଥାଉ) (ଏବେ ନୁହେଁ) (ପରେ ଦେଖିବା) (ସ୍କିପ) (jana nahin) (thau ebe) |
| voice.agent:_ORIGIN_START | କେଉଁଠୁ କୋଉଠୁ ଆରମ୍ଭ ଷ୍ଟାର୍ଟ ବାହାରିବା keunthu |
| voice.agent:_ORIGIN_WHEN | କେବେ ତାରିଖ ଦିନ kebe |
| voice.agent:_PLAN_START | ଆରମ୍ଭ ଷ୍ଟାର୍ଟ ସେଥିରୁ ଏଥିରୁ କରନ୍ତୁ କରିବା ପ୍ଲାନ ଭଲ ପ୍ଲିଜ kariba |
| voice.agent:_REQUEST_WORDS | କରନ୍ତୁ କରିବା ବନାନ୍ତୁ ପ୍ଲାନ ବୁକ ବୁକିଂ କନଫର୍ମ ଆରମ୍ଭ banantu ଟ୍ରିପ ଯାତ୍ରା ବୁଲା ପ୍ଲାନ ଇଟିନେରାରି jatra |
| voice.agent:_SAVE_WORDS_BN | ସେଭ |
| voice.agent:_THANKS_WORDS | ଧନ୍ୟବାଦ ଥ୍ୟାଙ୍କସ ସୁପର ବଢିଆ ଭଲ ଓକେ ଭାଇ ଭଉଣୀ ସାର ବାସ ଏତିକି ହୋଇଗଲା dhanyabad badhia |
| voice.agent:_TRIP_WORDS_BN | ଟ୍ରିପ ଯାତ୍ରା ବୁଲା ପ୍ଲାନ ଇଟିନେରାରି jatra |
| voice.agent:_YES | ହଁ ହଉ ହେଉ ଆଜ୍ଞା ଠିକ ଠିକ୍ ସହି ଚଳିବ ନିଶ୍ଚୟ ପକ୍କା ଓକେ କନଫର୍ମ ଦେଖାନ୍ତୁ ଦେଖାଅ hau agyan chaliba nischaya କରନ୍ତୁ କର ଦିଅନ୍ତୁ ଦିଅ ଅଛି ଆଜ୍ଞା ପ୍ଲିଜ karantu diantu achhi |
| voice.agent:_YES_BN | ହଁ ହଉ ହେଉ ଆଜ୍ଞା ଠିକ ଠିକ୍ ସହି ଚଳିବ ନିଶ୍ଚୟ ପକ୍କା ଓକେ କନଫର୍ମ ଦେଖାନ୍ତୁ ଦେଖାଅ hau agyan chaliba nischaya କରନ୍ତୁ କର ଦିଅନ୍ତୁ ଦିଅ ଅଛି ଆଜ୍ଞା ପ୍ଲିଜ karantu diantu achhi |
| voice.agent:_YES_BN_CORE | ହଁ ହଉ ହେଉ ଆଜ୍ଞା ଠିକ ଠିକ୍ ସହି ଚଳିବ ନିଶ୍ଚୟ ପକ୍କା ଓକେ କନଫର୍ମ ଦେଖାନ୍ତୁ ଦେଖାଅ hau agyan chaliba nischaya |
| voice.agent:_YES_CORE | ହଁ ହଉ ହେଉ ଆଜ୍ଞା ଠିକ ଠିକ୍ ସହି ଚଳିବ ନିଶ୍ଚୟ ପକ୍କା ଓକେ କନଫର୍ମ ଦେଖାନ୍ତୁ ଦେଖାଅ hau agyan chaliba nischaya |
| voice.bn_words:BN_DAY_WORDS | ଆଜି=0 aji=0 କାଲି=1 ପହରଦିନ=2 paharadina=2 |
| voice.bn_words:BN_MONTH_VARIANTS | ଜାନୁଆରୀ=1 ଫେବୃଆରୀ=2 ମାର୍ଚ୍ଚ=3 ଅପ୍ରେଲ=4 ମଇ=5 ଜୁନ=6 ଜୁଲାଇ=7 ଅଗଷ୍ଟ=8 ସେପ୍ଟେମ୍ବର=9 ଅକ୍ଟୋବର=10 ନଭେମ୍ବର=11 ଡିସେମ୍ବର=12 ଜାନୁୟାରୀ=1 ଫେବୃୟାରୀ=2 ମାର୍ଚ=3 ଏପ୍ରିଲ=4 |
| voice.bn_words:BN_MULTIPLIERS | ହଜାର=1000 ଲକ୍ଷ=100000 ଲାଖ=100000 lakhya=100000 କୋଟି=10000000 |
| voice.bn_words:BN_NUMBER_VARIANTS | ଶୂନ=0 ଏକ=1 ଦୁଇ=2 ତିନି=3 ଚାରି=4 ପାଞ୍ଚ=5 ଛଅ=6 ସାତ=7 ଆଠ=8 ନଅ=9 ଦଶ=10 ଏଗାର=11 ବାର=12 ତେର=13 ଚଉଦ=14 ପନ୍ଦର=15 ଷୋହଳ=16 ସତର=17 ଅଠର=18 ଉଣେଇଶ=19 କୋଡ଼ିଏ=20 ଏକୋଇଶ=21 ବାଇଶ=22 ତେଇଶ=23 ଚବିଶ=24 ପଚିଶ=25 ଛବିଶ=26 ସତେଇଶ=27 ଅଠେଇଶ=28 ଅଣତିରିଶ=29 ତିରିଶ=30 ଏକତିରିଶ=31 ବତିଶ=32 ତେତିଶ=33 ଚଉତିରିଶ=34 ପଞ୍ଚତିରିଶ=35 ଛତିଶ=36 ସଇଁତିରିଶ=37 ଅଠତିରିଶ=38 ଅଣଚାଳିଶ=39 ଚାଳିଶ=40 ଏକଚାଳିଶ=41 ବୟାଳିଶ=42 ତେୟାଳିଶ=43 ଚଉରାଳିଶ=44 ପଇଁଚାଳିଶ=45 ଛୟାଳିଶ=46 ସତଚାଳିଶ=47 ଅଠଚାଳିଶ=48 ଅଣଚାଶ=49 ପଚାଶ=50 ଏକାବନ=51 ବାଉନ=52 ତେପନ=53 ଚଉବନ=54 ପଞ୍ଚାବନ=55 ଛପନ=56 ସତାବନ=57 ଅଠାବନ=58 ଅଣଷଠି=59 ଷାଠିଏ=60 ଏକଷଠି=61 ବାଷଠି=62 ତେଷଠି=63 ଚଉଷଠି=64 ପଞ୍ଚଷଠି=65 ଛଅଷଠି=66 ସତଷଠି=67 ଅଠଷଠି=68 ଅଣସ୍ତରି=69 ସତୁରି=70 ଏକସ୍ତରି=71 ବାସ୍ତରି=72 ତେସ୍ତରି=73 ଚଉସ୍ତରି=74 ପଞ୍ଚସ୍ତରି=75 ଛଅସ୍ତରି=76 ସତସ୍ତରି=77 ଅଠସ୍ତରି=78 ଅଣାଅଶୀ=79 ଅଶୀ=80 ଏକାଅଶୀ=81 ବୟାଅଶୀ=82 ତେୟାଅଶୀ=83 ଚଉରାଅଶୀ=84 ପଞ୍ଚାଅଶୀ=85 ଛୟାଅଶୀ=86 ସତାଅଶୀ=87 ଅଠାଅଶୀ=88 ଅଣାନବେ=89 ନବେ=90 ଏକାନବେ=91 ବୟାନବେ=92 ତେୟାନବେ=93 ଚଉରାନବେ=94 ପଞ୍ଚାନବେ=95 ଛୟାନବେ=96 ସତାନବେ=9… |
| voice.bn_words:BN_ZERO_ANSWERS | କେହି ନାହାନ୍ତି ପିଲା ନାହାନ୍ତି କେହି ନାହିଁ ନାହାନ୍ତି ନା kehi nahanti |
| voice.booking_voice:NUMBER_WORDS | ଶୂନ=0 ଏକ=1 ଦୁଇ=2 ତିନି=3 ଚାରି=4 ପାଞ୍ଚ=5 ଛଅ=6 ସାତ=7 ଆଠ=8 ନଅ=9 ଦଶ=10 ଏଗାର=11 ବାର=12 ତେର=13 ଚଉଦ=14 ପନ୍ଦର=15 ଷୋହଳ=16 ସତର=17 ଅଠର=18 ଉଣେଇଶ=19 କୋଡ଼ିଏ=20 ଏକୋଇଶ=21 ବାଇଶ=22 ତେଇଶ=23 ଚବିଶ=24 ପଚିଶ=25 ଛବିଶ=26 ସତେଇଶ=27 ଅଠେଇଶ=28 ଅଣତିରିଶ=29 ତିରିଶ=30 ଏକତିରିଶ=31 ବତିଶ=32 ତେତିଶ=33 ଚଉତିରିଶ=34 ପଞ୍ଚତିରିଶ=35 ଛତିଶ=36 ସଇଁତିରିଶ=37 ଅଠତିରିଶ=38 ଅଣଚାଳିଶ=39 ଚାଳିଶ=40 ଏକଚାଳିଶ=41 ବୟାଳିଶ=42 ତେୟାଳିଶ=43 ଚଉରାଳିଶ=44 ପଇଁଚାଳିଶ=45 ଛୟାଳିଶ=46 ସତଚାଳିଶ=47 ଅଠଚାଳିଶ=48 ଅଣଚାଶ=49 ପଚାଶ=50 ଏକାବନ=51 ବାଉନ=52 ତେପନ=53 ଚଉବନ=54 ପଞ୍ଚାବନ=55 ଛପନ=56 ସତାବନ=57 ଅଠାବନ=58 ଅଣଷଠି=59 ଷାଠିଏ=60 ଏକଷଠି=61 ବାଷଠି=62 ତେଷଠି=63 ଚଉଷଠି=64 ପଞ୍ଚଷଠି=65 ଛଅଷଠି=66 ସତଷଠି=67 ଅଠଷଠି=68 ଅଣସ୍ତରି=69 ସତୁରି=70 ଏକସ୍ତରି=71 ବାସ୍ତରି=72 ତେସ୍ତରି=73 ଚଉସ୍ତରି=74 ପଞ୍ଚସ୍ତରି=75 ଛଅସ୍ତରି=76 ସତସ୍ତରି=77 ଅଠସ୍ତରି=78 ଅଣାଅଶୀ=79 ଅଶୀ=80 ଏକାଅଶୀ=81 ବୟାଅଶୀ=82 ତେୟାଅଶୀ=83 ଚଉରାଅଶୀ=84 ପଞ୍ଚାଅଶୀ=85 ଛୟାଅଶୀ=86 ସତାଅଶୀ=87 ଅଠାଅଶୀ=88 ଅଣାନବେ=89 ନବେ=90 ଏକାନବେ=91 ବୟାନବେ=92 ତେୟାନବେ=93 ଚଉରାନବେ=94 ପଞ୍ଚାନବେ=95 ଛୟାନବେ=96 ସତାନବେ=9… |
| voice.booking_voice:_AC | ଏସି କ୍ଲାସ ଟାୟାର |
| voice.booking_voice:_AGE_LABELS | ବୟସ |
| voice.booking_voice:_AGE_UNITS | ବୟସ ବର୍ଷ |
| voice.booking_voice:_AIRLINE_FILLER | ଏୟାରଲାଇନ ଫ୍ଲାଇଟ ଦରକାର ଯେକୌଣସି କେବଳ darkar |
| voice.booking_voice:_AIRLINE_PHRASES | ଇଣ୍ଡିଗୋ → IndiGo ଏୟାର ଇଣ୍ଡିଆ → Air India ସ୍ପାଇସଜେଟ → SpiceJet ଭିସ୍ତାରା → Vistara ଆକାସା ଏୟାର → Akasa Air ଏୟାର ଇଣ୍ଡିଆ ଏକ୍ସପ୍ରେସ → Air India Express ଆଲାଏନ୍ସ ଏୟାର → Alliance Air |
| voice.booking_voice:_SAID_PHRASES | ଇଣ୍ଡିଗୋ → IndiGo ଏୟାର ଇଣ୍ଡିଆ → Air India ସ୍ପାଇସଜେଟ → SpiceJet ଭିସ୍ତାରା → Vistara ଆକାସା ଏୟାର → Akasa Air ଏୟାର ଇଣ୍ଡିଆ ଏକ୍ସପ୍ରେସ → Air India Express ଆଲାଏନ୍ସ ଏୟାର → Alliance Air |
| voice.booking_voice:_BN_AIRLINE_PHRASES | ଇଣ୍ଡିଗୋ → IndiGo ଏୟାର ଇଣ୍ଡିଆ → Air India ସ୍ପାଇସଜେଟ → SpiceJet ଭିସ୍ତାରା → Vistara ଆକାସା ଏୟାର → Akasa Air ଏୟାର ଇଣ୍ଡିଆ ଏକ୍ସପ୍ରେସ → Air India Express ଆଲାଏନ୍ସ ଏୟାର → Alliance Air |
| voice.booking_voice:_ALL_SERVICES | ସବୁ ତିନୋଟିଯାକ sabu |
| voice.booking_voice:_ALL_TIME_WORDS | ସକାଳେ ସକାଳ ଭୋର sakale bhor ଖରାବେଳେ ଖରାବେଳ ଦିନବେଳା kharabele ସନ୍ଧ୍ୟାରେ ସନ୍ଧ୍ୟା ସଞ୍ଜ sandhyare sanja ରାତିରେ ରାତି ନାଇଟ ratire |
| voice.booking_voice:_BOOK | ବୁକ ବୁକିଂ |
| voice.booking_voice:_BUDGET | ବଜେଟ ଚିପ ଶସ୍ତା କମ shasta |
| voice.booking_voice:_CHEAPEST | ବଜେଟ ଚିପ ଶସ୍ତା କମ shasta |
| voice.booking_voice:_CANCEL_PHRASES | (ଏବେ ନୁହେଁ) (ବୁକିଂ ରଦ୍ଦ) (ବୁକିଂ କ୍ୟାନସଲ) (ବନ୍ଦ କରନ୍ତୁ) (ଥାଉ ଥାଉ) (booking cancel) (banda karantu) |
| voice.booking_voice:_CANCEL_WORDS | କ୍ୟାନସଲ କ୍ୟାନ୍ସଲ ରଦ୍ଦ ବନ୍ଦ ଥାଉ raddo thau |
| voice.booking_voice:_CLASS_NUM | ଫାଷ୍ଟ=1A ପ୍ରଥମ=1A ଏକ=1A prathama=1A ସେକେଣ୍ଡ=2A ଦ୍ୱିତୀୟ=2A ଦୁଇ=2A dwitiya=2A ଥାର୍ଡ=3A ତୃତୀୟ=3A ତିନି=3A trutiya=3A |
| voice.booking_voice:_CLASS_NUM_STAR | ତିନି=3 ଥ୍ରୀ=3 tini=3 ଚାରି=4 ଫୋର=4 ପାଞ୍ଚ=5 ଫାଇଭ=5 |
| voice.booking_voice:_DECIDE_PHRASES | (ଆପଣ ହିଁ ଠିକ କରନ୍ତୁ) (ଆପଣ ଦେଖନ୍ତୁ) (ଯାହା ବି ଚଳିବ) (ଯେକୌଣସି ଚଳିବ) (ଆପଣଙ୍କ ଇଚ୍ଛା) (jaha bi chaliba) (apananka ichha) |
| voice.booking_voice:_DECIDE_WORDS | ଇଚ୍ଛା ଯାହା ଠିକ |
| voice.booking_voice:_DIGIT_WORDS | ଶୂନ=0 ଏକ=1 ଦୁଇ=2 ତିନି=3 ଚାରି=4 ପାଞ୍ଚ=5 ଛଅ=6 ସାତ=7 ଆଠ=8 ନଅ=9 tini=3 pancha=5 |
| voice.booking_voice:_DONT_KNOW | ଜଣା jana |
| voice.booking_voice:_FIX_NAME | ନାଁ ନାମ ନେମ |
| voice.booking_voice:_FIX_NEG | ନା ନାହିଁ ନାଇଁ ନାହି ନୁହେଁ ଭୁଲ ରଦ୍ଦ କ୍ୟାନସଲ ବନ୍ଦ ଥାଉ ନୋ nuhen bhul thau |
| voice.booking_voice:_F_AIRLINE | ଏୟାରଲାଇନ |
| voice.booking_voice:_F_CLASS | କ୍ଲାସ କୋଚ ସ୍ଲିପର ଟାୟାର |
| voice.booking_voice:_F_NUMBER | ନମ୍ବର |
| voice.booking_voice:_F_PEOPLE | ଯାତ୍ରୀ ଯାତ୍ରୀମାନଙ୍କ ପାସେଞ୍ଜର jatri |
| voice.booking_voice:_F_PEOPLE_WITH | ବଦଳାନ୍ତୁ ବଦଳାଅ ପରିବର୍ତ୍ତନ ନାଁ ନାମ ନେମ ବୟସ |
| voice.booking_voice:_F_PHONE | ଫୋନ ମୋବାଇଲ |
| voice.booking_voice:_F_ROOMS | ରୁମ ବଖରା କୋଠରୀ bakhara |
| voice.booking_voice:_F_TATKAL | ତତ୍କାଳ |
| voice.booking_voice:_F_TIME | ସମୟ ଟାଇମ samaya |
| voice.booking_voice:_LEAD_LINK | ର ଙ୍କ ଙ୍କର |
| voice.booking_voice:_LUXURY | ଲକ୍ଜରୀ ଆଳିଶାନ ପ୍ରିମିୟମ |
| voice.booking_voice:_NAME_EXTRA_FILLER | ଭାଇ ଭଉଣୀ କେବଳ |
| voice.booking_voice:_NAME_FILLER | ମୋର ମୁଁ ପ୍ରଥମ ଦ୍ୱିତୀୟ ନାଁ ଯାତ୍ରୀ ପିଲା ପୁଅ ଝିଅ ଅଟେ |
| voice.booking_voice:_NAME_MARKERS | ନାଁ ନାମ ନେମ |
| voice.booking_voice:_NOT_OURS | ଅଟୋ ଉବର ଓଲା କ୍ୟାବ ଟେବୁଲ ଟ୍ୟାକ୍ସି ରେଷ୍ଟୁରାଣ୍ଟ |
| voice.booking_voice:_NO_WORDS | ନା ନାହିଁ ନାଇଁ ନାହି ନୁହେଁ ଭୁଲ ରଦ୍ଦ କ୍ୟାନସଲ ବନ୍ଦ ଥାଉ ନୋ nuhen bhul thau |
| voice.booking_voice:_PARTS | services: ସର୍ଭିସ ସେବା; flight: ଫ୍ଲାଇଟ ବିମାନ ଉଡାଜାହାଜ bimana; train: ଟ୍ରେନ ରେଳଗାଡି; hotel: ହୋଟେଲ ରହିବା; travellers: ଯାତ୍ରୀ ନାଁ ବୟସ ଲୋକ jatri; phone: ଫୋନ ମୋବାଇଲ |
| voice.booking_voice:_PHONE_FILLER | ଫୋନ ମୋବାଇଲ ନମ୍ବର |
| voice.booking_voice:_REPEAT | ଡବଲ=2 ଟ୍ରିପଲ=3 |
| voice.booking_voice:_SERVICE_WORDS | flight: ଫ୍ଲାଇଟ ବିମାନ ଉଡାଜାହାଜ bimana; train: ଟ୍ରେନ ରେଳଗାଡି; hotel: ହୋଟେଲ ରହିବା |
| voice.booking_voice:_SLEEPER | ସ୍ଲିପର |
| voice.booking_voice:_STAR | ଷ୍ଟାର |
| voice.booking_voice:_TIMES | morning: ସକାଳେ ସକାଳ ଭୋର sakale bhor; afternoon: ଖରାବେଳେ ଖରାବେଳ ଦିନବେଳା kharabele; evening: ସନ୍ଧ୍ୟାରେ ସନ୍ଧ୍ୟା ସଞ୍ଜ sandhyare sanja; night: ରାତିରେ ରାତି ନାଇଟ ratire |
| voice.booking_voice:_WHO | ଯାତ୍ରୀ ଯାତ୍ରୀମାନଙ୍କ ପାସେଞ୍ଜର jatri |
| voice.booking_voice:_YATRI_LIKE | ଯାତ୍ରୀ ଯାତ୍ରୀମାନଙ୍କ ପାସେଞ୍ଜର jatri |
| voice.booking_voice:_YES_EXTRA | ହଁ ହଉ ହେଉ ଆଜ୍ଞା ଠିକ ଠିକ୍ ସହି ଚଳିବ ନିଶ୍ଚୟ ପକ୍କା ଓକେ କନଫର୍ମ ଦେଖାନ୍ତୁ ଦେଖାଅ hau agyan chaliba nischaya |
| voice.confirm_words:_FILLER | ଏହା ସେହା ଆପଣ ଏବେ ପରେ ପ୍ଲିଜ ଦୟାକରି ବିବରଣୀ ସବୁ କୁ apana ଟ୍ରିପ ଯାତ୍ରା ବୁଲା ପ୍ଲାନ ଇଟିନେରାରି jatra ଧନ୍ୟବାଦ ଥ୍ୟାଙ୍କସ ସୁପର dhanyabad |
| voice.confirm_words:_NEGATIVE | ନା ନାହିଁ ନାଇଁ ନାହି ନୁହେଁ ଭୁଲ ରଦ୍ଦ କ୍ୟାନସଲ ବନ୍ଦ ଥାଉ ନୋ nuhen bhul thau ବଦଳାନ୍ତୁ ବଦଳାଅ ପରିବର୍ତ୍ତନ badalantu ଆଉ ରୁହନ୍ତୁ ରୁହ ruhantu |
| voice.confirm_words:_POSITIVE | ହଁ ହଉ ହେଉ ଆଜ୍ଞା ଠିକ ଠିକ୍ ସହି ଚଳିବ ନିଶ୍ଚୟ ପକ୍କା ଓକେ କନଫର୍ମ ଦେଖାନ୍ତୁ ଦେଖାଅ hau agyan chaliba nischaya କରନ୍ତୁ କରିବା ରଖନ୍ତୁ ବନାନ୍ତୁ ଯିବା banantu jiba |
| voice.confirm_words:_POSITIVE_PHRASES | (କରିଦିଅନ୍ତୁ) (ଆରମ୍ଭ କରିବା) (ଚାଲ ଯିବା) (ହଁ କରନ୍ତୁ) (karidiantu) (chala jiba) |
| voice.draft:NOT_A_CITY_WORDS | ମୁଁ ମୋର ମତେ ଏବେ ସହର ଜାଗା ଜଣା ଏହା ସେହା ସିଟି ଯିବି କହିବି ଟିକେ ଥାଉ ନାହିଁ ଠିକ mate ebe ନା ନାହିଁ ନାଇଁ ନାହି ନୁହେଁ ଭୁଲ ରଦ୍ଦ କ୍ୟାନସଲ ବନ୍ଦ ଥାଉ ନୋ nuhen bhul thau ଜଣା jana |
| voice.tools.lookups:DAY_WORDS | ଆଜି=0 aji=0 କାଲି=1 ପହରଦିନ=2 paharadina=2 |
| trip_purpose:_LABELS_BN | hackathon: ହ୍ୟାକାଥନ; conference: କନଫରେନ୍ସ; wedding: ବାହାଘର ବିବାହ; workshop: ୱର୍କସପ; interview: ଇଣ୍ଟରଭ୍ୟୁ; exam: ପରୀକ୍ଷା; event: ଇଭେଣ୍ଟ; work: କାମ; office: ଅଫିସ; meeting: ମିଟିଂ; client: କ୍ଲାଏଣ୍ଟ; business: ବିଜନେସ ବେପାର; seminar: ସେମିନାର |
| trip_purpose:_SKIP_PHRASES_BN | ଜଣା ନାହିଁ କିଛି ନାହିଁ ଥାଉ ପରେ ସ୍କିପ ନା |
| trip_purpose:_TYPE_WORDS_BN | event: ହ୍ୟାକାଥନ ଇଭେଣ୍ଟ କାର୍ଯ୍ୟକ୍ରମ କନଫରେନ୍ସ ସେମିନାର ବାହାଘର ବିବାହ ୱର୍କସପ ଇଣ୍ଟରଭ୍ୟୁ ପରୀକ୍ଷା; business: କାମ ବିଜନେସ ବେପାର ମିଟିଂ ଅଫିସ କ୍ଲାଏଣ୍ଟ; pilgrimage: ମନ୍ଦିର ଦର୍ଶନ ତୀର୍ଥ ପୂଜା; leisure: ବୁଲିବା ବୁଲି ଛୁଟି ଟୁର ହଲିଡେ |
