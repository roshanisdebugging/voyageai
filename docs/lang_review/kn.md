# Kannada (kn) strings for review

From `backend/voice/lang_packs/kn.py`. **Not reviewed by a native speaker.** Voice: `chetan_kn_conversation`.
Please check: is it the way people speak (not bookish), is it short, and do the word lists have the words you
would say? The Roman column is a letter-by-letter reading aid. `{x}` is filled in while the app runs.

## Fixed replies

| key | English meaning | Kannada | Roman (approx.) |
|---|---|---|---|
| booking_flow:ALREADY | Your request {no} is already saved. | ನಿಮ್ಮ ರಿಕ್ವೆಸ್ಟ್ {no} ಈಗಾಗಲೇ ಸೇವ್ ಆಗಿದೆ. | nimma rikvest {no} eegaagale sev aagide. |
| booking_flow:CANCELLED | Okay. | ಸರಿ. | sari. |
| booking_flow:DONE | This is a test for now. Nothing was sent. | ಇದು ಸದ್ಯಕ್ಕೆ ಟೆಸ್ಟ್ ಅಷ್ಟೇ. ಏನೂ ಕಳಿಸಿಲ್ಲ. | idu sadyakke test ashte. enoo kalisilla. |
| booking_flow:SAVED | Your request is saved: {no}. This is a test for now; it was not sent to the partner. | ನಿಮ್ಮ ರಿಕ್ವೆಸ್ಟ್ ಸೇವ್ ಆಯ್ತು: {no}. ಇದು ಸದ್ಯಕ್ಕೆ ಟೆಸ್ಟ್, ಪಾರ್ಟ್ನರ್‌ಗೆ ಕಳಿಸಿಲ್ಲ. | nimma rikvest sev aaytu: {no}. idu sadyakke test, paartnar‌ge kalisilla. |
| booking_flow:SENDING | Your request is saved: {no}. We are sending it to the partner. | ನಿಮ್ಮ ರಿಕ್ವೆಸ್ಟ್ ಸೇವ್ ಆಯ್ತು: {no}. ಪಾರ್ಟ್ನರ್‌ಗೆ ಕಳಿಸ್ತಾ ಇದೀವಿ. | nimma rikvest sev aaytu: {no}. paartnar‌ge kalistaa ideevi. |
| booking_flow:SEND_FAILED | Your request is saved ({no}), but sending it to the partner failed. We will try again. | ನಿಮ್ಮ ರಿಕ್ವೆಸ್ಟ್ ಸೇವ್ ಆಯ್ತು ({no}), ಆದರೆ ಪಾರ್ಟ್ನರ್‌ಗೆ ಕಳಿಸಕ್ಕೆ ಆಗಲಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸ್ತೀವಿ. | nimma rikvest sev aaytu ({no}), aadare paartnar‌ge kalisakke aagalilla. matte prayatnisteevi. |
| booking_flow:SENT | Your request is saved: {no}. It has been sent to the partner; they will contact you within {hours} hours. | ನಿಮ್ಮ ರಿಕ್ವೆಸ್ಟ್ ಸೇವ್ ಆಯ್ತು: {no}. ಪಾರ್ಟ್ನರ್‌ಗೆ ಕಳಿಸಿದೀವಿ, {hours} ಗಂಟೆ ಒಳಗೆ ಅವರು ಕಾಲ್ ಮಾಡ್ತಾರೆ. | nimma rikvest sev aaytu: {no}. paartnar‌ge kalisideevi, {hours} gamte olage avaru kaal maadtaare. |
| voice.agent:DECLINE_REPLY | I can only help with your trip. | ನಿಮ್ಮ ಟ್ರಿಪ್ ವಿಷಯದಲ್ಲಿ ಮಾತ್ರ ನಾನು ಸಹಾಯ ಮಾಡಬಹುದು. | nimma trip vishayadalli maatra naanu sahaaya maadabahudu. |
| tour_guide_service:VOICE_NOTE | Details may vary. | ವಿವರಗಳು ಬದಲಾಗಬಹುದು. | vivaragalu badalaagabahudu. |
| tour_guide_service:VOICE_NO_FACTS | I couldn't find reliable info right now. | ಈಗ ನಂಬಬಹುದಾದ ಮಾಹಿತಿ ಸಿಗಲಿಲ್ಲ. | eega nambabahudaada maahiti sigalilla. |
| voice.agent:ACK_REPLY | Okay. | ಸರಿ. | sari. |
| voice.agent:ANSWER_FAILED | I couldn't get an answer right now, please ask again in a moment. | ಈಗ ಉತ್ತರ ಸಿಗಲಿಲ್ಲ, ಸ್ವಲ್ಪ ಬಿಟ್ಟು ಕೇಳಿ. | eega uttara sigalilla, svalpa bittu keli. |
| voice.agent:CANCELLED_REPLY | Okay, no trip was created. Nothing was saved. | ಸರಿ, ಟ್ರಿಪ್ ಮಾಡಲ್ಲ. ಏನೂ ಸೇವ್ ಆಗಿಲ್ಲ. | sari, trip maadalla. enoo sev aagilla. |
| voice.agent:CONFIRMED_REPLY | Creating your trip. | ನಿಮ್ಮ ಟ್ರಿಪ್ ರೆಡಿ ಮಾಡ್ತಾ ಇದೀನಿ. | nimma trip redi maadtaa ideeni. |
| voice.agent:DATE_AGAIN | Okay, from which date to which date? | ಸರಿ, ಯಾವ ತಾರೀಖಿನಿಂದ ಯಾವ ತಾರೀಖಿನವರೆಗೆ? | sari, yaava taareekhinimda yaava taareekhinavarege? |
| voice.agent:DAYS_LENGTH | , {n} days | , {n} ದಿನ | , {n} dina |
| voice.agent:DELETE_REPLY | To delete a trip, please tap the delete button yourself, carefully. | ಟ್ರಿಪ್ ಡಿಲೀಟ್ ಮಾಡಕ್ಕೆ, ನೋಡಿ ಡಿಲೀಟ್ ಬಟನ್ ನೀವೇ ಒತ್ತಿ. | trip dileet maadakke, nodi dileet batan neeve otti. |
| voice.agent:EDIT_UNSUPPORTED_REPLY | I can't change an existing trip by voice yet. You can edit it on the trip screen with Swap or Optimize Day, add a place from the map with Add to Itinerary, or I can plan a new trip. | ಇರೋ ಟ್ರಿಪ್‌ನ ವಾಯ್ಸ್‌ನಲ್ಲಿ ಬದಲಿಸಕ್ಕೆ ಇನ್ನೂ ಆಗಲ್ಲ. ಟ್ರಿಪ್ ಸ್ಕ್ರೀನ್‌ನಲ್ಲಿ ಸ್ವಾಪ್ ಅಥವಾ ಆಪ್ಟಿಮೈಸ್ ಡೇ ಬಳಸಬಹುದು, ಮ್ಯಾಪ್‌ನಿಂದ ಜಾಗ ಸೇರಿಸಬಹುದು, ಇಲ್ಲಾಂದ್ರೆ ಹೊಸ ಟ್ರಿಪ್ ಪ್ಲಾನ್ ಮಾಡ್ತೀನಿ. | iro trip‌na vaays‌nalli badalisakke innoo aagalla. trip skreen‌nalli svaap athavaa aaptimais de balasabahudu, myaap‌nimda jaaga serisabahudu, illaamdre hosa trip plaan maadteeni. |
| voice.agent:FALLBACK_BY_LANG | Sorry, I didn't get that. Please say it again. | ಸಾರಿ, ಅರ್ಥ ಆಗಲಿಲ್ಲ. ಮತ್ತೆ ಹೇಳಿ. | saari, artha aagalilla. matte heli. |
| voice.agent:NOTHING_CHANGED | Okay, nothing changed. | ಸರಿ, ಏನೂ ಬದಲಿಸಿಲ್ಲ. | sari, enoo badalisilla. |
| voice.agent:NOTHING_TO_CONFIRM | There's nothing to confirm right now. | ಈಗ ಕನ್ಫರ್ಮ್ ಮಾಡಕ್ಕೆ ಏನೂ ಇಲ್ಲ. | eega kanpharm maadakke enoo illa. |
| voice.agent:ORIGIN_SKIPPED | Okay, without a starting city. | ಸರಿ, ಹೊರಡೋ ಊರು ಇಲ್ಲದೇ ಮಾಡ್ತೀನಿ. | sari, horado ooru illade maadteeni. |
| voice.agent:PLAN_ACCEPTED | Okay, we'll start from the checked plan. | ಸರಿ, ಚೆಕ್ ಮಾಡಿದ ಪ್ಲಾನ್‌ನಿಂದ ಶುರು ಮಾಡೋಣ. | sari, chek maadida plaan‌nimda shuru maadona. |
| voice.agent:PLAN_OFFER | There's a checked plan for {name}. Shall we start with it? | {name}ಗೆ ಚೆಕ್ ಮಾಡಿದ ಒಂದು ಪ್ಲಾನ್ ಇದೆ. ಅದರಿಂದ ಶುರು ಮಾಡಲಾ? | {name}ge chek maadida omdu plaan ide. adarimda shuru maadalaa? |
| voice.agent:READY_REPLY | All details are on the review page. Check them and tap Proceed, or say yes. | ಎಲ್ಲಾ ವಿವರ ರಿವ್ಯೂ ಪೇಜ್‌ನಲ್ಲಿದೆ. ನೋಡಿ ಪ್ರೊಸೀಡ್ ಒತ್ತಿ, ಇಲ್ಲಾ ಹೌದು ಅನ್ನಿ. | ellaa vivara rivyoo pej‌nallide. nodi proseed otti, illaa haudu anni. |
| voice.agent:REPLACED_NOTE | I dropped the previous trip draft. | ಹಳೇ ಟ್ರಿಪ್ ಡ್ರಾಫ್ಟ್ ತೆಗೆದೆ. | hale trip draapht tegede. |
| voice.agent:TRY_LATER_REPLY | I can't answer right now, please try again in a little while. | ಈಗ ಹೇಳಕ್ಕೆ ಆಗ್ತಿಲ್ಲ, ಸ್ವಲ್ಪ ಬಿಟ್ಟು ಪ್ರಯತ್ನಿಸಿ. | eega helakke aagtilla, svalpa bittu prayatnisi. |
| voice.agent:UNCLEAR_REPLY | Samajh nahi aaya, phir se boliye. | ಅರ್ಥ ಆಗಲಿಲ್ಲ, ಮತ್ತೆ ಹೇಳಿ. | artha aagalilla, matte heli. |
| voice.booking_voice:AGE_GUESS | Is the age {age}? Is that right? | ವಯಸ್ಸು {age} ಆ? | vayassu {age} aa? |
| voice.booking_voice:AIRLINE_ASK | {name} airline? Is that right? | {name} ಏರ್‌ಲೈನಾ? | {name} er‌lainaa? |
| voice.booking_voice:DECIDE_OFFER | Shall I take it as 'you decide'? | 'ನೀವೇ ಡಿಸೈಡ್ ಮಾಡಿ' ಅಂತ ತಗೊಳ್ಳಲಾ? | 'neeve disaid maadi' amta tagollalaa? |
| voice.booking_voice:NAME_UNCLEAR | I didn't get the name. Please say it again, or type it on the screen. | ಹೆಸರು ಅರ್ಥ ಆಗಲಿಲ್ಲ. ಮತ್ತೆ ಹೇಳಿ, ಇಲ್ಲಾ ಸ್ಕ್ರೀನ್‌ನಲ್ಲಿ ಟೈಪ್ ಮಾಡಿ. | hesaru artha aagalilla. matte heli, illaa skreen‌nalli taip maadi. |
| voice.booking_voice:NO_TRIP | Please open a trip first. | ಮೊದಲು ಒಂದು ಟ್ರಿಪ್ ತೆರೆಯಿರಿ. | modalu omdu trip tereyiri. |
| voice.booking_voice:RESUMED | Continuing the booking: | ಬುಕಿಂಗ್ ಮುಂದುವರಿಸ್ತೀನಿ: | bukimg mumduvaristeeni: |
| voice.booking_voice:SAY_NAME | Please say the correct name. | ಸರಿಯಾದ ಹೆಸರು ಹೇಳಿ. | sariyaada hesaru heli. |
| voice.booking_voice:SCREEN_HINT | You can also tap a button on the screen. | ಸ್ಕ್ರೀನ್ ಮೇಲಿನ ಬಟನ್ ಕೂಡ ಒತ್ತಬಹುದು. | skreen melina batan kooda ottabahudu. |
| voice.booking_voice:TYPE_HINT | You can also type it on the screen. | ಸ್ಕ್ರೀನ್‌ನಲ್ಲಿ ಟೈಪ್ ಕೂಡ ಮಾಡಬಹುದು. | skreen‌nalli taip kooda maadabahudu. |
| voice.booking_voice:TYPE_ONLY | Please type it on the screen. | ಸ್ಕ್ರೀನ್‌ನಲ್ಲಿ ಟೈಪ್ ಮಾಡಿ. | skreen‌nalli taip maadi. |
| voice.booking_voice:UNCLEAR | I didn't get that. | ಅರ್ಥ ಆಗಲಿಲ್ಲ. | artha aagalilla. |
| voice.draft:AREA_GIVE_UP | I couldn't find {name} either, so we'll go on without an area. | {name} ಕೂಡ ಸಿಗಲಿಲ್ಲ, ಹಾಗಾಗಿ ಏರಿಯಾ ಇಲ್ಲದೇ ಮಾಡ್ತೀನಿ. | {name} kooda sigalilla, haagaagi eriyaa illade maadteeni. |
| voice.draft:AREA_RETRY | I couldn't find {name} near {city}. Say the area again, or say skip? | {city} ಹತ್ತಿರ {name} ಸಿಗಲಿಲ್ಲ. ಏರಿಯಾ ಮತ್ತೆ ಹೇಳಿ, ಇಲ್ಲಾ ಸ್ಕಿಪ್ ಅನ್ನಿ? | {city} hattira {name} sigalilla. eriyaa matte heli, illaa skip anni? |
| voice.draft:NEAR_AREA | , near {area} | , {area} ಹತ್ತಿರ | , {area} hattira |
| voice.draft:ORIGIN_CHECK | Starting from {name}? Is that right? | {name}ನಿಂದ ಹೊರಡ್ತಿದೀರಾ? | {name}nimda horadtideeraa? |
| voice.draft:ORIGIN_GIVE_UP | I couldn't find {name} either, so we'll go on without a starting city. | {name} ಕೂಡ ಸಿಗಲಿಲ್ಲ, ಹಾಗಾಗಿ ಹೊರಡೋ ಊರು ಇಲ್ಲದೇ ಮಾಡ್ತೀನಿ. | {name} kooda sigalilla, haagaagi horado ooru illade maadteeni. |
| voice.draft:ORIGIN_RETRY | I couldn't find {name}. Say it again, or say skip? | {name} ಸಿಗಲಿಲ್ಲ. ಮತ್ತೆ ಹೇಳಿ, ಇಲ್ಲಾ ಸ್ಕಿಪ್ ಅನ್ನಿ? | {name} sigalilla. matte heli, illaa skip anni? |
| voice.draft:ORIGIN_SAME | Starting from {name} and going to {name}? Is that right? | {name}ನಿಂದ {name}ಗೇ ಹೋಗ್ತಿದೀರಾ? | {name}nimda {name}ge hogtideeraa? |
| voice.draft:OWN_PURPOSE | for your {text} | ನಿಮ್ಮ {text}ಗಾಗಿ | nimma {text}gaagi |
| voice.draft:READBACK | {start} to {end}, {nights}{why}. Is that right? | {start} ರಿಂದ {end} ವರೆಗೆ, {nights}{why}. ಸರಿನಾ? | {start} rimda {end} varege, {nights}{why}. sarinaa? |
| voice.draft:READBACK_FROM | {frm} to {to}, {start} to {end}, {nights}, {who}{why}. Is that right? | {frm}ನಿಂದ {to}ಗೆ, {start} ರಿಂದ {end} ವರೆಗೆ, {nights}, {who}{why}. ಸರಿನಾ? | {frm}nimda {to}ge, {start} rimda {end} varege, {nights}, {who}{why}. sarinaa? |
| voice.draft:SUMMARY | {dest}{origin}, {start} to {end}, {who}, budget ₹{budget:,}. Confirm saves what's on the review page. A trip can't be undone by voice. | {dest}{origin}, {start} ರಿಂದ {end} ವರೆಗೆ, {who}, ಬಜೆಟ್ ₹{budget:,}. ಕನ್ಫರ್ಮ್ ಮಾಡಿದ್ರೆ ರಿವ್ಯೂ ಪೇಜ್‌ನ ವಿವರ ಸೇವ್ ಆಗುತ್ತೆ. ವಾಯ್ಸ್‌ನಲ್ಲಿ ಟ್ರಿಪ್ ವಾಪಸ್ ತಗೊಳ್ಳಕ್ಕೆ ಆಗಲ್ಲ. | {dest}{origin}, {start} rimda {end} varege, {who}, bajet ₹{budget:,}. kanpharm maadidre rivyoo pej‌na vivara sev aagutte. vaays‌nalli trip vaapas tagollakke aagalla. |
| voice.pages:NO_TRIP_REPLY | No trip is open, opening your trips. | ಯಾವ ಟ್ರಿಪ್ ತೆರೆದಿಲ್ಲ, ನಿಮ್ಮ ಟ್ರಿಪ್‌ಗಳನ್ನ ತೆರೀತೀನಿ. | yaava trip teredilla, nimma trip‌galanna tereeteeni. |
| voice.pages:WHICH_PAGE_REPLY | Which page should I open? | ಯಾವ ಪೇಜ್ ತೆರೀಬೇಕು? | yaava pej tereebeku? |
| voice.pipeline:EMPTY_BY_LANG | I didn't hear anything. Please say it again. | ಏನೂ ಕೇಳಿಸಲಿಲ್ಲ. ಮತ್ತೆ ಹೇಳಿ. | enoo kelisalilla. matte heli. |
| voice.tools.actions:ASK_WHICH | Which one: {names}? | ಯಾವುದು: {names}? | yaavudu: {names}? |
| voice.tools.actions:DAY_TAG | {title} (day {n}) | {title} ({n}ನೇ ದಿನ) | {title} ({n}ne dina) |
| voice.tools.lookups:DAY_ON | On {day} {mon} | {day} {mon}ರಂದು | {day} {mon}ramdu |
| voice.tools.lookups:MAPS_UNAVAILABLE | Map search isn't available right now. | ಮ್ಯಾಪ್ ಸರ್ಚ್ ಈಗ ಸಿಗ್ತಿಲ್ಲ. | myaap sarch eega sigtilla. |
| voice.tools.lookups:NEARBY_FOUND | {Plural} {where}: {names}. Showing them on the map. | {where} ಈ {Plural} ಸಿಕ್ಕಿವೆ: {names}. ಮ್ಯಾಪ್‌ನಲ್ಲಿ ತೋರಿಸ್ತೀನಿ. | {where} ee {Plural} sikkive: {names}. myaap‌nalli toristeeni. |
| voice.tools.lookups:NEARBY_NONE | I couldn't find {plural} {where}. | {where} {plural} ಯಾವುದೂ ಸಿಗಲಿಲ್ಲ. | {where} {plural} yaavudoo sigalilla. |
| voice.tools.lookups:NO_LOCATION | I couldn't get your location. Please turn location on. | ನಿಮ್ಮ ಲೊಕೇಶನ್ ಸಿಗಲಿಲ್ಲ. ಲೊಕೇಶನ್ ಆನ್ ಮಾಡಿ. | nimma lokeshan sigalilla. lokeshan aan maadi. |
| voice.tools.lookups:NO_SUCH_TRIP | I couldn't find a trip like that. | ಅಂಥ ಟ್ರಿಪ್ ಕಾಣಲಿಲ್ಲ. | amtha trip kaanalilla. |
| voice.tools.lookups:RAIN_CHANCE | {p}% chance of rain | ಮಳೆ ಬರೋ ಸಾಧ್ಯತೆ {p}% | male baro saadhyate {p}% |
| voice.tools.lookups:ROUTE_NONE_STRAIGHT | {unavailable} In a straight line it's {straight}. | {unavailable} ನೇರ ದೂರ {straight}. | {unavailable} nera doora {straight}. |
| voice.tools.lookups:ROUTE_UNAVAILABLE | Routes aren't available right now. | ರೂಟ್ ಈಗ ಸಿಗ್ತಿಲ್ಲ. | root eega sigtilla. |
| voice.tools.lookups:TEMP_HIGH | high {t}°C | ಗರಿಷ್ಠ ತಾಪಮಾನ {t}°C | garishtha taapamaana {t}°C |
| voice.tools.lookups:TRAVEL_REPLY | {name} is {dist} from your location, {dur} {words}. | {name} ನಿಮ್ಮ ಲೊಕೇಶನ್‌ನಿಂದ {dist}, {words} {dur} ಆಗುತ್ತೆ. | {name} nimma lokeshan‌nimda {dist}, {words} {dur} aagutte. |
| voice.tools.lookups:WEATHER_REPLY | {when} in {name}: {parts}. | {when} {name}ನಲ್ಲಿ {parts}. | {when} {name}nalli {parts}. |
| voice.tools.lookups:WHERE_HERE | around you | ನಿಮ್ಮ ಹತ್ತಿರ | nimma hattira |
| voice.tools.lookups:WHERE_NEAR | near {spoken} | {spoken} ಹತ್ತಿರ | {spoken} hattira |
| voice.tools.lookups:WHICH_MONTH | the {mo} one | {mo} ತಿಂಗಳದ್ದು | {mo} timgaladdu |
| voice.tools.smart:ONE_STOP | one stop | ಒಂದು ಜಾಗ | omdu jaaga |
| booking_flow:ERRORS[services_empty] | Pick at least one: flight, train or hotel. | ಫ್ಲೈಟ್, ಟ್ರೈನ್, ಹೋಟೆಲ್: ಕನಿಷ್ಠ ಒಂದು ಆರಿಸಿ. | phlait, train, hotel: kanishtha omdu aarisi. |
| booking_flow:ERRORS[choice_invalid] | I didn't get that. | ಅರ್ಥ ಆಗಲಿಲ್ಲ. | artha aagalilla. |
| booking_flow:ERRORS[name_invalid] | A name can only have letters, 2 to 60 of them. | ಹೆಸರಲ್ಲಿ ಅಕ್ಷರ ಮಾತ್ರ ಇರಬೇಕು, 2 ರಿಂದ 60. | hesaralli akshara maatra irabeku, 2 rimda 60. |
| booking_flow:ERRORS[name_script] | Please write the name in English or Hindi. | ಹೆಸರನ್ನ ಕನ್ನಡ, ಇಂಗ್ಲಿಷ್ ಅಥವಾ ಹಿಂದಿಯಲ್ಲಿ ಬರೆಯಿರಿ. | hesaranna kannada, imglish athavaa himdiyalli bareyiri. |
| booking_flow:ERRORS[airline_invalid] | Please say the airline's name in letters only. | ಏರ್‌ಲೈನ್ ಹೆಸರನ್ನ ಅಕ್ಷರದಲ್ಲಿ ಮಾತ್ರ ಹೇಳಿ. | er‌lain hesaranna aksharadalli maatra heli. |
| booking_flow:ERRORS[airline_script] | Please write the airline's name in English or Hindi. | ಏರ್‌ಲೈನ್ ಹೆಸರನ್ನ ಕನ್ನಡ, ಇಂಗ್ಲಿಷ್ ಅಥವಾ ಹಿಂದಿಯಲ್ಲಿ ಬರೆಯಿರಿ. | er‌lain hesaranna kannada, imglish athavaa himdiyalli bareyiri. |
| booking_flow:ERRORS[airline_name_needed] | Which airline? | ಯಾವ ಏರ್‌ಲೈನ್? | yaava er‌lain? |
| booking_flow:ERRORS[age_mismatch] | Check and confirm ages that differ from the trip’s adult and child categories. | ಟ್ರಿಪ್‌ನ ದೊಡ್ಡವರು, ಮಕ್ಕಳ ಲೆಕ್ಕಕ್ಕೆ ಹೊಂದದ ವಯಸ್ಸುಗಳನ್ನ ನೋಡಿ ಕನ್ಫರ್ಮ್ ಮಾಡಿ. | trip‌na doddavaru, makkala lekkakke homdada vayassugalanna nodi kanpharm maadi. |
| booking_flow:ERRORS[age_invalid] | Please give an age as a whole number from 0 to 110. | ವಯಸ್ಸನ್ನ 0 ರಿಂದ 110 ಒಳಗೆ ಪೂರ್ಣ ಸಂಖ್ಯೆಯಲ್ಲಿ ಹೇಳಿ. | vayassanna 0 rimda 110 olage poorna samkhyeyalli heli. |
| booking_flow:ERRORS[rooms_invalid] | Rooms can be 1 to 9. | ರೂಮ್ 1 ರಿಂದ 9 ಇರಬಹುದು. | room 1 rimda 9 irabahudu. |
| booking_flow:ERRORS[phone_invalid] | That number doesn't look right. Please give a 10-digit mobile number starting with 6, 7, 8 or 9. | ಆ ನಂಬರ್ ಸರಿಯಿಲ್ಲ. 6, 7, 8 ಅಥವಾ 9 ರಿಂದ ಶುರುವಾಗೋ 10 ಅಂಕಿಯ ಮೊಬೈಲ್ ನಂಬರ್ ಹೇಳಿ. | aa nambar sariyilla. 6, 7, 8 athavaa 9 rimda shuruvaago 10 amkiya mobail nambar heli. |
| booking_flow:ERRORS[decide_not_allowed] | I need this one from you. | ಇದನ್ನ ನೀವೇ ಹೇಳಬೇಕು. | idanna neeve helabeku. |
| booking_flow:ERRORS[stale] | This question has changed. | ಈ ಪ್ರಶ್ನೆ ಬದಲಾಗಿದೆ. | ee prashne badalaagide. |
| booking_flow:ERRORS[trip_past] | This trip is already over. | ಈ ಟ್ರಿಪ್ ಮುಗಿದಿದೆ. | ee trip mugidide. |
| booking_flow:ERRORS[save_failed] | The request couldn't be saved. Please try again in a little while. | ರಿಕ್ವೆಸ್ಟ್ ಸೇವ್ ಆಗಲಿಲ್ಲ. ಸ್ವಲ್ಪ ಬಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. | rikvest sev aagalilla. svalpa bittu matte prayatnisi. |
| booking_flow:ERRORS[no_travellers] | This trip has no travellers. | ಈ ಟ್ರಿಪ್‌ನಲ್ಲಿ ಪ್ರಯಾಣಿಕರು ಯಾರೂ ಇಲ್ಲ. | ee trip‌nalli prayaanikaru yaaroo illa. |
| booking_flow:PROMPTS[services] | Flight, train or hotel? Pick one or more. | ಫ್ಲೈಟ್, ಟ್ರೈನ್, ಹೋಟೆಲ್: ಯಾವುದು ಬೇಕು? ಒಂದು ಅಥವಾ ಜಾಸ್ತಿ ಹೇಳಿ. | phlait, train, hotel: yaavudu beku? omdu athavaa jaasti heli. |
| booking_flow:PROMPTS[flight_time] | What time for the flight? Morning, afternoon, evening or night? | ಫ್ಲೈಟ್ ಯಾವ ಟೈಮ್‌ಗೆ? ಬೆಳಿಗ್ಗೆ, ಮಧ್ಯಾಹ್ನ, ಸಾಯಂಕಾಲ, ರಾತ್ರಿ? | phlait yaava taim‌ge? beligge, madhyaahna, saayamkaala, raatri? |
| booking_flow:PROMPTS[flight_airline] | Any particular airline, or the cheapest? | ಯಾವುದಾದರೂ ನಿರ್ದಿಷ್ಟ ಏರ್‌ಲೈನ್ ಬೇಕಾ, ಇಲ್ಲಾ ಕಡಿಮೆ ಬೆಲೆದು ಸಾಕಾ? | yaavudaadaroo nirdishta er‌lain bekaa, illaa kadime beledu saakaa? |
| booking_flow:PROMPTS[train_class] | Which train class? Sleeper, 3AC, 2AC or 1AC? | ಟ್ರೈನ್‌ನಲ್ಲಿ ಯಾವ ಕ್ಲಾಸ್? ಸ್ಲೀಪರ್, 3AC, 2AC, ಇಲ್ಲಾ 1AC? | train‌nalli yaava klaas? sleepar, 3AC, 2AC, illaa 1AC? |
| booking_flow:PROMPTS[train_time] | What time for the train? Morning, afternoon, evening or night? | ಟ್ರೈನ್ ಯಾವ ಟೈಮ್‌ಗೆ? ಬೆಳಿಗ್ಗೆ, ಮಧ್ಯಾಹ್ನ, ಸಾಯಂಕಾಲ, ರಾತ್ರಿ? | train yaava taim‌ge? beligge, madhyaahna, saayamkaala, raatri? |
| booking_flow:PROMPTS[train_tatkal] | Is Tatkal okay? | ತತ್ಕಾಲ್ ಓಕೆನಾ? | tatkaal okenaa? |
| booking_flow:PROMPTS[hotel_type] | What kind of hotel? Budget, 3-star or 4-star and above? | ಯಾವ ತರ ಹೋಟೆಲ್? ಬಜೆಟ್, 3-ಸ್ಟಾರ್, ಇಲ್ಲಾ 4-ಸ್ಟಾರ್ ಮತ್ತು ಮೇಲೆ? | yaava tara hotel? bajet, 3-staar, illaa 4-staar mattu mele? |
| booking_flow:PROMPTS[hotel_rooms] | How many rooms? 1 to 9. | ಎಷ್ಟು ರೂಮ್? 1 ರಿಂದ 9. | eshtu room? 1 rimda 9. |
| booking_flow:PROMPTS[name_adult] | Traveller {n}'s name? | {n}ನೇ ಪ್ರಯಾಣಿಕರ ಹೆಸರೇನು? | {n}ne prayaanikara hesarenu? |
| booking_flow:PROMPTS[name_child] | Child {n}'s name? | {n}ನೇ ಮಗುವಿನ ಹೆಸರೇನು? | {n}ne maguvina hesarenu? |
| booking_flow:PROMPTS[travellers_intro] | Now the travellers' names and ages. | ಈಗ ಪ್ರಯಾಣಿಕರ ಹೆಸರು, ವಯಸ್ಸು ಹೇಳಿ. | eega prayaanikara hesaru, vayassu heli. |
| booking_flow:PROMPTS[age] | How old is {name}? | {name} ವಯಸ್ಸು ಎಷ್ಟು? | {name} vayassu eshtu? |
| booking_flow:PROMPTS[age_child_check] | {name} is {age}? This is a child's place. Is that right? | {name} ವಯಸ್ಸು {age} ಆ? ಇದು ಮಗುವಿನ ಸೀಟು. ಸರಿನಾ? | {name} vayassu {age} aa? idu maguvina seetu. sarinaa? |
| booking_flow:PROMPTS[age_adult_check] | {name} is {age}? This is an adult's place. Is that right? | {name} ವಯಸ್ಸು {age} ಆ? ಇದು ದೊಡ್ಡವರ ಸೀಟು. ಸರಿನಾ? | {name} vayassu {age} aa? idu doddavara seetu. sarinaa? |
| booking_flow:PROMPTS[phone] | Please give one mobile number, 10 digits. | 10 ಅಂಕಿಯ ಮೊಬೈಲ್ ನಂಬರ್ ಹೇಳಿ. | 10 amkiya mobail nambar heli. |
| booking_flow:PROMPTS[phone_ok] | Number: {digits}. Is that right? | ನಂಬರ್: {digits}. ಸರಿನಾ? | nambar: {digits}. sarinaa? |
| booking_flow:PROMPTS[review] | Is that right? | ಸರಿನಾ? | sarinaa? |
| booking_flow:PROMPTS[review_screen] | Please check the details. | ವಿವರಗಳನ್ನ ನೋಡಿ. | vivaragalanna nodi. |
| booking_flow:PROMPTS[change] | What should I change? Flight, train, hotel, travellers or phone? | ಏನು ಬದಲಿಸಬೇಕು? ಫ್ಲೈಟ್, ಟ್ರೈನ್, ಹೋಟೆಲ್, ಪ್ರಯಾಣಿಕರು, ಇಲ್ಲಾ ಫೋನ್? | enu badalisabeku? phlait, train, hotel, prayaanikaru, illaa phon? |
| booking_flow:_SPOKEN[morning] | morning | ಬೆಳಿಗ್ಗೆ | beligge |
| booking_flow:_SPOKEN[afternoon] | afternoon | ಮಧ್ಯಾಹ್ನ | madhyaahna |
| booking_flow:_SPOKEN[evening] | evening | ಸಾಯಂಕಾಲ | saayamkaala |
| booking_flow:_SPOKEN[night] | night | ರಾತ್ರಿ | raatri |
| booking_flow:_SPOKEN[any] | any | ಯಾವುದಾದರೂ | yaavudaadaroo |
| booking_flow:_SPOKEN[SL] | sleeper | ಸ್ಲೀಪರ್ | sleepar |
| booking_flow:_SPOKEN[3A] | 3AC | 3AC | 3AC |
| booking_flow:_SPOKEN[2A] | 2AC | 2AC | 2AC |
| booking_flow:_SPOKEN[1A] | 1AC | 1AC | 1AC |
| booking_flow:_SPOKEN[budget] | budget | ಬಜೆಟ್ | bajet |
| booking_flow:_SPOKEN[3star] | 3-star | 3-ಸ್ಟಾರ್ | 3-staar |
| booking_flow:_SPOKEN[4plus] | 4-star or above | 4-ಸ್ಟಾರ್ ಅಥವಾ ಮೇಲೆ | 4-staar athavaa mele |
| booking_flow:_SPOKEN[cheapest] | cheapest | ಕಡಿಮೆ ಬೆಲೆದು | kadime beledu |
| booking_flow:_SPOKEN[tatkal_yes] | Tatkal okay | ತತ್ಕಾಲ್ ಓಕೆ | tatkaal oke |
| booking_flow:_SPOKEN[tatkal_no] | no Tatkal | ತತ್ಕಾಲ್ ಬೇಡ | tatkaal beda |
| booking_flow:_SPOKEN[room] | room | ರೂಮ್ | room |
| booking_flow:_SPOKEN[rooms] | rooms | ರೂಮ್ | room |
| booking_flow:_SPOKEN[traveller] | traveller | ಪ್ರಯಾಣಿಕರು | prayaanikaru |
| booking_flow:_SPOKEN[travellers] | travellers | ಪ್ರಯಾಣಿಕರು | prayaanikaru |
| booking_flow:_SPOKEN[consent] | Details go to our booking partner. | ವಿವರಗಳು ನಮ್ಮ ಬುಕಿಂಗ್ ಪಾರ್ಟ್ನರ್‌ಗೆ ಹೋಗುತ್ತೆ. | vivaragalu namma bukimg paartnar‌ge hogutte. |
| voice.draft:PROBLEMS[place_not_found] | I couldn't find {name} in India. Which place? | {name} ಇಂಡಿಯಾದಲ್ಲಿ ಸಿಗಲಿಲ್ಲ. ಯಾವ ಜಾಗ? | {name} imdiyaadalli sigalilla. yaava jaaga? |
| voice.draft:PROBLEMS[date_unclear] | I didn't get the date. | ತಾರೀಖು ಅರ್ಥ ಆಗಲಿಲ್ಲ. | taareekhu artha aagalilla. |
| voice.draft:PROBLEMS[days_range] | A trip can be 1 to 30 days. | ಟ್ರಿಪ್ 1 ರಿಂದ 30 ದಿನ ಇರಬಹುದು. | trip 1 rimda 30 dina irabahudu. |
| voice.draft:PROBLEMS[past_date] | That date has passed. Please say a future date. | ಆ ತಾರೀಖು ಮುಗಿದಿದೆ. ಮುಂದಿನ ತಾರೀಖು ಹೇಳಿ. | aa taareekhu mugidide. mumdina taareekhu heli. |
| voice.draft:PROBLEMS[too_far_ahead] | Trips can start at most a year ahead. | ಟ್ರಿಪ್‌ನ ಗರಿಷ್ಠ ಒಂದು ವರ್ಷ ಮುಂಚೆ ಪ್ಲಾನ್ ಮಾಡಬಹುದು. | trip‌na garishtha omdu varsha mumche plaan maadabahudu. |
| voice.draft:PROBLEMS[end_before_start] | The end date is before the start date. | ಮುಗಿಯೋ ತಾರೀಖು ಶುರು ತಾರೀಖಿಗಿಂತ ಮುಂಚೆ ಇದೆ. | mugiyo taareekhu shuru taareekhigimta mumche ide. |
| voice.draft:PROBLEMS[too_long] | A trip can be at most 30 days. | ಟ್ರಿಪ್ ಗರಿಷ್ಠ 30 ದಿನ. | trip garishtha 30 dina. |
| voice.draft:PROBLEMS[start_first] | Please tell me the start date first. | ಮೊದಲು ಶುರು ತಾರೀಖು ಹೇಳಿ. | modalu shuru taareekhu heli. |
| voice.draft:PROBLEMS[adults_min] | At least one adult must travel. | ಕನಿಷ್ಠ ಒಬ್ಬ ದೊಡ್ಡವರು ಇರಬೇಕು. | kanishtha obba doddavaru irabeku. |
| voice.draft:PROBLEMS[children_unclear] | I didn't get the number of children. | ಮಕ್ಕಳ ಸಂಖ್ಯೆ ಅರ್ಥ ಆಗಲಿಲ್ಲ. | makkala samkhye artha aagalilla. |
| voice.draft:PROBLEMS[too_many] | A trip can have at most {n} travelers. | ಒಂದು ಟ್ರಿಪ್‌ನಲ್ಲಿ ಗರಿಷ್ಠ {n} ಜನ. | omdu trip‌nalli garishtha {n} jana. |
| voice.draft:PROBLEMS[budget_unclear] | I didn't get the budget. | ಬಜೆಟ್ ಅರ್ಥ ಆಗಲಿಲ್ಲ. | bajet artha aagalilla. |
| voice.draft:PROBLEMS[budget_min] | The budget must be at least ₹{n:,}. | ಬಜೆಟ್ ಕನಿಷ್ಠ ₹{n:,} ಇರಬೇಕು. | bajet kanishtha ₹{n:,} irabeku. |
| voice.draft:PURPOSE_WORDS[leisure] | for a holiday | ಸುತ್ತಾಡಕ್ಕೆ | suttaadakke |
| voice.draft:PURPOSE_WORDS[business] | for work | ಕೆಲಸಕ್ಕೆ | kelasakke |
| voice.draft:PURPOSE_WORDS[event] | for an event | ಒಂದು ಕಾರ್ಯಕ್ರಮಕ್ಕೆ | omdu kaaryakramakke |
| voice.draft:PURPOSE_WORDS[pilgrimage] | for a pilgrimage | ತೀರ್ಥಯಾತ್ರೆಗೆ | teerthayaatrege |
| voice.draft:PURPOSE_WORDS[other] | for the reason you gave | ನೀವು ಹೇಳಿದ ಕೆಲಸಕ್ಕೆ | neevu helida kelasakke |
| voice.draft:QUESTIONS[destination] | Where do you want to go? | ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು? | ellige hogabeku? |
| voice.draft:QUESTIONS[start_date] | From which date to which date? | ಯಾವ ತಾರೀಖಿನಿಂದ ಯಾವ ತಾರೀಖಿನವರೆಗೆ? | yaava taareekhinimda yaava taareekhinavarege? |
| voice.draft:QUESTIONS[end_date] | Until which date? | ಯಾವ ತಾರೀಖಿನವರೆಗೆ? | yaava taareekhinavarege? |
| voice.draft:QUESTIONS[adults] | How many adults are going? | ಎಷ್ಟು ಜನ ದೊಡ್ಡವರು? | eshtu jana doddavaru? |
| voice.draft:QUESTIONS[children] | Any children coming along? | ಮಕ್ಕಳು ಯಾರಾದರೂ ಬರ್ತಿದಾರಾ? | makkalu yaaraadaroo bartidaaraa? |
| voice.draft:QUESTIONS[budget_inr] | What's the total budget? | ಒಟ್ಟು ಬಜೆಟ್ ಎಷ್ಟು? | ottu bajet eshtu? |
| voice.draft:QUESTIONS[origin_city] | Where are you starting from? | ಯಾವ ಊರಿಂದ ಹೊರಡ್ತಿದೀರಾ? | yaava oorimda horadtideeraa? |
| voice.draft:QUESTIONS[purpose] | What's the trip for? A holiday, work or business, an event like a hackathon, a pilgrimage, or something else? | ಟ್ರಿಪ್ ಯಾತಕ್ಕೆ? ಸುತ್ತಾಡಕ್ಕೆ, ಕೆಲಸ, ಹ್ಯಾಕಥಾನ್ ತರದ ಕಾರ್ಯಕ್ರಮ, ತೀರ್ಥಯಾತ್ರೆ, ಇಲ್ಲಾ ಬೇರೆ ಏನಾದರೂ? | trip yaatakke? suttaadakke, kelasa, hyaakathaan tarada kaaryakrama, teerthayaatre, illaa bere enaadaroo? |
| voice.draft:QUESTIONS[base_area] | Which area will you mostly be in? For example Electronic City. | ಹೆಚ್ಚು ಹೊತ್ತು ಯಾವ ಏರಿಯಾದಲ್ಲಿ ಇರ್ತೀರಾ? ಉದಾಹರಣೆಗೆ ಎಲೆಕ್ಟ್ರಾನಿಕ್ ಸಿಟಿ. | hechchu hottu yaava eriyaadalli irteeraa? udaaharanege elektraanik siti. |
| voice.pages:CONFIRM[home] | Opened home. | ಹೋಮ್ ತೆರೆದೆ. | hom terede. |
| voice.pages:CONFIRM[my_trips] | Opened your trips. | ನಿಮ್ಮ ಟ್ರಿಪ್‌ಗಳನ್ನ ತೆರೆದೆ. | nimma trip‌galanna terede. |
| voice.pages:CONFIRM[trip] | Opened your trip. | ನಿಮ್ಮ ಟ್ರಿಪ್ ತೆರೆದೆ. | nimma trip terede. |
| voice.pages:CONFIRM[itinerary] | Opened your itinerary. | ಇಟಿನರರಿ ತೆರೆದೆ. | itinarari terede. |
| voice.pages:CONFIRM[itinerary_day] | Opened day {n}. | {n}ನೇ ದಿನ ತೆರೆದೆ. | {n}ne dina terede. |
| voice.pages:CONFIRM[map] | Opened the map. | ಮ್ಯಾಪ್ ತೆರೆದೆ. | myaap terede. |
| voice.pages:CONFIRM[food] | Opened food places. | ಊಟದ ಜಾಗಗಳನ್ನ ತೆರೆದೆ. | ootada jaagagalanna terede. |
| voice.pages:CONFIRM[rides] | Opened rides. | ರೈಡ್ಸ್ ತೆರೆದೆ. | raids terede. |
| voice.pages:CONFIRM[expenses] | Opened your expenses. | ಖರ್ಚುಗಳನ್ನ ತೆರೆದೆ. | kharchugalanna terede. |
| voice.pages:CONFIRM[explore] | Opened explore. | ಎಕ್ಸ್‌ಪ್ಲೋರ್ ತೆರೆದೆ. | eks‌plor terede. |
| voice.pages:CONFIRM[guide] | Opened the tour guide. | ಟೂರ್ ಗೈಡ್ ತೆರೆದೆ. | toor gaid terede. |
| voice.pages:CONFIRM[saved_places] | Opened your saved places. | ಸೇವ್ ಮಾಡಿದ ಜಾಗಗಳನ್ನ ತೆರೆದೆ. | sev maadida jaagagalanna terede. |
| voice.pages:CONFIRM[more] | Opened more options. | ಇನ್ನಷ್ಟು ಆಪ್ಷನ್‌ಗಳನ್ನ ತೆರೆದೆ. | innashtu aapshan‌galanna terede. |
| voice.pages:CONFIRM[plan_trip] | Opened a new trip. | ಹೊಸ ಟ್ರಿಪ್ ತೆರೆದೆ. | hosa trip terede. |
| voice.tools.actions:CATEGORY_WORD[food] | food | ಊಟ | oota |
| voice.tools.actions:CATEGORY_WORD[transport] | transport | ಪ್ರಯಾಣ | prayaana |
| voice.tools.actions:CATEGORY_WORD[stay] | stay | ವಾಸ | vaasa |
| voice.tools.actions:CATEGORY_WORD[shopping] | shopping | ಶಾಪಿಂಗ್ | shaapimg |
| voice.tools.actions:CATEGORY_WORD[tickets] | tickets | ಟಿಕೆಟ್ | tiket |
| voice.tools.actions:CATEGORY_WORD[other] | other | ಇತರೆ | itare |
| voice.tools.actions:T[no_trip] | Which trip? | ಯಾವ ಟ್ರಿಪ್‌ನಲ್ಲಿ? | yaava trip‌nalli? |
| voice.tools.actions:T[trip_changed] | A different trip is open now, so nothing changed. Please say it again. | ಈಗ ಬೇರೆ ಟ್ರಿಪ್ ತೆರೆದಿದೆ, ಹಾಗಾಗಿ ಏನೂ ಬದಲಿಸಿಲ್ಲ. ಮತ್ತೆ ಹೇಳಿ. | eega bere trip teredide, haagaagi enoo badalisilla. matte heli. |
| voice.tools.actions:T[no_itinerary] | This trip's itinerary isn't ready yet. | ಈ ಟ್ರಿಪ್‌ನ ಇಟಿನರರಿ ಇನ್ನೂ ರೆಡಿ ಆಗಿಲ್ಲ. | ee trip‌na itinarari innoo redi aagilla. |
| voice.tools.actions:T[which_activity] | Which activity? I couldn't find that name in the itinerary. | ಯಾವ ಆಕ್ಟಿವಿಟಿ? ಇಟಿನರರಿಯಲ್ಲಿ ಆ ಹೆಸರು ಕಾಣಲಿಲ್ಲ. | yaava aaktiviti? itinarariyalli aa hesaru kaanalilla. |
| voice.tools.actions:T[no_activity_named] | Which activity? | ಯಾವ ಆಕ್ಟಿವಿಟಿ? | yaava aaktiviti? |
| voice.tools.actions:T[no_place] | Which place? Search for it or open it first, then say save. | ಯಾವ ಜಾಗ? ಮೊದಲು ಹುಡುಕಿ ಅಥವಾ ತೆರೆಯಿರಿ, ಆಮೇಲೆ ಸೇವ್ ಅನ್ನಿ. | yaava jaaga? modalu huduki athavaa tereyiri, aamele sev anni. |
| voice.tools.actions:T[not_saved] | That place isn't saved. | ಆ ಜಾಗ ಸೇವ್ ಆಗಿಲ್ಲ. | aa jaaga sev aagilla. |
| voice.tools.actions:T[bad_amount] | How much was it, in rupees? | ಎಷ್ಟು ರೂಪಾಯಿ ಆಯ್ತು? | eshtu roopaayi aaytu? |
| voice.tools.actions:T[regen_ask] | Rebuild the whole itinerary? It will take a little time. | ಇಡೀ ಇಟಿನರರಿಯನ್ನ ಮತ್ತೆ ಮಾಡಲಾ? ಸ್ವಲ್ಪ ಟೈಮ್ ಆಗುತ್ತೆ. | idee itinarariyanna matte maadalaa? svalpa taim aagutte. |
| voice.tools.actions:T[regen_busy] | The itinerary is already being rebuilt, please wait. | ಇಟಿನರರಿ ರೆಡಿ ಆಗ್ತಿದೆ, ಸ್ವಲ್ಪ ಕಾಯಿರಿ. | itinarari redi aagtide, svalpa kaayiri. |
| voice.tools.actions:T[regen_done] | Rebuilding the itinerary. I'll tell you when it's ready. | ಇಟಿನರರಿಯನ್ನ ಮತ್ತೆ ಮಾಡ್ತಿದೀನಿ. ರೆಡಿ ಆದಾಗ ಹೇಳ್ತೀನಿ. | itinarariyanna matte maadtideeni. redi aadaaga helteeni. |
| voice.tools.actions:T[rate_limited] | Too many requests right now, please try again in a bit. | ಈಗ ತುಂಬಾ ರಿಕ್ವೆಸ್ಟ್ ಬರ್ತಿದೆ, ಸ್ವಲ್ಪ ಬಿಟ್ಟು ಪ್ರಯತ್ನಿಸಿ. | eega tumbaa rikvest bartide, svalpa bittu prayatnisi. |
| voice.tools.actions:T[failed] | That didn't work, please try again. | ಅದು ಆಗಲಿಲ್ಲ, ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. | adu aagalilla, matte prayatnisi. |
| voice.tools.actions:T[gone] | That trip isn't available any more; nothing changed. | ಆ ಟ್ರಿಪ್ ಈಗ ಇಲ್ಲ; ಏನೂ ಬದಲಿಸಿಲ್ಲ. | aa trip eega illa; enoo badalisilla. |
| voice.tools.lookups:MODE_WORDS[drive] | by car | ಕಾರಲ್ಲಿ | kaaralli |
| voice.tools.lookups:MODE_WORDS[two_wheeler] | by bike | ಬೈಕಲ್ಲಿ | baikalli |
| voice.tools.lookups:MODE_WORDS[walk] | on foot | ನಡೆದು | nadedu |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_yes] | Yes, rain is likely. | ಹೌದು, ಮಳೆ ಬರಬಹುದು. | haudu, male barabahudu. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_maybe] | Maybe, it could rain. | ಬಹುಶಃ ಮಳೆ ಬರಬಹುದು. | bahushah male barabahudu. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_no] | No, rain is unlikely. | ಇಲ್ಲ, ಮಳೆ ಬರೋ ಸಾಧ್ಯತೆ ಕಡಿಮೆ. | illa, male baro saadhyate kadime. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_fine] | Yes, the weather looks fine. | ಹೌದು, ಹವಾಮಾನ ಚೆನ್ನಾಗಿದೆ. | haudu, havaamaana chennaagide. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_rain] | There's a high chance of rain. | ಮಳೆ ಬರೋ ಸಾಧ್ಯತೆ ಜಾಸ್ತಿ. | male baro saadhyate jaasti. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_hot] | It will be very hot. | ತುಂಬಾ ಸೆಕೆ ಇರುತ್ತೆ. | tumbaa seke irutte. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_cold] | It will be quite cold. | ತುಂಬಾ ಚಳಿ ಇರುತ್ತೆ. | tumbaa chali irutte. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_okay] | The weather is okay. | ಹವಾಮಾನ ಪರವಾಗಿಲ್ಲ. | havaamaana paravaagilla. |
| voice.tools.smart:TEXT[no_trip] | Open a trip first. | ಮೊದಲು ಒಂದು ಟ್ರಿಪ್ ತೆರೆಯಿರಿ. | modalu omdu trip tereyiri. |
| voice.tools.smart:TEXT[no_itinerary] | Your itinerary isn't ready yet. | ಇಟಿನರರಿ ಇನ್ನೂ ರೆಡಿ ಆಗಿಲ್ಲ. | itinarari innoo redi aagilla. |
| voice.tools.smart:TEXT[not_found] | I couldn't find that trip. | ಆ ಟ್ರಿಪ್ ಕಾಣಲಿಲ್ಲ. | aa trip kaanalilla. |
| voice.tools.smart:TEXT[need_day] | Which day? Say the day number, or today or tomorrow. | ಯಾವ ದಿನ? ದಿನದ ನಂಬರ್ ಹೇಳಿ, ಇಲ್ಲಾ ಇವತ್ತು, ನಾಳೆ ಅನ್ನಿ. | yaava dina? dinada nambar heli, illaa ivattu, naale anni. |
| voice.tools.smart:TEXT[outside_trip] | The trip runs from {start} to {end}. Which day? | ಟ್ರಿಪ್ {start} ರಿಂದ {end} ವರೆಗೆ. ಯಾವ ದಿನ? | trip {start} rimda {end} varege. yaava dina? |
| voice.tools.smart:TEXT[past_day] | That day has already passed. | ಆ ದಿನ ಮುಗಿದಿದೆ. | aa dina mugidide. |
| voice.tools.smart:TEXT[too_far] | There's no forecast that far ahead yet. | ಅಷ್ಟು ಮುಂದಿನ ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಇನ್ನೂ ಇಲ್ಲ. | ashtu mumdina havaamaana munsoochane innoo illa. |
| voice.tools.smart:TEXT[forecast_unavailable] | I couldn't get the weather right now. | ಈಗ ಹವಾಮಾನ ಸಿಗ್ತಿಲ್ಲ. | eega havaamaana sigtilla. |
| voice.tools.smart:TEXT[no_bad_weather_day] | {when}, the weather looks fine, so there's no need to change the plan. | {when} ಹವಾಮಾನ ಚೆನ್ನಾಗಿದೆ, ಪ್ಲಾನ್ ಬದಲಿಸೋದು ಬೇಡ. | {when} havaamaana chennaagide, plaan badalisodu beda. |
| voice.tools.smart:TEXT[no_bad_weather_trip] | The weather looks fine for your trip, so there's no need to change the plan. | ನಿಮ್ಮ ಟ್ರಿಪ್‌ಗೆ ಹವಾಮಾನ ಚೆನ್ನಾಗಿದೆ, ಪ್ಲಾನ್ ಬದಲಿಸೋದು ಬೇಡ. | nimma trip‌ge havaamaana chennaagide, plaan badalisodu beda. |
| voice.tools.smart:TEXT[no_indoor_needed] | The weather is bad, but none of your plans need changing. | ಹವಾಮಾನ ಸರಿಯಿಲ್ಲ, ಆದರೆ ಪ್ಲಾನ್‌ನಲ್ಲಿ ಏನೂ ಬದಲಿಸಬೇಕಿಲ್ಲ. | havaamaana sariyilla, aadare plaan‌nalli enoo badalisabekilla. |
| voice.tools.smart:TEXT[rate_limited] | Please try again in a little while. | ಸ್ವಲ್ಪ ಬಿಟ್ಟು ಪ್ರಯತ್ನಿಸಿ. | svalpa bittu prayatnisi. |
| voice.tools.smart:TEXT[failed] | I couldn't change the plan right now, please try again in a bit. | ಈಗ ಪ್ಲಾನ್ ಬದಲಿಸಕ್ಕೆ ಆಗಲಿಲ್ಲ, ಸ್ವಲ್ಪ ಬಿಟ್ಟು ಪ್ರಯತ್ನಿಸಿ. | eega plaan badalisakke aagalilla, svalpa bittu prayatnisi. |
| voice.tools.smart:TEXT[need_budget] | First tell me your budget. How much is it? | ಮೊದಲು ಬಜೆಟ್ ಹೇಳಿ. ಎಷ್ಟು? | modalu bajet heli. eshtu? |
| voice.tools.smart:TEXT[budget_low] | The budget must be at least {min} rupees. How much is it? | ಬಜೆಟ್ ಕನಿಷ್ಠ {min} ರೂಪಾಯಿ ಇರಬೇಕು. ಎಷ್ಟು? | bajet kanishtha {min} roopaayi irabeku. eshtu? |
| voice.tools.smart:TEXT[budget_high] | The budget can be at most {max} rupees. How much is it? | ಬಜೆಟ್ ಗರಿಷ್ಠ {max} ರೂಪಾಯಿ. ಎಷ್ಟು? | bajet garishtha {max} roopaayi. eshtu? |
| voice.tools.smart:TEXT[within_budget] | Your plan is already within budget. | ನಿಮ್ಮ ಪ್ಲಾನ್ ಈಗಾಗಲೇ ಬಜೆಟ್ ಒಳಗಿದೆ. | nimma plaan eegaagale bajet olagide. |
| voice.tools.smart:TEXT[no_savings] | I couldn't find cheaper options. | ಇದಕ್ಕಿಂತ ಕಡಿಮೆ ಬೆಲೆಯ ಆಪ್ಷನ್ ಸಿಗಲಿಲ್ಲ. | idakkimta kadime beleya aapshan sigalilla. |
| voice.tools.smart:TEXT[no_activities] | There are no activities on that day. | ಆ ದಿನ ಯಾವ ಆಕ್ಟಿವಿಟಿಯೂ ಇಲ್ಲ. | aa dina yaava aaktivitiyoo illa. |
| voice.tools.smart:TEXT[stale] | The plan had already changed, so nothing was changed. | ಪ್ಲಾನ್ ಅಷ್ಟರಲ್ಲಿ ಬದಲಾಗಿದೆ, ಹಾಗಾಗಿ ಏನೂ ಬದಲಿಸಿಲ್ಲ. | plaan ashtaralli badalaagide, haagaagi enoo badalisilla. |
| voice.tools.smart:TEXT[weather_q] | {when} the forecast is {cond}. Shall I {what}? | {when} {cond} ಅಂತ ಮುನ್ಸೂಚನೆ. {what}? | {when} {cond} amta munsoochane. {what}? |
| voice.tools.smart:TEXT[budget_q] | To save {saving}, shall I {what}? | {saving} ಉಳಿಸಕ್ಕೆ {what}? | {saving} ulisakke {what}? |
| voice.tools.smart:TEXT[day_q_MINIMIZE_TRAVEL_TIME] | Shall I reorder day {n} to cut travel time? | ಪ್ರಯಾಣ ಸಮಯ ಕಡಿಮೆ ಮಾಡಕ್ಕೆ {n}ನೇ ದಿನ ಮತ್ತೆ ಜೋಡಿಸಲಾ? | prayaana samaya kadime maadakke {n}ne dina matte jodisalaa? |
| voice.tools.smart:TEXT[day_q_RELAXED] | Shall I make day {n} more relaxed? | {n}ನೇ ದಿನನ ಸ್ವಲ್ಪ ಆರಾಮಾಗಿ ಮಾಡಲಾ? | {n}ne dinana svalpa aaraamaagi maadalaa? |
| voice.tools.smart:TEXT[day_q_MORE_SIGHTS] | Shall I reorder day {n} to fit in more sights? | ಜಾಸ್ತಿ ಜಾಗ ನೋಡಕ್ಕೆ {n}ನೇ ದಿನ ಬದಲಿಸಲಾ? | jaasti jaaga nodakke {n}ne dina badalisalaa? |
| voice.tools.smart:TEXT[applied] | Done. {what} | ಆಯ್ತು. {what} | aaytu. {what} |
| voice.tools.smart:TEXT[day_applied] | Day {n} is now: {titles}. | {n}ನೇ ದಿನ ಈಗ: {titles}. | {n}ne dina eega: {titles}. |
| voice.tools.smart:TEXT[cancelled] | Okay, nothing was changed. | ಸರಿ, ಏನೂ ಬದಲಿಸಲ್ಲ. | sari, enoo badalisalla. |
| voice.tools.smart:TEXT[budget_ask_amount] | What should the budget be? | ಬಜೆಟ್ ಎಷ್ಟು ಇಡಬೇಕು? | bajet eshtu idabeku? |
| voice.tools.smart:TEXT[budget_same] | The budget is already {amount}. | ಬಜೆಟ್ ಈಗಾಗಲೇ {amount} ಇದೆ. | bajet eegaagale {amount} ide. |
| voice.tools.smart:TEXT[budget_change_q] | Change the trip budget from {old} to {new}? | ಟ್ರಿಪ್ ಬಜೆಟ್‌ನ {old} ಇಂದ {new}ಗೆ ಬದಲಿಸಲಾ? | trip bajet‌na {old} imda {new}ge badalisalaa? |
| voice.tools.smart:TEXT[budget_set_q] | Set the trip budget to {new}? | ಟ್ರಿಪ್ ಬಜೆಟ್ {new} ಇಡಲಾ? | trip bajet {new} idalaa? |
| voice.tools.smart:TEXT[budget_set_done] | Done. The budget is now {new}. | ಆಯ್ತು. ಬಜೆಟ್ ಈಗ {new}. | aaytu. bajet eega {new}. |
| tour_guide_service:VOICE_DECLINE | I can only help with your trip. | ನಿಮ್ಮ ಟ್ರಿಪ್ ವಿಷಯದಲ್ಲಿ ಮಾತ್ರ ನಾನು ಸಹಾಯ ಮಾಡಬಹುದು. | nimma trip vishayadalli maatra naanu sahaaya maadabahudu. |
| tour_guide_service:VOICE_LANG_RULE | Reply in simple English. | Reply in natural, simple, colloquial spoken Kannada written in its own script (not formal or literary). Keep it short. | Reply in natural, simple, colloquial spoken Kannada written in its own script (not formal or literary). Keep it short. |
| voice.agent:OK_NO_REPLY | Okay. | ಸರಿ. | sari. |
| voice.agent:PLAN_DECLINED | Okay. | ಸರಿ. | sari. |
| voice.languages:OR_WORD |  or  |  ಅಥವಾ  |  athavaa  |
| voice.languages:AND_WORD |  and  |  ಮತ್ತೆ  |  matte  |
| voice.tools.actions:OR_WORD |  or  |  ಅಥವಾ  |  athavaa  |
| voice.tools.actions:AND_WORD |  and  |  ಮತ್ತೆ  |  matte  |
| voice.tools.lookups:OR_WORD |  or  |  ಅಥವಾ  |  athavaa  |
| voice.tools.lookups:AND_WORD |  and  |  ಮತ್ತೆ  |  matte  |
| voice.languages:_RULE_OVERRIDE |  | - Always reply in colloquial spoken Kannada (its own script, not formal or literary), whatever language the user speaks. Keep it short. | - Always reply in colloquial spoken Kannada (its own script, not formal or literary), whatever language the user speaks. Keep it short. |

## Inline replies

| key | English meaning | Kannada | Roman (approx.) |
|---|---|---|---|
| actions.add_expense.1 | Add ₹{amount} for {title} under {word} to your {trip_label(ctx)} trip? | {trip_label} ಟ್ರಿಪ್‌ನಲ್ಲಿ {word} ಲೆಕ್ಕಕ್ಕೆ {title}ಗೆ ₹{amount:,} ಸೇರಿಸಲಾ? | {trip_label} trip‌nalli {word} lekkakke {title}ge ₹{amount:,} serisalaa? |
| actions.add_expense.2 | Add ₹{amount} for {title} under {word}? | {word} ಲೆಕ್ಕಕ್ಕೆ {title}ಗೆ ₹{amount:,} ಸೇರಿಸಲಾ? | {word} lekkakke {title}ge ₹{amount:,} serisalaa? |
| actions.mark_activity_done.1 | In your {trip_label(ctx)} trip,  | {trip_label} ಟ್ರಿಪ್‌ನಲ್ಲಿ | {trip_label} trip‌nalli |
| actions.mark_activity_done.2 | {where}marked {act.title} as done. | {where} {act_title} ಮುಗಿದಿದೆ ಅಂತ ಮಾರ್ಕ್ ಮಾಡಿದೆ. | {where} {act_title} mugidide amta maark maadide. |
| actions.mark_activity_done.3 | {where}{act.title} is no longer marked done. | {where} {act_title} ಮೇಲಿನ ಮುಗಿದಿದೆ ಮಾರ್ಕ್ ತೆಗೆದೆ. | {where} {act_title} melina mugidide maark tegede. |
| actions.regenerate_itinerary.1 | Rebuild your {trip_label(ctx)} trip's whole itinerary? It will take a little time. | {trip_label} ಟ್ರಿಪ್‌ನ ಇಡೀ ಇಟಿನರರಿಯನ್ನ ಮತ್ತೆ ಮಾಡಲಾ? ಸ್ವಲ್ಪ ಟೈಮ್ ಆಗುತ್ತೆ. | {trip_label} trip‌na idee itinarariyanna matte maadalaa? svalpa taim aagutte. |
| actions.run_add_expense.1 | Added ₹{amount} under {word}. | {word} ಲೆಕ್ಕಕ್ಕೆ ₹{amount:,} ಸೇರಿಸಿದೆ. | {word} lekkakke ₹{amount:,} seriside. |
| actions.save_place.1 | {name} is already saved. | {name} ಈಗಾಗಲೇ ಸೇವ್ ಆಗಿದೆ. | {name} eegaagale sev aagide. |
| actions.save_place.2 | Saved {name}. | {name} ಸೇವ್ ಮಾಡಿದೆ. | {name} sev maadide. |
| actions.swap_activity.1 | Here are options instead of {act.title}. Pick one. | {act_title} ಬದಲಿಗೆ ಕೆಲವು ಆಪ್ಷನ್ ತೋರಿಸ್ತೀನಿ. ಇಷ್ಟ ಆದದ್ದು ಆರಿಸಿ. | {act_title} badalige kelavu aapshan toristeeni. ishta aadaddu aarisi. |
| actions.unsave_place.1 | Which one: {names}? | ಯಾವುದು: {names}? | yaavudu: {names}? |
| actions.unsave_place.2 | Removed {name} from saved places. | {name} ಸೇವ್ ಲಿಸ್ಟ್‌ನಿಂದ ತೆಗೆದೆ. | {name} sev list‌nimda tegede. |
| agent.run_agent.1 | Showing {name} on the map. | {name} ಮ್ಯಾಪ್‌ನಲ್ಲಿ ತೋರಿಸಿದೆ. | {name} myaap‌nalli toriside. |
| booking_flow.person_label.1 | Child {n} | ಮಗು {n} | magu {n} |
| booking_flow.person_label.2 | Traveller {n} | ಪ್ರಯಾಣಿಕರು {n} | prayaanikaru {n} |
| booking_flow.spoken_review.1 | Cheapest flight | ಕಡಿಮೆ ಬೆಲೆಯ ಫ್ಲೈಟ್ | kadime beleya phlait |
| draft.question_for.1 | From which date? | ಯಾವ ತಾರೀಖಿನಿಂದ ಹೋಗಬೇಕು? | yaava taareekhinimda hogabeku? |
| lookups.choice_reply.1 | Did you mean {joined}? | {joined} ಅಂತೀರಾ? | {joined} amteeraa? |
| lookups.days.1 | {n} days | {n} ದಿನ | {n} dina |
| lookups.get_travel_time.1 | Distance to which place? | ಯಾವ ಜಾಗಕ್ಕೆ ದೂರ? | yaava jaagakke doora? |
| lookups.get_travel_time.2 | I couldn't find that place. | ಆ ಜಾಗ ಸಿಗಲಿಲ್ಲ. | aa jaaga sigalilla. |
| lookups.get_travel_time.3 | You're at {name}. | ನೀವು {name}ನಲ್ಲೇ ಇದೀರಾ. | neevu {name}nalle ideeraa. |
| lookups.get_travel_time.4 | You're far from {name}: {km} km in a straight line. | ನೀವು {name}ನಿಂದ ದೂರ ಇದೀರಾ, ನೇರ ದೂರ {km} ಕಿ.ಮೀ. | neevu {name}nimda doora ideeraa, nera doora {km} ki.mee. |
| lookups.get_travel_time.5 | I couldn't find a route there. In a straight line it's {straight}. | ಅಲ್ಲಿಗೆ ರೂಟ್ ಸಿಗಲಿಲ್ಲ. ನೇರ ದೂರ {straight}. | allige root sigalilla. nera doora {straight}. |
| lookups.get_weather.1 | For which day? | ಯಾವ ದಿನದ ಹವಾಮಾನ? | yaava dinada havaamaana? |
| lookups.get_weather.2 | There's no forecast that far ahead yet. | ಅಷ್ಟು ಮುಂದಿನ ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಇನ್ನೂ ಇಲ್ಲ. | ashtu mumdina havaamaana munsoochane innoo illa. |
| lookups.get_weather.3 | I couldn't find that place. | ಆ ಜಾಗ ಸಿಗಲಿಲ್ಲ. | aa jaaga sigalilla. |
| lookups.get_weather.4 | Weather for which place? | ಯಾವ ಜಾಗದ ಹವಾಮಾನ ಹೇಳಬೇಕು? | yaava jaagada havaamaana helabeku? |
| lookups.get_weather.5 | I couldn't get the weather right now. | ಈಗ ಹವಾಮಾನ ಸಿಗ್ತಿಲ್ಲ. | eega havaamaana sigtilla. |
| lookups.get_weather.6 | I couldn't get the weather right now. | ಈಗ ಹವಾಮಾನ ಸಿಗ್ತಿಲ್ಲ. | eega havaamaana sigtilla. |
| lookups.list_my_trips.1 | You have no past trips. | ಹಳೇ ಟ್ರಿಪ್ ಯಾವುದೂ ಇಲ್ಲ. | hale trip yaavudoo illa. |
| lookups.list_my_trips.2 | You don't have any trips yet. Want to plan one? | ಈಗ ಯಾವ ಟ್ರಿಪ್ ಇಲ್ಲ. ಹೊಸದು ಪ್ಲಾನ್ ಮಾಡಲಾ? | eega yaava trip illa. hosadu plaan maadalaa? |
| lookups.open_trip.1 | You don't have any trips yet. | ಈಗ ಯಾವ ಟ್ರಿಪ್ ಇಲ್ಲ. | eega yaava trip illa. |
| lookups.open_trip.2 | Opened your {_short_name(t)} trip. | {short_name} ಟ್ರಿಪ್ ತೆರೆದೆ. | {short_name} trip terede. |
| lookups.rough_distance.1 | about {m} metres | ಸುಮಾರು {m} ಮೀಟರ್ | sumaaru {m} meetar |
| lookups.rough_distance.2 | about {txt} km | ಸುಮಾರು {txt} ಕಿಲೋಮೀಟರ್ | sumaaru {txt} kilomeetar |
| lookups.search_nearby.1 | What should I look for? A restaurant, cafe or hotel? | ಏನು ಹುಡುಕಬೇಕು? ರೆಸ್ಟೋರೆಂಟ್, ಕೆಫೆ, ಇಲ್ಲಾ ಹೋಟೆಲ್? | enu hudukabeku? restoremt, kephe, illaa hotel? |
| lookups.search_nearby.2 | Near which place should I look? | ಎಲ್ಲಿ ಹತ್ತಿರ ನೋಡಬೇಕು? | elli hattira nodabeku? |
| lookups.search_place.1 | Which place? | ಯಾವ ಜಾಗ? | yaava jaaga? |
| lookups.search_place.2 | I couldn't find that place. | ಆ ಜಾಗ ಸಿಗಲಿಲ್ಲ. | aa jaaga sigalilla. |
| lookups.search_place.3 | Showing {label} on the map. | {label} ಮ್ಯಾಪ್‌ನಲ್ಲಿ ತೋರಿಸಿದೆ. | {label} myaap‌nalli toriside. |
| lookups.search_place.4 | {name} is in {where}. Shall I show it on the map? | {name} {where}ನಲ್ಲಿದೆ. ಮ್ಯಾಪ್‌ನಲ್ಲಿ ತೋರಿಸಲಾ? | {name} {where}nallide. myaap‌nalli torisalaa? |
| lookups.search_place.5 | I found {name}. Shall I show it on the map? | {name} ಸಿಕ್ಕಿತು. ಮ್ಯಾಪ್‌ನಲ್ಲಿ ತೋರಿಸಲಾ? | {name} sikkitu. myaap‌nalli torisalaa? |
| lookups.when.1 | from {day} | {day} ರಿಂದ | {day} rimda |

## Day words and months

| key | English meaning | Kannada | Roman (approx.) |
|---|---|---|---|
| day 0 | today | ಇವತ್ತು | ivattu |
| day 1 | tomorrow | ನಾಳೆ | naale |
| day 2 | day after tomorrow | ನಾಡಿದ್ದು | naadiddu |
| month 1 | 1 | ಜನವರಿ | janavari |
| month 2 | 2 | ಫೆಬ್ರವರಿ | phebravari |
| month 3 | 3 | ಮಾರ್ಚ್ | maarch |
| month 4 | 4 | ಏಪ್ರಿಲ್ | epril |
| month 5 | 5 | ಮೇ | me |
| month 6 | 6 | ಜೂನ್ | joon |
| month 7 | 7 | ಜುಲೈ | julai |
| month 8 | 8 | ಆಗಸ್ಟ್ | aagast |
| month 9 | 9 | ಸೆಪ್ಟೆಂಬರ್ | septembar |
| month 10 | 10 | ಅಕ್ಟೋಬರ್ | aktobar |
| month 11 | 11 | ನವೆಂಬರ್ | navembar |
| month 12 | 12 | ಡಿಸೆಂಬರ್ | disembar |

## Pre-made audio lines (make_acks.py)

| key | English meaning | Kannada | Roman (approx.) |
|---|---|---|---|
| ack | One second. (after a slow turn) | ಒಂದು ನಿಮಿಷ. | omdu nimisha. |
| stt_failed | Sorry, I didn't catch that. | ಸಾರಿ, ಸರಿಯಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ಒಂದ್ಸಲ ಮತ್ತೆ ಹೇಳಿ. | saari, sariyaagi kelisalilla. omdsala matte heli. |
| backend_failed | Sorry, no answer right now. Try again shortly. | ಸಾರಿ, ಈಗ ಉತ್ತರ ಸಿಗ್ತಿಲ್ಲ. ಸ್ವಲ್ಪ ಬಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. | saari, eega uttara sigtilla. svalpa bittu matte prayatnisi. |
| stt_limit | This voice session reached its limit; the mic is turning off. | ಈ ಸೆಷನ್‌ನ ಲಿಮಿಟ್ ಮುಗೀತು, ಹಾಗಾಗಿ ಮೈಕ್ ಆಫ್ ಆಗ್ತಿದೆ. ಸ್ವಲ್ಪ ಬಿಟ್ಟು ಮತ್ತೆ ಶುರು ಮಾಡಿ. | ee seshan‌na limit mugeetu, haagaagi maik aaph aagtide. svalpa bittu matte shuru maadi. |

## Phrases to speak when testing

| key | English meaning | Kannada | Roman (approx.) |
|---|---|---|---|
| travel | Plan a trip to Jaipur | ಜೈಪುರಕ್ಕೆ ಒಂದು ಟ್ರಿಪ್ ಪ್ಲಾನ್ ಮಾಡಿ | jaipurakke omdu trip plaan maadi |
| date | 25 December to 2 January | ಡಿಸೆಂಬರ್ ಇಪ್ಪತ್ತೈದರಿಂದ ಜನವರಿ ಎರಡರವರೆಗೆ | disembar ippattaidarimda janavari eradaravarege |
| people | Two adults, no children | ಇಬ್ಬರು ದೊಡ್ಡವರು, ಮಕ್ಕಳಿಲ್ಲ | ibbaru doddavaru, makkalilla |
| budget | Budget fifty thousand | ಬಜೆಟ್ ಐವತ್ತು ಸಾವಿರ | bajet aivattu saavira |
| yes | Yes, okay | ಹೌದು, ಸರಿ | haudu, sari |
| no | No, don't | ಇಲ್ಲ, ಬೇಡ | illa, beda |
| weather | Will it rain tomorrow? | ನಾಳೆ ಮಳೆ ಬರುತ್ತಾ | naale male baruttaa |
| nearby | Is there a good restaurant nearby? | ಹತ್ತಿರ ಒಳ್ಳೆ ರೆಸ್ಟೋರೆಂಟ್ ಇದೆಯಾ | hattira olle restoremt ideyaa |
| map | Show it on the map | ಮ್ಯಾಪ್‌ನಲ್ಲಿ ತೋರಿಸಿ | myaap‌nalli torisi |
| cancel | Cancel the booking | ಬುಕಿಂಗ್ ಕ್ಯಾನ್ಸಲ್ ಮಾಡಿ | bukimg kyaansal maadi |
| unclear | I don't get this (should be asked again) | ನನಗೆ ಇದು ಅರ್ಥ ಆಗಲಿಲ್ಲ | nanage idu artha aagalilla |

## Word lists (what the app listens for)

The key names the list in the code. Long number lists are cut.

| list | words |
|---|---|
| voice.agent:_CANCEL_FIRST_WORDS | ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ಕಾನ್ಸಲ್ |
| voice.agent:_DECLINE_FOLLOWUP_BLOCK | ಹೋಟೆಲ್ ಊಟ ಟಿಕೆಟ್ ಮ್ಯಾಪ್ ಜಾಗ ಬಜೆಟ್ ಬಸ್ ಟ್ರೈನ್ ಟ್ಯಾಕ್ಸಿ ಆಟೋ ಬೀಚ್ ವಿಮಾನ ಏರ್ ಪೋರ್ಟ್ ಮಳೆ ಹವಾಮಾನ ತೆರೆಯಿರಿ ತೋರಿಸಿ ಬುಕ್ ಇವತ್ತು ನಾಳೆ oota male ಟ್ರಿಪ್ ಪ್ರವಾಸ ಪ್ರಯಾಣ ಪ್ಲಾನ್ ಇಟಿನರರಿ pravasa |
| voice.agent:_DECLINE_FOLLOWUP_REFS | ಇದು ಇದನ್ನ ಇದಕ್ಕೆ ಅದು ಅದನ್ನ ಅದಕ್ಕೆ idu idanna adu adanna |
| voice.agent:_DELETE_WORDS_BN | ಡಿಲೀಟ್ ಅಳಿಸಿ ತೆಗೆಯಿರಿ ತೆಗೀರಿ delete alisi tegeyiri |
| voice.agent:_NO | ಇಲ್ಲ ಇಲ್ಲಾ ಬೇಡ ಬೇಡಾ ಅಲ್ಲ ನೋ ತಪ್ಪು ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ನಿಲ್ಲಿಸಿ ಸಾಕು illa beda alla thappu raddu nillisi saaku ಮಾಡಬೇಡಿ ಮಾಡ್ಬೇಡಿ ಬೇಕಿಲ್ಲ ಧನ್ಯವಾದ ಥ್ಯಾಂಕ್ಸ್ ಟ್ರಿಪ್ ಪ್ಲೀಸ್ maadbedi bekilla |
| voice.agent:_NO_BN | ಇಲ್ಲ ಇಲ್ಲಾ ಬೇಡ ಬೇಡಾ ಅಲ್ಲ ನೋ ತಪ್ಪು ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ನಿಲ್ಲಿಸಿ ಸಾಕು illa beda alla thappu raddu nillisi saaku ಮಾಡಬೇಡಿ ಮಾಡ್ಬೇಡಿ ಬೇಕಿಲ್ಲ ಧನ್ಯವಾದ ಥ್ಯಾಂಕ್ಸ್ ಟ್ರಿಪ್ ಪ್ಲೀಸ್ maadbedi bekilla |
| voice.agent:_NO_BN_CORE | ಇಲ್ಲ ಇಲ್ಲಾ ಬೇಡ ಬೇಡಾ ಅಲ್ಲ ನೋ ತಪ್ಪು ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ನಿಲ್ಲಿಸಿ ಸಾಕು illa beda alla thappu raddu nillisi saaku |
| voice.agent:_NO_CORE | ಇಲ್ಲ ಇಲ್ಲಾ ಬೇಡ ಬೇಡಾ ಅಲ್ಲ ನೋ ತಪ್ಪು ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ನಿಲ್ಲಿಸಿ ಸಾಕು illa beda alla thappu raddu nillisi saaku |
| voice.agent:_ORIGIN_SKIP_FILLER | ನಾನು ನನ್ನ ನನಗೆ ಈಗ ಊರು ಜಾಗ ಗೊತ್ತಿಲ್ಲ ಅದು ಇದು ಸಿಟಿ ಹೋಗ್ತೀನಿ ಹೇಳ್ತೀನಿ ಸ್ವಲ್ಪ ಬಿಡಿ ಇಲ್ಲ ಸರಿ naanu nanage eega gottilla bidi ಎಲ್ಲಿ ಎಲ್ಲಿಂದ ಇಂದ ಶುರು ಸ್ಟಾರ್ಟ್ ಹೊರಡೋ elli ellinda |
| voice.agent:_ORIGIN_SKIP_PHRASES | (ಗೊತ್ತಿಲ್ಲ) (ನನಗೆ ಗೊತ್ತಿಲ್ಲ) (ನೆನಪಿಲ್ಲ) (ಬಿಡಿ) (ಈಗ ಬೇಡ) (ಆಮೇಲೆ ನೋಡೋಣ) (ಸ್ಕಿಪ್) (gottilla) (nanage gottilla) (eega beda) |
| voice.agent:_ORIGIN_START | ಎಲ್ಲಿ ಎಲ್ಲಿಂದ ಇಂದ ಶುರು ಸ್ಟಾರ್ಟ್ ಹೊರಡೋ elli ellinda |
| voice.agent:_ORIGIN_WHEN | ಯಾವಾಗ ತಾರೀಖು ದಿನ yaavaaga tareekhu dina |
| voice.agent:_PLAN_START | ಶುರು ಸ್ಟಾರ್ಟ್ ಇದರಿಂದ ಅದರಿಂದ ಮಾಡಿ ಮಾಡೋಣ ಪ್ಲಾನ್ ಸರಿ ಪ್ಲೀಸ್ shuru maadona |
| voice.agent:_REQUEST_WORDS | ಮಾಡಿ ಮಾಡು ಪ್ಲಾನ್ ಬುಕ್ ಬುಕಿಂಗ್ ಕನ್ಫರ್ಮ್ ಶುರು maadi shuru ಟ್ರಿಪ್ ಪ್ರವಾಸ ಪ್ರಯಾಣ ಪ್ಲಾನ್ ಇಟಿನರರಿ pravasa |
| voice.agent:_SAVE_WORDS_BN | ಸೇವ್ ಸೇವ್ಡ್ |
| voice.agent:_THANKS_WORDS | ಧನ್ಯವಾದ ಥ್ಯಾಂಕ್ಸ್ ಸೂಪರ್ ಚೆನ್ನಾಗಿದೆ ಒಳ್ಳೇದು ಸರಿ ಓಕೆ ಅಣ್ಣ ಅಕ್ಕ ಸಾರ್ ಸಾಕು ಅಷ್ಟೇ ಮುಗೀತು dhanyavada chennagide |
| voice.agent:_TRIP_WORDS_BN | ಟ್ರಿಪ್ ಪ್ರವಾಸ ಪ್ರಯಾಣ ಪ್ಲಾನ್ ಇಟಿನರರಿ pravasa |
| voice.agent:_YES | ಹೌದು ಹೂಂ ಹೂ ಸರಿ ಸರೀ ಓಕೆ ಒಕೆ ಆಯ್ತು ಖಂಡಿತ ಖಂಡಿತಾ ಕನ್ಫರ್ಮ್ ತೋರಿಸಿ ತೋರ್ಸಿ howdu haudu aaytu khandita torisi ಮಾಡಿ ಮಾಡು ಮಾಡ್ರಿ ಹಾಕಿ ಕೊಡಿ ಪ್ಲೀಸ್ ರೀ maadi haaki kodi |
| voice.agent:_YES_BN | ಹೌದು ಹೂಂ ಹೂ ಸರಿ ಸರೀ ಓಕೆ ಒಕೆ ಆಯ್ತು ಖಂಡಿತ ಖಂಡಿತಾ ಕನ್ಫರ್ಮ್ ತೋರಿಸಿ ತೋರ್ಸಿ howdu haudu aaytu khandita torisi ಮಾಡಿ ಮಾಡು ಮಾಡ್ರಿ ಹಾಕಿ ಕೊಡಿ ಪ್ಲೀಸ್ ರೀ maadi haaki kodi |
| voice.agent:_YES_BN_CORE | ಹೌದು ಹೂಂ ಹೂ ಸರಿ ಸರೀ ಓಕೆ ಒಕೆ ಆಯ್ತು ಖಂಡಿತ ಖಂಡಿತಾ ಕನ್ಫರ್ಮ್ ತೋರಿಸಿ ತೋರ್ಸಿ howdu haudu aaytu khandita torisi |
| voice.agent:_YES_CORE | ಹೌದು ಹೂಂ ಹೂ ಸರಿ ಸರೀ ಓಕೆ ಒಕೆ ಆಯ್ತು ಖಂಡಿತ ಖಂಡಿತಾ ಕನ್ಫರ್ಮ್ ತೋರಿಸಿ ತೋರ್ಸಿ howdu haudu aaytu khandita torisi |
| voice.bn_words:BN_DAY_WORDS | ಇವತ್ತು=0 ಇಂದು=0 ಇವತ್ತಿನ=0 ivattu=0 indu=0 ನಾಳೆ=1 ನಾಳೆಯ=1 naale=1 ನಾಡಿದ್ದು=2 naadiddu=2 |
| voice.bn_words:BN_MONTH_VARIANTS | ಜನವರಿ=1 ಫೆಬ್ರವರಿ=2 ಮಾರ್ಚ್=3 ಏಪ್ರಿಲ್=4 ಮೇ=5 ಜೂನ್=6 ಜುಲೈ=7 ಆಗಸ್ಟ್=8 ಸೆಪ್ಟೆಂಬರ್=9 ಅಕ್ಟೋಬರ್=10 ನವೆಂಬರ್=11 ಡಿಸೆಂಬರ್=12 janavari=1 febravari=2 epril=4 joon=6 ಆಗಷ್ಟ್=8 aagast=8 ಸೆಪ್ಟಂಬರ್=9 ನವಂಬರ್=11 ಡಿಸಂಬರ್=12 disembar=12 |
| voice.bn_words:BN_MULTIPLIERS | ಸಾವಿರ=1000 saavira=1000 ಲಕ್ಷ=100000 laksha=100000 lakh=100000 ಕೋಟಿ=10000000 koti=10000000 |
| voice.bn_words:BN_NUMBER_VARIANTS | ಸೊನ್ನೆ=0 ಜೀರೋ=0 sonne=0 ಒಂದು=1 ondu=1 ಎರಡು=2 eradu=2 ಮೂರು=3 mooru=3 ನಾಲ್ಕು=4 naalku=4 ಐದು=5 aidu=5 ಆರು=6 aaru=6 ಏಳು=7 yelu=7 ಎಂಟು=8 entu=8 ಒಂಬತ್ತು=9 ombattu=9 ಹತ್ತು=10 hattu=10 ಹನ್ನೊಂದು=11 hannondu=11 ಹನ್ನೆರಡು=12 hanneradu=12 ಹದಿಮೂರು=13 hadimooru=13 ಹದಿನಾಲ್ಕು=14 hadinaalku=14 ಹದಿನೈದು=15 hadinaidu=15 ಹದಿನಾರು=16 hadinaaru=16 ಹದಿನೇಳು=17 hadinelu=17 ಹದಿನೆಂಟು=18 hadinentu=18 ಹತ್ತೊಂಬತ್ತು=19 hattombattu=19 ಇಪ್ಪತ್ತು=20 ippattu=20 ಮೂವತ್ತು=30 moovattu=30 ನಲವತ್ತು=40 nalavattu=40 ಐವತ್ತು=50 aivattu=50 ಅರವತ್ತು=60 aravattu=60 ಎಪ್ಪತ್ತು=70 eppattu=70 ಎಂಬತ್ತು=80 embattu=80 ತೊಂಬತ್ತು=90 tombattu=90 ನೂರು=100 nooru=100 ಇಪ್ಪತ್ತೊಂದು=21 ಇಪ್ಪತ್ಒಂದು=21 ಇಪ್ಪತ್ತೆರಡು=22 ಇಪ್ಪತ್ಎರಡು=22 ಇಪ್ಪತ್ಮೂರು=23 ಇಪ್ಪತ್ನಾಲ್ಕು=24 ಇಪ್ಪತ್ತೈದು=25 ಇಪ್ಪತ್ಐದು=25 ಇಪ್ಪತ್ತಾರು=26 ಇಪ್ಪತ್ಆರು=26 ಇಪ್ಪತ್ತೇಳು=27 ಇಪ್ಪತ್ಏಳು=27 ಇಪ್ಪತ್ತೆಂಟು=28 ಇಪ್ಪತ್ಎಂಟು=28 ಇಪ್ಪತ್ತೊಂಬತ್ತು=29 ಇಪ್ಪತ್ಒಂಬತ್ತು=29 ಮೂವತ್ತೊಂದು=31 ಮೂವತ್ಒಂದು=31 ಮೂವತ್ತೆರಡು=32 ಮೂವತ್ಎರಡು=32 ಮೂವತ್ಮೂರ… |
| voice.bn_words:BN_ZERO_ANSWERS | ಯಾರೂ ಇಲ್ಲ ಯಾರು ಇಲ್ಲ ಮಕ್ಕಳಿಲ್ಲ ಮಕ್ಕಳು ಇಲ್ಲ ಇಲ್ಲ ಬೇಡ yaaru illa makkalilla |
| voice.booking_voice:NUMBER_WORDS | ಸೊನ್ನೆ=0 ಜೀರೋ=0 sonne=0 ಒಂದು=1 ondu=1 ಎರಡು=2 eradu=2 ಮೂರು=3 mooru=3 ನಾಲ್ಕು=4 naalku=4 ಐದು=5 aidu=5 ಆರು=6 aaru=6 ಏಳು=7 yelu=7 ಎಂಟು=8 entu=8 ಒಂಬತ್ತು=9 ombattu=9 ಹತ್ತು=10 hattu=10 ಹನ್ನೊಂದು=11 hannondu=11 ಹನ್ನೆರಡು=12 hanneradu=12 ಹದಿಮೂರು=13 hadimooru=13 ಹದಿನಾಲ್ಕು=14 hadinaalku=14 ಹದಿನೈದು=15 hadinaidu=15 ಹದಿನಾರು=16 hadinaaru=16 ಹದಿನೇಳು=17 hadinelu=17 ಹದಿನೆಂಟು=18 hadinentu=18 ಹತ್ತೊಂಬತ್ತು=19 hattombattu=19 ಇಪ್ಪತ್ತು=20 ippattu=20 ಮೂವತ್ತು=30 moovattu=30 ನಲವತ್ತು=40 nalavattu=40 ಐವತ್ತು=50 aivattu=50 ಅರವತ್ತು=60 aravattu=60 ಎಪ್ಪತ್ತು=70 eppattu=70 ಎಂಬತ್ತು=80 embattu=80 ತೊಂಬತ್ತು=90 tombattu=90 ನೂರು=100 nooru=100 ಇಪ್ಪತ್ತೊಂದು=21 ಇಪ್ಪತ್ಒಂದು=21 ಇಪ್ಪತ್ತೆರಡು=22 ಇಪ್ಪತ್ಎರಡು=22 ಇಪ್ಪತ್ಮೂರು=23 ಇಪ್ಪತ್ನಾಲ್ಕು=24 ಇಪ್ಪತ್ತೈದು=25 ಇಪ್ಪತ್ಐದು=25 ಇಪ್ಪತ್ತಾರು=26 ಇಪ್ಪತ್ಆರು=26 ಇಪ್ಪತ್ತೇಳು=27 ಇಪ್ಪತ್ಏಳು=27 ಇಪ್ಪತ್ತೆಂಟು=28 ಇಪ್ಪತ್ಎಂಟು=28 ಇಪ್ಪತ್ತೊಂಬತ್ತು=29 ಇಪ್ಪತ್ಒಂಬತ್ತು=29 ಮೂವತ್ತೊಂದು=31 ಮೂವತ್ಒಂದು=31 ಮೂವತ್ತೆರಡು=32 ಮೂವತ್ಎರಡು=32 ಮೂವತ್ಮೂರ… |
| voice.booking_voice:_AC | ಎಸಿ ಕ್ಲಾಸ್ ಟೈರ್ |
| voice.booking_voice:_AGE_LABELS | ವಯಸ್ಸು ವಯಸ್ಸಿನ |
| voice.booking_voice:_AGE_UNITS | ವಯಸ್ಸು ವಯಸ್ಸಿನ vayassu ವರ್ಷ varsha |
| voice.booking_voice:_AIRLINE_FILLER | ಏರ್ ಲೈನ್ ಏರ್ ಲೈನ್ಸ್ ಫ್ಲೈಟ್ ಬೇಕು ಯಾವುದಾದರೂ ಒಂದು ಮಾತ್ರ beku |
| voice.booking_voice:_AIRLINE_PHRASES | ಇಂಡಿಗೋ → IndiGo ಏರ್ ಇಂಡಿಯಾ → Air India ಸ್ಪೈಸ್ ಜೆಟ್ → SpiceJet ಸ್ಪೈಸ್ ಜೆಟ್ → SpiceJet ವಿಸ್ತಾರಾ → Vistara ಆಕಾಶ ಏರ್ → Akasa Air ಆಕಾಸಾ → Akasa Air ಏರ್ ಇಂಡಿಯಾ ಎಕ್ಸ್ ಪ್ರೆಸ್ → Air India Express ಅಲಯನ್ಸ್ ಏರ್ → Alliance Air |
| voice.booking_voice:_SAID_PHRASES | ಇಂಡಿಗೋ → IndiGo ಏರ್ ಇಂಡಿಯಾ → Air India ಸ್ಪೈಸ್ ಜೆಟ್ → SpiceJet ಸ್ಪೈಸ್ ಜೆಟ್ → SpiceJet ವಿಸ್ತಾರಾ → Vistara ಆಕಾಶ ಏರ್ → Akasa Air ಆಕಾಸಾ → Akasa Air ಏರ್ ಇಂಡಿಯಾ ಎಕ್ಸ್ ಪ್ರೆಸ್ → Air India Express ಅಲಯನ್ಸ್ ಏರ್ → Alliance Air |
| voice.booking_voice:_BN_AIRLINE_PHRASES | ಇಂಡಿಗೋ → IndiGo ಏರ್ ಇಂಡಿಯಾ → Air India ಸ್ಪೈಸ್ ಜೆಟ್ → SpiceJet ಸ್ಪೈಸ್ ಜೆಟ್ → SpiceJet ವಿಸ್ತಾರಾ → Vistara ಆಕಾಶ ಏರ್ → Akasa Air ಆಕಾಸಾ → Akasa Air ಏರ್ ಇಂಡಿಯಾ ಎಕ್ಸ್ ಪ್ರೆಸ್ → Air India Express ಅಲಯನ್ಸ್ ಏರ್ → Alliance Air |
| voice.booking_voice:_ALL_SERVICES | ಎಲ್ಲಾ ಮೂರೂ ಮೂರು ella |
| voice.booking_voice:_ALL_TIME_WORDS | ಬೆಳಿಗ್ಗೆ ಬೆಳಗ್ಗೆ ಮುಂಜಾನೆ beligge belagge ಮಧ್ಯಾಹ್ನ madhyahna ಸಾಯಂಕಾಲ ಸಂಜೆ sanje sayankala ರಾತ್ರಿ ನೈಟ್ raatri |
| voice.booking_voice:_BOOK | ಬುಕ್ ಬುಕಿಂಗ್ |
| voice.booking_voice:_BUDGET | ಬಜೆಟ್ ಚೀಪ್ ಅಗ್ಗ ಅಗ್ಗದ ಕಡಿಮೆ agga kadime |
| voice.booking_voice:_CHEAPEST | ಬಜೆಟ್ ಚೀಪ್ ಅಗ್ಗ ಅಗ್ಗದ ಕಡಿಮೆ agga kadime |
| voice.booking_voice:_CANCEL_PHRASES | (ಈಗ ಬೇಡ) (ಬುಕಿಂಗ್ ರದ್ದು) (ಬುಕಿಂಗ್ ಕ್ಯಾನ್ಸಲ್) (ನಿಲ್ಲಿಸಿ) (ಬೇಡ ಬಿಡಿ) (eega beda) (booking cancel) |
| voice.booking_voice:_CANCEL_WORDS | ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ಕಾನ್ಸಲ್ ನಿಲ್ಲಿಸಿ ಬಿಡಿ ಬಿಟ್ಬಿಡಿ raddu nillisi bidi |
| voice.booking_voice:_CLASS_NUM | ಫಸ್ಟ್=1A ಮೊದಲನೇ=1A ಒಂದು=1A modalane=1A ಸೆಕೆಂಡ್=2A ಎರಡನೇ=2A ಎರಡು=2A eradane=2A ಥರ್ಡ್=3A ಮೂರನೇ=3A ಮೂರು=3A moorane=3A |
| voice.booking_voice:_CLASS_NUM_STAR | ಮೂರು=3 ತ್ರೀ=3 mooru=3 ನಾಲ್ಕು=4 ಫೋರ್=4 naalku=4 ಐದು=5 ಫೈವ್=5 aidu=5 |
| voice.booking_voice:_DECIDE_PHRASES | (ನೀವೇ ಡಿಸೈಡ್ ಮಾಡಿ) (ನೀವೇ ನೋಡಿ) (ಯಾವುದಾದರೂ ಪರವಾಗಿಲ್ಲ) (ಯಾವುದಾದರೂ ಓಕೆ) (ನಿಮ್ಮ ಇಷ್ಟ) (neeve nodi) (yavudadru paravagilla) (nimma ishta) |
| voice.booking_voice:_DECIDE_WORDS | ಯಾವುದಾದರೂ ಏನಾದರೂ ಡಿಸೈಡ್ |
| voice.booking_voice:_DIGIT_WORDS | ಸೊನ್ನೆ=0 ಜೀರೋ=0 sonne=0 ಒಂದು=1 ondu=1 ಎರಡು=2 eradu=2 ಮೂರು=3 mooru=3 ನಾಲ್ಕು=4 naalku=4 ಐದು=5 aidu=5 ಆರು=6 aaru=6 ಏಳು=7 yelu=7 ಎಂಟು=8 entu=8 ಒಂಬತ್ತು=9 ombattu=9 |
| voice.booking_voice:_DONT_KNOW | ಗೊತ್ತಿಲ್ಲ gottilla |
| voice.booking_voice:_FIX_NAME | ಹೆಸರು ನೇಮ್ |
| voice.booking_voice:_FIX_NEG | ಇಲ್ಲ ಇಲ್ಲಾ ಬೇಡ ಬೇಡಾ ಅಲ್ಲ ನೋ ತಪ್ಪು ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ನಿಲ್ಲಿಸಿ ಸಾಕು illa beda alla thappu raddu nillisi saaku |
| voice.booking_voice:_F_AIRLINE | ಏರ್ ಲೈನ್ ಏರ್ ಲೈನ್ಸ್ |
| voice.booking_voice:_F_CLASS | ಕ್ಲಾಸ್ ಕೋಚ್ ಸ್ಲೀಪರ್ ಟೈರ್ |
| voice.booking_voice:_F_NUMBER | ನಂಬರ್ |
| voice.booking_voice:_F_PEOPLE | ಪ್ರಯಾಣಿಕ ಪ್ರಯಾಣಿಕರು ಪ್ರಯಾಣಿಕರ ಪ್ಯಾಸೆಂಜರ್ prayanikaru |
| voice.booking_voice:_F_PEOPLE_WITH | ಬದಲಿಸಿ ಬದಲಾಯಿಸಿ ಚೇಂಜ್ ಹೆಸರು ನೇಮ್ ವಯಸ್ಸು ವಯಸ್ಸಿನ |
| voice.booking_voice:_F_PHONE | ಫೋನ್ ಮೊಬೈಲ್ |
| voice.booking_voice:_F_ROOMS | ರೂಮ್ ಕೋಣೆ kone |
| voice.booking_voice:_F_TATKAL | ತತ್ಕಾಲ್ |
| voice.booking_voice:_F_TIME | ಟೈಮ್ ಸಮಯ samaya |
| voice.booking_voice:_LEAD_LINK | ಅವರ |
| voice.booking_voice:_LUXURY | ಲಕ್ಸುರಿ ಐಷಾರಾಮಿ ಪ್ರೀಮಿಯಂ |
| voice.booking_voice:_NAME_EXTRA_FILLER | ಅವರು ಅಣ್ಣ ಅಕ್ಕ ಮಾತ್ರ |
| voice.booking_voice:_NAME_FILLER | ನನ್ನ ನಾನು ಮೊದಲ ಎರಡನೇ ಹೆಸರು ಪ್ರಯಾಣಿಕ ಮಗು ಮಗ ಮಗಳು |
| voice.booking_voice:_NAME_MARKERS | ಹೆಸರು ನೇಮ್ |
| voice.booking_voice:_NOT_OURS | ಆಟೋ ಊಬರ್ ಓಲಾ ಕ್ಯಾಬ್ ಟೇಬಲ್ ಟ್ಯಾಕ್ಸಿ ರೆಸ್ಟೋರೆಂಟ್ |
| voice.booking_voice:_NO_WORDS | ಇಲ್ಲ ಇಲ್ಲಾ ಬೇಡ ಬೇಡಾ ಅಲ್ಲ ನೋ ತಪ್ಪು ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ನಿಲ್ಲಿಸಿ ಸಾಕು illa beda alla thappu raddu nillisi saaku |
| voice.booking_voice:_PARTS | services: ಸರ್ವಿಸ್ ಸೇವೆ; flight: ಫ್ಲೈಟ್ ವಿಮಾನ vimaana; train: ಟ್ರೈನ್ ರೈಲು railu; hotel: ಹೋಟೆಲ್ ವಸತಿ vasati; travellers: ಪ್ರಯಾಣಿಕರು ಹೆಸರು ವಯಸ್ಸು ಜನ prayanikaru; phone: ಫೋನ್ ಮೊಬೈಲ್ |
| voice.booking_voice:_PHONE_FILLER | ಫೋನ್ ಮೊಬೈಲ್ ನಂಬರ್ |
| voice.booking_voice:_REPEAT | ಡಬಲ್=2 ಟ್ರಿಪಲ್=3 |
| voice.booking_voice:_SERVICE_WORDS | flight: ಫ್ಲೈಟ್ ವಿಮಾನ vimaana; train: ಟ್ರೈನ್ ರೈಲು railu; hotel: ಹೋಟೆಲ್ ವಸತಿ vasati |
| voice.booking_voice:_SLEEPER | ಸ್ಲೀಪರ್ |
| voice.booking_voice:_STAR | ಸ್ಟಾರ್ ನಕ್ಷತ್ರ |
| voice.booking_voice:_TIMES | morning: ಬೆಳಿಗ್ಗೆ ಬೆಳಗ್ಗೆ ಮುಂಜಾನೆ beligge belagge; afternoon: ಮಧ್ಯಾಹ್ನ madhyahna; evening: ಸಾಯಂಕಾಲ ಸಂಜೆ sanje sayankala; night: ರಾತ್ರಿ ನೈಟ್ raatri |
| voice.booking_voice:_WHO | ಪ್ರಯಾಣಿಕ ಪ್ರಯಾಣಿಕರು ಪ್ರಯಾಣಿಕರ ಪ್ಯಾಸೆಂಜರ್ prayanikaru |
| voice.booking_voice:_YATRI_LIKE | ಪ್ರಯಾಣಿಕ ಪ್ರಯಾಣಿಕರು ಪ್ರಯಾಣಿಕರ ಪ್ಯಾಸೆಂಜರ್ prayanikaru |
| voice.booking_voice:_YES_EXTRA | ಹೌದು ಹೂಂ ಹೂ ಸರಿ ಸರೀ ಓಕೆ ಒಕೆ ಆಯ್ತು ಖಂಡಿತ ಖಂಡಿತಾ ಕನ್ಫರ್ಮ್ ತೋರಿಸಿ ತೋರ್ಸಿ howdu haudu aaytu khandita torisi |
| voice.confirm_words:_FILLER | ಇದು ಈ ಅದು ಆ ನೀವು ಈಗ ಆಮೇಲೆ ಪ್ಲೀಸ್ ದಯವಿಟ್ಟು ವಿವರ ಒಂದು ಎಲ್ಲಾ ರೀ idu adu eega amele ಟ್ರಿಪ್ ಪ್ರವಾಸ ಪ್ರಯಾಣ ಪ್ಲಾನ್ ಇಟಿನರರಿ pravasa ಧನ್ಯವಾದ ಥ್ಯಾಂಕ್ಸ್ ಸೂಪರ್ dhanyavada |
| voice.confirm_words:_NEGATIVE | ಇಲ್ಲ ಇಲ್ಲಾ ಬೇಡ ಬೇಡಾ ಅಲ್ಲ ನೋ ತಪ್ಪು ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ನಿಲ್ಲಿಸಿ ಸಾಕು illa beda alla thappu raddu nillisi saaku ಬದಲಿಸಿ ಬದಲಾಯಿಸಿ ಚೇಂಜ್ badalisi ಬೇರೆ ನಿಲ್ಲಿ ಇರಿ bere nilli |
| voice.confirm_words:_POSITIVE | ಹೌದು ಹೂಂ ಹೂ ಸರಿ ಸರೀ ಓಕೆ ಒಕೆ ಆಯ್ತು ಖಂಡಿತ ಖಂಡಿತಾ ಕನ್ಫರ್ಮ್ ತೋರಿಸಿ ತೋರ್ಸಿ howdu haudu aaytu khandita torisi ಮಾಡಿ ಮಾಡು ಮಾಡಿಬಿಡಿ ಹಾಕಿ ಶುರು ಹೋಗೋಣ maadi haaki |
| voice.confirm_words:_POSITIVE_PHRASES | (ಮಾಡಿಬಿಡಿ) (ಶುರು ಮಾಡೋಣ) (ಹೋಗೋಣ) (ಸರಿ ಮಾಡಿ) (maadibidi) (hogona) |
| voice.draft:NOT_A_CITY_WORDS | ನಾನು ನನ್ನ ನನಗೆ ಈಗ ಊರು ಜಾಗ ಗೊತ್ತಿಲ್ಲ ಅದು ಇದು ಸಿಟಿ ಹೋಗ್ತೀನಿ ಹೇಳ್ತೀನಿ ಸ್ವಲ್ಪ ಬಿಡಿ ಇಲ್ಲ ಸರಿ naanu nanage eega gottilla bidi ಇಲ್ಲ ಇಲ್ಲಾ ಬೇಡ ಬೇಡಾ ಅಲ್ಲ ನೋ ತಪ್ಪು ರದ್ದು ಕ್ಯಾನ್ಸಲ್ ನಿಲ್ಲಿಸಿ ಸಾಕು illa beda alla thappu raddu nillisi saaku ಗೊತ್ತಿಲ್ಲ gottilla |
| voice.tools.lookups:DAY_WORDS | ಇವತ್ತು=0 ಇಂದು=0 ಇವತ್ತಿನ=0 ivattu=0 indu=0 ನಾಳೆ=1 ನಾಳೆಯ=1 naale=1 ನಾಡಿದ್ದು=2 naadiddu=2 |
| trip_purpose:_LABELS_BN | hackathon: ಹ್ಯಾಕಥಾನ್; conference: ಕಾನ್ಫರೆನ್ಸ್; wedding: ಮದುವೆ; workshop: ವರ್ಕ್ ಶಾಪ್; interview: ಇಂಟರ್ ವ್ಯೂ; exam: ಪರೀಕ್ಷೆ ಎಕ್ಸಾಮ್; event: ಇವೆಂಟ್; work: ಕೆಲಸ ಕೆಲಸಕ್ಕೆ; office: ಆಫೀಸ್; meeting: ಮೀಟಿಂಗ್; client: ಕ್ಲೈಂಟ್; business: ಬಿಸಿನೆಸ್; seminar: ಸೆಮಿನಾರ್ |
| trip_purpose:_SKIP_PHRASES_BN | ಗೊತ್ತಿಲ್ಲ ಏನೂ ಇಲ್ಲ ಬಿಡಿ ಆಮೇಲೆ ಸ್ಕಿಪ್ ಬೇಡ |
| trip_purpose:_TYPE_WORDS_BN | event: ಹ್ಯಾಕಥಾನ್ ಇವೆಂಟ್ ಕಾರ್ಯಕ್ರಮ ಕಾನ್ಫರೆನ್ಸ್ ಸೆಮಿನಾರ್ ಮದುವೆ ವರ್ಕ್ ಶಾಪ್ ಇಂಟರ್ ವ್ಯೂ ಪರೀಕ್ಷೆ ಎಕ್ಸಾಮ್; business: ಕೆಲಸ ಕೆಲಸಕ್ಕೆ ಬಿಸಿನೆಸ್ ಮೀಟಿಂಗ್ ಆಫೀಸ್ ಕ್ಲೈಂಟ್; pilgrimage: ದೇವಸ್ಥಾನ ಗುಡಿ ದರ್ಶನ ತೀರ್ಥಯಾತ್ರೆ ಪೂಜೆ; leisure: ಸುತ್ತಾಡಕ್ಕೆ ರಜೆ ಟೂರ್ ಹಾಲಿಡೇ |
