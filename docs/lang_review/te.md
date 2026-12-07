# Telugu (te) strings for review

From `backend/voice/lang_packs/te.py`. **Not reviewed by a native speaker.** Voice: `tarun_te_narration`.
Please check: is it the way people speak (not bookish), is it short, and do the word lists have the words you
would say? The Roman column is a letter-by-letter reading aid. `{x}` is filled in while the app runs.

## Fixed replies

| key | English meaning | Telugu | Roman (approx.) |
|---|---|---|---|
| booking_flow:ALREADY | Your request {no} is already saved. | మీ రిక్వెస్ట్ {no} ఇప్పటికే సేవ్ అయింది. | mee rikvest {no} ippatike sev ayimdi. |
| booking_flow:CANCELLED | Okay. | సరే. | sare. |
| booking_flow:DONE | This is a test for now. Nothing was sent. | ఇది ప్రస్తుతానికి టెస్ట్ మాత్రమే. ఏమీ పంపలేదు. | idi prastutaaniki test maatrame. emee pampaledu. |
| booking_flow:SAVED | Your request is saved: {no}. This is a test for now; it was not sent to the partner. | మీ రిక్వెస్ట్ సేవ్ అయింది: {no}. ఇది ప్రస్తుతానికి టెస్ట్, పార్టనర్‌కి పంపలేదు. | mee rikvest sev ayimdi: {no}. idi prastutaaniki test, paartanar‌ki pampaledu. |
| booking_flow:SENDING | Your request is saved: {no}. We are sending it to the partner. | మీ రిక్వెస్ట్ సేవ్ అయింది: {no}. పార్టనర్‌కి పంపుతున్నాం. | mee rikvest sev ayimdi: {no}. paartanar‌ki pamputunnaam. |
| booking_flow:SEND_FAILED | Your request is saved ({no}), but sending it to the partner failed. We will try again. | మీ రిక్వెస్ట్ సేవ్ అయింది ({no}), కానీ పార్టనర్‌కి పంపలేకపోయాం. మళ్ళీ ప్రయత్నిస్తాం. | mee rikvest sev ayimdi ({no}), kaanee paartanar‌ki pampalekapoyaam. mallee prayatnistaam. |
| booking_flow:SENT | Your request is saved: {no}. It has been sent to the partner; they will contact you within {hours} hours. | మీ రిక్వెస్ట్ సేవ్ అయింది: {no}. పార్టనర్‌కి పంపాం, {hours} గంటల్లో వాళ్ళు కాల్ చేస్తారు. | mee rikvest sev ayimdi: {no}. paartanar‌ki pampaam, {hours} gamtallo vaallu kaal chestaaru. |
| voice.agent:DECLINE_REPLY | I can only help with your trip. | నేను మీ ట్రిప్ విషయాల్లో మాత్రమే సాయం చేయగలను. | nenu mee trip vishayaallo maatrame saayam cheyagalanu. |
| tour_guide_service:VOICE_NOTE | Details may vary. | వివరాలు మారొచ్చు. | vivaraalu maarochchu. |
| tour_guide_service:VOICE_NO_FACTS | I couldn't find reliable info right now. | ఇప్పుడు నమ్మదగిన సమాచారం దొరకలేదు. | ippudu nammadagina samaachaaram dorakaledu. |
| voice.agent:ACK_REPLY | Okay. | సరే. | sare. |
| voice.agent:ANSWER_FAILED | I couldn't get an answer right now, please ask again in a moment. | ఇప్పుడు సమాధానం దొరకలేదు, కాసేపయ్యాక అడగండి. | ippudu samaadhaanam dorakaledu, kaasepayyaaka adagamdi. |
| voice.agent:CANCELLED_REPLY | Okay, no trip was created. Nothing was saved. | సరే, ట్రిప్ చేయడం లేదు. ఏమీ సేవ్ కాలేదు. | sare, trip cheyadam ledu. emee sev kaaledu. |
| voice.agent:CONFIRMED_REPLY | Creating your trip. | మీ ట్రిప్ తయారు చేస్తున్నాను. | mee trip tayaaru chestunnaanu. |
| voice.agent:DATE_AGAIN | Okay, from which date to which date? | సరే, ఏ తేదీ నుంచి ఏ తేదీ వరకు? | sare, e tedee numchi e tedee varaku? |
| voice.agent:DAYS_LENGTH | , {n} days | , {n} రోజులు | , {n} rojulu |
| voice.agent:DELETE_REPLY | To delete a trip, please tap the delete button yourself, carefully. | ట్రిప్ డిలీట్ చేయాలంటే, చూసుకుని డిలీట్ బటన్ మీరే నొక్కండి. | trip dileet cheyaalamte, choosukuni dileet batan meere nokkamdi. |
| voice.agent:EDIT_UNSUPPORTED_REPLY | I can't change an existing trip by voice yet. You can edit it on the trip screen with Swap or Optimize Day, add a place from the map with Add to Itinerary, or I can plan a new trip. | ఉన్న ట్రిప్‌ని వాయిస్‌తో మార్చడం ఇంకా కుదరదు. ట్రిప్ స్క్రీన్‌లో స్వాప్ లేదా ఆప్టిమైజ్ డే వాడొచ్చు, మ్యాప్ నుంచి ప్లేస్ యాడ్ చేయొచ్చు, లేదా కొత్త ట్రిప్ ప్లాన్ చేస్తాను. | unna trip‌ni vaayis‌to maarchadam imkaa kudaradu. trip skreen‌lo svaap ledaa aaptimaij de vaadochchu, myaap numchi ples yaad cheyochchu, ledaa kotta trip plaan chestaanu. |
| voice.agent:FALLBACK_BY_LANG | Sorry, I didn't get that. Please say it again. | సారీ, అర్థం కాలేదు. మళ్ళీ చెప్పండి. | saaree, artham kaaledu. mallee cheppamdi. |
| voice.agent:NOTHING_CHANGED | Okay, nothing changed. | సరే, ఏమీ మార్చలేదు. | sare, emee maarchaledu. |
| voice.agent:NOTHING_TO_CONFIRM | There's nothing to confirm right now. | ఇప్పుడు కన్ఫర్మ్ చేయడానికి ఏమీ లేదు. | ippudu kanpharm cheyadaaniki emee ledu. |
| voice.agent:ORIGIN_SKIPPED | Okay, without a starting city. | సరే, స్టార్టింగ్ సిటీ లేకుండానే చేస్తాను. | sare, staartimg sitee lekumdaane chestaanu. |
| voice.agent:PLAN_ACCEPTED | Okay, we'll start from the checked plan. | సరే, చెక్ చేసిన ప్లాన్‌తో మొదలుపెడదాం. | sare, chek chesina plaan‌to modalupedadaam. |
| voice.agent:PLAN_OFFER | There's a checked plan for {name}. Shall we start with it? | {name}కి చెక్ చేసిన ప్లాన్ ఒకటి ఉంది. దానితో మొదలుపెట్టనా? | {name}ki chek chesina plaan okati umdi. daanito modalupettanaa? |
| voice.agent:READY_REPLY | All details are on the review page. Check them and tap Proceed, or say yes. | వివరాలన్నీ రివ్యూ పేజీలో ఉన్నాయి. చూసి ప్రొసీడ్ నొక్కండి, లేదా అవును అని చెప్పండి. | vivaraalannee rivyoo pejeelo unnaayi. choosi proseed nokkamdi, ledaa avunu ani cheppamdi. |
| voice.agent:REPLACED_NOTE | I dropped the previous trip draft. | పాత ట్రిప్ డ్రాఫ్ట్ తీసేశాను. | paata trip draapht teeseshaanu. |
| voice.agent:TRY_LATER_REPLY | I can't answer right now, please try again in a little while. | ఇప్పుడు చెప్పలేకపోతున్నాను, కాసేపయ్యాక ప్రయత్నించండి. | ippudu cheppalekapotunnaanu, kaasepayyaaka prayatnimchamdi. |
| voice.agent:UNCLEAR_REPLY | Samajh nahi aaya, phir se boliye. | అర్థం కాలేదు, మళ్ళీ చెప్పండి. | artham kaaledu, mallee cheppamdi. |
| voice.booking_voice:AGE_GUESS | Is the age {age}? Is that right? | వయసు {age} ఆ? | vayasu {age} aa? |
| voice.booking_voice:AIRLINE_ASK | {name} airline? Is that right? | {name} ఎయిర్‌లైనా? | {name} eyir‌lainaa? |
| voice.booking_voice:DECIDE_OFFER | Shall I take it as 'you decide'? | 'మీరే నిర్ణయించండి' అని తీసుకోనా? | 'meere nirnayimchamdi' ani teesukonaa? |
| voice.booking_voice:NAME_UNCLEAR | I didn't get the name. Please say it again, or type it on the screen. | పేరు అర్థం కాలేదు. మళ్ళీ చెప్పండి, లేదా స్క్రీన్‌లో టైప్ చేయండి. | peru artham kaaledu. mallee cheppamdi, ledaa skreen‌lo taip cheyamdi. |
| voice.booking_voice:NO_TRIP | Please open a trip first. | ముందు ఒక ట్రిప్ తెరవండి. | mumdu oka trip teravamdi. |
| voice.booking_voice:RESUMED | Continuing the booking: | బుకింగ్ కొనసాగిస్తున్నాను: | bukimg konasaagistunnaanu: |
| voice.booking_voice:SAY_NAME | Please say the correct name. | సరైన పేరు చెప్పండి. | saraina peru cheppamdi. |
| voice.booking_voice:SCREEN_HINT | You can also tap a button on the screen. | స్క్రీన్ మీది బటన్ కూడా నొక్కొచ్చు. | skreen meedi batan koodaa nokkochchu. |
| voice.booking_voice:TYPE_HINT | You can also type it on the screen. | స్క్రీన్‌లో టైప్ కూడా చేయొచ్చు. | skreen‌lo taip koodaa cheyochchu. |
| voice.booking_voice:TYPE_ONLY | Please type it on the screen. | స్క్రీన్‌లో టైప్ చేయండి. | skreen‌lo taip cheyamdi. |
| voice.booking_voice:UNCLEAR | I didn't get that. | అర్థం కాలేదు. | artham kaaledu. |
| voice.draft:AREA_GIVE_UP | I couldn't find {name} either, so we'll go on without an area. | {name} కూడా దొరకలేదు, కాబట్టి ఏరియా లేకుండానే చేస్తాను. | {name} koodaa dorakaledu, kaabatti eriyaa lekumdaane chestaanu. |
| voice.draft:AREA_RETRY | I couldn't find {name} near {city}. Say the area again, or say skip? | {city} దగ్గర {name} దొరకలేదు. ఏరియా మళ్ళీ చెప్పండి, లేదా స్కిప్ అనండి? | {city} daggara {name} dorakaledu. eriyaa mallee cheppamdi, ledaa skip anamdi? |
| voice.draft:NEAR_AREA | , near {area} | , {area} దగ్గర | , {area} daggara |
| voice.draft:ORIGIN_CHECK | Starting from {name}? Is that right? | {name} నుంచి బయలుదేరుతున్నారా? | {name} numchi bayaluderutunnaaraa? |
| voice.draft:ORIGIN_GIVE_UP | I couldn't find {name} either, so we'll go on without a starting city. | {name} కూడా దొరకలేదు, కాబట్టి స్టార్టింగ్ సిటీ లేకుండానే చేస్తాను. | {name} koodaa dorakaledu, kaabatti staartimg sitee lekumdaane chestaanu. |
| voice.draft:ORIGIN_RETRY | I couldn't find {name}. Say it again, or say skip? | {name} దొరకలేదు. మళ్ళీ చెప్పండి, లేదా స్కిప్ అనండి? | {name} dorakaledu. mallee cheppamdi, ledaa skip anamdi? |
| voice.draft:ORIGIN_SAME | Starting from {name} and going to {name}? Is that right? | {name} నుంచి {name}కే వెళ్తున్నారా? | {name} numchi {name}ke veltunnaaraa? |
| voice.draft:OWN_PURPOSE | for your {text} | మీ {text} కోసం | mee {text} kosam |
| voice.draft:READBACK | {start} to {end}, {nights}{why}. Is that right? | {start} నుంచి {end} వరకు, {nights}{why}. సరేనా? | {start} numchi {end} varaku, {nights}{why}. sarenaa? |
| voice.draft:READBACK_FROM | {frm} to {to}, {start} to {end}, {nights}, {who}{why}. Is that right? | {frm} నుంచి {to}కి, {start} నుంచి {end} వరకు, {nights}, {who}{why}. సరేనా? | {frm} numchi {to}ki, {start} numchi {end} varaku, {nights}, {who}{why}. sarenaa? |
| voice.draft:SUMMARY | {dest}{origin}, {start} to {end}, {who}, budget ₹{budget:,}. Confirm saves what's on the review page. A trip can't be undone by voice. | {dest}{origin}, {start} నుంచి {end} వరకు, {who}, బడ్జెట్ ₹{budget:,}. కన్ఫర్మ్ చేస్తే రివ్యూ పేజీలోని వివరాలు సేవ్ అవుతాయి. వాయిస్‌తో ట్రిప్‌ని వెనక్కి తీసుకోలేరు. | {dest}{origin}, {start} numchi {end} varaku, {who}, badjet ₹{budget:,}. kanpharm cheste rivyoo pejeeloni vivaraalu sev avutaayi. vaayis‌to trip‌ni venakki teesukoleru. |
| voice.pages:NO_TRIP_REPLY | No trip is open, opening your trips. | ఏ ట్రిప్ తెరిచి లేదు, మీ ట్రిప్‌లు తెరుస్తున్నాను. | e trip terichi ledu, mee trip‌lu terustunnaanu. |
| voice.pages:WHICH_PAGE_REPLY | Which page should I open? | ఏ పేజీ తెరవాలి? | e pejee teravaali? |
| voice.pipeline:EMPTY_BY_LANG | I didn't hear anything. Please say it again. | ఏమీ వినిపించలేదు. మళ్ళీ చెప్పండి. | emee vinipimchaledu. mallee cheppamdi. |
| voice.tools.actions:ASK_WHICH | Which one: {names}? | ఏది: {names}? | edi: {names}? |
| voice.tools.actions:DAY_TAG | {title} (day {n}) | {title} ({n}వ రోజు) | {title} ({n}va roju) |
| voice.tools.lookups:DAY_ON | On {day} {mon} | {day} {mon}న | {day} {mon}na |
| voice.tools.lookups:MAPS_UNAVAILABLE | Map search isn't available right now. | మ్యాప్ సెర్చ్ ఇప్పుడు అందుబాటులో లేదు. | myaap serch ippudu amdubaatulo ledu. |
| voice.tools.lookups:NEARBY_FOUND | {Plural} {where}: {names}. Showing them on the map. | {where} ఈ {Plural} దొరికాయి: {names}. మ్యాప్‌లో చూపిస్తున్నాను. | {where} ee {Plural} dorikaayi: {names}. myaap‌lo choopistunnaanu. |
| voice.tools.lookups:NEARBY_NONE | I couldn't find {plural} {where}. | {where} {plural} ఏవీ దొరకలేదు. | {where} {plural} evee dorakaledu. |
| voice.tools.lookups:NO_LOCATION | I couldn't get your location. Please turn location on. | మీ లొకేషన్ దొరకలేదు. లొకేషన్ ఆన్ చేయండి. | mee lokeshan dorakaledu. lokeshan aan cheyamdi. |
| voice.tools.lookups:NO_SUCH_TRIP | I couldn't find a trip like that. | అలాంటి ట్రిప్ కనిపించలేదు. | alaamti trip kanipimchaledu. |
| voice.tools.lookups:RAIN_CHANCE | {p}% chance of rain | వర్షం పడే అవకాశం {p}% | varsham pade avakaasham {p}% |
| voice.tools.lookups:ROUTE_NONE_STRAIGHT | {unavailable} In a straight line it's {straight}. | {unavailable} నేరుగా దూరం {straight}. | {unavailable} nerugaa dooram {straight}. |
| voice.tools.lookups:ROUTE_UNAVAILABLE | Routes aren't available right now. | రూట్ ఇప్పుడు దొరకడం లేదు. | root ippudu dorakadam ledu. |
| voice.tools.lookups:TEMP_HIGH | high {t}°C | గరిష్ట ఉష్ణోగ్రత {t}°C | garishta ushnograta {t}°C |
| voice.tools.lookups:TRAVEL_REPLY | {name} is {dist} from your location, {dur} {words}. | {name} మీ లొకేషన్ నుంచి {dist}, {words} {dur} పడుతుంది. | {name} mee lokeshan numchi {dist}, {words} {dur} padutumdi. |
| voice.tools.lookups:WEATHER_REPLY | {when} in {name}: {parts}. | {when} {name}లో {parts}. | {when} {name}lo {parts}. |
| voice.tools.lookups:WHERE_HERE | around you | మీ దగ్గర్లో | mee daggarlo |
| voice.tools.lookups:WHERE_NEAR | near {spoken} | {spoken} దగ్గర | {spoken} daggara |
| voice.tools.lookups:WHICH_MONTH | the {mo} one | {mo} నెలది | {mo} neladi |
| voice.tools.smart:ONE_STOP | one stop | ఒక ప్లేస్ | oka ples |
| booking_flow:ERRORS[services_empty] | Pick at least one: flight, train or hotel. | ఫ్లైట్, ట్రైన్, హోటల్: కనీసం ఒకటి ఎంచుకోండి. | phlait, train, hotal: kaneesam okati emchukomdi. |
| booking_flow:ERRORS[choice_invalid] | I didn't get that. | అర్థం కాలేదు. | artham kaaledu. |
| booking_flow:ERRORS[name_invalid] | A name can only have letters, 2 to 60 of them. | పేరులో అక్షరాలు మాత్రమే ఉండాలి, 2 నుంచి 60 వరకు. | perulo aksharaalu maatrame umdaali, 2 numchi 60 varaku. |
| booking_flow:ERRORS[name_script] | Please write the name in English or Hindi. | పేరు తెలుగు, ఇంగ్లీష్ లేదా హిందీలో రాయండి. | peru telugu, imgleesh ledaa himdeelo raayamdi. |
| booking_flow:ERRORS[airline_invalid] | Please say the airline's name in letters only. | ఎయిర్‌లైన్ పేరు అక్షరాల్లో మాత్రమే చెప్పండి. | eyir‌lain peru aksharaallo maatrame cheppamdi. |
| booking_flow:ERRORS[airline_script] | Please write the airline's name in English or Hindi. | ఎయిర్‌లైన్ పేరు తెలుగు, ఇంగ్లీష్ లేదా హిందీలో రాయండి. | eyir‌lain peru telugu, imgleesh ledaa himdeelo raayamdi. |
| booking_flow:ERRORS[airline_name_needed] | Which airline? | ఏ ఎయిర్‌లైన్? | e eyir‌lain? |
| booking_flow:ERRORS[age_mismatch] | Check and confirm ages that differ from the trip’s adult and child categories. | ట్రిప్‌లోని పెద్దలు, పిల్లల లెక్కకి సరిపోని వయసుల్ని చూసి కన్ఫర్మ్ చేయండి. | trip‌loni peddalu, pillala lekkaki sariponi vayasulni choosi kanpharm cheyamdi. |
| booking_flow:ERRORS[age_invalid] | Please give an age as a whole number from 0 to 110. | వయసు 0 నుంచి 110 వరకు పూర్తి సంఖ్యలో చెప్పండి. | vayasu 0 numchi 110 varaku poorti samkhyalo cheppamdi. |
| booking_flow:ERRORS[rooms_invalid] | Rooms can be 1 to 9. | రూమ్‌లు 1 నుంచి 9 వరకు ఉండొచ్చు. | room‌lu 1 numchi 9 varaku umdochchu. |
| booking_flow:ERRORS[phone_invalid] | That number doesn't look right. Please give a 10-digit mobile number starting with 6, 7, 8 or 9. | ఆ నంబర్ సరిగ్గా లేదు. 6, 7, 8 లేదా 9తో మొదలయ్యే 10 అంకెల మొబైల్ నంబర్ చెప్పండి. | aa nambar sariggaa ledu. 6, 7, 8 ledaa 9to modalayye 10 amkela mobail nambar cheppamdi. |
| booking_flow:ERRORS[decide_not_allowed] | I need this one from you. | ఇది మీరే చెప్పాలి. | idi meere cheppaali. |
| booking_flow:ERRORS[stale] | This question has changed. | ఈ ప్రశ్న మారిపోయింది. | ee prashna maaripoyimdi. |
| booking_flow:ERRORS[trip_past] | This trip is already over. | ఈ ట్రిప్ అయిపోయింది. | ee trip ayipoyimdi. |
| booking_flow:ERRORS[save_failed] | The request couldn't be saved. Please try again in a little while. | రిక్వెస్ట్ సేవ్ కాలేదు. కాసేపయ్యాక మళ్ళీ ప్రయత్నించండి. | rikvest sev kaaledu. kaasepayyaaka mallee prayatnimchamdi. |
| booking_flow:ERRORS[no_travellers] | This trip has no travellers. | ఈ ట్రిప్‌లో ప్రయాణికులు ఎవరూ లేరు. | ee trip‌lo prayaanikulu evaroo leru. |
| booking_flow:PROMPTS[services] | Flight, train or hotel? Pick one or more. | ఫ్లైట్, ట్రైన్, హోటల్: ఏవి కావాలి? ఒకటి లేదా ఎక్కువ చెప్పండి. | phlait, train, hotal: evi kaavaali? okati ledaa ekkuva cheppamdi. |
| booking_flow:PROMPTS[flight_time] | What time for the flight? Morning, afternoon, evening or night? | ఫ్లైట్ ఏ టైమ్‌లో? ఉదయం, మధ్యాహ్నం, సాయంత్రం, రాత్రి? | phlait e taim‌lo? udayam, madhyaahnam, saayamtram, raatri? |
| booking_flow:PROMPTS[flight_airline] | Any particular airline, or the cheapest? | ప్రత్యేకంగా ఏదైనా ఎయిర్‌లైన్ కావాలా, లేక చవకైనది చాలా? | pratyekamgaa edainaa eyir‌lain kaavaalaa, leka chavakainadi chaalaa? |
| booking_flow:PROMPTS[train_class] | Which train class? Sleeper, 3AC, 2AC or 1AC? | ట్రైన్‌లో ఏ క్లాస్? స్లీపర్, 3AC, 2AC, లేక 1AC? | train‌lo e klaas? sleepar, 3AC, 2AC, leka 1AC? |
| booking_flow:PROMPTS[train_time] | What time for the train? Morning, afternoon, evening or night? | ట్రైన్ ఏ టైమ్‌లో? ఉదయం, మధ్యాహ్నం, సాయంత్రం, రాత్రి? | train e taim‌lo? udayam, madhyaahnam, saayamtram, raatri? |
| booking_flow:PROMPTS[train_tatkal] | Is Tatkal okay? | తత్కాల్ ఓకేనా? | tatkaal okenaa? |
| booking_flow:PROMPTS[hotel_type] | What kind of hotel? Budget, 3-star or 4-star and above? | ఎలాంటి హోటల్? బడ్జెట్, 3-స్టార్, లేక 4-స్టార్ ఆపైన? | elaamti hotal? badjet, 3-staar, leka 4-staar aapaina? |
| booking_flow:PROMPTS[hotel_rooms] | How many rooms? 1 to 9. | ఎన్ని రూమ్‌లు? 1 నుంచి 9 వరకు. | enni room‌lu? 1 numchi 9 varaku. |
| booking_flow:PROMPTS[name_adult] | Traveller {n}'s name? | {n}వ ప్రయాణికుడి పేరు ఏంటి? | {n}va prayaanikudi peru emti? |
| booking_flow:PROMPTS[name_child] | Child {n}'s name? | {n}వ పిల్లల పేరు ఏంటి? | {n}va pillala peru emti? |
| booking_flow:PROMPTS[travellers_intro] | Now the travellers' names and ages. | ఇప్పుడు ప్రయాణికుల పేర్లు, వయసులు చెప్పండి. | ippudu prayaanikula perlu, vayasulu cheppamdi. |
| booking_flow:PROMPTS[age] | How old is {name}? | {name} వయసు ఎంత? | {name} vayasu emta? |
| booking_flow:PROMPTS[age_child_check] | {name} is {age}? This is a child's place. Is that right? | {name} వయసు {age} ఆ? ఇది పిల్లల సీటు. సరేనా? | {name} vayasu {age} aa? idi pillala seetu. sarenaa? |
| booking_flow:PROMPTS[age_adult_check] | {name} is {age}? This is an adult's place. Is that right? | {name} వయసు {age} ఆ? ఇది పెద్దల సీటు. సరేనా? | {name} vayasu {age} aa? idi peddala seetu. sarenaa? |
| booking_flow:PROMPTS[phone] | Please give one mobile number, 10 digits. | 10 అంకెల మొబైల్ నంబర్ చెప్పండి. | 10 amkela mobail nambar cheppamdi. |
| booking_flow:PROMPTS[phone_ok] | Number: {digits}. Is that right? | నంబర్: {digits}. సరేనా? | nambar: {digits}. sarenaa? |
| booking_flow:PROMPTS[review] | Is that right? | సరేనా? | sarenaa? |
| booking_flow:PROMPTS[review_screen] | Please check the details. | వివరాలు చూడండి. | vivaraalu choodamdi. |
| booking_flow:PROMPTS[change] | What should I change? Flight, train, hotel, travellers or phone? | ఏది మార్చాలి? ఫ్లైట్, ట్రైన్, హోటల్, ప్రయాణికులు, లేక ఫోన్? | edi maarchaali? phlait, train, hotal, prayaanikulu, leka phon? |
| booking_flow:_SPOKEN[morning] | morning | ఉదయం | udayam |
| booking_flow:_SPOKEN[afternoon] | afternoon | మధ్యాహ్నం | madhyaahnam |
| booking_flow:_SPOKEN[evening] | evening | సాయంత్రం | saayamtram |
| booking_flow:_SPOKEN[night] | night | రాత్రి | raatri |
| booking_flow:_SPOKEN[any] | any | ఏదైనా | edainaa |
| booking_flow:_SPOKEN[SL] | sleeper | స్లీపర్ | sleepar |
| booking_flow:_SPOKEN[3A] | 3AC | 3AC | 3AC |
| booking_flow:_SPOKEN[2A] | 2AC | 2AC | 2AC |
| booking_flow:_SPOKEN[1A] | 1AC | 1AC | 1AC |
| booking_flow:_SPOKEN[budget] | budget | బడ్జెట్ | badjet |
| booking_flow:_SPOKEN[3star] | 3-star | 3-స్టార్ | 3-staar |
| booking_flow:_SPOKEN[4plus] | 4-star or above | 4-స్టార్ లేదా ఆపైన | 4-staar ledaa aapaina |
| booking_flow:_SPOKEN[cheapest] | cheapest | చవకైనది | chavakainadi |
| booking_flow:_SPOKEN[tatkal_yes] | Tatkal okay | తత్కాల్ ఓకే | tatkaal oke |
| booking_flow:_SPOKEN[tatkal_no] | no Tatkal | తత్కాల్ వద్దు | tatkaal vaddu |
| booking_flow:_SPOKEN[room] | room | రూమ్ | room |
| booking_flow:_SPOKEN[rooms] | rooms | రూమ్‌లు | room‌lu |
| booking_flow:_SPOKEN[traveller] | traveller | ప్రయాణికుడు | prayaanikudu |
| booking_flow:_SPOKEN[travellers] | travellers | ప్రయాణికులు | prayaanikulu |
| booking_flow:_SPOKEN[consent] | Details go to our booking partner. | వివరాలు మా బుకింగ్ పార్టనర్‌కి వెళ్తాయి. | vivaraalu maa bukimg paartanar‌ki veltaayi. |
| voice.draft:PROBLEMS[place_not_found] | I couldn't find {name} in India. Which place? | {name} ఇండియాలో దొరకలేదు. ఏ ప్లేస్? | {name} imdiyaalo dorakaledu. e ples? |
| voice.draft:PROBLEMS[date_unclear] | I didn't get the date. | తేదీ అర్థం కాలేదు. | tedee artham kaaledu. |
| voice.draft:PROBLEMS[days_range] | A trip can be 1 to 30 days. | ట్రిప్ 1 నుంచి 30 రోజుల వరకు ఉండొచ్చు. | trip 1 numchi 30 rojula varaku umdochchu. |
| voice.draft:PROBLEMS[past_date] | That date has passed. Please say a future date. | ఆ తేదీ అయిపోయింది. రాబోయే తేదీ చెప్పండి. | aa tedee ayipoyimdi. raaboye tedee cheppamdi. |
| voice.draft:PROBLEMS[too_far_ahead] | Trips can start at most a year ahead. | ట్రిప్ గరిష్టంగా ఒక సంవత్సరం ముందే ప్లాన్ చేయొచ్చు. | trip garishtamgaa oka samvatsaram mumde plaan cheyochchu. |
| voice.draft:PROBLEMS[end_before_start] | The end date is before the start date. | ముగింపు తేదీ మొదలయ్యే తేదీకి ముందు ఉంది. | mugimpu tedee modalayye tedeeki mumdu umdi. |
| voice.draft:PROBLEMS[too_long] | A trip can be at most 30 days. | ట్రిప్ గరిష్టంగా 30 రోజులు. | trip garishtamgaa 30 rojulu. |
| voice.draft:PROBLEMS[start_first] | Please tell me the start date first. | ముందు మొదలయ్యే తేదీ చెప్పండి. | mumdu modalayye tedee cheppamdi. |
| voice.draft:PROBLEMS[adults_min] | At least one adult must travel. | కనీసం ఒక పెద్దవారు ఉండాలి. | kaneesam oka peddavaaru umdaali. |
| voice.draft:PROBLEMS[children_unclear] | I didn't get the number of children. | పిల్లల సంఖ్య అర్థం కాలేదు. | pillala samkhya artham kaaledu. |
| voice.draft:PROBLEMS[too_many] | A trip can have at most {n} travelers. | ఒక ట్రిప్‌లో గరిష్టంగా {n} మంది. | oka trip‌lo garishtamgaa {n} mamdi. |
| voice.draft:PROBLEMS[budget_unclear] | I didn't get the budget. | బడ్జెట్ అర్థం కాలేదు. | badjet artham kaaledu. |
| voice.draft:PROBLEMS[budget_min] | The budget must be at least ₹{n:,}. | బడ్జెట్ కనీసం ₹{n:,} ఉండాలి. | badjet kaneesam ₹{n:,} umdaali. |
| voice.draft:PURPOSE_WORDS[leisure] | for a holiday | తిరగడానికి | tiragadaaniki |
| voice.draft:PURPOSE_WORDS[business] | for work | పని కోసం | pani kosam |
| voice.draft:PURPOSE_WORDS[event] | for an event | ఒక ఈవెంట్ కోసం | oka eevemt kosam |
| voice.draft:PURPOSE_WORDS[pilgrimage] | for a pilgrimage | తీర్థయాత్ర కోసం | teerthayaatra kosam |
| voice.draft:PURPOSE_WORDS[other] | for the reason you gave | మీరు చెప్పిన పని కోసం | meeru cheppina pani kosam |
| voice.draft:QUESTIONS[destination] | Where do you want to go? | ఎక్కడికి వెళ్ళాలి? | ekkadiki vellaali? |
| voice.draft:QUESTIONS[start_date] | From which date to which date? | ఏ తేదీ నుంచి ఏ తేదీ వరకు? | e tedee numchi e tedee varaku? |
| voice.draft:QUESTIONS[end_date] | Until which date? | ఏ తేదీ వరకు? | e tedee varaku? |
| voice.draft:QUESTIONS[adults] | How many adults are going? | పెద్దలు ఎంత మంది? | peddalu emta mamdi? |
| voice.draft:QUESTIONS[children] | Any children coming along? | పిల్లలు ఎవరైనా వస్తున్నారా? | pillalu evarainaa vastunnaaraa? |
| voice.draft:QUESTIONS[budget_inr] | What's the total budget? | మొత్తం బడ్జెట్ ఎంత? | mottam badjet emta? |
| voice.draft:QUESTIONS[origin_city] | Where are you starting from? | ఏ ఊరి నుంచి బయలుదేరుతున్నారు? | e oori numchi bayaluderutunnaaru? |
| voice.draft:QUESTIONS[purpose] | What's the trip for? A holiday, work or business, an event like a hackathon, a pilgrimage, or something else? | ట్రిప్ దేనికి? తిరగడానికి, పని, హ్యాకథాన్ లాంటి ఈవెంట్, తీర్థయాత్ర, లేక ఇంకేదైనా? | trip deniki? tiragadaaniki, pani, hyaakathaan laamti eevemt, teerthayaatra, leka imkedainaa? |
| voice.draft:QUESTIONS[base_area] | Which area will you mostly be in? For example Electronic City. | ఎక్కువగా ఏ ఏరియాలో ఉంటారు? ఉదాహరణకి ఎలక్ట్రానిక్ సిటీ. | ekkuvagaa e eriyaalo umtaaru? udaaharanaki elaktraanik sitee. |
| voice.pages:CONFIRM[home] | Opened home. | హోమ్ తెరిచాను. | hom terichaanu. |
| voice.pages:CONFIRM[my_trips] | Opened your trips. | మీ ట్రిప్‌లు తెరిచాను. | mee trip‌lu terichaanu. |
| voice.pages:CONFIRM[trip] | Opened your trip. | మీ ట్రిప్ తెరిచాను. | mee trip terichaanu. |
| voice.pages:CONFIRM[itinerary] | Opened your itinerary. | ఇటినరరీ తెరిచాను. | itinararee terichaanu. |
| voice.pages:CONFIRM[itinerary_day] | Opened day {n}. | {n}వ రోజు తెరిచాను. | {n}va roju terichaanu. |
| voice.pages:CONFIRM[map] | Opened the map. | మ్యాప్ తెరిచాను. | myaap terichaanu. |
| voice.pages:CONFIRM[food] | Opened food places. | ఫుడ్ ప్లేసెస్ తెరిచాను. | phud pleses terichaanu. |
| voice.pages:CONFIRM[rides] | Opened rides. | రైడ్స్ తెరిచాను. | raids terichaanu. |
| voice.pages:CONFIRM[expenses] | Opened your expenses. | ఖర్చులు తెరిచాను. | kharchulu terichaanu. |
| voice.pages:CONFIRM[explore] | Opened explore. | ఎక్స్‌ప్లోర్ తెరిచాను. | eks‌plor terichaanu. |
| voice.pages:CONFIRM[guide] | Opened the tour guide. | టూర్ గైడ్ తెరిచాను. | toor gaid terichaanu. |
| voice.pages:CONFIRM[saved_places] | Opened your saved places. | సేవ్ చేసిన ప్లేసెస్ తెరిచాను. | sev chesina pleses terichaanu. |
| voice.pages:CONFIRM[more] | Opened more options. | మరిన్ని ఆప్షన్లు తెరిచాను. | marinni aapshanlu terichaanu. |
| voice.pages:CONFIRM[plan_trip] | Opened a new trip. | కొత్త ట్రిప్ తెరిచాను. | kotta trip terichaanu. |
| voice.tools.actions:CATEGORY_WORD[food] | food | ఫుడ్ | phud |
| voice.tools.actions:CATEGORY_WORD[transport] | transport | ప్రయాణం | prayaanam |
| voice.tools.actions:CATEGORY_WORD[stay] | stay | బస | basa |
| voice.tools.actions:CATEGORY_WORD[shopping] | shopping | షాపింగ్ | shaapimg |
| voice.tools.actions:CATEGORY_WORD[tickets] | tickets | టికెట్లు | tiketlu |
| voice.tools.actions:CATEGORY_WORD[other] | other | ఇతర | itara |
| voice.tools.actions:T[no_trip] | Which trip? | ఏ ట్రిప్‌లో? | e trip‌lo? |
| voice.tools.actions:T[trip_changed] | A different trip is open now, so nothing changed. Please say it again. | ఇప్పుడు వేరే ట్రిప్ తెరిచి ఉంది, కాబట్టి ఏమీ మార్చలేదు. మళ్ళీ చెప్పండి. | ippudu vere trip terichi umdi, kaabatti emee maarchaledu. mallee cheppamdi. |
| voice.tools.actions:T[no_itinerary] | This trip's itinerary isn't ready yet. | ఈ ట్రిప్ ఇటినరరీ ఇంకా రెడీ కాలేదు. | ee trip itinararee imkaa redee kaaledu. |
| voice.tools.actions:T[which_activity] | Which activity? I couldn't find that name in the itinerary. | ఏ యాక్టివిటీ? ఇటినరరీలో ఆ పేరు కనిపించలేదు. | e yaaktivitee? itinarareelo aa peru kanipimchaledu. |
| voice.tools.actions:T[no_activity_named] | Which activity? | ఏ యాక్టివిటీ? | e yaaktivitee? |
| voice.tools.actions:T[no_place] | Which place? Search for it or open it first, then say save. | ఏ ప్లేస్? ముందు వెతకండి లేదా తెరవండి, తర్వాత సేవ్ అనండి. | e ples? mumdu vetakamdi ledaa teravamdi, tarvaata sev anamdi. |
| voice.tools.actions:T[not_saved] | That place isn't saved. | ఆ ప్లేస్ సేవ్ చేసి లేదు. | aa ples sev chesi ledu. |
| voice.tools.actions:T[bad_amount] | How much was it, in rupees? | ఎంత రూపాయలు అయింది? | emta roopaayalu ayimdi? |
| voice.tools.actions:T[regen_ask] | Rebuild the whole itinerary? It will take a little time. | ఇటినరరీ మొత్తం మళ్ళీ తయారు చేయనా? కొంత టైమ్ పడుతుంది. | itinararee mottam mallee tayaaru cheyanaa? komta taim padutumdi. |
| voice.tools.actions:T[regen_busy] | The itinerary is already being rebuilt, please wait. | ఇటినరరీ తయారవుతోంది, కాస్త ఆగండి. | itinararee tayaaravutomdi, kaasta aagamdi. |
| voice.tools.actions:T[regen_done] | Rebuilding the itinerary. I'll tell you when it's ready. | ఇటినరరీ మళ్ళీ తయారు చేస్తున్నాను. రెడీ అవ్వగానే చెప్తాను. | itinararee mallee tayaaru chestunnaanu. redee avvagaane cheptaanu. |
| voice.tools.actions:T[rate_limited] | Too many requests right now, please try again in a bit. | ఇప్పుడు చాలా రిక్వెస్ట్‌లు వస్తున్నాయి, కాసేపయ్యాక ప్రయత్నించండి. | ippudu chaalaa rikvest‌lu vastunnaayi, kaasepayyaaka prayatnimchamdi. |
| voice.tools.actions:T[failed] | That didn't work, please try again. | అది కాలేదు, మళ్ళీ ప్రయత్నించండి. | adi kaaledu, mallee prayatnimchamdi. |
| voice.tools.actions:T[gone] | That trip isn't available any more; nothing changed. | ఆ ట్రిప్ ఇప్పుడు లేదు; ఏమీ మార్చలేదు. | aa trip ippudu ledu; emee maarchaledu. |
| voice.tools.lookups:MODE_WORDS[drive] | by car | కారులో | kaarulo |
| voice.tools.lookups:MODE_WORDS[two_wheeler] | by bike | బైక్ మీద | baik meeda |
| voice.tools.lookups:MODE_WORDS[walk] | on foot | నడిచి | nadichi |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_yes] | Yes, rain is likely. | అవును, వర్షం పడొచ్చు. | avunu, varsham padochchu. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_maybe] | Maybe, it could rain. | బహుశా వర్షం పడొచ్చు. | bahushaa varsham padochchu. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_no] | No, rain is unlikely. | లేదు, వర్షం పడే అవకాశం తక్కువ. | ledu, varsham pade avakaasham takkuva. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_fine] | Yes, the weather looks fine. | అవును, వాతావరణం బాగుంది. | avunu, vaataavaranam baagumdi. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_rain] | There's a high chance of rain. | వర్షం పడే అవకాశం ఎక్కువ. | varsham pade avakaasham ekkuva. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_hot] | It will be very hot. | చాలా వేడిగా ఉంటుంది. | chaalaa vedigaa umtumdi. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_cold] | It will be quite cold. | బాగా చలిగా ఉంటుంది. | baagaa chaligaa umtumdi. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_okay] | The weather is okay. | వాతావరణం పర్లేదు. | vaataavaranam parledu. |
| voice.tools.smart:TEXT[no_trip] | Open a trip first. | ముందు ఒక ట్రిప్ తెరవండి. | mumdu oka trip teravamdi. |
| voice.tools.smart:TEXT[no_itinerary] | Your itinerary isn't ready yet. | ఇటినరరీ ఇంకా రెడీ కాలేదు. | itinararee imkaa redee kaaledu. |
| voice.tools.smart:TEXT[not_found] | I couldn't find that trip. | ఆ ట్రిప్ కనిపించలేదు. | aa trip kanipimchaledu. |
| voice.tools.smart:TEXT[need_day] | Which day? Say the day number, or today or tomorrow. | ఏ రోజు? రోజు నంబర్ చెప్పండి, లేదా ఈరోజు, రేపు అనండి. | e roju? roju nambar cheppamdi, ledaa eeroju, repu anamdi. |
| voice.tools.smart:TEXT[outside_trip] | The trip runs from {start} to {end}. Which day? | ట్రిప్ {start} నుంచి {end} వరకు. ఏ రోజు? | trip {start} numchi {end} varaku. e roju? |
| voice.tools.smart:TEXT[past_day] | That day has already passed. | ఆ రోజు అయిపోయింది. | aa roju ayipoyimdi. |
| voice.tools.smart:TEXT[too_far] | There's no forecast that far ahead yet. | అంత ముందుకి ఇంకా వాతావరణ అంచనా లేదు. | amta mumduki imkaa vaataavarana amchanaa ledu. |
| voice.tools.smart:TEXT[forecast_unavailable] | I couldn't get the weather right now. | ఇప్పుడు వాతావరణం దొరకడం లేదు. | ippudu vaataavaranam dorakadam ledu. |
| voice.tools.smart:TEXT[no_bad_weather_day] | {when}, the weather looks fine, so there's no need to change the plan. | {when} వాతావరణం బాగుంది, ప్లాన్ మార్చక్కర్లేదు. | {when} vaataavaranam baagumdi, plaan maarchakkarledu. |
| voice.tools.smart:TEXT[no_bad_weather_trip] | The weather looks fine for your trip, so there's no need to change the plan. | మీ ట్రిప్‌కి వాతావరణం బాగుంది, ప్లాన్ మార్చక్కర్లేదు. | mee trip‌ki vaataavaranam baagumdi, plaan maarchakkarledu. |
| voice.tools.smart:TEXT[no_indoor_needed] | The weather is bad, but none of your plans need changing. | వాతావరణం బాలేదు, కానీ ప్లాన్‌లో ఏదీ మార్చక్కర్లేదు. | vaataavaranam baaledu, kaanee plaan‌lo edee maarchakkarledu. |
| voice.tools.smart:TEXT[rate_limited] | Please try again in a little while. | కాసేపయ్యాక ప్రయత్నించండి. | kaasepayyaaka prayatnimchamdi. |
| voice.tools.smart:TEXT[failed] | I couldn't change the plan right now, please try again in a bit. | ఇప్పుడు ప్లాన్ మార్చలేకపోయాను, కాసేపయ్యాక ప్రయత్నించండి. | ippudu plaan maarchalekapoyaanu, kaasepayyaaka prayatnimchamdi. |
| voice.tools.smart:TEXT[need_budget] | First tell me your budget. How much is it? | ముందు బడ్జెట్ చెప్పండి. ఎంత? | mumdu badjet cheppamdi. emta? |
| voice.tools.smart:TEXT[budget_low] | The budget must be at least {min} rupees. How much is it? | బడ్జెట్ కనీసం {min} రూపాయలు ఉండాలి. ఎంత? | badjet kaneesam {min} roopaayalu umdaali. emta? |
| voice.tools.smart:TEXT[budget_high] | The budget can be at most {max} rupees. How much is it? | బడ్జెట్ గరిష్టంగా {max} రూపాయలు. ఎంత? | badjet garishtamgaa {max} roopaayalu. emta? |
| voice.tools.smart:TEXT[within_budget] | Your plan is already within budget. | మీ ప్లాన్ ఇప్పటికే బడ్జెట్‌లో ఉంది. | mee plaan ippatike badjet‌lo umdi. |
| voice.tools.smart:TEXT[no_savings] | I couldn't find cheaper options. | ఇంతకంటే చవకైన ఆప్షన్ దొరకలేదు. | imtakamte chavakaina aapshan dorakaledu. |
| voice.tools.smart:TEXT[no_activities] | There are no activities on that day. | ఆ రోజున యాక్టివిటీలు ఏమీ లేవు. | aa rojuna yaaktiviteelu emee levu. |
| voice.tools.smart:TEXT[stale] | The plan had already changed, so nothing was changed. | ప్లాన్ ఈలోపు మారింది, కాబట్టి ఏమీ మార్చలేదు. | plaan eelopu maarimdi, kaabatti emee maarchaledu. |
| voice.tools.smart:TEXT[weather_q] | {when} the forecast is {cond}. Shall I {what}? | {when} {cond} అని అంచనా. {what}? | {when} {cond} ani amchanaa. {what}? |
| voice.tools.smart:TEXT[budget_q] | To save {saving}, shall I {what}? | {saving} ఆదా చేయడానికి {what}? | {saving} aadaa cheyadaaniki {what}? |
| voice.tools.smart:TEXT[day_q_MINIMIZE_TRAVEL_TIME] | Shall I reorder day {n} to cut travel time? | ప్రయాణ సమయం తగ్గించడానికి {n}వ రోజుని మళ్ళీ అమర్చనా? | prayaana samayam taggimchadaaniki {n}va rojuni mallee amarchanaa? |
| voice.tools.smart:TEXT[day_q_RELAXED] | Shall I make day {n} more relaxed? | {n}వ రోజుని కాస్త రిలాక్స్‌డ్‌గా చేయనా? | {n}va rojuni kaasta rilaaks‌d‌gaa cheyanaa? |
| voice.tools.smart:TEXT[day_q_MORE_SIGHTS] | Shall I reorder day {n} to fit in more sights? | ఎక్కువ ప్లేసెస్ చూడటానికి {n}వ రోజుని మార్చనా? | ekkuva pleses choodataaniki {n}va rojuni maarchanaa? |
| voice.tools.smart:TEXT[applied] | Done. {what} | అయిపోయింది. {what} | ayipoyimdi. {what} |
| voice.tools.smart:TEXT[day_applied] | Day {n} is now: {titles}. | {n}వ రోజు ఇప్పుడు: {titles}. | {n}va roju ippudu: {titles}. |
| voice.tools.smart:TEXT[cancelled] | Okay, nothing was changed. | సరే, ఏమీ మార్చడం లేదు. | sare, emee maarchadam ledu. |
| voice.tools.smart:TEXT[budget_ask_amount] | What should the budget be? | బడ్జెట్ ఎంత పెట్టాలి? | badjet emta pettaali? |
| voice.tools.smart:TEXT[budget_same] | The budget is already {amount}. | బడ్జెట్ ఇప్పటికే {amount} ఉంది. | badjet ippatike {amount} umdi. |
| voice.tools.smart:TEXT[budget_change_q] | Change the trip budget from {old} to {new}? | ట్రిప్ బడ్జెట్‌ని {old} నుంచి {new}కి మార్చనా? | trip badjet‌ni {old} numchi {new}ki maarchanaa? |
| voice.tools.smart:TEXT[budget_set_q] | Set the trip budget to {new}? | ట్రిప్ బడ్జెట్ {new} పెట్టనా? | trip badjet {new} pettanaa? |
| voice.tools.smart:TEXT[budget_set_done] | Done. The budget is now {new}. | అయిపోయింది. బడ్జెట్ ఇప్పుడు {new}. | ayipoyimdi. badjet ippudu {new}. |
| tour_guide_service:VOICE_DECLINE | I can only help with your trip. | నేను మీ ట్రిప్ విషయాల్లో మాత్రమే సాయం చేయగలను. | nenu mee trip vishayaallo maatrame saayam cheyagalanu. |
| tour_guide_service:VOICE_LANG_RULE | Reply in simple English. | Reply in natural, simple, colloquial spoken Telugu written in its own script (not formal or literary). Keep it short. | Reply in natural, simple, colloquial spoken Telugu written in its own script (not formal or literary). Keep it short. |
| voice.agent:OK_NO_REPLY | Okay. | సరే. | sare. |
| voice.agent:PLAN_DECLINED | Okay. | సరే. | sare. |
| voice.languages:OR_WORD |  or  |  లేదా  |  ledaa  |
| voice.languages:AND_WORD |  and  |  ఇంకా  |  imkaa  |
| voice.tools.actions:OR_WORD |  or  |  లేదా  |  ledaa  |
| voice.tools.actions:AND_WORD |  and  |  ఇంకా  |  imkaa  |
| voice.tools.lookups:OR_WORD |  or  |  లేదా  |  ledaa  |
| voice.tools.lookups:AND_WORD |  and  |  ఇంకా  |  imkaa  |
| voice.languages:_RULE_OVERRIDE |  | - Always reply in colloquial spoken Telugu (its own script, not formal or literary), whatever language the user speaks. Keep it short. | - Always reply in colloquial spoken Telugu (its own script, not formal or literary), whatever language the user speaks. Keep it short. |

## Inline replies

| key | English meaning | Telugu | Roman (approx.) |
|---|---|---|---|
| actions.add_expense.1 | Add ₹{amount} for {title} under {word} to your {trip_label(ctx)} trip? | {trip_label} ట్రిప్‌లో {word} కింద {title}కి ₹{amount:,} యాడ్ చేయనా? | {trip_label} trip‌lo {word} kimda {title}ki ₹{amount:,} yaad cheyanaa? |
| actions.add_expense.2 | Add ₹{amount} for {title} under {word}? | {word} కింద {title}కి ₹{amount:,} యాడ్ చేయనా? | {word} kimda {title}ki ₹{amount:,} yaad cheyanaa? |
| actions.mark_activity_done.1 | In your {trip_label(ctx)} trip,  | {trip_label} ట్రిప్‌లో | {trip_label} trip‌lo |
| actions.mark_activity_done.2 | {where}marked {act.title} as done. | {where} {act_title} అయిపోయినట్టు మార్క్ చేశాను. | {where} {act_title} ayipoyinattu maark cheshaanu. |
| actions.mark_activity_done.3 | {where}{act.title} is no longer marked done. | {where} {act_title} మీద అయిపోయింది మార్క్ తీసేశాను. | {where} {act_title} meeda ayipoyimdi maark teeseshaanu. |
| actions.regenerate_itinerary.1 | Rebuild your {trip_label(ctx)} trip's whole itinerary? It will take a little time. | {trip_label} ట్రిప్ ఇటినరరీ మొత్తం మళ్ళీ తయారు చేయనా? కొంత టైమ్ పడుతుంది. | {trip_label} trip itinararee mottam mallee tayaaru cheyanaa? komta taim padutumdi. |
| actions.run_add_expense.1 | Added ₹{amount} under {word}. | {word} కింద ₹{amount:,} యాడ్ చేశాను. | {word} kimda ₹{amount:,} yaad cheshaanu. |
| actions.save_place.1 | {name} is already saved. | {name} ఇప్పటికే సేవ్ అయి ఉంది. | {name} ippatike sev ayi umdi. |
| actions.save_place.2 | Saved {name}. | {name} సేవ్ చేశాను. | {name} sev cheshaanu. |
| actions.swap_activity.1 | Here are options instead of {act.title}. Pick one. | {act_title}కి బదులు కొన్ని ఆప్షన్లు చూపిస్తున్నాను. నచ్చినది ఎంచుకోండి. | {act_title}ki badulu konni aapshanlu choopistunnaanu. nachchinadi emchukomdi. |
| actions.unsave_place.1 | Which one: {names}? | ఏది: {names}? | edi: {names}? |
| actions.unsave_place.2 | Removed {name} from saved places. | {name} సేవ్ లిస్ట్ నుంచి తీసేశాను. | {name} sev list numchi teeseshaanu. |
| agent.run_agent.1 | Showing {name} on the map. | {name} మ్యాప్‌లో చూపించాను. | {name} myaap‌lo choopimchaanu. |
| booking_flow.person_label.1 | Child {n} | పిల్లలు {n} | pillalu {n} |
| booking_flow.person_label.2 | Traveller {n} | ప్రయాణికుడు {n} | prayaanikudu {n} |
| booking_flow.spoken_review.1 | Cheapest flight | చవకైన ఫ్లైట్ | chavakaina phlait |
| draft.question_for.1 | From which date? | ఏ తేదీ నుంచి వెళ్ళాలి? | e tedee numchi vellaali? |
| lookups.choice_reply.1 | Did you mean {joined}? | {joined} అంటున్నారా? | {joined} amtunnaaraa? |
| lookups.days.1 | {n} days | {n} రోజులు | {n} rojulu |
| lookups.get_travel_time.1 | Distance to which place? | ఏ ప్లేస్‌కి దూరం? | e ples‌ki dooram? |
| lookups.get_travel_time.2 | I couldn't find that place. | ఆ ప్లేస్ దొరకలేదు. | aa ples dorakaledu. |
| lookups.get_travel_time.3 | You're at {name}. | మీరు {name}లోనే ఉన్నారు. | meeru {name}lone unnaaru. |
| lookups.get_travel_time.4 | You're far from {name}: {km} km in a straight line. | మీరు {name}కి దూరంగా ఉన్నారు, నేరుగా {km} కి.మీ. | meeru {name}ki dooramgaa unnaaru, nerugaa {km} ki.mee. |
| lookups.get_travel_time.5 | I couldn't find a route there. In a straight line it's {straight}. | అక్కడికి రూట్ దొరకలేదు. నేరుగా దూరం {straight}. | akkadiki root dorakaledu. nerugaa dooram {straight}. |
| lookups.get_weather.1 | For which day? | ఏ రోజు వాతావరణం? | e roju vaataavaranam? |
| lookups.get_weather.2 | There's no forecast that far ahead yet. | అంత ముందుకి ఇంకా వాతావరణ అంచనా లేదు. | amta mumduki imkaa vaataavarana amchanaa ledu. |
| lookups.get_weather.3 | I couldn't find that place. | ఆ ప్లేస్ దొరకలేదు. | aa ples dorakaledu. |
| lookups.get_weather.4 | Weather for which place? | ఏ ప్లేస్ వాతావరణం చెప్పాలి? | e ples vaataavaranam cheppaali? |
| lookups.get_weather.5 | I couldn't get the weather right now. | ఇప్పుడు వాతావరణం దొరకడం లేదు. | ippudu vaataavaranam dorakadam ledu. |
| lookups.get_weather.6 | I couldn't get the weather right now. | ఇప్పుడు వాతావరణం దొరకడం లేదు. | ippudu vaataavaranam dorakadam ledu. |
| lookups.list_my_trips.1 | You have no past trips. | పాత ట్రిప్‌లు ఏమీ లేవు. | paata trip‌lu emee levu. |
| lookups.list_my_trips.2 | You don't have any trips yet. Want to plan one? | ఇప్పుడు ట్రిప్‌లు ఏమీ లేవు. కొత్తది ప్లాన్ చేయనా? | ippudu trip‌lu emee levu. kottadi plaan cheyanaa? |
| lookups.open_trip.1 | You don't have any trips yet. | ఇప్పుడు ట్రిప్‌లు ఏమీ లేవు. | ippudu trip‌lu emee levu. |
| lookups.open_trip.2 | Opened your {_short_name(t)} trip. | {short_name} ట్రిప్ తెరిచాను. | {short_name} trip terichaanu. |
| lookups.rough_distance.1 | about {m} metres | దాదాపు {m} మీటర్లు | daadaapu {m} meetarlu |
| lookups.rough_distance.2 | about {txt} km | దాదాపు {txt} కిలోమీటర్లు | daadaapu {txt} kilomeetarlu |
| lookups.search_nearby.1 | What should I look for? A restaurant, cafe or hotel? | ఏం వెతకాలి? రెస్టారెంట్, కెఫే, లేక హోటల్? | em vetakaali? restaaremt, kephe, leka hotal? |
| lookups.search_nearby.2 | Near which place should I look? | ఎక్కడ దగ్గర చూడాలి? | ekkada daggara choodaali? |
| lookups.search_place.1 | Which place? | ఏ ప్లేస్? | e ples? |
| lookups.search_place.2 | I couldn't find that place. | ఆ ప్లేస్ దొరకలేదు. | aa ples dorakaledu. |
| lookups.search_place.3 | Showing {label} on the map. | {label} మ్యాప్‌లో చూపించాను. | {label} myaap‌lo choopimchaanu. |
| lookups.search_place.4 | {name} is in {where}. Shall I show it on the map? | {name} {where}లో ఉంది. మ్యాప్‌లో చూపించనా? | {name} {where}lo umdi. myaap‌lo choopimchanaa? |
| lookups.search_place.5 | I found {name}. Shall I show it on the map? | {name} దొరికింది. మ్యాప్‌లో చూపించనా? | {name} dorikimdi. myaap‌lo choopimchanaa? |
| lookups.when.1 | from {day} | {day} నుంచి | {day} numchi |

## Day words and months

| key | English meaning | Telugu | Roman (approx.) |
|---|---|---|---|
| day 0 | today | ఈరోజు | eeroju |
| day 1 | tomorrow | రేపు | repu |
| day 2 | day after tomorrow | ఎల్లుండి | ellumdi |
| month 1 | 1 | జనవరి | janavari |
| month 2 | 2 | ఫిబ్రవరి | phibravari |
| month 3 | 3 | మార్చి | maarchi |
| month 4 | 4 | ఏప్రిల్ | epril |
| month 5 | 5 | మే | me |
| month 6 | 6 | జూన్ | joon |
| month 7 | 7 | జూలై | joolai |
| month 8 | 8 | ఆగస్టు | aagastu |
| month 9 | 9 | సెప్టెంబర్ | septembar |
| month 10 | 10 | అక్టోబర్ | aktobar |
| month 11 | 11 | నవంబర్ | navambar |
| month 12 | 12 | డిసెంబర్ | disembar |

## Pre-made audio lines (make_acks.py)

| key | English meaning | Telugu | Roman (approx.) |
|---|---|---|---|
| ack | One second. (after a slow turn) | ఒక్క నిమిషం. | okka nimisham. |
| stt_failed | Sorry, I didn't catch that. | సారీ, సరిగ్గా వినిపించలేదు. ఒకసారి మళ్ళీ చెప్పండి. | saaree, sariggaa vinipimchaledu. okasaari mallee cheppamdi. |
| backend_failed | Sorry, no answer right now. Try again shortly. | సారీ, ఇప్పుడు సమాధానం దొరకడం లేదు. కాసేపయ్యాక మళ్ళీ ప్రయత్నించండి. | saaree, ippudu samaadhaanam dorakadam ledu. kaasepayyaaka mallee prayatnimchamdi. |
| stt_limit | This voice session reached its limit; the mic is turning off. | ఈ సెషన్ లిమిట్ అయిపోయింది, కాబట్టి మైక్ ఆఫ్ అవుతోంది. కాసేపయ్యాక మళ్ళీ మొదలుపెట్టండి. | ee seshan limit ayipoyimdi, kaabatti maik aaph avutomdi. kaasepayyaaka mallee modalupettamdi. |

## Phrases to speak when testing

| key | English meaning | Telugu | Roman (approx.) |
|---|---|---|---|
| travel | Plan a trip to Jaipur | జైపూర్‌కి ఒక ట్రిప్ ప్లాన్ చేయండి | jaipoor‌ki oka trip plaan cheyamdi |
| date | 25 December to 2 January | డిసెంబర్ ఇరవై ఐదు నుంచి జనవరి రెండు వరకు | disembar iravai aidu numchi janavari remdu varaku |
| people | Two adults, no children | ఇద్దరు పెద్దలు, పిల్లలు లేరు | iddaru peddalu, pillalu leru |
| budget | Budget fifty thousand | బడ్జెట్ యాభై వేలు | badjet yaabhai velu |
| yes | Yes, okay | అవును, సరే | avunu, sare |
| no | No, don't | లేదు, వద్దు | ledu, vaddu |
| weather | Will it rain tomorrow? | రేపు వర్షం పడుతుందా | repu varsham padutumdaa |
| nearby | Is there a good restaurant nearby? | దగ్గర్లో మంచి రెస్టారెంట్ ఉందా | daggarlo mamchi restaaremt umdaa |
| map | Show it on the map | మ్యాప్‌లో చూపించండి | myaap‌lo choopimchamdi |
| cancel | Cancel the booking | బుకింగ్ క్యాన్సల్ చేయండి | bukimg kyaansal cheyamdi |
| unclear | I don't get this (should be asked again) | నాకు ఇది అర్థం కాలేదు | naaku idi artham kaaledu |

## Word lists (what the app listens for)

The key names the list in the code. Long number lists are cut.

| list | words |
|---|---|
| voice.agent:_CANCEL_FIRST_WORDS | రద్దు క్యాన్సల్ కాన్సల్ |
| voice.agent:_DECLINE_FOLLOWUP_BLOCK | హోటల్ ఫుడ్ భోజనం టికెట్ మ్యాప్ ప్లేస్ బడ్జెట్ బస్ ట్రైన్ టాక్సీ ఆటో బీచ్ విమానం ఎయిర్ పోర్ట్ వర్షం వాతావరణం తెరవండి చూపించండి బుక్ ఈరోజు రేపు bhojanam varsham ట్రిప్ ప్రయాణం యాత్ర ప్లాన్ ఇటినరరీ prayanam |
| voice.agent:_DECLINE_FOLLOWUP_REFS | ఇది దీన్ని దీనికి అది దాన్ని దానికి idi deenni adi daanni |
| voice.agent:_DELETE_WORDS_BN | డిలీట్ తొలగించు తొలగించండి తీసేయండి delete tolaginchandi teeseyandi |
| voice.agent:_NO | కాదు లేదు వద్దు వద్దండి నో తప్పు రద్దు క్యాన్సల్ ఆపండి ఆపు చాలు kaadu ledu vaddu thappu raddu aapandi chaalu చేయకండి చేయొద్దు అవసరం లేదండి థాంక్స్ ధన్యవాదాలు ట్రిప్ ప్లీజ్ cheyakandi cheyoddu avasaram |
| voice.agent:_NO_BN | కాదు లేదు వద్దు వద్దండి నో తప్పు రద్దు క్యాన్సల్ ఆపండి ఆపు చాలు kaadu ledu vaddu thappu raddu aapandi chaalu చేయకండి చేయొద్దు అవసరం లేదండి థాంక్స్ ధన్యవాదాలు ట్రిప్ ప్లీజ్ cheyakandi cheyoddu avasaram |
| voice.agent:_NO_BN_CORE | కాదు లేదు వద్దు వద్దండి నో తప్పు రద్దు క్యాన్సల్ ఆపండి ఆపు చాలు kaadu ledu vaddu thappu raddu aapandi chaalu |
| voice.agent:_NO_CORE | కాదు లేదు వద్దు వద్దండి నో తప్పు రద్దు క్యాన్సల్ ఆపండి ఆపు చాలు kaadu ledu vaddu thappu raddu aapandi chaalu |
| voice.agent:_ORIGIN_SKIP_FILLER | నేను నా నాకు ఇప్పుడు ఊరు చోటు తెలియదు తెలీదు అది ఇది సిటీ వెళ్తున్నా చెప్తాను కొంచెం వదిలేయండి లేదు సరే nenu naaku ippudu teliyadu teleedu ఎక్కడ ఎక్కడి ఎక్కడినుంచి నుంచి స్టార్ట్ బయలుదేరే ekkada ekkadinunchi nunchi |
| voice.agent:_ORIGIN_SKIP_PHRASES | (తెలియదు) (తెలీదు) (నాకు తెలియదు) (నాకు తెలీదు) (గుర్తు లేదు) (వదిలేయండి) (ఇప్పుడు వద్దు) (తర్వాత చూద్దాం) (స్కిప్) (teliyadu) (naaku teliyadu) (ippudu vaddu) |
| voice.agent:_ORIGIN_START | ఎక్కడ ఎక్కడి ఎక్కడినుంచి నుంచి స్టార్ట్ బయలుదేరే ekkada ekkadinunchi nunchi |
| voice.agent:_ORIGIN_WHEN | ఎప్పుడు తేదీ రోజు eppudu tedi roju |
| voice.agent:_PLAN_START | మొదలుపెట్టండి స్టార్ట్ దీనితో దానితో నుంచి చేయండి ప్లాన్ సరే ప్లీజ్ modalupettandi |
| voice.agent:_REQUEST_WORDS | చేయండి చెయ్యండి తయారు ప్లాన్ బుక్ బుకింగ్ కన్ఫర్మ్ మొదలుపెట్టండి cheyandi modalupettandi ట్రిప్ ప్రయాణం యాత్ర ప్లాన్ ఇటినరరీ prayanam |
| voice.agent:_SAVE_WORDS_BN | సేవ్ సేవ్డ్ |
| voice.agent:_THANKS_WORDS | థాంక్స్ ధన్యవాదాలు సూపర్ బాగుంది బావుంది మంచిది సరే ఓకే అన్నా అక్కా సార్ చాలు అంతే అయిపోయింది dhanyavadalu bagundi manchidi |
| voice.agent:_TRIP_WORDS_BN | ట్రిప్ ప్రయాణం యాత్ర ప్లాన్ ఇటినరరీ prayanam |
| voice.agent:_YES | అవును ఔను ఆ ఆఁ సరే సరేనండి ఓకే ఒకే ఉంది తప్పకుండా ఖచ్చితంగా కన్ఫర్మ్ చూపించండి చూపించు avunu aunu sare thappakunda khachitanga chupinchandi చేయండి చెయ్యండి చెయ్ చేయి పెట్టండి ఇవ్వండి ప్లీజ్ అండి cheyandi cheyyandi pettandi ivvandi andi |
| voice.agent:_YES_BN | అవును ఔను ఆ ఆఁ సరే సరేనండి ఓకే ఒకే ఉంది తప్పకుండా ఖచ్చితంగా కన్ఫర్మ్ చూపించండి చూపించు avunu aunu sare thappakunda khachitanga chupinchandi చేయండి చెయ్యండి చెయ్ చేయి పెట్టండి ఇవ్వండి ప్లీజ్ అండి cheyandi cheyyandi pettandi ivvandi andi |
| voice.agent:_YES_BN_CORE | అవును ఔను ఆ ఆఁ సరే సరేనండి ఓకే ఒకే ఉంది తప్పకుండా ఖచ్చితంగా కన్ఫర్మ్ చూపించండి చూపించు avunu aunu sare thappakunda khachitanga chupinchandi |
| voice.agent:_YES_CORE | అవును ఔను ఆ ఆఁ సరే సరేనండి ఓకే ఒకే ఉంది తప్పకుండా ఖచ్చితంగా కన్ఫర్మ్ చూపించండి చూపించు avunu aunu sare thappakunda khachitanga chupinchandi |
| voice.bn_words:BN_DAY_WORDS | ఈరోజు=0 ఇవాళ=0 నేడు=0 eeroju=0 ivala=0 రేపు=1 repu=1 ఎల్లుండి=2 ellundi=2 |
| voice.bn_words:BN_MONTH_VARIANTS | జనవరి=1 ఫిబ్రవరి=2 మార్చి=3 ఏప్రిల్=4 మే=5 జూన్=6 జూలై=7 ఆగస్టు=8 సెప్టెంబర్=9 అక్టోబర్=10 నవంబర్=11 డిసెంబర్=12 janavari=1 phibravari=2 మార్చ్=3 maarchi=3 epril=4 joon=6 జులై=7 ఆగస్ట్=8 aagastu=8 సెప్టెంబరు=9 అక్టోబరు=10 నవంబరు=11 navambar=11 డిసెంబరు=12 disembar=12 |
| voice.bn_words:BN_MULTIPLIERS | వెయ్యి=1000 వేలు=1000 వేల=1000 veyyi=1000 velu=1000 vela=1000 లక్ష=100000 లక్షలు=100000 laksha=100000 lakshalu=100000 lakh=100000 కోటి=10000000 కోట్లు=10000000 koti=10000000 |
| voice.bn_words:BN_NUMBER_VARIANTS | సున్నా=0 జీరో=0 sunna=0 ఒకటి=1 ఒక్కటి=1 okati=1 రెండు=2 rendu=2 మూడు=3 moodu=3 నాలుగు=4 naalugu=4 ఐదు=5 అయిదు=5 aidu=5 ayidu=5 ఆరు=6 aaru=6 ఏడు=7 yedu=7 ఎనిమిది=8 enimidi=8 తొమ్మిది=9 tommidi=9 పది=10 padi=10 పదకొండు=11 padakondu=11 పన్నెండు=12 pannendu=12 పదమూడు=13 padamoodu=13 పద్నాలుగు=14 padnaalugu=14 పదిహేను=15 padihenu=15 పదహారు=16 padahaaru=16 పదిహేడు=17 padihedu=17 పద్దెనిమిది=18 paddenimidi=18 పందొమ్మిది=19 pandommidi=19 ఇరవై=20 iravai=20 ముప్పై=30 muppai=30 నలభై=40 nalabhai=40 యాభై=50 యాబై=50 yabhai=50 అరవై=60 aravai=60 డెబ్బై=70 debbai=70 ఎనభై=80 enabhai=80 తొంభై=90 tombhai=90 వంద=100 నూరు=100 vanda=100 ఇరవైఒకటి=21 ఇరవైఒక్కటి=21 ఇరవైరెండు=22 ఇరవైమూడు=23 ఇరవైనాలుగు=24 ఇరవైఐదు=25 ఇరవైఅయిదు=25 ఇరవైఆరు=26 ఇరవైఏడు=27 ఇరవైఎనిమిది=28 ఇరవైతొమ్మిది=29 ముప్పైఒకటి=31 ముప్పైఒక్కటి=31 ముప్పైరెండు=32 ముప్పైమూడు=33 ముప్పైనాలుగు=34 ముప్పైఐదు=35 ముప్పైఅయిదు=35 ముప్పైఆరు=36 ముప్పైఏడు=37 ముప్పైఎ… |
| voice.bn_words:BN_ZERO_ANSWERS | ఎవరూ లేరు ఎవరూ రావడం లేదు పిల్లలు లేరు లేరు లేదు వద్దు evaru leru pillalu leru |
| voice.booking_voice:NUMBER_WORDS | సున్నా=0 జీరో=0 sunna=0 ఒకటి=1 ఒక్కటి=1 okati=1 రెండు=2 rendu=2 మూడు=3 moodu=3 నాలుగు=4 naalugu=4 ఐదు=5 అయిదు=5 aidu=5 ayidu=5 ఆరు=6 aaru=6 ఏడు=7 yedu=7 ఎనిమిది=8 enimidi=8 తొమ్మిది=9 tommidi=9 పది=10 padi=10 పదకొండు=11 padakondu=11 పన్నెండు=12 pannendu=12 పదమూడు=13 padamoodu=13 పద్నాలుగు=14 padnaalugu=14 పదిహేను=15 padihenu=15 పదహారు=16 padahaaru=16 పదిహేడు=17 padihedu=17 పద్దెనిమిది=18 paddenimidi=18 పందొమ్మిది=19 pandommidi=19 ఇరవై=20 iravai=20 ముప్పై=30 muppai=30 నలభై=40 nalabhai=40 యాభై=50 యాబై=50 yabhai=50 అరవై=60 aravai=60 డెబ్బై=70 debbai=70 ఎనభై=80 enabhai=80 తొంభై=90 tombhai=90 వంద=100 నూరు=100 vanda=100 ఇరవైఒకటి=21 ఇరవైఒక్కటి=21 ఇరవైరెండు=22 ఇరవైమూడు=23 ఇరవైనాలుగు=24 ఇరవైఐదు=25 ఇరవైఅయిదు=25 ఇరవైఆరు=26 ఇరవైఏడు=27 ఇరవైఎనిమిది=28 ఇరవైతొమ్మిది=29 ముప్పైఒకటి=31 ముప్పైఒక్కటి=31 ముప్పైరెండు=32 ముప్పైమూడు=33 ముప్పైనాలుగు=34 ముప్పైఐదు=35 ముప్పైఅయిదు=35 ముప్పైఆరు=36 ముప్పైఏడు=37 ముప్పైఎ… |
| voice.booking_voice:_AC | ఏసీ క్లాస్ టైర్ |
| voice.booking_voice:_AGE_LABELS | వయసు వయస్సు ఏళ్ళు |
| voice.booking_voice:_AGE_UNITS | వయసు వయస్సు ఏళ్ళు vayasu yellu సంవత్సరం సంవత్సరాలు samvatsaram |
| voice.booking_voice:_AIRLINE_FILLER | ఎయిర్ లైన్ ఎయిర్ లైన్స్ ఫ్లైట్ కావాలి ఏదైనా ఒక మాత్రమే kavali edaina |
| voice.booking_voice:_AIRLINE_PHRASES | ఇండిగో → IndiGo ఎయిర్ ఇండియా → Air India స్పైస్ జెట్ → SpiceJet స్పైస్ జెట్ → SpiceJet విస్తారా → Vistara ఆకాశ ఎయిర్ → Akasa Air ఆకాసా → Akasa Air ఎయిర్ ఇండియా ఎక్స్ ప్రెస్ → Air India Express అలయన్స్ ఎయిర్ → Alliance Air |
| voice.booking_voice:_SAID_PHRASES | ఇండిగో → IndiGo ఎయిర్ ఇండియా → Air India స్పైస్ జెట్ → SpiceJet స్పైస్ జెట్ → SpiceJet విస్తారా → Vistara ఆకాశ ఎయిర్ → Akasa Air ఆకాసా → Akasa Air ఎయిర్ ఇండియా ఎక్స్ ప్రెస్ → Air India Express అలయన్స్ ఎయిర్ → Alliance Air |
| voice.booking_voice:_BN_AIRLINE_PHRASES | ఇండిగో → IndiGo ఎయిర్ ఇండియా → Air India స్పైస్ జెట్ → SpiceJet స్పైస్ జెట్ → SpiceJet విస్తారా → Vistara ఆకాశ ఎయిర్ → Akasa Air ఆకాసా → Akasa Air ఎయిర్ ఇండియా ఎక్స్ ప్రెస్ → Air India Express అలయన్స్ ఎయిర్ → Alliance Air |
| voice.booking_voice:_ALL_SERVICES | అన్నీ మూడూ మూడు anni |
| voice.booking_voice:_ALL_TIME_WORDS | ఉదయం పొద్దున పొద్దున్నే udayam podduna మధ్యాహ్నం madhyahnam సాయంత్రం sayantram రాత్రి నైట్ raatri |
| voice.booking_voice:_BOOK | బుక్ బుకింగ్ |
| voice.booking_voice:_BUDGET | బడ్జెట్ చీప్ చవక చవకైన తక్కువ chavaka takkuva |
| voice.booking_voice:_CHEAPEST | బడ్జెట్ చీప్ చవక చవకైన తక్కువ chavaka takkuva |
| voice.booking_voice:_CANCEL_PHRASES | (ఇప్పుడు వద్దు) (బుకింగ్ రద్దు) (బుకింగ్ క్యాన్సల్) (ఆపేయండి) (వద్దు వదిలేయండి) (ippudu vaddu) (booking cancel) |
| voice.booking_voice:_CANCEL_WORDS | రద్దు క్యాన్సల్ కాన్సల్ ఆపండి ఆపేయండి వదిలేయండి raddu aapandi vadileyandi |
| voice.booking_voice:_CLASS_NUM | ఫస్ట్=1A మొదటి=1A ఒకటి=1A modati=1A okati=1A సెకండ్=2A రెండో=2A రెండు=2A rendo=2A rendu=2A థర్డ్=3A మూడో=3A మూడు=3A moodo=3A |
| voice.booking_voice:_CLASS_NUM_STAR | మూడు=3 త్రీ=3 moodu=3 నాలుగు=4 ఫోర్=4 naalugu=4 ఐదు=5 ఫైవ్=5 aidu=5 |
| voice.booking_voice:_DECIDE_PHRASES | (మీరే నిర్ణయించండి) (మీరే చూడండి) (ఏదైనా పర్లేదు) (ఏదైనా ఓకే) (మీ ఇష్టం) (meere nirnayinchandi) (edaina parledu) (mee ishtam) |
| voice.booking_voice:_DECIDE_WORDS | ఏదైనా ఏదైనాసరే నిర్ణయించండి edaina |
| voice.booking_voice:_DIGIT_WORDS | సున్నా=0 జీరో=0 sunna=0 ఒకటి=1 ఒక్కటి=1 okati=1 రెండు=2 rendu=2 మూడు=3 moodu=3 నాలుగు=4 naalugu=4 ఐదు=5 అయిదు=5 aidu=5 ayidu=5 ఆరు=6 aaru=6 ఏడు=7 yedu=7 ఎనిమిది=8 enimidi=8 తొమ్మిది=9 tommidi=9 |
| voice.booking_voice:_DONT_KNOW | తెలియదు తెలీదు teliyadu teleedu |
| voice.booking_voice:_FIX_NAME | పేరు నేమ్ |
| voice.booking_voice:_FIX_NEG | కాదు లేదు వద్దు వద్దండి నో తప్పు రద్దు క్యాన్సల్ ఆపండి ఆపు చాలు kaadu ledu vaddu thappu raddu aapandi chaalu |
| voice.booking_voice:_F_AIRLINE | ఎయిర్ లైన్ ఎయిర్ లైన్స్ |
| voice.booking_voice:_F_CLASS | క్లాస్ కోచ్ స్లీపర్ టైర్ |
| voice.booking_voice:_F_NUMBER | నంబర్ |
| voice.booking_voice:_F_PEOPLE | ప్రయాణికుడు ప్రయాణికులు ప్రయాణికుల పాసింజర్ prayanikulu |
| voice.booking_voice:_F_PEOPLE_WITH | మార్చండి మార్చాలి మార్పు పేరు నేమ్ వయసు వయస్సు ఏళ్ళు |
| voice.booking_voice:_F_PHONE | ఫోన్ మొబైల్ |
| voice.booking_voice:_F_ROOMS | రూమ్ రూమ్ లు గది గదులు gadi gadulu |
| voice.booking_voice:_F_TATKAL | తత్కాల్ |
| voice.booking_voice:_F_TIME | టైమ్ సమయం samayam |
| voice.booking_voice:_LEAD_LINK | యొక్క |
| voice.booking_voice:_LUXURY | లగ్జరీ లక్సరీ ప్రీమియం |
| voice.booking_voice:_NAME_EXTRA_FILLER | గారు అన్న అక్క మాత్రమే |
| voice.booking_voice:_NAME_FILLER | నా నేను మొదటి రెండో పేరు ప్రయాణికుడు పిల్లలు అబ్బాయి అమ్మాయి |
| voice.booking_voice:_NAME_MARKERS | పేరు నేమ్ |
| voice.booking_voice:_NOT_OURS | ఆటో ఊబర్ ఓలా క్యాబ్ టేబుల్ టాక్సీ రెస్టారెంట్ |
| voice.booking_voice:_NO_WORDS | కాదు లేదు వద్దు వద్దండి నో తప్పు రద్దు క్యాన్సల్ ఆపండి ఆపు చాలు kaadu ledu vaddu thappu raddu aapandi chaalu |
| voice.booking_voice:_PARTS | services: సర్వీస్ సేవ; flight: ఫ్లైట్ విమానం vimanam; train: ట్రైన్ రైలు railu; hotel: హోటల్ బస; travellers: ప్రయాణికులు పేర్లు వయసు మనుషులు prayanikulu; phone: ఫోన్ మొబైల్ |
| voice.booking_voice:_PHONE_FILLER | ఫోన్ మొబైల్ నంబర్ |
| voice.booking_voice:_REPEAT | డబుల్=2 ట్రిపుల్=3 |
| voice.booking_voice:_SERVICE_WORDS | flight: ఫ్లైట్ విమానం vimanam; train: ట్రైన్ రైలు railu; hotel: హోటల్ బస |
| voice.booking_voice:_SLEEPER | స్లీపర్ |
| voice.booking_voice:_STAR | స్టార్ నక్షత్రాల |
| voice.booking_voice:_TIMES | morning: ఉదయం పొద్దున పొద్దున్నే udayam podduna; afternoon: మధ్యాహ్నం madhyahnam; evening: సాయంత్రం sayantram; night: రాత్రి నైట్ raatri |
| voice.booking_voice:_WHO | ప్రయాణికుడు ప్రయాణికులు ప్రయాణికుల పాసింజర్ prayanikulu |
| voice.booking_voice:_YATRI_LIKE | ప్రయాణికుడు ప్రయాణికులు ప్రయాణికుల పాసింజర్ prayanikulu |
| voice.booking_voice:_YES_EXTRA | అవును ఔను ఆ ఆఁ సరే సరేనండి ఓకే ఒకే ఉంది తప్పకుండా ఖచ్చితంగా కన్ఫర్మ్ చూపించండి చూపించు avunu aunu sare thappakunda khachitanga chupinchandi |
| voice.confirm_words:_FILLER | ఇది ఈ అది ఆ మీరు ఇప్పుడు తర్వాత ప్లీజ్ దయచేసి వివరాలు ఒక అన్నీ అండి idi adi ippudu tarvata ట్రిప్ ప్రయాణం యాత్ర ప్లాన్ ఇటినరరీ prayanam థాంక్స్ ధన్యవాదాలు సూపర్ dhanyavadalu |
| voice.confirm_words:_NEGATIVE | కాదు లేదు వద్దు వద్దండి నో తప్పు రద్దు క్యాన్సల్ ఆపండి ఆపు చాలు kaadu ledu vaddu thappu raddu aapandi chaalu మార్చండి మార్చాలి మార్పు marchandi marchali వేరే ఆగండి ఉండండి vere aagandi |
| voice.confirm_words:_POSITIVE | అవును ఔను ఆ ఆఁ సరే సరేనండి ఓకే ఒకే ఉంది తప్పకుండా ఖచ్చితంగా కన్ఫర్మ్ చూపించండి చూపించు avunu aunu sare thappakunda khachitanga chupinchandi చేయండి చెయ్యండి చేసేయండి పెట్టండి తయారు మొదలుపెట్టండి వెళ్దాం cheyandi pettandi |
| voice.confirm_words:_POSITIVE_PHRASES | (చేసేయండి) (మొదలుపెడదాం) (వెళ్దాం) (సరే చేయండి) (cheseyandi) (veldam) |
| voice.draft:NOT_A_CITY_WORDS | నేను నా నాకు ఇప్పుడు ఊరు చోటు తెలియదు తెలీదు అది ఇది సిటీ వెళ్తున్నా చెప్తాను కొంచెం వదిలేయండి లేదు సరే nenu naaku ippudu teliyadu teleedu కాదు లేదు వద్దు వద్దండి నో తప్పు రద్దు క్యాన్సల్ ఆపండి ఆపు చాలు kaadu ledu vaddu thappu raddu aapandi chaalu తెలియదు తెలీదు teliyadu teleedu |
| voice.tools.lookups:DAY_WORDS | ఈరోజు=0 ఇవాళ=0 నేడు=0 eeroju=0 ivala=0 రేపు=1 repu=1 ఎల్లుండి=2 ellundi=2 |
| trip_purpose:_LABELS_BN | hackathon: హ్యాకథాన్; conference: కాన్ఫరెన్స్; wedding: పెళ్లి పెళ్ళి వివాహం; workshop: వర్క్ షాప్; interview: ఇంటర్వ్యూ; exam: పరీక్ష ఎగ్జామ్; event: ఈవెంట్; work: పని పనికి; office: ఆఫీస్; meeting: మీటింగ్; client: క్లయింట్; business: బిజినెస్; seminar: సెమినార్ |
| trip_purpose:_SKIP_PHRASES_BN | తెలియదు ఏమీ లేదు వదిలేయండి తర్వాత స్కిప్ వద్దు |
| trip_purpose:_TYPE_WORDS_BN | event: హ్యాకథాన్ ఈవెంట్ కార్యక్రమం కాన్ఫరెన్స్ సెమినార్ పెళ్లి పెళ్ళి వివాహం వర్క్ షాప్ ఇంటర్వ్యూ పరీక్ష ఎగ్జామ్; business: పని పనికి బిజినెస్ మీటింగ్ ఆఫీస్ క్లయింట్; pilgrimage: గుడి దేవాలయం దర్శనం తీర్థయాత్ర యాత్ర పూజ; leisure: తిరగడానికి విహారం సెలవు టూర్ హాలిడే |
