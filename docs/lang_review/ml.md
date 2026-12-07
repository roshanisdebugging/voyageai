# Malayalam (ml) strings for review

From `backend/voice/lang_packs/ml.py`. **Not reviewed by a native speaker.** Voice: `aayan_hi_conversational`.
Please check: is it the way people speak (not bookish), is it short, and do the word lists have the words you
would say? The Roman column is a letter-by-letter reading aid. `{x}` is filled in while the app runs.

## Fixed replies

| key | English meaning | Malayalam | Roman (approx.) |
|---|---|---|---|
| booking_flow:ALREADY | Your request {no} is already saved. | നിങ്ങളുടെ റിക്വസ്റ്റ് {no} നേരത്തെ സേവ് ആയിട്ടുണ്ട്. | ningngalute rikvasrr {no} neratte sev aayittunt. |
| booking_flow:CANCELLED | Okay. | ശരി. | shari. |
| booking_flow:DONE | This is a test for now. Nothing was sent. | ഇത് ഇപ്പോൾ വെറും ടെസ്റ്റ് ആണ്. ഒന്നും അയച്ചിട്ടില്ല. | it ippol verum tesrr aan. onnum ayachchittilla. |
| booking_flow:SAVED | Your request is saved: {no}. This is a test for now; it was not sent to the partner. | നിങ്ങളുടെ റിക്വസ്റ്റ് സേവ് ആയി: {no}. ഇത് ഇപ്പോൾ ടെസ്റ്റ് ആണ്, പാർട്ണർക്ക് അയച്ചിട്ടില്ല. | ningngalute rikvasrr sev aayi: {no}. it ippol tesrr aan, paartnarkk ayachchittilla. |
| booking_flow:SENDING | Your request is saved: {no}. We are sending it to the partner. | നിങ്ങളുടെ റിക്വസ്റ്റ് സേവ് ആയി: {no}. പാർട്ണർക്ക് അയച്ചുകൊണ്ടിരിക്കുന്നു. | ningngalute rikvasrr sev aayi: {no}. paartnarkk ayachchukontirikkunnu. |
| booking_flow:SEND_FAILED | Your request is saved ({no}), but sending it to the partner failed. We will try again. | നിങ്ങളുടെ റിക്വസ്റ്റ് സേവ് ആയി ({no}), പക്ഷേ പാർട്ണർക്ക് അയക്കാൻ പറ്റിയില്ല. വീണ്ടും ശ്രമിക്കാം. | ningngalute rikvasrr sev aayi ({no}), pakshe paartnarkk ayakkaan parriyilla. veentum shramikkaam. |
| booking_flow:SENT | Your request is saved: {no}. It has been sent to the partner; they will contact you within {hours} hours. | നിങ്ങളുടെ റിക്വസ്റ്റ് സേവ് ആയി: {no}. പാർട്ണർക്ക് അയച്ചു, {hours} മണിക്കൂറിനുള്ളിൽ അവർ വിളിക്കും. | ningngalute rikvasrr sev aayi: {no}. paartnarkk ayachchu, {hours} manikkoorinullil avar vilikkum. |
| voice.agent:DECLINE_REPLY | I can only help with your trip. | എനിക്ക് നിങ്ങളുടെ ട്രിപ്പിന്റെ കാര്യത്തിലേ സഹായിക്കാൻ പറ്റൂ. | enikk ningngalute trippinre kaaryattile sahaayikkaan parroo. |
| tour_guide_service:VOICE_NOTE | Details may vary. | വിവരങ്ങൾ മാറാം. | vivarangngal maaraam. |
| tour_guide_service:VOICE_NO_FACTS | I couldn't find reliable info right now. | ഇപ്പോൾ ഉറപ്പുള്ള വിവരം കിട്ടിയില്ല. | ippol urappulla vivaram kittiyilla. |
| voice.agent:ACK_REPLY | Okay. | ശരി. | shari. |
| voice.agent:ANSWER_FAILED | I couldn't get an answer right now, please ask again in a moment. | ഇപ്പോൾ ഉത്തരം കിട്ടിയില്ല, കുറച്ച് കഴിഞ്ഞ് ചോദിക്കൂ. | ippol uttaram kittiyilla, kurachch kazhinjnj chodikkoo. |
| voice.agent:CANCELLED_REPLY | Okay, no trip was created. Nothing was saved. | ശരി, ട്രിപ്പ് ഉണ്ടാക്കുന്നില്ല. ഒന്നും സേവ് ആയിട്ടില്ല. | shari, tripp untaakkunnilla. onnum sev aayittilla. |
| voice.agent:CONFIRMED_REPLY | Creating your trip. | നിങ്ങളുടെ ട്രിപ്പ് ഉണ്ടാക്കുന്നു. | ningngalute tripp untaakkunnu. |
| voice.agent:DATE_AGAIN | Okay, from which date to which date? | ശരി, ഏത് തീയതി മുതൽ ഏത് തീയതി വരെ? | shari, et teeyati mutal et teeyati vare? |
| voice.agent:DAYS_LENGTH | , {n} days | , {n} ദിവസം | , {n} divasam |
| voice.agent:DELETE_REPLY | To delete a trip, please tap the delete button yourself, carefully. | ട്രിപ്പ് ഡിലീറ്റ് ചെയ്യാൻ, നോക്കിയിട്ട് ഡിലീറ്റ് ബട്ടൺ നിങ്ങൾ തന്നെ അമർത്തൂ. | tripp dileerr cheyyaan, nokkiyitt dileerr battan ningngal tanne amarttoo. |
| voice.agent:EDIT_UNSUPPORTED_REPLY | I can't change an existing trip by voice yet. You can edit it on the trip screen with Swap or Optimize Day, add a place from the map with Add to Itinerary, or I can plan a new trip. | ഉള്ള ട്രിപ്പ് ശബ്ദം കൊണ്ട് മാറ്റാൻ ഇതുവരെ പറ്റില്ല. ട്രിപ്പ് സ്ക്രീനിൽ സ്വാപ്പ് അല്ലെങ്കിൽ ഒപ്റ്റിമൈസ് ഡേ ഉപയോഗിക്കാം, മാപ്പിൽ നിന്ന് സ്ഥലം ചേർക്കാം, അല്ലെങ്കിൽ ഞാൻ പുതിയ ട്രിപ്പ് പ്ലാൻ ചെയ്യാം. | ulla tripp shabdam kont maarraan ituvare parrilla. tripp skreenil svaapp allengkil oprrimais de upayogikkaam, maappil ninn sthalam cherkkaam, allengkil njaan putiya tripp plaan cheyyaam. |
| voice.agent:FALLBACK_BY_LANG | Sorry, I didn't get that. Please say it again. | ക്ഷമിക്കണം, മനസ്സിലായില്ല. ഒന്നുകൂടി പറയൂ. | kshamikkanam, manassilaayilla. onnukooti parayoo. |
| voice.agent:NOTHING_CHANGED | Okay, nothing changed. | ശരി, ഒന്നും മാറ്റിയില്ല. | shari, onnum maarriyilla. |
| voice.agent:NOTHING_TO_CONFIRM | There's nothing to confirm right now. | ഇപ്പോൾ ഉറപ്പിക്കാൻ ഒന്നുമില്ല. | ippol urappikkaan onnumilla. |
| voice.agent:ORIGIN_SKIPPED | Okay, without a starting city. | ശരി, തുടങ്ങുന്ന സ്ഥലം ഇല്ലാതെ ചെയ്യാം. | shari, tutangngunna sthalam illaate cheyyaam. |
| voice.agent:PLAN_ACCEPTED | Okay, we'll start from the checked plan. | ശരി, പരിശോധിച്ച പ്ലാനിൽ നിന്ന് തുടങ്ങാം. | shari, parishodhichcha plaanil ninn tutangngaam. |
| voice.agent:PLAN_OFFER | There's a checked plan for {name}. Shall we start with it? | {name}-ന് പരിശോധിച്ച ഒരു പ്ലാൻ ഉണ്ട്. അതിൽ നിന്ന് തുടങ്ങട്ടെ? | {name}-n parishodhichcha oru plaan unt. atil ninn tutangngatte? |
| voice.agent:READY_REPLY | All details are on the review page. Check them and tap Proceed, or say yes. | എല്ലാ വിവരവും റിവ്യൂ പേജിൽ ഉണ്ട്. നോക്കിയിട്ട് പ്രൊസീഡ് അമർത്തൂ, അല്ലെങ്കിൽ അതെ എന്ന് പറയൂ. | ellaa vivaravum rivyoo pejil unt. nokkiyitt proseed amarttoo, allengkil ate enn parayoo. |
| voice.agent:REPLACED_NOTE | I dropped the previous trip draft. | പഴയ ട്രിപ്പ് ഡ്രാഫ്റ്റ് കളഞ്ഞു. | pazhaya tripp draaphrr kalanjnju. |
| voice.agent:TRY_LATER_REPLY | I can't answer right now, please try again in a little while. | ഇപ്പോൾ പറയാൻ പറ്റുന്നില്ല, കുറച്ച് കഴിഞ്ഞ് ശ്രമിക്കൂ. | ippol parayaan parrunnilla, kurachch kazhinjnj shramikkoo. |
| voice.agent:UNCLEAR_REPLY | Samajh nahi aaya, phir se boliye. | മനസ്സിലായില്ല, ഒന്നുകൂടി പറയൂ. | manassilaayilla, onnukooti parayoo. |
| voice.booking_voice:AGE_GUESS | Is the age {age}? Is that right? | വയസ്സ് {age} ആണോ? | vayass {age} aano? |
| voice.booking_voice:AIRLINE_ASK | {name} airline? Is that right? | {name} എയർലൈൻ ആണോ? | {name} eyarlain aano? |
| voice.booking_voice:DECIDE_OFFER | Shall I take it as 'you decide'? | 'നിങ്ങൾ തീരുമാനിച്ചോളൂ' എന്ന് എടുക്കട്ടെ? | 'ningngal teerumaanichcholoo' enn etukkatte? |
| voice.booking_voice:NAME_UNCLEAR | I didn't get the name. Please say it again, or type it on the screen. | പേര് മനസ്സിലായില്ല. ഒന്നുകൂടി പറയൂ, അല്ലെങ്കിൽ സ്ക്രീനിൽ ടൈപ്പ് ചെയ്യൂ. | per manassilaayilla. onnukooti parayoo, allengkil skreenil taipp cheyyoo. |
| voice.booking_voice:NO_TRIP | Please open a trip first. | ആദ്യം ഒരു ട്രിപ്പ് തുറക്കൂ. | aadyam oru tripp turakkoo. |
| voice.booking_voice:RESUMED | Continuing the booking: | ബുക്കിംഗ് തുടരുന്നു: | bukkimg tutarunnu: |
| voice.booking_voice:SAY_NAME | Please say the correct name. | ശരിയായ പേര് പറയൂ. | shariyaaya per parayoo. |
| voice.booking_voice:SCREEN_HINT | You can also tap a button on the screen. | സ്ക്രീനിലെ ബട്ടണും അമർത്താം. | skreenile battanum amarttaam. |
| voice.booking_voice:TYPE_HINT | You can also type it on the screen. | സ്ക്രീനിൽ ടൈപ്പും ചെയ്യാം. | skreenil taippum cheyyaam. |
| voice.booking_voice:TYPE_ONLY | Please type it on the screen. | സ്ക്രീനിൽ ടൈപ്പ് ചെയ്യൂ. | skreenil taipp cheyyoo. |
| voice.booking_voice:UNCLEAR | I didn't get that. | മനസ്സിലായില്ല. | manassilaayilla. |
| voice.draft:AREA_GIVE_UP | I couldn't find {name} either, so we'll go on without an area. | {name}-ഉം കിട്ടിയില്ല, അതുകൊണ്ട് ഏരിയ ഇല്ലാതെ ചെയ്യാം. | {name}-um kittiyilla, atukont eriya illaate cheyyaam. |
| voice.draft:AREA_RETRY | I couldn't find {name} near {city}. Say the area again, or say skip? | {city}-ക്ക് അടുത്ത് {name} കിട്ടിയില്ല. ഏരിയ ഒന്നുകൂടി പറയൂ, അല്ലെങ്കിൽ സ്കിപ്പ് പറയണോ? | {city}-kk atutt {name} kittiyilla. eriya onnukooti parayoo, allengkil skipp parayano? |
| voice.draft:NEAR_AREA | , near {area} | , {area}-ക്ക് അടുത്ത് | , {area}-kk atutt |
| voice.draft:ORIGIN_CHECK | Starting from {name}? Is that right? | {name}-ൽ നിന്നാണോ തുടങ്ങുന്നത്? | {name}-l ninnaano tutangngunnat? |
| voice.draft:ORIGIN_GIVE_UP | I couldn't find {name} either, so we'll go on without a starting city. | {name}-ഉം കിട്ടിയില്ല, അതുകൊണ്ട് തുടങ്ങുന്ന സ്ഥലം ഇല്ലാതെ ചെയ്യാം. | {name}-um kittiyilla, atukont tutangngunna sthalam illaate cheyyaam. |
| voice.draft:ORIGIN_RETRY | I couldn't find {name}. Say it again, or say skip? | {name} കിട്ടിയില്ല. ഒന്നുകൂടി പറയൂ, അല്ലെങ്കിൽ സ്കിപ്പ് പറയണോ? | {name} kittiyilla. onnukooti parayoo, allengkil skipp parayano? |
| voice.draft:ORIGIN_SAME | Starting from {name} and going to {name}? Is that right? | {name}-ൽ നിന്ന് {name}-ലേക്ക് തന്നെയാണോ പോകുന്നത്? | {name}-l ninn {name}-lekk tanneyaano pokunnat? |
| voice.draft:OWN_PURPOSE | for your {text} | നിങ്ങളുടെ {text}-നു വേണ്ടി | ningngalute {text}-nu venti |
| voice.draft:READBACK | {start} to {end}, {nights}{why}. Is that right? | {start} മുതൽ {end} വരെ, {nights}{why}. ശരിയാണോ? | {start} mutal {end} vare, {nights}{why}. shariyaano? |
| voice.draft:READBACK_FROM | {frm} to {to}, {start} to {end}, {nights}, {who}{why}. Is that right? | {frm}-ൽ നിന്ന് {to}-ലേക്ക്, {start} മുതൽ {end} വരെ, {nights}, {who}{why}. ശരിയാണോ? | {frm}-l ninn {to}-lekk, {start} mutal {end} vare, {nights}, {who}{why}. shariyaano? |
| voice.draft:SUMMARY | {dest}{origin}, {start} to {end}, {who}, budget ₹{budget:,}. Confirm saves what's on the review page. A trip can't be undone by voice. | {dest}{origin}, {start} മുതൽ {end} വരെ, {who}, ബജറ്റ് ₹{budget:,}. കൺഫേം ചെയ്താൽ റിവ്യൂ പേജിലെ വിവരം സേവ് ആകും. ശബ്ദം കൊണ്ട് ട്രിപ്പ് തിരിച്ചെടുക്കാൻ പറ്റില്ല. | {dest}{origin}, {start} mutal {end} vare, {who}, bajarr ₹{budget:,}. kanphem cheytaal rivyoo pejile vivaram sev aakum. shabdam kont tripp tirichchetukkaan parrilla. |
| voice.pages:NO_TRIP_REPLY | No trip is open, opening your trips. | ഒരു ട്രിപ്പും തുറന്നിട്ടില്ല, നിങ്ങളുടെ ട്രിപ്പുകൾ തുറക്കാം. | oru trippum turannittilla, ningngalute trippukal turakkaam. |
| voice.pages:WHICH_PAGE_REPLY | Which page should I open? | ഏത് പേജ് തുറക്കണം? | et pej turakkanam? |
| voice.pipeline:EMPTY_BY_LANG | I didn't hear anything. Please say it again. | ഒന്നും കേട്ടില്ല. ഒന്നുകൂടി പറയൂ. | onnum kettilla. onnukooti parayoo. |
| voice.tools.actions:ASK_WHICH | Which one: {names}? | ഏതാണ്: {names}? | etaan: {names}? |
| voice.tools.actions:DAY_TAG | {title} (day {n}) | {title} ({n}-ാം ദിവസം) | {title} ({n}-aam divasam) |
| voice.tools.lookups:DAY_ON | On {day} {mon} | {day} {mon}-ന് | {day} {mon}-n |
| voice.tools.lookups:MAPS_UNAVAILABLE | Map search isn't available right now. | മാപ്പ് സെർച്ച് ഇപ്പോൾ കിട്ടുന്നില്ല. | maapp serchch ippol kittunnilla. |
| voice.tools.lookups:NEARBY_FOUND | {Plural} {where}: {names}. Showing them on the map. | {where} ഈ {Plural} കിട്ടി: {names}. മാപ്പിൽ കാണിക്കാം. | {where} ee {Plural} kitti: {names}. maappil kaanikkaam. |
| voice.tools.lookups:NEARBY_NONE | I couldn't find {plural} {where}. | {where} {plural} ഒന്നും കിട്ടിയില്ല. | {where} {plural} onnum kittiyilla. |
| voice.tools.lookups:NO_LOCATION | I couldn't get your location. Please turn location on. | നിങ്ങളുടെ ലൊക്കേഷൻ കിട്ടിയില്ല. ലൊക്കേഷൻ ഓൺ ആക്കൂ. | ningngalute lokkeshan kittiyilla. lokkeshan on aakkoo. |
| voice.tools.lookups:NO_SUCH_TRIP | I couldn't find a trip like that. | അങ്ങനെ ഒരു ട്രിപ്പ് കണ്ടില്ല. | angngane oru tripp kantilla. |
| voice.tools.lookups:RAIN_CHANCE | {p}% chance of rain | മഴയ്ക്ക് {p}% സാധ്യത | mazhaykk {p}% saadhyata |
| voice.tools.lookups:ROUTE_NONE_STRAIGHT | {unavailable} In a straight line it's {straight}. | {unavailable} നേർദൂരം {straight}. | {unavailable} nerdooram {straight}. |
| voice.tools.lookups:ROUTE_UNAVAILABLE | Routes aren't available right now. | റൂട്ട് ഇപ്പോൾ കിട്ടുന്നില്ല. | roott ippol kittunnilla. |
| voice.tools.lookups:TEMP_HIGH | high {t}°C | കൂടിയ ചൂട് {t}°C | kootiya choot {t}°C |
| voice.tools.lookups:TRAVEL_REPLY | {name} is {dist} from your location, {dur} {words}. | {name} നിങ്ങളുടെ ലൊക്കേഷനിൽ നിന്ന് {dist}, {words} {dur} എടുക്കും. | {name} ningngalute lokkeshanil ninn {dist}, {words} {dur} etukkum. |
| voice.tools.lookups:WEATHER_REPLY | {when} in {name}: {parts}. | {when} {name}-ൽ {parts}. | {when} {name}-l {parts}. |
| voice.tools.lookups:WHERE_HERE | around you | നിങ്ങളുടെ അടുത്ത് | ningngalute atutt |
| voice.tools.lookups:WHERE_NEAR | near {spoken} | {spoken}-ന് അടുത്ത് | {spoken}-n atutt |
| voice.tools.lookups:WHICH_MONTH | the {mo} one | {mo} മാസത്തേത് | {mo} maasattet |
| voice.tools.smart:ONE_STOP | one stop | ഒരു സ്ഥലം | oru sthalam |
| booking_flow:ERRORS[services_empty] | Pick at least one: flight, train or hotel. | ഫ്ലൈറ്റ്, ട്രെയിൻ, ഹോട്ടൽ: ഒന്നെങ്കിലും തിരഞ്ഞെടുക്കൂ. | phlairr, treyin, hottal: onnengkilum tiranjnjetukkoo. |
| booking_flow:ERRORS[choice_invalid] | I didn't get that. | മനസ്സിലായില്ല. | manassilaayilla. |
| booking_flow:ERRORS[name_invalid] | A name can only have letters, 2 to 60 of them. | പേരിൽ അക്ഷരങ്ങൾ മാത്രം, 2 മുതൽ 60 വരെ. | peril aksharangngal maatram, 2 mutal 60 vare. |
| booking_flow:ERRORS[name_script] | Please write the name in English or Hindi. | പേര് മലയാളത്തിലോ ഇംഗ്ലീഷിലോ ഹിന്ദിയിലോ എഴുതൂ. | per malayaalattilo imgleeshilo hindiyilo ezhutoo. |
| booking_flow:ERRORS[airline_invalid] | Please say the airline's name in letters only. | എയർലൈനിന്റെ പേര് അക്ഷരത്തിൽ മാത്രം പറയൂ. | eyarlaininre per aksharattil maatram parayoo. |
| booking_flow:ERRORS[airline_script] | Please write the airline's name in English or Hindi. | എയർലൈനിന്റെ പേര് മലയാളത്തിലോ ഇംഗ്ലീഷിലോ ഹിന്ദിയിലോ എഴുതൂ. | eyarlaininre per malayaalattilo imgleeshilo hindiyilo ezhutoo. |
| booking_flow:ERRORS[airline_name_needed] | Which airline? | ഏത് എയർലൈൻ? | et eyarlain? |
| booking_flow:ERRORS[age_mismatch] | Check and confirm ages that differ from the trip’s adult and child categories. | ട്രിപ്പിലെ മുതിർന്നവർ, കുട്ടികൾ എന്നതുമായി ചേരാത്ത വയസ്സ് പരിശോധിച്ച് ഉറപ്പിക്കൂ. | trippile mutirnnavar, kuttikal ennatumaayi cheraatta vayass parishodhichch urappikkoo. |
| booking_flow:ERRORS[age_invalid] | Please give an age as a whole number from 0 to 110. | വയസ്സ് 0 മുതൽ 110 വരെ മുഴുവൻ സംഖ്യയായി പറയൂ. | vayass 0 mutal 110 vare muzhuvan samkhyayaayi parayoo. |
| booking_flow:ERRORS[rooms_invalid] | Rooms can be 1 to 9. | റൂം 1 മുതൽ 9 വരെ ആകാം. | room 1 mutal 9 vare aakaam. |
| booking_flow:ERRORS[phone_invalid] | That number doesn't look right. Please give a 10-digit mobile number starting with 6, 7, 8 or 9. | ആ നമ്പർ ശരിയല്ല. 6, 7, 8 അല്ലെങ്കിൽ 9-ൽ തുടങ്ങുന്ന 10 അക്ക മൊബൈൽ നമ്പർ പറയൂ. | aa nampar shariyalla. 6, 7, 8 allengkil 9-l tutangngunna 10 akka mobail nampar parayoo. |
| booking_flow:ERRORS[decide_not_allowed] | I need this one from you. | ഇത് നിങ്ങൾ തന്നെ പറയണം. | it ningngal tanne parayanam. |
| booking_flow:ERRORS[stale] | This question has changed. | ഈ ചോദ്യം മാറി. | ee chodyam maari. |
| booking_flow:ERRORS[trip_past] | This trip is already over. | ഈ ട്രിപ്പ് കഴിഞ്ഞു. | ee tripp kazhinjnju. |
| booking_flow:ERRORS[save_failed] | The request couldn't be saved. Please try again in a little while. | റിക്വസ്റ്റ് സേവ് ചെയ്യാൻ പറ്റിയില്ല. കുറച്ച് കഴിഞ്ഞ് വീണ്ടും ശ്രമിക്കൂ. | rikvasrr sev cheyyaan parriyilla. kurachch kazhinjnj veentum shramikkoo. |
| booking_flow:ERRORS[no_travellers] | This trip has no travellers. | ഈ ട്രിപ്പിൽ യാത്രക്കാർ ആരുമില്ല. | ee trippil yaatrakkaar aarumilla. |
| booking_flow:PROMPTS[services] | Flight, train or hotel? Pick one or more. | ഫ്ലൈറ്റ്, ട്രെയിൻ, ഹോട്ടൽ: ഏതാണ് വേണ്ടത്? ഒന്നോ അതിലധികമോ പറയൂ. | phlairr, treyin, hottal: etaan ventat? onno atiladhikamo parayoo. |
| booking_flow:PROMPTS[flight_time] | What time for the flight? Morning, afternoon, evening or night? | ഫ്ലൈറ്റ് ഏത് സമയത്ത്? രാവിലെ, ഉച്ചയ്ക്ക്, വൈകുന്നേരം, രാത്രി? | phlairr et samayatt? raavile, uchchaykk, vaikunneram, raatri? |
| booking_flow:PROMPTS[flight_airline] | Any particular airline, or the cheapest? | ഏതെങ്കിലും പ്രത്യേക എയർലൈൻ വേണോ, അതോ ഏറ്റവും കുറഞ്ഞത് മതിയോ? | etengkilum pratyeka eyarlain veno, ato erravum kuranjnjat matiyo? |
| booking_flow:PROMPTS[train_class] | Which train class? Sleeper, 3AC, 2AC or 1AC? | ട്രെയിനിൽ ഏത് ക്ലാസ്? സ്ലീപ്പർ, 3AC, 2AC, അതോ 1AC? | treyinil et klaas? sleeppar, 3AC, 2AC, ato 1AC? |
| booking_flow:PROMPTS[train_time] | What time for the train? Morning, afternoon, evening or night? | ട്രെയിൻ ഏത് സമയത്ത്? രാവിലെ, ഉച്ചയ്ക്ക്, വൈകുന്നേരം, രാത്രി? | treyin et samayatt? raavile, uchchaykk, vaikunneram, raatri? |
| booking_flow:PROMPTS[train_tatkal] | Is Tatkal okay? | തത്കാൽ ഓക്കെ ആണോ? | tatkaal okke aano? |
| booking_flow:PROMPTS[hotel_type] | What kind of hotel? Budget, 3-star or 4-star and above? | ഏത് തരം ഹോട്ടൽ? ബജറ്റ്, 3-സ്റ്റാർ, അതോ 4-സ്റ്റാറോ അതിന് മുകളിലോ? | et taram hottal? bajarr, 3-srraar, ato 4-srraaro atin mukalilo? |
| booking_flow:PROMPTS[hotel_rooms] | How many rooms? 1 to 9. | എത്ര റൂം? 1 മുതൽ 9 വരെ. | etra room? 1 mutal 9 vare. |
| booking_flow:PROMPTS[name_adult] | Traveller {n}'s name? | {n}-ാമത്തെ യാത്രക്കാരന്റെ പേര് എന്താണ്? | {n}-aamatte yaatrakkaaranre per entaan? |
| booking_flow:PROMPTS[name_child] | Child {n}'s name? | {n}-ാമത്തെ കുട്ടിയുടെ പേര് എന്താണ്? | {n}-aamatte kuttiyute per entaan? |
| booking_flow:PROMPTS[travellers_intro] | Now the travellers' names and ages. | ഇനി യാത്രക്കാരുടെ പേരും വയസ്സും പറയൂ. | ini yaatrakkaarute perum vayassum parayoo. |
| booking_flow:PROMPTS[age] | How old is {name}? | {name}-ന് എത്ര വയസ്സായി? | {name}-n etra vayassaayi? |
| booking_flow:PROMPTS[age_child_check] | {name} is {age}? This is a child's place. Is that right? | {name}-ന് {age} വയസ്സാണോ? ഇത് കുട്ടിക്കുള്ള സീറ്റാണ്. ശരിയാണോ? | {name}-n {age} vayassaano? it kuttikkulla seerraan. shariyaano? |
| booking_flow:PROMPTS[age_adult_check] | {name} is {age}? This is an adult's place. Is that right? | {name}-ന് {age} വയസ്സാണോ? ഇത് മുതിർന്നവർക്കുള്ള സീറ്റാണ്. ശരിയാണോ? | {name}-n {age} vayassaano? it mutirnnavarkkulla seerraan. shariyaano? |
| booking_flow:PROMPTS[phone] | Please give one mobile number, 10 digits. | ഒരു 10 അക്ക മൊബൈൽ നമ്പർ പറയൂ. | oru 10 akka mobail nampar parayoo. |
| booking_flow:PROMPTS[phone_ok] | Number: {digits}. Is that right? | നമ്പർ: {digits}. ശരിയാണോ? | nampar: {digits}. shariyaano? |
| booking_flow:PROMPTS[review] | Is that right? | ശരിയാണോ? | shariyaano? |
| booking_flow:PROMPTS[review_screen] | Please check the details. | വിവരങ്ങൾ നോക്കൂ. | vivarangngal nokkoo. |
| booking_flow:PROMPTS[change] | What should I change? Flight, train, hotel, travellers or phone? | എന്താണ് മാറ്റേണ്ടത്? ഫ്ലൈറ്റ്, ട്രെയിൻ, ഹോട്ടൽ, യാത്രക്കാർ, അതോ ഫോൺ? | entaan maarrentat? phlairr, treyin, hottal, yaatrakkaar, ato phon? |
| booking_flow:_SPOKEN[morning] | morning | രാവിലെ | raavile |
| booking_flow:_SPOKEN[afternoon] | afternoon | ഉച്ചയ്ക്ക് | uchchaykk |
| booking_flow:_SPOKEN[evening] | evening | വൈകുന്നേരം | vaikunneram |
| booking_flow:_SPOKEN[night] | night | രാത്രി | raatri |
| booking_flow:_SPOKEN[any] | any | ഏതായാലും | etaayaalum |
| booking_flow:_SPOKEN[SL] | sleeper | സ്ലീപ്പർ | sleeppar |
| booking_flow:_SPOKEN[3A] | 3AC | 3AC | 3AC |
| booking_flow:_SPOKEN[2A] | 2AC | 2AC | 2AC |
| booking_flow:_SPOKEN[1A] | 1AC | 1AC | 1AC |
| booking_flow:_SPOKEN[budget] | budget | ബജറ്റ് | bajarr |
| booking_flow:_SPOKEN[3star] | 3-star | 3-സ്റ്റാർ | 3-srraar |
| booking_flow:_SPOKEN[4plus] | 4-star or above | 4-സ്റ്റാറോ അതിന് മുകളിലോ | 4-srraaro atin mukalilo |
| booking_flow:_SPOKEN[cheapest] | cheapest | ഏറ്റവും കുറഞ്ഞത് | erravum kuranjnjat |
| booking_flow:_SPOKEN[tatkal_yes] | Tatkal okay | തത്കാൽ ഓക്കെ | tatkaal okke |
| booking_flow:_SPOKEN[tatkal_no] | no Tatkal | തത്കാൽ വേണ്ട | tatkaal venta |
| booking_flow:_SPOKEN[room] | room | റൂം | room |
| booking_flow:_SPOKEN[rooms] | rooms | റൂം | room |
| booking_flow:_SPOKEN[traveller] | traveller | യാത്രക്കാരൻ | yaatrakkaaran |
| booking_flow:_SPOKEN[travellers] | travellers | യാത്രക്കാർ | yaatrakkaar |
| booking_flow:_SPOKEN[consent] | Details go to our booking partner. | വിവരങ്ങൾ ഞങ്ങളുടെ ബുക്കിംഗ് പാർട്ണർക്ക് പോകും. | vivarangngal njangngalute bukkimg paartnarkk pokum. |
| voice.draft:PROBLEMS[place_not_found] | I couldn't find {name} in India. Which place? | {name} ഇന്ത്യയിൽ കിട്ടിയില്ല. ഏത് സ്ഥലം? | {name} intyayil kittiyilla. et sthalam? |
| voice.draft:PROBLEMS[date_unclear] | I didn't get the date. | തീയതി മനസ്സിലായില്ല. | teeyati manassilaayilla. |
| voice.draft:PROBLEMS[days_range] | A trip can be 1 to 30 days. | ട്രിപ്പ് 1 മുതൽ 30 ദിവസം വരെ ആകാം. | tripp 1 mutal 30 divasam vare aakaam. |
| voice.draft:PROBLEMS[past_date] | That date has passed. Please say a future date. | ആ തീയതി കഴിഞ്ഞു. വരാനുള്ള തീയതി പറയൂ. | aa teeyati kazhinjnju. varaanulla teeyati parayoo. |
| voice.draft:PROBLEMS[too_far_ahead] | Trips can start at most a year ahead. | ട്രിപ്പ് പരമാവധി ഒരു വർഷം മുൻകൂട്ടിയേ പ്ലാൻ ചെയ്യാനാകൂ. | tripp paramaavadhi oru varsham munkoottiye plaan cheyyaanaakoo. |
| voice.draft:PROBLEMS[end_before_start] | The end date is before the start date. | തീരുന്ന തീയതി തുടങ്ങുന്ന തീയതിക്ക് മുമ്പാണ്. | teerunna teeyati tutangngunna teeyatikk mumpaan. |
| voice.draft:PROBLEMS[too_long] | A trip can be at most 30 days. | ട്രിപ്പ് പരമാവധി 30 ദിവസം. | tripp paramaavadhi 30 divasam. |
| voice.draft:PROBLEMS[start_first] | Please tell me the start date first. | ആദ്യം തുടങ്ങുന്ന തീയതി പറയൂ. | aadyam tutangngunna teeyati parayoo. |
| voice.draft:PROBLEMS[adults_min] | At least one adult must travel. | കുറഞ്ഞത് ഒരു മുതിർന്ന ആൾ വേണം. | kuranjnjat oru mutirnna aal venam. |
| voice.draft:PROBLEMS[children_unclear] | I didn't get the number of children. | കുട്ടികളുടെ എണ്ണം മനസ്സിലായില്ല. | kuttikalute ennam manassilaayilla. |
| voice.draft:PROBLEMS[too_many] | A trip can have at most {n} travelers. | ഒരു ട്രിപ്പിൽ പരമാവധി {n} യാത്രക്കാർ. | oru trippil paramaavadhi {n} yaatrakkaar. |
| voice.draft:PROBLEMS[budget_unclear] | I didn't get the budget. | ബജറ്റ് മനസ്സിലായില്ല. | bajarr manassilaayilla. |
| voice.draft:PROBLEMS[budget_min] | The budget must be at least ₹{n:,}. | ബജറ്റ് കുറഞ്ഞത് ₹{n:,} വേണം. | bajarr kuranjnjat ₹{n:,} venam. |
| voice.draft:PURPOSE_WORDS[leisure] | for a holiday | കറങ്ങാൻ | karangngaan |
| voice.draft:PURPOSE_WORDS[business] | for work | ജോലിക്കായി | jolikkaayi |
| voice.draft:PURPOSE_WORDS[event] | for an event | ഒരു പരിപാടിക്കായി | oru paripaatikkaayi |
| voice.draft:PURPOSE_WORDS[pilgrimage] | for a pilgrimage | തീർത്ഥാടനത്തിനായി | teertthaatanattinaayi |
| voice.draft:PURPOSE_WORDS[other] | for the reason you gave | നിങ്ങൾ പറഞ്ഞ കാര്യത്തിനായി | ningngal paranjnja kaaryattinaayi |
| voice.draft:QUESTIONS[destination] | Where do you want to go? | എവിടേക്കാണ് പോകേണ്ടത്? | evitekkaan pokentat? |
| voice.draft:QUESTIONS[start_date] | From which date to which date? | ഏത് തീയതി മുതൽ ഏത് തീയതി വരെ? | et teeyati mutal et teeyati vare? |
| voice.draft:QUESTIONS[end_date] | Until which date? | ഏത് തീയതി വരെ? | et teeyati vare? |
| voice.draft:QUESTIONS[adults] | How many adults are going? | എത്ര മുതിർന്നവർ ഉണ്ട്? | etra mutirnnavar unt? |
| voice.draft:QUESTIONS[children] | Any children coming along? | കുട്ടികൾ ആരെങ്കിലും ഉണ്ടോ? | kuttikal aarengkilum unto? |
| voice.draft:QUESTIONS[budget_inr] | What's the total budget? | മൊത്തം ബജറ്റ് എത്രയാണ്? | mottam bajarr etrayaan? |
| voice.draft:QUESTIONS[origin_city] | Where are you starting from? | ഏത് സ്ഥലത്തുനിന്നാണ് തുടങ്ങുന്നത്? | et sthalattuninnaan tutangngunnat? |
| voice.draft:QUESTIONS[purpose] | What's the trip for? A holiday, work or business, an event like a hackathon, a pilgrimage, or something else? | ട്രിപ്പ് എന്തിനാണ്? കറങ്ങാൻ, ജോലി, ഹാക്കത്തോൺ പോലൊരു പരിപാടി, തീർത്ഥാടനം, അതോ വേറെ എന്തെങ്കിലും? | tripp entinaan? karangngaan, joli, haakkatton poloru paripaati, teertthaatanam, ato vere entengkilum? |
| voice.draft:QUESTIONS[base_area] | Which area will you mostly be in? For example Electronic City. | കൂടുതൽ സമയം ഏത് ഏരിയയിൽ ആയിരിക്കും? ഉദാഹരണം ഇലക്ട്രോണിക് സിറ്റി. | kootutal samayam et eriyayil aayirikkum? udaaharanam ilaktronik sirri. |
| voice.pages:CONFIRM[home] | Opened home. | ഹോം തുറന്നു. | hom turannu. |
| voice.pages:CONFIRM[my_trips] | Opened your trips. | നിങ്ങളുടെ ട്രിപ്പുകൾ തുറന്നു. | ningngalute trippukal turannu. |
| voice.pages:CONFIRM[trip] | Opened your trip. | നിങ്ങളുടെ ട്രിപ്പ് തുറന്നു. | ningngalute tripp turannu. |
| voice.pages:CONFIRM[itinerary] | Opened your itinerary. | ഇറ്റിനററി തുറന്നു. | irrinarari turannu. |
| voice.pages:CONFIRM[itinerary_day] | Opened day {n}. | {n}-ാം ദിവസം തുറന്നു. | {n}-aam divasam turannu. |
| voice.pages:CONFIRM[map] | Opened the map. | മാപ്പ് തുറന്നു. | maapp turannu. |
| voice.pages:CONFIRM[food] | Opened food places. | ഭക്ഷണ സ്ഥലങ്ങൾ തുറന്നു. | bhakshana sthalangngal turannu. |
| voice.pages:CONFIRM[rides] | Opened rides. | റൈഡ്സ് തുറന്നു. | raids turannu. |
| voice.pages:CONFIRM[expenses] | Opened your expenses. | ചെലവുകൾ തുറന്നു. | chelavukal turannu. |
| voice.pages:CONFIRM[explore] | Opened explore. | എക്സ്പ്ലോർ തുറന്നു. | eksplor turannu. |
| voice.pages:CONFIRM[guide] | Opened the tour guide. | ടൂർ ഗൈഡ് തുറന്നു. | toor gaid turannu. |
| voice.pages:CONFIRM[saved_places] | Opened your saved places. | സേവ് ചെയ്ത സ്ഥലങ്ങൾ തുറന്നു. | sev cheyta sthalangngal turannu. |
| voice.pages:CONFIRM[more] | Opened more options. | കൂടുതൽ ഓപ്ഷനുകൾ തുറന്നു. | kootutal opshanukal turannu. |
| voice.pages:CONFIRM[plan_trip] | Opened a new trip. | പുതിയ ട്രിപ്പ് തുറന്നു. | putiya tripp turannu. |
| voice.tools.actions:CATEGORY_WORD[food] | food | ഭക്ഷണം | bhakshanam |
| voice.tools.actions:CATEGORY_WORD[transport] | transport | യാത്ര | yaatra |
| voice.tools.actions:CATEGORY_WORD[stay] | stay | താമസം | taamasam |
| voice.tools.actions:CATEGORY_WORD[shopping] | shopping | ഷോപ്പിംഗ് | shoppimg |
| voice.tools.actions:CATEGORY_WORD[tickets] | tickets | ടിക്കറ്റ് | tikkarr |
| voice.tools.actions:CATEGORY_WORD[other] | other | മറ്റുള്ളവ | marrullava |
| voice.tools.actions:T[no_trip] | Which trip? | ഏത് ട്രിപ്പിൽ? | et trippil? |
| voice.tools.actions:T[trip_changed] | A different trip is open now, so nothing changed. Please say it again. | ഇപ്പോൾ വേറൊരു ട്രിപ്പാണ് തുറന്നിരിക്കുന്നത്, അതുകൊണ്ട് ഒന്നും മാറ്റിയില്ല. ഒന്നുകൂടി പറയൂ. | ippol veroru trippaan turannirikkunnat, atukont onnum maarriyilla. onnukooti parayoo. |
| voice.tools.actions:T[no_itinerary] | This trip's itinerary isn't ready yet. | ഈ ട്രിപ്പിന്റെ ഇറ്റിനററി ഇതുവരെ തയ്യാറായിട്ടില്ല. | ee trippinre irrinarari ituvare tayyaaraayittilla. |
| voice.tools.actions:T[which_activity] | Which activity? I couldn't find that name in the itinerary. | ഏത് ആക്ടിവിറ്റി? ഇറ്റിനററിയിൽ ആ പേര് കണ്ടില്ല. | et aaktivirri? irrinarariyil aa per kantilla. |
| voice.tools.actions:T[no_activity_named] | Which activity? | ഏത് ആക്ടിവിറ്റി? | et aaktivirri? |
| voice.tools.actions:T[no_place] | Which place? Search for it or open it first, then say save. | ഏത് സ്ഥലം? ആദ്യം തിരയൂ അല്ലെങ്കിൽ തുറക്കൂ, എന്നിട്ട് സേവ് എന്ന് പറയൂ. | et sthalam? aadyam tirayoo allengkil turakkoo, ennitt sev enn parayoo. |
| voice.tools.actions:T[not_saved] | That place isn't saved. | ആ സ്ഥലം സേവ് ചെയ്തിട്ടില്ല. | aa sthalam sev cheytittilla. |
| voice.tools.actions:T[bad_amount] | How much was it, in rupees? | എത്ര രൂപ ആയി? | etra roopa aayi? |
| voice.tools.actions:T[regen_ask] | Rebuild the whole itinerary? It will take a little time. | മുഴുവൻ ഇറ്റിനററിയും വീണ്ടും ഉണ്ടാക്കട്ടെ? കുറച്ച് സമയം എടുക്കും. | muzhuvan irrinarariyum veentum untaakkatte? kurachch samayam etukkum. |
| voice.tools.actions:T[regen_busy] | The itinerary is already being rebuilt, please wait. | ഇറ്റിനററി ഉണ്ടാക്കിക്കൊണ്ടിരിക്കുന്നു, ഒന്ന് കാത്തിരിക്കൂ. | irrinarari untaakkikkontirikkunnu, onn kaattirikkoo. |
| voice.tools.actions:T[regen_done] | Rebuilding the itinerary. I'll tell you when it's ready. | ഇറ്റിനററി വീണ്ടും ഉണ്ടാക്കുന്നു. തയ്യാറായാൽ പറയാം. | irrinarari veentum untaakkunnu. tayyaaraayaal parayaam. |
| voice.tools.actions:T[rate_limited] | Too many requests right now, please try again in a bit. | ഇപ്പോൾ തിരക്കാണ്, കുറച്ച് കഴിഞ്ഞ് ശ്രമിക്കൂ. | ippol tirakkaan, kurachch kazhinjnj shramikkoo. |
| voice.tools.actions:T[failed] | That didn't work, please try again. | അത് നടന്നില്ല, ഒന്നുകൂടി ശ്രമിക്കൂ. | at natannilla, onnukooti shramikkoo. |
| voice.tools.actions:T[gone] | That trip isn't available any more; nothing changed. | ആ ട്രിപ്പ് ഇപ്പോൾ ഇല്ല; ഒന്നും മാറ്റിയില്ല. | aa tripp ippol illa; onnum maarriyilla. |
| voice.tools.lookups:MODE_WORDS[drive] | by car | കാറിൽ | kaaril |
| voice.tools.lookups:MODE_WORDS[two_wheeler] | by bike | ബൈക്കിൽ | baikkil |
| voice.tools.lookups:MODE_WORDS[walk] | on foot | നടന്ന് | natann |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_yes] | Yes, rain is likely. | ഉണ്ട്, മഴ പെയ്തേക്കും. | unt, mazha peytekkum. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_maybe] | Maybe, it could rain. | ചിലപ്പോൾ മഴ പെയ്യാം. | chilappol mazha peyyaam. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_no] | No, rain is unlikely. | ഇല്ല, മഴയ്ക്ക് സാധ്യത കുറവാണ്. | illa, mazhaykk saadhyata kuravaan. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_fine] | Yes, the weather looks fine. | അതെ, കാലാവസ്ഥ നല്ലതാണ്. | ate, kaalaavastha nallataan. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_rain] | There's a high chance of rain. | മഴയ്ക്ക് സാധ്യത കൂടുതലാണ്. | mazhaykk saadhyata kootutalaan. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_hot] | It will be very hot. | നല്ല ചൂടായിരിക്കും. | nalla chootaayirikkum. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_cold] | It will be quite cold. | നല്ല തണുപ്പായിരിക്കും. | nalla tanuppaayirikkum. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_okay] | The weather is okay. | കാലാവസ്ഥ കുഴപ്പമില്ല. | kaalaavastha kuzhappamilla. |
| voice.tools.smart:TEXT[no_trip] | Open a trip first. | ആദ്യം ഒരു ട്രിപ്പ് തുറക്കൂ. | aadyam oru tripp turakkoo. |
| voice.tools.smart:TEXT[no_itinerary] | Your itinerary isn't ready yet. | ഇറ്റിനററി ഇതുവരെ തയ്യാറായിട്ടില്ല. | irrinarari ituvare tayyaaraayittilla. |
| voice.tools.smart:TEXT[not_found] | I couldn't find that trip. | ആ ട്രിപ്പ് കണ്ടില്ല. | aa tripp kantilla. |
| voice.tools.smart:TEXT[need_day] | Which day? Say the day number, or today or tomorrow. | ഏത് ദിവസം? ദിവസത്തിന്റെ നമ്പർ പറയൂ, അല്ലെങ്കിൽ ഇന്ന്, നാളെ എന്ന് പറയൂ. | et divasam? divasattinre nampar parayoo, allengkil inn, naale enn parayoo. |
| voice.tools.smart:TEXT[outside_trip] | The trip runs from {start} to {end}. Which day? | ട്രിപ്പ് {start} മുതൽ {end} വരെയാണ്. ഏത് ദിവസം? | tripp {start} mutal {end} vareyaan. et divasam? |
| voice.tools.smart:TEXT[past_day] | That day has already passed. | ആ ദിവസം കഴിഞ്ഞു. | aa divasam kazhinjnju. |
| voice.tools.smart:TEXT[too_far] | There's no forecast that far ahead yet. | അത്രയും ദൂരത്തെ കാലാവസ്ഥ പ്രവചനം ഇതുവരെ ഇല്ല. | atrayum dooratte kaalaavastha pravachanam ituvare illa. |
| voice.tools.smart:TEXT[forecast_unavailable] | I couldn't get the weather right now. | ഇപ്പോൾ കാലാവസ്ഥ കിട്ടുന്നില്ല. | ippol kaalaavastha kittunnilla. |
| voice.tools.smart:TEXT[no_bad_weather_day] | {when}, the weather looks fine, so there's no need to change the plan. | {when} കാലാവസ്ഥ നല്ലതാണ്, പ്ലാൻ മാറ്റേണ്ട. | {when} kaalaavastha nallataan, plaan maarrenta. |
| voice.tools.smart:TEXT[no_bad_weather_trip] | The weather looks fine for your trip, so there's no need to change the plan. | ട്രിപ്പിന് കാലാവസ്ഥ നല്ലതാണ്, പ്ലാൻ മാറ്റേണ്ട. | trippin kaalaavastha nallataan, plaan maarrenta. |
| voice.tools.smart:TEXT[no_indoor_needed] | The weather is bad, but none of your plans need changing. | കാലാവസ്ഥ മോശമാണ്, പക്ഷേ പ്ലാനിൽ ഒന്നും മാറ്റേണ്ടതില്ല. | kaalaavastha moshamaan, pakshe plaanil onnum maarrentatilla. |
| voice.tools.smart:TEXT[rate_limited] | Please try again in a little while. | കുറച്ച് കഴിഞ്ഞ് ശ്രമിക്കൂ. | kurachch kazhinjnj shramikkoo. |
| voice.tools.smart:TEXT[failed] | I couldn't change the plan right now, please try again in a bit. | ഇപ്പോൾ പ്ലാൻ മാറ്റാൻ പറ്റിയില്ല, കുറച്ച് കഴിഞ്ഞ് ശ്രമിക്കൂ. | ippol plaan maarraan parriyilla, kurachch kazhinjnj shramikkoo. |
| voice.tools.smart:TEXT[need_budget] | First tell me your budget. How much is it? | ആദ്യം ബജറ്റ് പറയൂ. എത്ര? | aadyam bajarr parayoo. etra? |
| voice.tools.smart:TEXT[budget_low] | The budget must be at least {min} rupees. How much is it? | ബജറ്റ് കുറഞ്ഞത് {min} രൂപ വേണം. എത്ര? | bajarr kuranjnjat {min} roopa venam. etra? |
| voice.tools.smart:TEXT[budget_high] | The budget can be at most {max} rupees. How much is it? | ബജറ്റ് പരമാവധി {max} രൂപ. എത്ര? | bajarr paramaavadhi {max} roopa. etra? |
| voice.tools.smart:TEXT[within_budget] | Your plan is already within budget. | പ്ലാൻ ഇപ്പോൾ തന്നെ ബജറ്റിനുള്ളിലാണ്. | plaan ippol tanne bajarrinullilaan. |
| voice.tools.smart:TEXT[no_savings] | I couldn't find cheaper options. | ഇതിലും കുറഞ്ഞ ഓപ്ഷൻ കിട്ടിയില്ല. | itilum kuranjnja opshan kittiyilla. |
| voice.tools.smart:TEXT[no_activities] | There are no activities on that day. | ആ ദിവസം ഒരു ആക്ടിവിറ്റിയും ഇല്ല. | aa divasam oru aaktivirriyum illa. |
| voice.tools.smart:TEXT[stale] | The plan had already changed, so nothing was changed. | പ്ലാൻ ഇതിനിടെ മാറി, അതുകൊണ്ട് ഒന്നും മാറ്റിയില്ല. | plaan itinite maari, atukont onnum maarriyilla. |
| voice.tools.smart:TEXT[weather_q] | {when} the forecast is {cond}. Shall I {what}? | {when} {cond} ആണ് പ്രവചനം. {what}? | {when} {cond} aan pravachanam. {what}? |
| voice.tools.smart:TEXT[budget_q] | To save {saving}, shall I {what}? | {saving} ലാഭിക്കാൻ {what}? | {saving} laabhikkaan {what}? |
| voice.tools.smart:TEXT[day_q_MINIMIZE_TRAVEL_TIME] | Shall I reorder day {n} to cut travel time? | യാത്രാ സമയം കുറയ്ക്കാൻ {n}-ാം ദിവസം മാറ്റി ക്രമീകരിക്കട്ടെ? | yaatraa samayam kuraykkaan {n}-aam divasam maarri krameekarikkatte? |
| voice.tools.smart:TEXT[day_q_RELAXED] | Shall I make day {n} more relaxed? | {n}-ാം ദിവസം കുറച്ച് റിലാക്സ്ഡ് ആക്കട്ടെ? | {n}-aam divasam kurachch rilaaksd aakkatte? |
| voice.tools.smart:TEXT[day_q_MORE_SIGHTS] | Shall I reorder day {n} to fit in more sights? | കൂടുതൽ സ്ഥലങ്ങൾ കാണാൻ {n}-ാം ദിവസം മാറ്റട്ടെ? | kootutal sthalangngal kaanaan {n}-aam divasam maarratte? |
| voice.tools.smart:TEXT[applied] | Done. {what} | ചെയ്തു. {what} | cheytu. {what} |
| voice.tools.smart:TEXT[day_applied] | Day {n} is now: {titles}. | {n}-ാം ദിവസം ഇപ്പോൾ: {titles}. | {n}-aam divasam ippol: {titles}. |
| voice.tools.smart:TEXT[cancelled] | Okay, nothing was changed. | ശരി, ഒന്നും മാറ്റുന്നില്ല. | shari, onnum maarrunnilla. |
| voice.tools.smart:TEXT[budget_ask_amount] | What should the budget be? | ബജറ്റ് എത്ര ആക്കണം? | bajarr etra aakkanam? |
| voice.tools.smart:TEXT[budget_same] | The budget is already {amount}. | ബജറ്റ് ഇപ്പോൾ തന്നെ {amount} ആണ്. | bajarr ippol tanne {amount} aan. |
| voice.tools.smart:TEXT[budget_change_q] | Change the trip budget from {old} to {new}? | ബജറ്റ് {old}-ൽ നിന്ന് {new} ആക്കട്ടെ? | bajarr {old}-l ninn {new} aakkatte? |
| voice.tools.smart:TEXT[budget_set_q] | Set the trip budget to {new}? | ബജറ്റ് {new} ആക്കട്ടെ? | bajarr {new} aakkatte? |
| voice.tools.smart:TEXT[budget_set_done] | Done. The budget is now {new}. | ചെയ്തു. ബജറ്റ് ഇപ്പോൾ {new}. | cheytu. bajarr ippol {new}. |
| tour_guide_service:VOICE_DECLINE | I can only help with your trip. | എനിക്ക് നിങ്ങളുടെ ട്രിപ്പിന്റെ കാര്യത്തിലേ സഹായിക്കാൻ പറ്റൂ. | enikk ningngalute trippinre kaaryattile sahaayikkaan parroo. |
| tour_guide_service:VOICE_LANG_RULE | Reply in simple English. | Reply in natural, simple, colloquial spoken Malayalam written in its own script (not formal or literary). Keep it short. | Reply in natural, simple, colloquial spoken Malayalam written in its own script (not formal or literary). Keep it short. |
| voice.agent:OK_NO_REPLY | Okay. | ശരി. | shari. |
| voice.agent:PLAN_DECLINED | Okay. | ശരി. | shari. |
| voice.languages:OR_WORD |  or  |  അതോ  |  ato  |
| voice.languages:AND_WORD |  and  |  പിന്നെ  |  pinne  |
| voice.tools.actions:OR_WORD |  or  |  അതോ  |  ato  |
| voice.tools.actions:AND_WORD |  and  |  പിന്നെ  |  pinne  |
| voice.tools.lookups:OR_WORD |  or  |  അതോ  |  ato  |
| voice.tools.lookups:AND_WORD |  and  |  പിന്നെ  |  pinne  |
| voice.languages:_RULE_OVERRIDE |  | - Always reply in colloquial spoken Malayalam (its own script, not formal or literary), whatever language the user speaks. Keep it short. | - Always reply in colloquial spoken Malayalam (its own script, not formal or literary), whatever language the user speaks. Keep it short. |

## Inline replies

| key | English meaning | Malayalam | Roman (approx.) |
|---|---|---|---|
| actions.add_expense.1 | Add ₹{amount} for {title} under {word} to your {trip_label(ctx)} trip? | {trip_label} ട്രിപ്പിൽ {word} ഇനത്തിൽ {title}-ന് ₹{amount:,} ചേർക്കട്ടെ? | {trip_label} trippil {word} inattil {title}-n ₹{amount:,} cherkkatte? |
| actions.add_expense.2 | Add ₹{amount} for {title} under {word}? | {word} ഇനത്തിൽ {title}-ന് ₹{amount:,} ചേർക്കട്ടെ? | {word} inattil {title}-n ₹{amount:,} cherkkatte? |
| actions.mark_activity_done.1 | In your {trip_label(ctx)} trip,  | {trip_label} ട്രിപ്പിൽ | {trip_label} trippil |
| actions.mark_activity_done.2 | {where}marked {act.title} as done. | {where} {act_title} കഴിഞ്ഞതായി മാർക്ക് ചെയ്തു. | {where} {act_title} kazhinjnjataayi maarkk cheytu. |
| actions.mark_activity_done.3 | {where}{act.title} is no longer marked done. | {where} {act_title} കഴിഞ്ഞു എന്ന മാർക്ക് മാറ്റി. | {where} {act_title} kazhinjnju enna maarkk maarri. |
| actions.regenerate_itinerary.1 | Rebuild your {trip_label(ctx)} trip's whole itinerary? It will take a little time. | {trip_label} ട്രിപ്പിന്റെ ഇറ്റിനററി മുഴുവൻ വീണ്ടും ഉണ്ടാക്കട്ടെ? കുറച്ച് സമയം എടുക്കും. | {trip_label} trippinre irrinarari muzhuvan veentum untaakkatte? kurachch samayam etukkum. |
| actions.run_add_expense.1 | Added ₹{amount} under {word}. | {word} ഇനത്തിൽ ₹{amount:,} ചേർത്തു. | {word} inattil ₹{amount:,} cherttu. |
| actions.save_place.1 | {name} is already saved. | {name} നേരത്തെ സേവ് ചെയ്തിട്ടുണ്ട്. | {name} neratte sev cheytittunt. |
| actions.save_place.2 | Saved {name}. | {name} സേവ് ചെയ്തു. | {name} sev cheytu. |
| actions.swap_activity.1 | Here are options instead of {act.title}. Pick one. | {act_title}-ന് പകരം ചില ഓപ്ഷനുകൾ കാണിക്കാം. ഇഷ്ടമുള്ളത് തിരഞ്ഞെടുക്കൂ. | {act_title}-n pakaram chila opshanukal kaanikkaam. ishtamullat tiranjnjetukkoo. |
| actions.unsave_place.1 | Which one: {names}? | ഏതാണ്: {names}? | etaan: {names}? |
| actions.unsave_place.2 | Removed {name} from saved places. | {name} സേവ് ലിസ്റ്റിൽ നിന്ന് മാറ്റി. | {name} sev lisrril ninn maarri. |
| agent.run_agent.1 | Showing {name} on the map. | {name} മാപ്പിൽ കാണിച്ചു. | {name} maappil kaanichchu. |
| booking_flow.person_label.1 | Child {n} | കുട്ടി {n} | kutti {n} |
| booking_flow.person_label.2 | Traveller {n} | യാത്രക്കാരൻ {n} | yaatrakkaaran {n} |
| booking_flow.spoken_review.1 | Cheapest flight | ഏറ്റവും കുറഞ്ഞ ഫ്ലൈറ്റ് | erravum kuranjnja phlairr |
| draft.question_for.1 | From which date? | ഏത് തീയതി മുതൽ പോകണം? | et teeyati mutal pokanam? |
| lookups.choice_reply.1 | Did you mean {joined}? | {joined} ആണോ ഉദ്ദേശിച്ചത്? | {joined} aano uddeshichchat? |
| lookups.days.1 | {n} days | {n} ദിവസം | {n} divasam |
| lookups.get_travel_time.1 | Distance to which place? | ഏത് സ്ഥലത്തേക്കുള്ള ദൂരം? | et sthalattekkulla dooram? |
| lookups.get_travel_time.2 | I couldn't find that place. | ആ സ്ഥലം കണ്ടില്ല. | aa sthalam kantilla. |
| lookups.get_travel_time.3 | You're at {name}. | നിങ്ങൾ {name}-ൽ തന്നെയാണ്. | ningngal {name}-l tanneyaan. |
| lookups.get_travel_time.4 | You're far from {name}: {km} km in a straight line. | നിങ്ങൾ {name}-ൽ നിന്ന് ദൂരെയാണ്, നേർദൂരം {km} കി.മീ. | ningngal {name}-l ninn dooreyaan, nerdooram {km} ki.mee. |
| lookups.get_travel_time.5 | I couldn't find a route there. In a straight line it's {straight}. | അവിടേക്ക് റൂട്ട് കിട്ടിയില്ല. നേർദൂരം {straight}. | avitekk roott kittiyilla. nerdooram {straight}. |
| lookups.get_weather.1 | For which day? | ഏത് ദിവസത്തെ കാലാവസ്ഥ? | et divasatte kaalaavastha? |
| lookups.get_weather.2 | There's no forecast that far ahead yet. | അത്രയും ദൂരത്തെ കാലാവസ്ഥ പ്രവചനം ഇതുവരെ ഇല്ല. | atrayum dooratte kaalaavastha pravachanam ituvare illa. |
| lookups.get_weather.3 | I couldn't find that place. | ആ സ്ഥലം കണ്ടില്ല. | aa sthalam kantilla. |
| lookups.get_weather.4 | Weather for which place? | ഏത് സ്ഥലത്തെ കാലാവസ്ഥ പറയണം? | et sthalatte kaalaavastha parayanam? |
| lookups.get_weather.5 | I couldn't get the weather right now. | ഇപ്പോൾ കാലാവസ്ഥ കിട്ടുന്നില്ല. | ippol kaalaavastha kittunnilla. |
| lookups.get_weather.6 | I couldn't get the weather right now. | ഇപ്പോൾ കാലാവസ്ഥ കിട്ടുന്നില്ല. | ippol kaalaavastha kittunnilla. |
| lookups.list_my_trips.1 | You have no past trips. | പഴയ ട്രിപ്പുകൾ ഒന്നുമില്ല. | pazhaya trippukal onnumilla. |
| lookups.list_my_trips.2 | You don't have any trips yet. Want to plan one? | ഇപ്പോൾ ട്രിപ്പുകൾ ഒന്നുമില്ല. പുതിയത് പ്ലാൻ ചെയ്യട്ടെ? | ippol trippukal onnumilla. putiyat plaan cheyyatte? |
| lookups.open_trip.1 | You don't have any trips yet. | ഇപ്പോൾ ട്രിപ്പുകൾ ഒന്നുമില്ല. | ippol trippukal onnumilla. |
| lookups.open_trip.2 | Opened your {_short_name(t)} trip. | {short_name} ട്രിപ്പ് തുറന്നു. | {short_name} tripp turannu. |
| lookups.rough_distance.1 | about {m} metres | ഏകദേശം {m} മീറ്റർ | ekadesham {m} meerrar |
| lookups.rough_distance.2 | about {txt} km | ഏകദേശം {txt} കിലോമീറ്റർ | ekadesham {txt} kilomeerrar |
| lookups.search_nearby.1 | What should I look for? A restaurant, cafe or hotel? | എന്താണ് തിരയേണ്ടത്? റസ്റ്റോറന്റ്, കഫേ, അതോ ഹോട്ടൽ? | entaan tirayentat? rasrroranr, kaphe, ato hottal? |
| lookups.search_nearby.2 | Near which place should I look? | എവിടെ അടുത്ത് നോക്കണം? | evite atutt nokkanam? |
| lookups.search_place.1 | Which place? | ഏത് സ്ഥലം? | et sthalam? |
| lookups.search_place.2 | I couldn't find that place. | ആ സ്ഥലം കണ്ടില്ല. | aa sthalam kantilla. |
| lookups.search_place.3 | Showing {label} on the map. | {label} മാപ്പിൽ കാണിച്ചു. | {label} maappil kaanichchu. |
| lookups.search_place.4 | {name} is in {where}. Shall I show it on the map? | {name} {where}-ൽ ആണ്. മാപ്പിൽ കാണിക്കട്ടെ? | {name} {where}-l aan. maappil kaanikkatte? |
| lookups.search_place.5 | I found {name}. Shall I show it on the map? | {name} കിട്ടി. മാപ്പിൽ കാണിക്കട്ടെ? | {name} kitti. maappil kaanikkatte? |
| lookups.when.1 | from {day} | {day} മുതൽ | {day} mutal |

## Day words and months

| key | English meaning | Malayalam | Roman (approx.) |
|---|---|---|---|
| day 0 | today | ഇന്ന് | inn |
| day 1 | tomorrow | നാളെ | naale |
| day 2 | day after tomorrow | മറ്റന്നാൾ | marrannaal |
| month 1 | 1 | ജനുവരി | januvari |
| month 2 | 2 | ഫെബ്രുവരി | phebruvari |
| month 3 | 3 | മാർച്ച് | maarchch |
| month 4 | 4 | ഏപ്രിൽ | epril |
| month 5 | 5 | മേയ് | mey |
| month 6 | 6 | ജൂൺ | joon |
| month 7 | 7 | ജൂലൈ | joolai |
| month 8 | 8 | ഓഗസ്റ്റ് | ogasrr |
| month 9 | 9 | സെപ്റ്റംബർ | seprrambar |
| month 10 | 10 | ഒക്ടോബർ | oktobar |
| month 11 | 11 | നവംബർ | navambar |
| month 12 | 12 | ഡിസംബർ | disambar |

## Pre-made audio lines (make_acks.py)

| key | English meaning | Malayalam | Roman (approx.) |
|---|---|---|---|
| ack | One second. (after a slow turn) | ഒരു നിമിഷം. | oru nimisham. |
| stt_failed | Sorry, I didn't catch that. | ക്ഷമിക്കണം, ശരിക്ക് കേട്ടില്ല. ഒന്നുകൂടി പറയാമോ? | kshamikkanam, sharikk kettilla. onnukooti parayaamo? |
| backend_failed | Sorry, no answer right now. Try again shortly. | ക്ഷമിക്കണം, ഇപ്പോൾ ഉത്തരം കിട്ടുന്നില്ല. കുറച്ച് കഴിഞ്ഞ് ശ്രമിക്കൂ. | kshamikkanam, ippol uttaram kittunnilla. kurachch kazhinjnj shramikkoo. |
| stt_limit | This voice session reached its limit; the mic is turning off. | ഈ സെഷന്റെ പരിധി കഴിഞ്ഞു, അതുകൊണ്ട് മൈക്ക് ഓഫ് ആകുന്നു. കുറച്ച് കഴിഞ്ഞ് വീണ്ടും തുടങ്ങൂ. | ee seshanre paridhi kazhinjnju, atukont maikk oph aakunnu. kurachch kazhinjnj veentum tutangngoo. |

## Phrases to speak when testing

| key | English meaning | Malayalam | Roman (approx.) |
|---|---|---|---|
| travel | Plan a trip to Jaipur | ജയ്പൂരിലേക്ക് ഒരു ട്രിപ്പ് പ്ലാൻ ചെയ്യൂ | jaypoorilekk oru tripp plaan cheyyoo |
| date | 25 December to 2 January | ഡിസംബർ ഇരുപത്തഞ്ച് മുതൽ ജനുവരി രണ്ട് വരെ | disambar irupattanjch mutal januvari rant vare |
| people | Two adults, no children | രണ്ട് മുതിർന്നവർ, കുട്ടികൾ ഇല്ല | rant mutirnnavar, kuttikal illa |
| budget | Budget fifty thousand | ബജറ്റ് അമ്പതിനായിരം | bajarr ampatinaayiram |
| yes | Yes, okay | അതെ, ശരി | ate, shari |
| no | No, don't | ഇല്ല, വേണ്ട | illa, venta |
| weather | Will it rain tomorrow? | നാളെ മഴ പെയ്യുമോ | naale mazha peyyumo |
| nearby | Is there a good restaurant nearby? | അടുത്ത് നല്ല റസ്റ്റോറന്റ് ഉണ്ടോ | atutt nalla rasrroranr unto |
| map | Show it on the map | മാപ്പിൽ കാണിക്കൂ | maappil kaanikkoo |
| cancel | Cancel the booking | ബുക്കിംഗ് ക്യാൻസൽ ചെയ്യൂ | bukkimg kyaansal cheyyoo |
| unclear | I don't get this (should be asked again) | എനിക്ക് ഇത് മനസ്സിലായില്ല | enikk it manassilaayilla |

## Word lists (what the app listens for)

The key names the list in the code. Long number lists are cut.

| list | words |
|---|---|
| voice.agent:_CANCEL_FIRST_WORDS | റദ്ദ് ക്യാൻസൽ കാൻസൽ |
| voice.agent:_DECLINE_FOLLOWUP_BLOCK | ഹോട്ടൽ ഭക്ഷണം ടിക്കറ്റ് മാപ്പ് സ്ഥലം ബജറ്റ് ബസ് ട്രെയിൻ ടാക്സി ഓട്ടോ ബീച്ച് വിമാനം എയർപോർട്ട് മഴ കാലാവസ്ഥ തുറക്കൂ കാണിക്കൂ ബുക്ക് ഇന്ന് നാളെ bhakshanam sthalam mazha ട്രിപ്പ് യാത്ര പ്ലാൻ ഇറ്റിനററി yathra |
| voice.agent:_DECLINE_FOLLOWUP_REFS | ഇത് ഇതിന് ഇതിനെ അത് അതിന് അതിനെ ithu athu ithine athine |
| voice.agent:_DELETE_WORDS_BN | ഡിലീറ്റ് മായ്ക്കൂ നീക്കം നീക്കൂ കളയൂ delete maaykku kalayu neekku |
| voice.agent:_NO | ഇല്ല അല്ല വേണ്ട വേണ്ടാ അരുത് നോ തെറ്റ് തെറ്റാണ് റദ്ദാക്കൂ ക്യാൻസൽ നിർത്തൂ മതി illa alla venda vendaa aruthu thettu nirthu mathi ചെയ്യണ്ട ചെയ്യരുത് ആവശ്യമില്ല നന്ദി താങ്ക്സ് ട്രിപ്പ് പ്ലീസ് cheyyanda aavashyamilla nandi |
| voice.agent:_NO_BN | ഇല്ല അല്ല വേണ്ട വേണ്ടാ അരുത് നോ തെറ്റ് തെറ്റാണ് റദ്ദാക്കൂ ക്യാൻസൽ നിർത്തൂ മതി illa alla venda vendaa aruthu thettu nirthu mathi ചെയ്യണ്ട ചെയ്യരുത് ആവശ്യമില്ല നന്ദി താങ്ക്സ് ട്രിപ്പ് പ്ലീസ് cheyyanda aavashyamilla nandi |
| voice.agent:_NO_BN_CORE | ഇല്ല അല്ല വേണ്ട വേണ്ടാ അരുത് നോ തെറ്റ് തെറ്റാണ് റദ്ദാക്കൂ ക്യാൻസൽ നിർത്തൂ മതി illa alla venda vendaa aruthu thettu nirthu mathi |
| voice.agent:_NO_CORE | ഇല്ല അല്ല വേണ്ട വേണ്ടാ അരുത് നോ തെറ്റ് തെറ്റാണ് റദ്ദാക്കൂ ക്യാൻസൽ നിർത്തൂ മതി illa alla venda vendaa aruthu thettu nirthu mathi |
| voice.agent:_ORIGIN_SKIP_FILLER | ഞാൻ എന്റെ എനിക്ക് ഇപ്പോൾ സ്ഥലം അറിയില്ല അത് ഇത് സിറ്റി പോകുന്നു പറയാം കുറച്ച് വിടൂ ഇല്ല ശരി njan ente enikku ippol ariyilla vidu എവിടെ എവിടെനിന്ന് നിന്ന് തുടക്കം സ്റ്റാർട്ട് പുറപ്പെടുന്നത് evide evideninnu thudakkam |
| voice.agent:_ORIGIN_SKIP_PHRASES | (അറിയില്ല) (എനിക്കറിയില്ല) (എനിക്ക് അറിയില്ല) (ഓർമ്മയില്ല) (വിടൂ) (ഇപ്പോൾ വേണ്ട) (പിന്നെ നോക്കാം) (സ്കിപ്പ്) (ariyilla) (enikkariyilla) (ippol venda) |
| voice.agent:_ORIGIN_START | എവിടെ എവിടെനിന്ന് നിന്ന് തുടക്കം സ്റ്റാർട്ട് പുറപ്പെടുന്നത് evide evideninnu thudakkam |
| voice.agent:_ORIGIN_WHEN | എപ്പോൾ എന്ന് തീയതി ദിവസം eppol thiyathi divasam |
| voice.agent:_PLAN_START | തുടങ്ങൂ തുടങ്ങാം അതിൽ ഇതിൽ നിന്ന് ചെയ്യൂ പ്ലാൻ ശരി പ്ലീസ് thudangu thudangaam |
| voice.agent:_REQUEST_WORDS | ചെയ്യൂ ഉണ്ടാക്കൂ പ്ലാൻ ബുക്ക് ബുക്കിംഗ് കൺഫേം തുടങ്ങൂ cheyyu undakku thudangu ട്രിപ്പ് യാത്ര പ്ലാൻ ഇറ്റിനററി yathra |
| voice.agent:_SAVE_WORDS_BN | സേവ് സേവ്ഡ് |
| voice.agent:_THANKS_WORDS | നന്ദി താങ്ക്സ് സൂപ്പർ അടിപൊളി കൊള്ളാം നല്ലത് ശരി ഓക്കെ ചേട്ടാ ചേച്ചി മതി അത്രേയുള്ളൂ കഴിഞ്ഞു nandi adipoli kollaam |
| voice.agent:_TRIP_WORDS_BN | ട്രിപ്പ് യാത്ര പ്ലാൻ ഇറ്റിനററി yathra |
| voice.agent:_YES | അതെ അതേ ആ ആം ആണ് ശരി ശരിയാണ് ശരിയാ ഓക്കെ ഓകെ ഉവ്വ് ഉണ്ട് തീർച്ചയായും ഉറപ്പായും കൺഫേം കാണിക്കൂ കാണിക്ക് athe sheri shari shariyaanu uvvu theerchayayum urappayum kaanikku ചെയ്യൂ ചെയ്തോളൂ ചെയ്തോ ചെയ് ആക്കൂ തരൂ പ്ലീസ് തന്നെ cheyyu cheytholu cheytho aakku tharu thanne |
| voice.agent:_YES_BN | അതെ അതേ ആ ആം ആണ് ശരി ശരിയാണ് ശരിയാ ഓക്കെ ഓകെ ഉവ്വ് ഉണ്ട് തീർച്ചയായും ഉറപ്പായും കൺഫേം കാണിക്കൂ കാണിക്ക് athe sheri shari shariyaanu uvvu theerchayayum urappayum kaanikku ചെയ്യൂ ചെയ്തോളൂ ചെയ്തോ ചെയ് ആക്കൂ തരൂ പ്ലീസ് തന്നെ cheyyu cheytholu cheytho aakku tharu thanne |
| voice.agent:_YES_BN_CORE | അതെ അതേ ആ ആം ആണ് ശരി ശരിയാണ് ശരിയാ ഓക്കെ ഓകെ ഉവ്വ് ഉണ്ട് തീർച്ചയായും ഉറപ്പായും കൺഫേം കാണിക്കൂ കാണിക്ക് athe sheri shari shariyaanu uvvu theerchayayum urappayum kaanikku |
| voice.agent:_YES_CORE | അതെ അതേ ആ ആം ആണ് ശരി ശരിയാണ് ശരിയാ ഓക്കെ ഓകെ ഉവ്വ് ഉണ്ട് തീർച്ചയായും ഉറപ്പായും കൺഫേം കാണിക്കൂ കാണിക്ക് athe sheri shari shariyaanu uvvu theerchayayum urappayum kaanikku |
| voice.bn_words:BN_DAY_WORDS | ഇന്ന്=0 ഇന്നത്തെ=0 innu=0 നാളെ=1 നാളത്തെ=1 naale=1 naalathe=1 മറ്റന്നാൾ=2 mattannaal=2 |
| voice.bn_words:BN_MONTH_VARIANTS | ജനുവരി=1 ഫെബ്രുവരി=2 മാർച്ച്=3 ഏപ്രിൽ=4 മേയ്=5 ജൂൺ=6 ജൂലൈ=7 ഓഗസ്റ്റ്=8 സെപ്റ്റംബർ=9 ഒക്ടോബർ=10 നവംബർ=11 ഡിസംബർ=12 januvari=1 februvari=2 maarchu=3 epril=4 മെയ്=5 മേ=5 joon=6 ജൂലായ്=7 ആഗസ്റ്റ്=8 septambar=9 october=10 navambar=11 disambar=12 |
| voice.bn_words:BN_MULTIPLIERS | ആയിരം=1000 aayiram=1000 ലക്ഷം=100000 laksham=100000 lakh=100000 കോടി=10000000 kodi=10000000 |
| voice.bn_words:BN_NUMBER_VARIANTS | പൂജ്യം=0 സീറോ=0 poojyam=0 ഒന്ന്=1 ഒരു=1 onnu=1 രണ്ട്=2 randu=2 മൂന്ന്=3 moonnu=3 നാല്=4 naalu=4 അഞ്ച്=5 anchu=5 ആറ്=6 aaru=6 ഏഴ്=7 ezhu=7 എട്ട്=8 ettu=8 ഒമ്പത്=9 ഒൻപത്=9 ombathu=9 onpathu=9 പത്ത്=10 pathu=10 പതിനൊന്ന്=11 pathinonnu=11 പന്ത്രണ്ട്=12 panthrandu=12 പതിമൂന്ന്=13 pathimoonnu=13 പതിനാല്=14 pathinaalu=14 പതിനഞ്ച്=15 pathinanchu=15 പതിനാറ്=16 pathinaaru=16 പതിനേഴ്=17 pathinezhu=17 പതിനെട്ട്=18 pathinettu=18 പത്തൊമ്പത്=19 pathombathu=19 ഇരുപത്=20 irupathu=20 മുപ്പത്=30 muppathu=30 നാല്പത്=40 നാൽപ്പത്=40 nalpathu=40 അമ്പത്=50 അൻപത്=50 ampathu=50 അറുപത്=60 arupathu=60 എഴുപത്=70 ezhupathu=70 എൺപത്=80 enpathu=80 തൊണ്ണൂറ്=90 thonnooru=90 നൂറ്=100 nooru=100 ഇരുപത്തിയൊന്ന്=21 ഇരുപത്തിഒന്ന്=21 ഇരുപത്തിയൊരു=21 ഇരുപത്തിഒരു=21 ഇരുപത്തിരണ്ട്=22 ഇരുപത്തിമൂന്ന്=23 ഇരുപത്തിനാല്=24 ഇരുപത്തിയഞ്ച്=25 ഇരുപത്തിഅഞ്ച്=25 ഇരുപത്തിയാറ്=26 ഇരുപത്തിആറ്=26 ഇരുപത്തിയേഴ്=27 ഇരുപത്തിഏഴ്=27 ഇരുപത്തിയെട്ട്=28 ഇ… |
| voice.bn_words:BN_ZERO_ANSWERS | ആരുമില്ല ആരും ഇല്ല കുട്ടികൾ ഇല്ല കുട്ടികളില്ല ഇല്ല വേണ്ട aarumilla illa |
| voice.booking_voice:NUMBER_WORDS | പൂജ്യം=0 സീറോ=0 poojyam=0 ഒന്ന്=1 ഒരു=1 onnu=1 രണ്ട്=2 randu=2 മൂന്ന്=3 moonnu=3 നാല്=4 naalu=4 അഞ്ച്=5 anchu=5 ആറ്=6 aaru=6 ഏഴ്=7 ezhu=7 എട്ട്=8 ettu=8 ഒമ്പത്=9 ഒൻപത്=9 ombathu=9 onpathu=9 പത്ത്=10 pathu=10 പതിനൊന്ന്=11 pathinonnu=11 പന്ത്രണ്ട്=12 panthrandu=12 പതിമൂന്ന്=13 pathimoonnu=13 പതിനാല്=14 pathinaalu=14 പതിനഞ്ച്=15 pathinanchu=15 പതിനാറ്=16 pathinaaru=16 പതിനേഴ്=17 pathinezhu=17 പതിനെട്ട്=18 pathinettu=18 പത്തൊമ്പത്=19 pathombathu=19 ഇരുപത്=20 irupathu=20 മുപ്പത്=30 muppathu=30 നാല്പത്=40 നാൽപ്പത്=40 nalpathu=40 അമ്പത്=50 അൻപത്=50 ampathu=50 അറുപത്=60 arupathu=60 എഴുപത്=70 ezhupathu=70 എൺപത്=80 enpathu=80 തൊണ്ണൂറ്=90 thonnooru=90 നൂറ്=100 nooru=100 ഇരുപത്തിയൊന്ന്=21 ഇരുപത്തിഒന്ന്=21 ഇരുപത്തിയൊരു=21 ഇരുപത്തിഒരു=21 ഇരുപത്തിരണ്ട്=22 ഇരുപത്തിമൂന്ന്=23 ഇരുപത്തിനാല്=24 ഇരുപത്തിയഞ്ച്=25 ഇരുപത്തിഅഞ്ച്=25 ഇരുപത്തിയാറ്=26 ഇരുപത്തിആറ്=26 ഇരുപത്തിയേഴ്=27 ഇരുപത്തിഏഴ്=27 ഇരുപത്തിയെട്ട്=28 ഇ… |
| voice.booking_voice:_AC | എസി ക്ലാസ് ടയർ |
| voice.booking_voice:_AGE_LABELS | വയസ്സ് വയസ് പ്രായം |
| voice.booking_voice:_AGE_UNITS | വയസ്സ് വയസ് പ്രായം vayassu praayam വർഷം varsham |
| voice.booking_voice:_AIRLINE_FILLER | എയർലൈൻ എയർലൈൻസ് ഫ്ലൈറ്റ് വേണം ഏതെങ്കിലും ഒരു മാത്രം venam ethenkilum |
| voice.booking_voice:_AIRLINE_PHRASES | ഇൻഡിഗോ → IndiGo എയർ ഇന്ത്യ → Air India സ്പൈസ് ജെറ്റ് → SpiceJet സ്പൈസ്ജെറ്റ് → SpiceJet വിസ്താര → Vistara ആകാശ എയർ → Akasa Air ആകാസ → Akasa Air എയർ ഇന്ത്യ എക്സ്പ്രസ് → Air India Express അലയൻസ് എയർ → Alliance Air |
| voice.booking_voice:_SAID_PHRASES | ഇൻഡിഗോ → IndiGo എയർ ഇന്ത്യ → Air India സ്പൈസ് ജെറ്റ് → SpiceJet സ്പൈസ്ജെറ്റ് → SpiceJet വിസ്താര → Vistara ആകാശ എയർ → Akasa Air ആകാസ → Akasa Air എയർ ഇന്ത്യ എക്സ്പ്രസ് → Air India Express അലയൻസ് എയർ → Alliance Air |
| voice.booking_voice:_BN_AIRLINE_PHRASES | ഇൻഡിഗോ → IndiGo എയർ ഇന്ത്യ → Air India സ്പൈസ് ജെറ്റ് → SpiceJet സ്പൈസ്ജെറ്റ് → SpiceJet വിസ്താര → Vistara ആകാശ എയർ → Akasa Air ആകാസ → Akasa Air എയർ ഇന്ത്യ എക്സ്പ്രസ് → Air India Express അലയൻസ് എയർ → Alliance Air |
| voice.booking_voice:_ALL_SERVICES | എല്ലാം മൂന്നും ellaam moonnum |
| voice.booking_voice:_ALL_TIME_WORDS | രാവിലെ പുലർച്ചെ raavile pularche ഉച്ചയ്ക്ക് ഉച്ച ഉച്ചക്ക് ucha uchakku വൈകുന്നേരം വൈകിട്ട് സന്ധ്യ vaikunneram vaikittu രാത്രി നൈറ്റ് raathri |
| voice.booking_voice:_BOOK | ബുക്ക് ബുക്കിംഗ് |
| voice.booking_voice:_BUDGET | ബജറ്റ് ചീപ്പ് വിലകുറഞ്ഞ കുറഞ്ഞ vilakuranja |
| voice.booking_voice:_CHEAPEST | ബജറ്റ് ചീപ്പ് വിലകുറഞ്ഞ കുറഞ്ഞ vilakuranja |
| voice.booking_voice:_CANCEL_PHRASES | (ഇപ്പോൾ വേണ്ട) (ബുക്കിംഗ് റദ്ദാക്കൂ) (ബുക്കിംഗ് ക്യാൻസൽ) (നിർത്തൂ) (വേണ്ട വിടൂ) (ippol venda) (booking cancel) |
| voice.booking_voice:_CANCEL_WORDS | റദ്ദാക്കൂ റദ്ദ് ക്യാൻസൽ കാൻസൽ നിർത്തൂ നിർത്ത് raddakku nirthu |
| voice.booking_voice:_CLASS_NUM | ഒന്നാം=1A ഫസ്റ്റ്=1A ഒന്ന്=1A onnaam=1A രണ്ടാം=2A സെക്കൻഡ്=2A രണ്ട്=2A randaam=2A മൂന്നാം=3A തേർഡ്=3A മൂന്ന്=3A moonnaam=3A |
| voice.booking_voice:_CLASS_NUM_STAR | മൂന്ന്=3 ത്രീ=3 moonnu=3 നാല്=4 ഫോർ=4 naalu=4 അഞ്ച്=5 ഫൈവ്=5 anchu=5 |
| voice.booking_voice:_DECIDE_PHRASES | (നിങ്ങൾ തീരുമാനിച്ചോളൂ) (നിങ്ങൾ നോക്കിക്കോളൂ) (എന്തായാലും കുഴപ്പമില്ല) (ഏതായാലും മതി) (നിങ്ങളുടെ ഇഷ്ടം) (ningal theerumanicholu) (ethayalum mathi) |
| voice.booking_voice:_DECIDE_WORDS | എന്തും ഏതും തീരുമാനിക്കൂ |
| voice.booking_voice:_DIGIT_WORDS | പൂജ്യം=0 സീറോ=0 poojyam=0 ഒന്ന്=1 ഒരു=1 onnu=1 രണ്ട്=2 randu=2 മൂന്ന്=3 moonnu=3 നാല്=4 naalu=4 അഞ്ച്=5 anchu=5 ആറ്=6 aaru=6 ഏഴ്=7 ezhu=7 എട്ട്=8 ettu=8 ഒമ്പത്=9 ഒൻപത്=9 ombathu=9 onpathu=9 |
| voice.booking_voice:_DONT_KNOW | അറിയില്ല അറീല ariyilla areela |
| voice.booking_voice:_FIX_NAME | പേര് നെയിം |
| voice.booking_voice:_FIX_NEG | ഇല്ല അല്ല വേണ്ട വേണ്ടാ അരുത് നോ തെറ്റ് തെറ്റാണ് റദ്ദാക്കൂ ക്യാൻസൽ നിർത്തൂ മതി illa alla venda vendaa aruthu thettu nirthu mathi |
| voice.booking_voice:_F_AIRLINE | എയർലൈൻ എയർലൈൻസ് |
| voice.booking_voice:_F_CLASS | ക്ലാസ് കോച്ച് സ്ലീപ്പർ ടയർ |
| voice.booking_voice:_F_NUMBER | നമ്പർ |
| voice.booking_voice:_F_PEOPLE | യാത്രക്കാരൻ യാത്രക്കാർ യാത്രക്കാരുടെ പാസഞ്ചർ yaathrakkar |
| voice.booking_voice:_F_PEOPLE_WITH | മാറ്റൂ മാറ്റണം മാറ്റം പേര് നെയിം വയസ്സ് വയസ് പ്രായം |
| voice.booking_voice:_F_PHONE | ഫോൺ മൊബൈൽ |
| voice.booking_voice:_F_ROOMS | റൂം മുറി muri |
| voice.booking_voice:_F_TATKAL | തത്കാൽ തൽക്കാൽ |
| voice.booking_voice:_F_TIME | സമയം ടൈം samayam |
| voice.booking_voice:_LEAD_LINK | ന്റെ ഉടെ |
| voice.booking_voice:_LUXURY | ലക്ഷ്വറി ആഡംബര പ്രീമിയം |
| voice.booking_voice:_NAME_EXTRA_FILLER | ചേട്ടൻ ചേച്ചി മാത്രം ആണ് |
| voice.booking_voice:_NAME_FILLER | എന്റെ ഞാൻ ഒന്നാമത്തെ രണ്ടാമത്തെ പേര് യാത്രക്കാരൻ കുട്ടി മകൻ മകൾ ആണ് |
| voice.booking_voice:_NAME_MARKERS | പേര് നെയിം |
| voice.booking_voice:_NOT_OURS | ഓട്ടോ ഊബർ ഓല ക്യാബ് ടേബിൾ ടാക്സി റസ്റ്റോറന്റ് |
| voice.booking_voice:_NO_WORDS | ഇല്ല അല്ല വേണ്ട വേണ്ടാ അരുത് നോ തെറ്റ് തെറ്റാണ് റദ്ദാക്കൂ ക്യാൻസൽ നിർത്തൂ മതി illa alla venda vendaa aruthu thettu nirthu mathi |
| voice.booking_voice:_PARTS | services: സർവീസ് സേവനം; flight: ഫ്ലൈറ്റ് വിമാനം vimaanam; train: ട്രെയിൻ തീവണ്ടി റെയിൽ theevandi; hotel: ഹോട്ടൽ താമസം thaamasam; travellers: യാത്രക്കാർ പേര് വയസ്സ് ആളുകൾ aalukal; phone: ഫോൺ മൊബൈൽ |
| voice.booking_voice:_PHONE_FILLER | ഫോൺ മൊബൈൽ നമ്പർ |
| voice.booking_voice:_REPEAT | ഡബിൾ=2 ട്രിപ്പിൾ=3 |
| voice.booking_voice:_SERVICE_WORDS | flight: ഫ്ലൈറ്റ് വിമാനം vimaanam; train: ട്രെയിൻ തീവണ്ടി റെയിൽ theevandi; hotel: ഹോട്ടൽ താമസം thaamasam |
| voice.booking_voice:_SLEEPER | സ്ലീപ്പർ |
| voice.booking_voice:_STAR | സ്റ്റാർ നക്ഷത്ര |
| voice.booking_voice:_TIMES | morning: രാവിലെ പുലർച്ചെ raavile pularche; afternoon: ഉച്ചയ്ക്ക് ഉച്ച ഉച്ചക്ക് ucha uchakku; evening: വൈകുന്നേരം വൈകിട്ട് സന്ധ്യ vaikunneram vaikittu; night: രാത്രി നൈറ്റ് raathri |
| voice.booking_voice:_WHO | യാത്രക്കാരൻ യാത്രക്കാർ യാത്രക്കാരുടെ പാസഞ്ചർ yaathrakkar |
| voice.booking_voice:_YATRI_LIKE | യാത്രക്കാരൻ യാത്രക്കാർ യാത്രക്കാരുടെ പാസഞ്ചർ yaathrakkar |
| voice.booking_voice:_YES_EXTRA | അതെ അതേ ആ ആം ആണ് ശരി ശരിയാണ് ശരിയാ ഓക്കെ ഓകെ ഉവ്വ് ഉണ്ട് തീർച്ചയായും ഉറപ്പായും കൺഫേം കാണിക്കൂ കാണിക്ക് athe sheri shari shariyaanu uvvu theerchayayum urappayum kaanikku |
| voice.confirm_words:_FILLER | ഇത് ഈ അത് ആ തന്നെ നിങ്ങൾ ഇപ്പോൾ പിന്നെ പ്ലീസ് ദയവായി വിവരം ഒരു എല്ലാം ithu athu ippol pinne ട്രിപ്പ് യാത്ര പ്ലാൻ ഇറ്റിനററി yathra നന്ദി താങ്ക്സ് സൂപ്പർ അടിപൊളി nandi |
| voice.confirm_words:_NEGATIVE | ഇല്ല അല്ല വേണ്ട വേണ്ടാ അരുത് നോ തെറ്റ് തെറ്റാണ് റദ്ദാക്കൂ ക്യാൻസൽ നിർത്തൂ മതി illa alla venda vendaa aruthu thettu nirthu mathi മാറ്റൂ മാറ്റണം മാറ്റം maattu maattanam വേറെ നിൽക്കൂ കാത്തിരിക്കൂ nilkku vere |
| voice.confirm_words:_POSITIVE | അതെ അതേ ആ ആം ആണ് ശരി ശരിയാണ് ശരിയാ ഓക്കെ ഓകെ ഉവ്വ് ഉണ്ട് തീർച്ചയായും ഉറപ്പായും കൺഫേം കാണിക്കൂ കാണിക്ക് athe sheri shari shariyaanu uvvu theerchayayum urappayum kaanikku ചെയ്യൂ ചെയ്തോളൂ ആക്കൂ ഉണ്ടാക്കൂ തുടങ്ങൂ പോകാം cheyyu undakku |
| voice.confirm_words:_POSITIVE_PHRASES | (ചെയ്തോളൂ) (തുടങ്ങാം) (പോകാം) (ശരി ചെയ്യൂ) (cheytholu) (pokaam) |
| voice.draft:NOT_A_CITY_WORDS | ഞാൻ എന്റെ എനിക്ക് ഇപ്പോൾ സ്ഥലം അറിയില്ല അത് ഇത് സിറ്റി പോകുന്നു പറയാം കുറച്ച് വിടൂ ഇല്ല ശരി njan ente enikku ippol ariyilla vidu ഇല്ല അല്ല വേണ്ട വേണ്ടാ അരുത് നോ തെറ്റ് തെറ്റാണ് റദ്ദാക്കൂ ക്യാൻസൽ നിർത്തൂ മതി illa alla venda vendaa aruthu thettu nirthu mathi അറിയില്ല അറീല ariyilla areela |
| voice.tools.lookups:DAY_WORDS | ഇന്ന്=0 ഇന്നത്തെ=0 innu=0 നാളെ=1 നാളത്തെ=1 naale=1 naalathe=1 മറ്റന്നാൾ=2 mattannaal=2 |
| trip_purpose:_LABELS_BN | hackathon: ഹാക്കത്തോൺ; conference: കോൺഫറൻസ്; wedding: കല്യാണം വിവാഹം; workshop: വർക്ക്ഷോപ്പ്; interview: ഇന്റർവ്യൂ; exam: പരീക്ഷ എക്സാം; event: ഇവന്റ്; work: ജോലി ജോലിക്ക്; office: ഓഫീസ്; meeting: മീറ്റിംഗ്; client: ക്ലയന്റ്; business: ബിസിനസ്; seminar: സെമിനാർ |
| trip_purpose:_SKIP_PHRASES_BN | അറിയില്ല ഒന്നുമില്ല വിടൂ പിന്നെ സ്കിപ്പ് വേണ്ട |
| trip_purpose:_TYPE_WORDS_BN | event: ഹാക്കത്തോൺ ഇവന്റ് പരിപാടി കോൺഫറൻസ് സെമിനാർ കല്യാണം വിവാഹം വർക്ക്ഷോപ്പ് ഇന്റർവ്യൂ പരീക്ഷ എക്സാം; business: ജോലി ജോലിക്ക് ബിസിനസ് മീറ്റിംഗ് ഓഫീസ് ക്ലയന്റ്; pilgrimage: അമ്പലം ക്ഷേത്രം ക്ഷേത്രത്തിൽ ദർശനം തീർത്ഥാടനം പള്ളി; leisure: കറങ്ങാൻ വിനോദം അവധി ടൂർ ഹോളിഡേ |
