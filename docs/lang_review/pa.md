# Punjabi (pa) strings for review

From `backend/voice/lang_packs/pa.py`. **Not reviewed by a native speaker.** Voice: `anand_pa_conversation`.
Please check: is it the way people speak (not bookish), is it short, and do the word lists have the words you
would say? The Roman column is a letter-by-letter reading aid. `{x}` is filled in while the app runs.

## Fixed replies

| key | English meaning | Punjabi | Roman (approx.) |
|---|---|---|---|
| booking_flow:ALREADY | Your request {no} is already saved. | ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ {no} ਪਹਿਲਾਂ ਹੀ ਸੇਵ ਹੈ। | tuhaadee rikuaisat {no} pahilaam hee sev hai |
| booking_flow:CANCELLED | Okay. | ਠੀਕ ਹੈ। | theek hai |
| booking_flow:DONE | This is a test for now. Nothing was sent. | ਇਹ ਹਾਲੇ ਸਿਰਫ਼ ਟੈਸਟ ਹੈ। ਕੁਝ ਨਹੀਂ ਭੇਜਿਆ। | ih haale siraph taisat hai kujh naheem bhejiaa |
| booking_flow:SAVED | Your request is saved: {no}. This is a test for now; it was not sent to the partner. | ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ ਸੇਵ ਹੋ ਗਈ: {no}। ਇਹ ਹਾਲੇ ਟੈਸਟ ਹੈ, ਪਾਰਟਨਰ ਨੂੰ ਨਹੀਂ ਭੇਜੀ। | tuhaadee rikuaisat sev ho gaee: {no} ih haale taisat hai, paaratanar noon naheem bhejee |
| booking_flow:SENDING | Your request is saved: {no}. We are sending it to the partner. | ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ ਸੇਵ ਹੋ ਗਈ: {no}। ਪਾਰਟਨਰ ਨੂੰ ਭੇਜ ਰਹੇ ਆਂ। | tuhaadee rikuaisat sev ho gaee: {no} paaratanar noon bhej rahe aam |
| booking_flow:SEND_FAILED | Your request is saved ({no}), but sending it to the partner failed. We will try again. | ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ ਸੇਵ ਹੋ ਗਈ ({no}), ਪਰ ਪਾਰਟਨਰ ਨੂੰ ਨਹੀਂ ਭੇਜੀ ਜਾ ਸਕੀ। ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰਾਂਗੇ। | tuhaadee rikuaisat sev ho gaee ({no}), par paaratanar noon naheem bhejee jaa sakee dubaaraa kosis karaamge |
| booking_flow:SENT | Your request is saved: {no}. It has been sent to the partner; they will contact you within {hours} hours. | ਤੁਹਾਡੀ ਰਿਕੁਐਸਟ ਸੇਵ ਹੋ ਗਈ: {no}। ਪਾਰਟਨਰ ਨੂੰ ਭੇਜ ਦਿੱਤੀ, {hours} ਘੰਟਿਆਂ ਵਿੱਚ ਉਹ ਕਾਲ ਕਰਨਗੇ। | tuhaadee rikuaisat sev ho gaee: {no} paaratanar noon bhej ditee, {hours} ghntiaam vich uh kaal karanage |
| voice.agent:DECLINE_REPLY | I can only help with your trip. | ਮੈਂ ਸਿਰਫ਼ ਤੁਹਾਡੀ ਟ੍ਰਿਪ ਵਿੱਚ ਮਦਦ ਕਰ ਸਕਦੇ ਆਂ। | maim siraph tuhaadee trip vich madad kar sakade aam |
| tour_guide_service:VOICE_NOTE | Details may vary. | ਵੇਰਵੇ ਬਦਲ ਸਕਦੇ ਨੇ। | verave badal sakade ne |
| tour_guide_service:VOICE_NO_FACTS | I couldn't find reliable info right now. | ਹਾਲੇ ਪੱਕੀ ਜਾਣਕਾਰੀ ਨਹੀਂ ਮਿਲੀ। | haale pkee jaanakaaree naheem milee |
| voice.agent:ACK_REPLY | Okay. | ਠੀਕ ਹੈ। | theek hai |
| voice.agent:ANSWER_FAILED | I couldn't get an answer right now, please ask again in a moment. | ਹਾਲੇ ਜਵਾਬ ਨਹੀਂ ਮਿਲਿਆ, ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਪੁੱਛੋ। | haale javaab naheem miliaa, thorhee der baaad puchho |
| voice.agent:CANCELLED_REPLY | Okay, no trip was created. Nothing was saved. | ਠੀਕ ਹੈ, ਟ੍ਰਿਪ ਨਹੀਂ ਬਣਾਉਂਦੇ। ਕੁਝ ਸੇਵ ਨਹੀਂ ਹੋਇਆ। | theek hai, trip naheem banaaumde kujh sev naheem hoiaa |
| voice.agent:CONFIRMED_REPLY | Creating your trip. | ਤੁਹਾਡੀ ਟ੍ਰਿਪ ਬਣਾ ਰਹੇ ਆਂ। | tuhaadee trip banaa rahe aam |
| voice.agent:DATE_AGAIN | Okay, from which date to which date? | ਠੀਕ ਹੈ, ਕਿਹੜੀ ਤਰੀਕ ਤੋਂ ਕਿਹੜੀ ਤਰੀਕ ਤੱਕ? | theek hai, kihree tareek tom kihree tareek tk? |
| voice.agent:DAYS_LENGTH | , {n} days | , {n} ਦਿਨ | , {n} din |
| voice.agent:DELETE_REPLY | To delete a trip, please tap the delete button yourself, carefully. | ਟ੍ਰਿਪ ਡਿਲੀਟ ਕਰਨ ਲਈ, ਦੇਖ ਕੇ ਡਿਲੀਟ ਬਟਨ ਤੁਸੀਂ ਆਪ ਦਬਾਓ। | trip dileet karan laee, dekh ke dileet batan tuseem aap dabaao |
| voice.agent:EDIT_UNSUPPORTED_REPLY | I can't change an existing trip by voice yet. You can edit it on the trip screen with Swap or Optimize Day, add a place from the map with Add to Itinerary, or I can plan a new trip. | ਮੌਜੂਦਾ ਟ੍ਰਿਪ ਹਾਲੇ ਆਵਾਜ਼ ਨਾਲ ਨਹੀਂ ਬਦਲੀ ਜਾ ਸਕਦੀ। ਟ੍ਰਿਪ ਸਕ੍ਰੀਨ 'ਤੇ ਸਵੈਪ ਜਾਂ ਓਪਟੀਮਾਈਜ਼ ਡੇ ਵਰਤੋ, ਮੈਪ ਤੋਂ ਥਾਂ ਜੋੜੋ, ਜਾਂ ਨਵੀਂ ਟ੍ਰਿਪ ਪਲਾਨ ਕਰੀਏ। | maujoodaa trip haale aavaaj naal naheem badalee jaa sakadee trip sakreen 'te savaip jaam opateemaaeej de varato, maip tom thaam joro, jaam naveem trip palaan kareee |
| voice.agent:FALLBACK_BY_LANG | Sorry, I didn't get that. Please say it again. | ਸੌਰੀ, ਸਮਝ ਨਹੀਂ ਆਇਆ। ਦੁਬਾਰਾ ਦੱਸੋ। | sauree, samajh naheem aaiaa dubaaraa dso |
| voice.agent:NOTHING_CHANGED | Okay, nothing changed. | ਠੀਕ ਹੈ, ਕੁਝ ਨਹੀਂ ਬਦਲਿਆ। | theek hai, kujh naheem badaliaa |
| voice.agent:NOTHING_TO_CONFIRM | There's nothing to confirm right now. | ਹਾਲੇ ਕਨਫ਼ਰਮ ਕਰਨ ਵਾਲਾ ਕੁਝ ਨਹੀਂ। | haale kanapharam karan vaalaa kujh naheem |
| voice.agent:ORIGIN_SKIPPED | Okay, without a starting city. | ਠੀਕ ਹੈ, ਚੱਲਣ ਵਾਲਾ ਸ਼ਹਿਰ ਲਏ ਬਿਨਾਂ ਕਰਦੇ ਆਂ। | theek hai, chlan vaalaa sahir lae binaam karade aam |
| voice.agent:PLAN_ACCEPTED | Okay, we'll start from the checked plan. | ਠੀਕ ਹੈ, ਚੈੱਕ ਕੀਤੇ ਪਲਾਨ ਤੋਂ ਸ਼ੁਰੂ ਕਰੀਏ। | theek hai, chaik keete palaan tom suroo kareee |
| voice.agent:PLAN_OFFER | There's a checked plan for {name}. Shall we start with it? | {name} ਲਈ ਇੱਕ ਚੈੱਕ ਕੀਤਾ ਪਲਾਨ ਹੈ। ਉਸ ਤੋਂ ਸ਼ੁਰੂ ਕਰੀਏ? | {name} laee ik chaik keetaa palaan hai us tom suroo kareee? |
| voice.agent:READY_REPLY | All details are on the review page. Check them and tap Proceed, or say yes. | ਸਾਰੇ ਵੇਰਵੇ ਰਿਵਿਊ ਪੇਜ 'ਤੇ ਨੇ। ਦੇਖ ਕੇ ਪ੍ਰੋਸੀਡ ਦਬਾਓ, ਜਾਂ ਹਾਂ ਕਹੋ। | saare verave rivioo pej 'te ne dekh ke proseed dabaao, jaam haam kaho |
| voice.agent:REPLACED_NOTE | I dropped the previous trip draft. | ਪੁਰਾਣਾ ਟ੍ਰਿਪ ਡ੍ਰਾਫ਼ਟ ਹਟਾ ਦਿੱਤਾ। | puraanaa trip draaphat hataa ditaa |
| voice.agent:TRY_LATER_REPLY | I can't answer right now, please try again in a little while. | ਹਾਲੇ ਨਹੀਂ ਦੱਸ ਸਕਦੇ, ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਕੋਸ਼ਿਸ਼ ਕਰੋ। | haale naheem ds sakade, thorhee der baaad kosis karo |
| voice.agent:UNCLEAR_REPLY | Samajh nahi aaya, phir se boliye. | ਸਮਝ ਨਹੀਂ ਆਇਆ, ਦੁਬਾਰਾ ਦੱਸੋ। | samajh naheem aaiaa, dubaaraa dso |
| voice.booking_voice:AGE_GUESS | Is the age {age}? Is that right? | ਉਮਰ {age}? | umar {age}? |
| voice.booking_voice:AIRLINE_ASK | {name} airline? Is that right? | {name} ਏਅਰਲਾਈਨ? | {name} earalaaeen? |
| voice.booking_voice:DECIDE_OFFER | Shall I take it as 'you decide'? | ਇਸਨੂੰ 'ਤੁਸੀਂ ਹੀ ਦੇਖ ਲਓ' ਮੰਨ ਲਈਏ? | isanoon 'tuseem hee dekh lao' mnn laeee? |
| voice.booking_voice:NAME_UNCLEAR | I didn't get the name. Please say it again, or type it on the screen. | ਨਾਂ ਸਮਝ ਨਹੀਂ ਆਇਆ। ਦੁਬਾਰਾ ਦੱਸੋ, ਜਾਂ ਸਕ੍ਰੀਨ 'ਤੇ ਟਾਈਪ ਕਰੋ। | naam samajh naheem aaiaa dubaaraa dso, jaam sakreen 'te taaeep karo |
| voice.booking_voice:NO_TRIP | Please open a trip first. | ਪਹਿਲਾਂ ਕੋਈ ਟ੍ਰਿਪ ਖੋਲ੍ਹੋ। | pahilaam koee trip kholho |
| voice.booking_voice:RESUMED | Continuing the booking: | ਬੁਕਿੰਗ ਅੱਗੇ ਚਲਾਉਂਦੇ ਆਂ: | buking age chalaaumde aam: |
| voice.booking_voice:SAY_NAME | Please say the correct name. | ਸਹੀ ਨਾਂ ਦੱਸੋ। | sahee naam dso |
| voice.booking_voice:SCREEN_HINT | You can also tap a button on the screen. | ਸਕ੍ਰੀਨ ਵਾਲਾ ਬਟਨ ਵੀ ਦਬਾ ਸਕਦੇ ਓ। | sakreen vaalaa batan vee dabaa sakade o |
| voice.booking_voice:TYPE_HINT | You can also type it on the screen. | ਸਕ੍ਰੀਨ 'ਤੇ ਟਾਈਪ ਵੀ ਕਰ ਸਕਦੇ ਓ। | sakreen 'te taaeep vee kar sakade o |
| voice.booking_voice:TYPE_ONLY | Please type it on the screen. | ਸਕ੍ਰੀਨ 'ਤੇ ਟਾਈਪ ਕਰੋ। | sakreen 'te taaeep karo |
| voice.booking_voice:UNCLEAR | I didn't get that. | ਸਮਝ ਨਹੀਂ ਆਇਆ। | samajh naheem aaiaa |
| voice.draft:AREA_GIVE_UP | I couldn't find {name} either, so we'll go on without an area. | {name} ਵੀ ਨਹੀਂ ਲੱਭਿਆ, ਇਸ ਲਈ ਏਰੀਆ ਛੱਡ ਕੇ ਕਰਦੇ ਆਂ। | {name} vee naheem lbhiaa, is laee ereeaa chhd ke karade aam |
| voice.draft:AREA_RETRY | I couldn't find {name} near {city}. Say the area again, or say skip? | {city} ਨੇੜੇ {name} ਨਹੀਂ ਲੱਭਿਆ। ਏਰੀਆ ਦੁਬਾਰਾ ਦੱਸੋ, ਜਾਂ ਸਕਿੱਪ ਕਹੋ? | {city} nere {name} naheem lbhiaa ereeaa dubaaraa dso, jaam sakip kaho? |
| voice.draft:NEAR_AREA | , near {area} | , {area} ਦੇ ਨੇੜੇ | , {area} de nere |
| voice.draft:ORIGIN_CHECK | Starting from {name}? Is that right? | {name} ਤੋਂ ਚੱਲਣਾ ਹੈ? | {name} tom chlanaa hai? |
| voice.draft:ORIGIN_GIVE_UP | I couldn't find {name} either, so we'll go on without a starting city. | {name} ਵੀ ਨਹੀਂ ਲੱਭਿਆ, ਇਸ ਲਈ ਚੱਲਣ ਵਾਲਾ ਸ਼ਹਿਰ ਛੱਡ ਕੇ ਕਰਦੇ ਆਂ। | {name} vee naheem lbhiaa, is laee chlan vaalaa sahir chhd ke karade aam |
| voice.draft:ORIGIN_RETRY | I couldn't find {name}. Say it again, or say skip? | {name} ਨਹੀਂ ਲੱਭਿਆ। ਦੁਬਾਰਾ ਦੱਸੋ, ਜਾਂ ਸਕਿੱਪ ਕਹੋ? | {name} naheem lbhiaa dubaaraa dso, jaam sakip kaho? |
| voice.draft:ORIGIN_SAME | Starting from {name} and going to {name}? Is that right? | {name} ਤੋਂ {name} ਹੀ ਜਾਣਾ ਹੈ? | {name} tom {name} hee jaanaa hai? |
| voice.draft:OWN_PURPOSE | for your {text} | ਤੁਹਾਡੇ {text} ਲਈ | tuhaade {text} laee |
| voice.draft:READBACK | {start} to {end}, {nights}{why}. Is that right? | {start} ਤੋਂ {end}, {nights}{why}। ਠੀਕ ਹੈ? | {start} tom {end}, {nights}{why} theek hai? |
| voice.draft:READBACK_FROM | {frm} to {to}, {start} to {end}, {nights}, {who}{why}. Is that right? | {frm} ਤੋਂ {to}, {start} ਤੋਂ {end}, {nights}, {who}{why}। ਠੀਕ ਹੈ? | {frm} tom {to}, {start} tom {end}, {nights}, {who}{why} theek hai? |
| voice.draft:SUMMARY | {dest}{origin}, {start} to {end}, {who}, budget ₹{budget:,}. Confirm saves what's on the review page. A trip can't be undone by voice. | {dest}{origin}, {start} ਤੋਂ {end}, {who}, ਬਜਟ ₹{budget:,}। ਕਨਫ਼ਰਮ ਕਰੋਗੇ ਤਾਂ ਰਿਵਿਊ ਪੇਜ ਵਾਲੇ ਵੇਰਵੇ ਸੇਵ ਹੋਣਗੇ। ਆਵਾਜ਼ ਨਾਲ ਟ੍ਰਿਪ ਵਾਪਸ ਨਹੀਂ ਲਈ ਜਾ ਸਕਦੀ। | {dest}{origin}, {start} tom {end}, {who}, bajat ₹{budget:,} kanapharam karoge taam rivioo pej vaale verave sev honage aavaaj naal trip vaapas naheem laee jaa sakadee |
| voice.pages:NO_TRIP_REPLY | No trip is open, opening your trips. | ਕੋਈ ਟ੍ਰਿਪ ਖੁੱਲ੍ਹੀ ਨਹੀਂ, ਤੁਹਾਡੀਆਂ ਟ੍ਰਿਪਾਂ ਖੋਲ੍ਹਦੇ ਆਂ। | koee trip khulhee naheem, tuhaadeeaam tripaam kholhade aam |
| voice.pages:WHICH_PAGE_REPLY | Which page should I open? | ਕਿਹੜਾ ਪੇਜ ਖੋਲ੍ਹੀਏ? | kihraa pej kholheee? |
| voice.pipeline:EMPTY_BY_LANG | I didn't hear anything. Please say it again. | ਕੁਝ ਸੁਣਿਆ ਨਹੀਂ। ਦੁਬਾਰਾ ਦੱਸੋ। | kujh suniaa naheem dubaaraa dso |
| voice.tools.actions:ASK_WHICH | Which one: {names}? | ਕਿਹੜਾ: {names}? | kihraa: {names}? |
| voice.tools.actions:DAY_TAG | {title} (day {n}) | {title} (ਦਿਨ {n}) | {title} (din {n}) |
| voice.tools.lookups:DAY_ON | On {day} {mon} | {day} {mon} ਨੂੰ | {day} {mon} noon |
| voice.tools.lookups:MAPS_UNAVAILABLE | Map search isn't available right now. | ਮੈਪ ਸਰਚ ਹਾਲੇ ਉਪਲਬਧ ਨਹੀਂ। | maip sarach haale upalabadh naheem |
| voice.tools.lookups:NEARBY_FOUND | {Plural} {where}: {names}. Showing them on the map. | {where} ਇਹ {Plural} ਲੱਭੇ: {names}। ਮੈਪ 'ਤੇ ਦਿਖਾ ਰਹੇ ਆਂ। | {where} ih {Plural} lbhe: {names} maip 'te dikhaa rahe aam |
| voice.tools.lookups:NEARBY_NONE | I couldn't find {plural} {where}. | {where} ਕੋਈ {plural} ਨਹੀਂ ਲੱਭੇ। | {where} koee {plural} naheem lbhe |
| voice.tools.lookups:NO_LOCATION | I couldn't get your location. Please turn location on. | ਤੁਹਾਡੀ ਲੋਕੇਸ਼ਨ ਨਹੀਂ ਮਿਲੀ। ਲੋਕੇਸ਼ਨ ਚਾਲੂ ਕਰੋ। | tuhaadee lokesan naheem milee lokesan chaaloo karo |
| voice.tools.lookups:NO_SUCH_TRIP | I couldn't find a trip like that. | ਇਹੋ ਜਿਹੀ ਟ੍ਰਿਪ ਨਹੀਂ ਦਿਸੀ। | iho jihee trip naheem disee |
| voice.tools.lookups:RAIN_CHANCE | {p}% chance of rain | ਮੀਂਹ ਦੇ ਆਸਾਰ {p}% | meemh de aasaar {p}% |
| voice.tools.lookups:ROUTE_NONE_STRAIGHT | {unavailable} In a straight line it's {straight}. | {unavailable} ਸਿੱਧੀ ਦੂਰੀ {straight}। | {unavailable} sidhee dooree {straight} |
| voice.tools.lookups:ROUTE_UNAVAILABLE | Routes aren't available right now. | ਰੂਟ ਹਾਲੇ ਨਹੀਂ ਮਿਲ ਰਿਹਾ। | root haale naheem mil rihaa |
| voice.tools.lookups:TEMP_HIGH | high {t}°C | ਵੱਧ ਤੋਂ ਵੱਧ ਤਾਪਮਾਨ {t}°C | vdh tom vdh taapamaan {t}°C |
| voice.tools.lookups:TRAVEL_REPLY | {name} is {dist} from your location, {dur} {words}. | {name} ਤੁਹਾਡੀ ਲੋਕੇਸ਼ਨ ਤੋਂ {dist}, {words} {dur} ਲੱਗਣਗੇ। | {name} tuhaadee lokesan tom {dist}, {words} {dur} lganage |
| voice.tools.lookups:WEATHER_REPLY | {when} in {name}: {parts}. | {when} {name} ਵਿੱਚ {parts}। | {when} {name} vich {parts} |
| voice.tools.lookups:WHERE_HERE | around you | ਤੁਹਾਡੇ ਆਸੇ-ਪਾਸੇ | tuhaade aase-paase |
| voice.tools.lookups:WHERE_NEAR | near {spoken} | {spoken} ਦੇ ਨੇੜੇ | {spoken} de nere |
| voice.tools.lookups:WHICH_MONTH | the {mo} one | {mo} ਮਹੀਨੇ ਵਾਲੀ | {mo} maheene vaalee |
| voice.tools.smart:ONE_STOP | one stop | ਇੱਕ ਥਾਂ | ik thaam |
| booking_flow:ERRORS[services_empty] | Pick at least one: flight, train or hotel. | ਫ਼ਲਾਈਟ, ਟ੍ਰੇਨ, ਹੋਟਲ: ਘੱਟੋ-ਘੱਟ ਇੱਕ ਚੁਣੋ। | phalaaeet, tren, hotal: ghto-ght ik chuno |
| booking_flow:ERRORS[choice_invalid] | I didn't get that. | ਸਮਝ ਨਹੀਂ ਆਇਆ। | samajh naheem aaiaa |
| booking_flow:ERRORS[name_invalid] | A name can only have letters, 2 to 60 of them. | ਨਾਂ ਵਿੱਚ ਸਿਰਫ਼ ਅੱਖਰ ਹੋਣ, 2 ਤੋਂ 60। | naam vich siraph akhar hon, 2 tom 60 |
| booking_flow:ERRORS[name_script] | Please write the name in English or Hindi. | ਨਾਂ ਪੰਜਾਬੀ, ਅੰਗਰੇਜ਼ੀ ਜਾਂ ਹਿੰਦੀ ਵਿੱਚ ਲਿਖੋ। | naam pnjaabee, angarejee jaam hindee vich likho |
| booking_flow:ERRORS[airline_invalid] | Please say the airline's name in letters only. | ਏਅਰਲਾਈਨ ਦਾ ਨਾਂ ਸਿਰਫ਼ ਅੱਖਰਾਂ ਵਿੱਚ ਦੱਸੋ। | earalaaeen daa naam siraph akharaam vich dso |
| booking_flow:ERRORS[airline_script] | Please write the airline's name in English or Hindi. | ਏਅਰਲਾਈਨ ਦਾ ਨਾਂ ਪੰਜਾਬੀ, ਅੰਗਰੇਜ਼ੀ ਜਾਂ ਹਿੰਦੀ ਵਿੱਚ ਲਿਖੋ। | earalaaeen daa naam pnjaabee, angarejee jaam hindee vich likho |
| booking_flow:ERRORS[airline_name_needed] | Which airline? | ਕਿਹੜੀ ਏਅਰਲਾਈਨ? | kihree earalaaeen? |
| booking_flow:ERRORS[age_mismatch] | Check and confirm ages that differ from the trip’s adult and child categories. | ਟ੍ਰਿਪ ਦੇ ਵੱਡਿਆਂ ਤੇ ਬੱਚਿਆਂ ਦੀ ਗਿਣਤੀ ਨਾਲ ਨਾ ਮਿਲਦੀਆਂ ਉਮਰਾਂ ਦੇਖ ਕੇ ਕਨਫ਼ਰਮ ਕਰੋ। | trip de vdiaam te bchiaam dee ginatee naal naa miladeeaam umaraam dekh ke kanapharam karo |
| booking_flow:ERRORS[age_invalid] | Please give an age as a whole number from 0 to 110. | ਉਮਰ 0 ਤੋਂ 110 ਵਿਚਕਾਰ ਪੂਰੀ ਗਿਣਤੀ ਵਿੱਚ ਦੱਸੋ। | umar 0 tom 110 vichakaar pooree ginatee vich dso |
| booking_flow:ERRORS[rooms_invalid] | Rooms can be 1 to 9. | ਕਮਰੇ 1 ਤੋਂ 9 ਹੋ ਸਕਦੇ ਨੇ। | kamare 1 tom 9 ho sakade ne |
| booking_flow:ERRORS[phone_invalid] | That number doesn't look right. Please give a 10-digit mobile number starting with 6, 7, 8 or 9. | ਇਹ ਨੰਬਰ ਠੀਕ ਨਹੀਂ। 6, 7, 8 ਜਾਂ 9 ਨਾਲ ਸ਼ੁਰੂ ਹੁੰਦਾ 10 ਅੰਕਾਂ ਦਾ ਮੋਬਾਈਲ ਨੰਬਰ ਦੱਸੋ। | ih nnbar theek naheem 6, 7, 8 jaam 9 naal suroo hundaa 10 ankaam daa mobaaeel nnbar dso |
| booking_flow:ERRORS[decide_not_allowed] | I need this one from you. | ਇਹ ਤੁਹਾਨੂੰ ਹੀ ਦੱਸਣਾ ਪਵੇਗਾ। | ih tuhaanoon hee dsanaa pavegaa |
| booking_flow:ERRORS[stale] | This question has changed. | ਇਹ ਸਵਾਲ ਬਦਲ ਗਿਆ ਹੈ। | ih savaal badal giaa hai |
| booking_flow:ERRORS[trip_past] | This trip is already over. | ਇਹ ਟ੍ਰਿਪ ਖ਼ਤਮ ਹੋ ਚੁੱਕੀ ਹੈ। | ih trip khatam ho chukee hai |
| booking_flow:ERRORS[save_failed] | The request couldn't be saved. Please try again in a little while. | ਰਿਕੁਐਸਟ ਸੇਵ ਨਹੀਂ ਹੋਈ। ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ। | rikuaisat sev naheem hoee thorhee der baaad dubaaraa kosis karo |
| booking_flow:ERRORS[no_travellers] | This trip has no travellers. | ਇਸ ਟ੍ਰਿਪ ਵਿੱਚ ਕੋਈ ਮੁਸਾਫ਼ਰ ਨਹੀਂ। | is trip vich koee musaaphar naheem |
| booking_flow:PROMPTS[services] | Flight, train or hotel? Pick one or more. | ਫ਼ਲਾਈਟ, ਟ੍ਰੇਨ, ਹੋਟਲ: ਕੀ ਚਾਹੀਦਾ? ਇੱਕ ਜਾਂ ਵੱਧ ਦੱਸੋ। | phalaaeet, tren, hotal: kee chaaheedaa? ik jaam vdh dso |
| booking_flow:PROMPTS[flight_time] | What time for the flight? Morning, afternoon, evening or night? | ਫ਼ਲਾਈਟ ਕਿਹੜੇ ਵੇਲੇ? ਸਵੇਰੇ, ਦੁਪਹਿਰੇ, ਸ਼ਾਮੀਂ, ਰਾਤੀਂ? | phalaaeet kihre vele? savere, dupahire, saameem, raateem? |
| booking_flow:PROMPTS[flight_airline] | Any particular airline, or the cheapest? | ਕੋਈ ਖ਼ਾਸ ਏਅਰਲਾਈਨ ਚਾਹੀਦੀ, ਜਾਂ ਸਭ ਤੋਂ ਸਸਤੀ ਚੱਲੇਗੀ? | koee khaas earalaaeen chaaheedee, jaam sabh tom sasatee chlegee? |
| booking_flow:PROMPTS[train_class] | Which train class? Sleeper, 3AC, 2AC or 1AC? | ਟ੍ਰੇਨ ਵਿੱਚ ਕਿਹੜੀ ਕਲਾਸ? ਸਲੀਪਰ, 3AC, 2AC, ਜਾਂ 1AC? | tren vich kihree kalaas? saleepar, 3AC, 2AC, jaam 1AC? |
| booking_flow:PROMPTS[train_time] | What time for the train? Morning, afternoon, evening or night? | ਟ੍ਰੇਨ ਕਿਹੜੇ ਵੇਲੇ? ਸਵੇਰੇ, ਦੁਪਹਿਰੇ, ਸ਼ਾਮੀਂ, ਰਾਤੀਂ? | tren kihre vele? savere, dupahire, saameem, raateem? |
| booking_flow:PROMPTS[train_tatkal] | Is Tatkal okay? | ਤਤਕਾਲ ਚੱਲੇਗਾ? | tatakaal chlegaa? |
| booking_flow:PROMPTS[hotel_type] | What kind of hotel? Budget, 3-star or 4-star and above? | ਕਿਹੋ ਜਿਹਾ ਹੋਟਲ? ਬਜਟ, 3-ਸਟਾਰ, ਜਾਂ 4-ਸਟਾਰ ਤੇ ਉੱਤੇ? | kiho jihaa hotal? bajat, 3-sataar, jaam 4-sataar te ute? |
| booking_flow:PROMPTS[hotel_rooms] | How many rooms? 1 to 9. | ਕਿੰਨੇ ਕਮਰੇ? 1 ਤੋਂ 9। | kinne kamare? 1 tom 9 |
| booking_flow:PROMPTS[name_adult] | Traveller {n}'s name? | ਮੁਸਾਫ਼ਰ {n} ਦਾ ਨਾਂ ਕੀ ਹੈ? | musaaphar {n} daa naam kee hai? |
| booking_flow:PROMPTS[name_child] | Child {n}'s name? | ਬੱਚੇ {n} ਦਾ ਨਾਂ ਕੀ ਹੈ? | bche {n} daa naam kee hai? |
| booking_flow:PROMPTS[travellers_intro] | Now the travellers' names and ages. | ਹੁਣ ਮੁਸਾਫ਼ਰਾਂ ਦੇ ਨਾਂ ਤੇ ਉਮਰ ਦੱਸੋ। | hun musaapharaam de naam te umar dso |
| booking_flow:PROMPTS[age] | How old is {name}? | {name} ਦੀ ਉਮਰ ਕਿੰਨੀ? | {name} dee umar kinnee? |
| booking_flow:PROMPTS[age_child_check] | {name} is {age}? This is a child's place. Is that right? | {name} ਦੀ ਉਮਰ {age} ਹੈ? ਇਹ ਬੱਚੇ ਦੀ ਸੀਟ ਹੈ। ਠੀਕ? | {name} dee umar {age} hai? ih bche dee seet hai theek? |
| booking_flow:PROMPTS[age_adult_check] | {name} is {age}? This is an adult's place. Is that right? | {name} ਦੀ ਉਮਰ {age} ਹੈ? ਇਹ ਵੱਡੇ ਦੀ ਸੀਟ ਹੈ। ਠੀਕ? | {name} dee umar {age} hai? ih vde dee seet hai theek? |
| booking_flow:PROMPTS[phone] | Please give one mobile number, 10 digits. | 10 ਅੰਕਾਂ ਦਾ ਮੋਬਾਈਲ ਨੰਬਰ ਦੱਸੋ। | 10 ankaam daa mobaaeel nnbar dso |
| booking_flow:PROMPTS[phone_ok] | Number: {digits}. Is that right? | ਨੰਬਰ: {digits}। ਠੀਕ ਹੈ? | nnbar: {digits} theek hai? |
| booking_flow:PROMPTS[review] | Is that right? | ਠੀਕ ਹੈ ਨਾ? | theek hai naa? |
| booking_flow:PROMPTS[review_screen] | Please check the details. | ਵੇਰਵੇ ਦੇਖੋ। | verave dekho |
| booking_flow:PROMPTS[change] | What should I change? Flight, train, hotel, travellers or phone? | ਕੀ ਬਦਲਣਾ ਹੈ? ਫ਼ਲਾਈਟ, ਟ੍ਰੇਨ, ਹੋਟਲ, ਮੁਸਾਫ਼ਰ, ਜਾਂ ਫ਼ੋਨ? | kee badalanaa hai? phalaaeet, tren, hotal, musaaphar, jaam phon? |
| booking_flow:_SPOKEN[morning] | morning | ਸਵੇਰੇ | savere |
| booking_flow:_SPOKEN[afternoon] | afternoon | ਦੁਪਹਿਰੇ | dupahire |
| booking_flow:_SPOKEN[evening] | evening | ਸ਼ਾਮੀਂ | saameem |
| booking_flow:_SPOKEN[night] | night | ਰਾਤੀਂ | raateem |
| booking_flow:_SPOKEN[any] | any | ਕਿਸੇ ਵੀ ਵੇਲੇ | kise vee vele |
| booking_flow:_SPOKEN[SL] | sleeper | ਸਲੀਪਰ | saleepar |
| booking_flow:_SPOKEN[3A] | 3AC | 3AC | 3AC |
| booking_flow:_SPOKEN[2A] | 2AC | 2AC | 2AC |
| booking_flow:_SPOKEN[1A] | 1AC | 1AC | 1AC |
| booking_flow:_SPOKEN[budget] | budget | ਬਜਟ | bajat |
| booking_flow:_SPOKEN[3star] | 3-star | 3-ਸਟਾਰ | 3-sataar |
| booking_flow:_SPOKEN[4plus] | 4-star or above | 4-ਸਟਾਰ ਜਾਂ ਉੱਤੇ | 4-sataar jaam ute |
| booking_flow:_SPOKEN[cheapest] | cheapest | ਸਭ ਤੋਂ ਸਸਤੀ | sabh tom sasatee |
| booking_flow:_SPOKEN[tatkal_yes] | Tatkal okay | ਤਤਕਾਲ ਚੱਲੇਗਾ | tatakaal chlegaa |
| booking_flow:_SPOKEN[tatkal_no] | no Tatkal | ਤਤਕਾਲ ਨਹੀਂ | tatakaal naheem |
| booking_flow:_SPOKEN[room] | room | ਕਮਰਾ | kamaraa |
| booking_flow:_SPOKEN[rooms] | rooms | ਕਮਰੇ | kamare |
| booking_flow:_SPOKEN[traveller] | traveller | ਮੁਸਾਫ਼ਰ | musaaphar |
| booking_flow:_SPOKEN[travellers] | travellers | ਮੁਸਾਫ਼ਰ | musaaphar |
| booking_flow:_SPOKEN[consent] | Details go to our booking partner. | ਵੇਰਵੇ ਸਾਡੇ ਬੁਕਿੰਗ ਪਾਰਟਨਰ ਨੂੰ ਜਾਣਗੇ। | verave saade buking paaratanar noon jaanage |
| voice.draft:PROBLEMS[place_not_found] | I couldn't find {name} in India. Which place? | {name} ਭਾਰਤ ਵਿੱਚ ਨਹੀਂ ਲੱਭਿਆ। ਕਿਹੜੀ ਥਾਂ? | {name} bhaarat vich naheem lbhiaa kihree thaam? |
| voice.draft:PROBLEMS[date_unclear] | I didn't get the date. | ਤਰੀਕ ਸਮਝ ਨਹੀਂ ਆਈ। | tareek samajh naheem aaee |
| voice.draft:PROBLEMS[days_range] | A trip can be 1 to 30 days. | ਟ੍ਰਿਪ 1 ਤੋਂ 30 ਦਿਨਾਂ ਦੀ ਹੋ ਸਕਦੀ ਹੈ। | trip 1 tom 30 dinaam dee ho sakadee hai |
| voice.draft:PROBLEMS[past_date] | That date has passed. Please say a future date. | ਉਹ ਤਰੀਕ ਲੰਘ ਗਈ। ਆਉਣ ਵਾਲੀ ਤਰੀਕ ਦੱਸੋ। | uh tareek lngh gaee aaun vaalee tareek dso |
| voice.draft:PROBLEMS[too_far_ahead] | Trips can start at most a year ahead. | ਟ੍ਰਿਪ ਵੱਧ ਤੋਂ ਵੱਧ ਇੱਕ ਸਾਲ ਪਹਿਲਾਂ ਪਲਾਨ ਹੋ ਸਕਦੀ ਹੈ। | trip vdh tom vdh ik saal pahilaam palaan ho sakadee hai |
| voice.draft:PROBLEMS[end_before_start] | The end date is before the start date. | ਆਖ਼ਰੀ ਤਰੀਕ ਸ਼ੁਰੂ ਵਾਲੀ ਤਰੀਕ ਤੋਂ ਪਹਿਲਾਂ ਦੀ ਹੈ। | aakharee tareek suroo vaalee tareek tom pahilaam dee hai |
| voice.draft:PROBLEMS[too_long] | A trip can be at most 30 days. | ਟ੍ਰਿਪ ਵੱਧ ਤੋਂ ਵੱਧ 30 ਦਿਨਾਂ ਦੀ। | trip vdh tom vdh 30 dinaam dee |
| voice.draft:PROBLEMS[start_first] | Please tell me the start date first. | ਪਹਿਲਾਂ ਸ਼ੁਰੂ ਵਾਲੀ ਤਰੀਕ ਦੱਸੋ। | pahilaam suroo vaalee tareek dso |
| voice.draft:PROBLEMS[adults_min] | At least one adult must travel. | ਘੱਟੋ-ਘੱਟ ਇੱਕ ਵੱਡਾ ਬੰਦਾ ਚਾਹੀਦਾ। | ghto-ght ik vdaa bndaa chaaheedaa |
| voice.draft:PROBLEMS[children_unclear] | I didn't get the number of children. | ਬੱਚਿਆਂ ਦੀ ਗਿਣਤੀ ਸਮਝ ਨਹੀਂ ਆਈ। | bchiaam dee ginatee samajh naheem aaee |
| voice.draft:PROBLEMS[too_many] | A trip can have at most {n} travelers. | ਇੱਕ ਟ੍ਰਿਪ ਵਿੱਚ ਵੱਧ ਤੋਂ ਵੱਧ {n} ਮੁਸਾਫ਼ਰ। | ik trip vich vdh tom vdh {n} musaaphar |
| voice.draft:PROBLEMS[budget_unclear] | I didn't get the budget. | ਬਜਟ ਸਮਝ ਨਹੀਂ ਆਇਆ। | bajat samajh naheem aaiaa |
| voice.draft:PROBLEMS[budget_min] | The budget must be at least ₹{n:,}. | ਬਜਟ ਘੱਟੋ-ਘੱਟ ₹{n:,} ਚਾਹੀਦਾ। | bajat ghto-ght ₹{n:,} chaaheedaa |
| voice.draft:PURPOSE_WORDS[leisure] | for a holiday | ਘੁੰਮਣ ਲਈ | ghunman laee |
| voice.draft:PURPOSE_WORDS[business] | for work | ਕੰਮ ਲਈ | knm laee |
| voice.draft:PURPOSE_WORDS[event] | for an event | ਇੱਕ ਪ੍ਰੋਗਰਾਮ ਲਈ | ik progaraam laee |
| voice.draft:PURPOSE_WORDS[pilgrimage] | for a pilgrimage | ਦਰਸ਼ਨ ਲਈ | darasan laee |
| voice.draft:PURPOSE_WORDS[other] | for the reason you gave | ਤੁਹਾਡੇ ਦੱਸੇ ਕੰਮ ਲਈ | tuhaade dse knm laee |
| voice.draft:QUESTIONS[destination] | Where do you want to go? | ਕਿੱਥੇ ਜਾਣਾ ਹੈ? | kithe jaanaa hai? |
| voice.draft:QUESTIONS[start_date] | From which date to which date? | ਕਿਹੜੀ ਤਰੀਕ ਤੋਂ ਕਿਹੜੀ ਤਰੀਕ ਤੱਕ? | kihree tareek tom kihree tareek tk? |
| voice.draft:QUESTIONS[end_date] | Until which date? | ਕਿਹੜੀ ਤਰੀਕ ਤੱਕ? | kihree tareek tk? |
| voice.draft:QUESTIONS[adults] | How many adults are going? | ਕਿੰਨੇ ਵੱਡੇ ਬੰਦੇ? | kinne vde bnde? |
| voice.draft:QUESTIONS[children] | Any children coming along? | ਬੱਚੇ ਨਾਲ ਨੇ? | bche naal ne? |
| voice.draft:QUESTIONS[budget_inr] | What's the total budget? | ਕੁੱਲ ਬਜਟ ਕਿੰਨਾ? | kul bajat kinnaa? |
| voice.draft:QUESTIONS[origin_city] | Where are you starting from? | ਕਿਹੜੇ ਸ਼ਹਿਰ ਤੋਂ ਚੱਲੋਗੇ? | kihre sahir tom chloge? |
| voice.draft:QUESTIONS[purpose] | What's the trip for? A holiday, work or business, an event like a hackathon, a pilgrimage, or something else? | ਟ੍ਰਿਪ ਕਾਹਦੇ ਲਈ? ਘੁੰਮਣ, ਕੰਮ, ਹੈਕਾਥਾਨ ਵਰਗਾ ਪ੍ਰੋਗਰਾਮ, ਦਰਸ਼ਨ, ਜਾਂ ਹੋਰ ਕੁਝ? | trip kaahade laee? ghunman, knm, haikaathaan varagaa progaraam, darasan, jaam hor kujh? |
| voice.draft:QUESTIONS[base_area] | Which area will you mostly be in? For example Electronic City. | ਜ਼ਿਆਦਾ ਕਿਹੜੇ ਏਰੀਆ ਵਿੱਚ ਰਹੋਗੇ? ਜਿਵੇਂ ਇਲੈਕਟ੍ਰਾਨਿਕ ਸਿਟੀ। | jiaadaa kihre ereeaa vich rahoge? jivem ilaikatraanik sitee |
| voice.pages:CONFIRM[home] | Opened home. | ਹੋਮ ਖੋਲ੍ਹ ਦਿੱਤਾ। | hom kholh ditaa |
| voice.pages:CONFIRM[my_trips] | Opened your trips. | ਤੁਹਾਡੀਆਂ ਟ੍ਰਿਪਾਂ ਖੋਲ੍ਹ ਦਿੱਤੀਆਂ। | tuhaadeeaam tripaam kholh diteeaam |
| voice.pages:CONFIRM[trip] | Opened your trip. | ਤੁਹਾਡੀ ਟ੍ਰਿਪ ਖੋਲ੍ਹ ਦਿੱਤੀ। | tuhaadee trip kholh ditee |
| voice.pages:CONFIRM[itinerary] | Opened your itinerary. | ਇਟਿਨਰਰੀ ਖੋਲ੍ਹ ਦਿੱਤੀ। | itinararee kholh ditee |
| voice.pages:CONFIRM[itinerary_day] | Opened day {n}. | ਦਿਨ {n} ਖੋਲ੍ਹ ਦਿੱਤਾ। | din {n} kholh ditaa |
| voice.pages:CONFIRM[map] | Opened the map. | ਮੈਪ ਖੋਲ੍ਹ ਦਿੱਤਾ। | maip kholh ditaa |
| voice.pages:CONFIRM[food] | Opened food places. | ਖਾਣ ਵਾਲੀਆਂ ਥਾਵਾਂ ਖੋਲ੍ਹ ਦਿੱਤੀਆਂ। | khaan vaaleeaam thaavaam kholh diteeaam |
| voice.pages:CONFIRM[rides] | Opened rides. | ਰਾਈਡਾਂ ਖੋਲ੍ਹ ਦਿੱਤੀਆਂ। | raaeedaam kholh diteeaam |
| voice.pages:CONFIRM[expenses] | Opened your expenses. | ਖ਼ਰਚੇ ਖੋਲ੍ਹ ਦਿੱਤੇ। | kharache kholh dite |
| voice.pages:CONFIRM[explore] | Opened explore. | ਐਕਸਪਲੋਰ ਖੋਲ੍ਹ ਦਿੱਤਾ। | aikasapalor kholh ditaa |
| voice.pages:CONFIRM[guide] | Opened the tour guide. | ਟੂਰ ਗਾਈਡ ਖੋਲ੍ਹ ਦਿੱਤਾ। | toor gaaeed kholh ditaa |
| voice.pages:CONFIRM[saved_places] | Opened your saved places. | ਸੇਵ ਕੀਤੀਆਂ ਥਾਵਾਂ ਖੋਲ੍ਹ ਦਿੱਤੀਆਂ। | sev keeteeaam thaavaam kholh diteeaam |
| voice.pages:CONFIRM[more] | Opened more options. | ਹੋਰ ਆਪਸ਼ਨ ਖੋਲ੍ਹ ਦਿੱਤੇ। | hor aapasan kholh dite |
| voice.pages:CONFIRM[plan_trip] | Opened a new trip. | ਨਵੀਂ ਟ੍ਰਿਪ ਖੋਲ੍ਹ ਦਿੱਤੀ। | naveem trip kholh ditee |
| voice.tools.actions:CATEGORY_WORD[food] | food | ਖਾਣਾ | khaanaa |
| voice.tools.actions:CATEGORY_WORD[transport] | transport | ਸਫ਼ਰ | saphar |
| voice.tools.actions:CATEGORY_WORD[stay] | stay | ਰਹਿਣਾ | rahinaa |
| voice.tools.actions:CATEGORY_WORD[shopping] | shopping | ਸ਼ਾਪਿੰਗ | saaping |
| voice.tools.actions:CATEGORY_WORD[tickets] | tickets | ਟਿਕਟ | tikat |
| voice.tools.actions:CATEGORY_WORD[other] | other | ਹੋਰ | hor |
| voice.tools.actions:T[no_trip] | Which trip? | ਕਿਹੜੀ ਟ੍ਰਿਪ ਵਿੱਚ? | kihree trip vich? |
| voice.tools.actions:T[trip_changed] | A different trip is open now, so nothing changed. Please say it again. | ਹੁਣ ਹੋਰ ਟ੍ਰਿਪ ਖੁੱਲ੍ਹੀ ਹੈ, ਇਸ ਲਈ ਕੁਝ ਨਹੀਂ ਬਦਲਿਆ। ਦੁਬਾਰਾ ਦੱਸੋ। | hun hor trip khulhee hai, is laee kujh naheem badaliaa dubaaraa dso |
| voice.tools.actions:T[no_itinerary] | This trip's itinerary isn't ready yet. | ਇਸ ਟ੍ਰਿਪ ਦੀ ਇਟਿਨਰਰੀ ਹਾਲੇ ਤਿਆਰ ਨਹੀਂ। | is trip dee itinararee haale tiaar naheem |
| voice.tools.actions:T[which_activity] | Which activity? I couldn't find that name in the itinerary. | ਕਿਹੜੀ ਐਕਟੀਵਿਟੀ? ਇਟਿਨਰਰੀ ਵਿੱਚ ਉਹ ਨਾਂ ਨਹੀਂ ਦਿਸਿਆ। | kihree aikateevitee? itinararee vich uh naam naheem disiaa |
| voice.tools.actions:T[no_activity_named] | Which activity? | ਕਿਹੜੀ ਐਕਟੀਵਿਟੀ? | kihree aikateevitee? |
| voice.tools.actions:T[no_place] | Which place? Search for it or open it first, then say save. | ਕਿਹੜੀ ਥਾਂ? ਪਹਿਲਾਂ ਲੱਭੋ ਜਾਂ ਖੋਲ੍ਹੋ, ਫਿਰ ਸੇਵ ਕਹੋ। | kihree thaam? pahilaam lbho jaam kholho, phir sev kaho |
| voice.tools.actions:T[not_saved] | That place isn't saved. | ਉਹ ਥਾਂ ਸੇਵ ਨਹੀਂ ਹੈ। | uh thaam sev naheem hai |
| voice.tools.actions:T[bad_amount] | How much was it, in rupees? | ਕਿੰਨੇ ਰੁਪਏ ਲੱਗੇ? | kinne rupae lge? |
| voice.tools.actions:T[regen_ask] | Rebuild the whole itinerary? It will take a little time. | ਸਾਰੀ ਇਟਿਨਰਰੀ ਦੁਬਾਰਾ ਬਣਾਈਏ? ਥੋੜ੍ਹਾ ਟਾਈਮ ਲੱਗੇਗਾ। | saaree itinararee dubaaraa banaaeee? thorhaa taaeem lgegaa |
| voice.tools.actions:T[regen_busy] | The itinerary is already being rebuilt, please wait. | ਇਟਿਨਰਰੀ ਬਣ ਰਹੀ ਹੈ, ਥੋੜ੍ਹਾ ਰੁਕੋ। | itinararee ban rahee hai, thorhaa ruko |
| voice.tools.actions:T[regen_done] | Rebuilding the itinerary. I'll tell you when it's ready. | ਇਟਿਨਰਰੀ ਦੁਬਾਰਾ ਬਣਾ ਰਹੇ ਆਂ। ਤਿਆਰ ਹੋਣ 'ਤੇ ਦੱਸਾਂਗੇ। | itinararee dubaaraa banaa rahe aam tiaar hon 'te dsaamge |
| voice.tools.actions:T[rate_limited] | Too many requests right now, please try again in a bit. | ਹਾਲੇ ਬਹੁਤ ਰਿਕੁਐਸਟਾਂ ਆ ਰਹੀਆਂ ਨੇ, ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਕੋਸ਼ਿਸ਼ ਕਰੋ। | haale bahut rikuaisataam aa raheeaam ne, thorhee der baaad kosis karo |
| voice.tools.actions:T[failed] | That didn't work, please try again. | ਉਹ ਨਹੀਂ ਹੋਇਆ, ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ। | uh naheem hoiaa, dubaaraa kosis karo |
| voice.tools.actions:T[gone] | That trip isn't available any more; nothing changed. | ਉਹ ਟ੍ਰਿਪ ਹੁਣ ਨਹੀਂ ਹੈ; ਕੁਝ ਨਹੀਂ ਬਦਲਿਆ। | uh trip hun naheem hai; kujh naheem badaliaa |
| voice.tools.lookups:MODE_WORDS[drive] | by car | ਗੱਡੀ ਰਾਹੀਂ | gdee raaheem |
| voice.tools.lookups:MODE_WORDS[two_wheeler] | by bike | ਬਾਈਕ 'ਤੇ | baaeek 'te |
| voice.tools.lookups:MODE_WORDS[walk] | on foot | ਪੈਦਲ | paidal |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_yes] | Yes, rain is likely. | ਹਾਂ, ਮੀਂਹ ਪੈ ਸਕਦਾ। | haam, meemh pai sakadaa |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_maybe] | Maybe, it could rain. | ਸ਼ਾਇਦ ਮੀਂਹ ਪਵੇ। | saaid meemh pave |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_no] | No, rain is unlikely. | ਨਹੀਂ, ਮੀਂਹ ਦੇ ਆਸਾਰ ਘੱਟ ਨੇ। | naheem, meemh de aasaar ght ne |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_fine] | Yes, the weather looks fine. | ਹਾਂ, ਮੌਸਮ ਵਧੀਆ ਹੈ। | haam, mausam vadheeaa hai |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_rain] | There's a high chance of rain. | ਮੀਂਹ ਦੇ ਆਸਾਰ ਜ਼ਿਆਦਾ ਨੇ। | meemh de aasaar jiaadaa ne |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_hot] | It will be very hot. | ਬਹੁਤ ਗਰਮੀ ਹੋਵੇਗੀ। | bahut garamee hovegee |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_cold] | It will be quite cold. | ਚੰਗੀ ਠੰਢ ਹੋਵੇਗੀ। | chngee thndh hovegee |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_okay] | The weather is okay. | ਮੌਸਮ ਠੀਕ-ਠਾਕ ਹੈ। | mausam theek-thaak hai |
| voice.tools.smart:TEXT[no_trip] | Open a trip first. | ਪਹਿਲਾਂ ਕੋਈ ਟ੍ਰਿਪ ਖੋਲ੍ਹੋ। | pahilaam koee trip kholho |
| voice.tools.smart:TEXT[no_itinerary] | Your itinerary isn't ready yet. | ਇਟਿਨਰਰੀ ਹਾਲੇ ਤਿਆਰ ਨਹੀਂ। | itinararee haale tiaar naheem |
| voice.tools.smart:TEXT[not_found] | I couldn't find that trip. | ਉਹ ਟ੍ਰਿਪ ਨਹੀਂ ਦਿਸੀ। | uh trip naheem disee |
| voice.tools.smart:TEXT[need_day] | Which day? Say the day number, or today or tomorrow. | ਕਿਹੜਾ ਦਿਨ? ਦਿਨ ਦਾ ਨੰਬਰ ਦੱਸੋ, ਜਾਂ ਅੱਜ, ਭਲਕੇ ਕਹੋ। | kihraa din? din daa nnbar dso, jaam aj, bhalake kaho |
| voice.tools.smart:TEXT[outside_trip] | The trip runs from {start} to {end}. Which day? | ਟ੍ਰਿਪ {start} ਤੋਂ {end} ਤੱਕ ਹੈ। ਕਿਹੜਾ ਦਿਨ? | trip {start} tom {end} tk hai kihraa din? |
| voice.tools.smart:TEXT[past_day] | That day has already passed. | ਉਹ ਦਿਨ ਲੰਘ ਗਿਆ। | uh din lngh giaa |
| voice.tools.smart:TEXT[too_far] | There's no forecast that far ahead yet. | ਇੰਨੀ ਅੱਗੇ ਦਾ ਮੌਸਮ ਹਾਲੇ ਨਹੀਂ ਪਤਾ। | innee age daa mausam haale naheem pataa |
| voice.tools.smart:TEXT[forecast_unavailable] | I couldn't get the weather right now. | ਹਾਲੇ ਮੌਸਮ ਨਹੀਂ ਮਿਲ ਰਿਹਾ। | haale mausam naheem mil rihaa |
| voice.tools.smart:TEXT[no_bad_weather_day] | {when}, the weather looks fine, so there's no need to change the plan. | {when} ਮੌਸਮ ਵਧੀਆ ਹੈ, ਪਲਾਨ ਬਦਲਣ ਦੀ ਲੋੜ ਨਹੀਂ। | {when} mausam vadheeaa hai, palaan badalan dee lor naheem |
| voice.tools.smart:TEXT[no_bad_weather_trip] | The weather looks fine for your trip, so there's no need to change the plan. | ਤੁਹਾਡੀ ਟ੍ਰਿਪ ਲਈ ਮੌਸਮ ਵਧੀਆ ਹੈ, ਪਲਾਨ ਬਦਲਣ ਦੀ ਲੋੜ ਨਹੀਂ। | tuhaadee trip laee mausam vadheeaa hai, palaan badalan dee lor naheem |
| voice.tools.smart:TEXT[no_indoor_needed] | The weather is bad, but none of your plans need changing. | ਮੌਸਮ ਖ਼ਰਾਬ ਹੈ, ਪਰ ਪਲਾਨ ਵਿੱਚ ਕੁਝ ਬਦਲਣ ਦੀ ਲੋੜ ਨਹੀਂ। | mausam kharaab hai, par palaan vich kujh badalan dee lor naheem |
| voice.tools.smart:TEXT[rate_limited] | Please try again in a little while. | ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਕੋਸ਼ਿਸ਼ ਕਰੋ। | thorhee der baaad kosis karo |
| voice.tools.smart:TEXT[failed] | I couldn't change the plan right now, please try again in a bit. | ਹਾਲੇ ਪਲਾਨ ਨਹੀਂ ਬਦਲਿਆ ਗਿਆ, ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਕੋਸ਼ਿਸ਼ ਕਰੋ। | haale palaan naheem badaliaa giaa, thorhee der baaad kosis karo |
| voice.tools.smart:TEXT[need_budget] | First tell me your budget. How much is it? | ਪਹਿਲਾਂ ਬਜਟ ਦੱਸੋ। ਕਿੰਨਾ? | pahilaam bajat dso kinnaa? |
| voice.tools.smart:TEXT[budget_low] | The budget must be at least {min} rupees. How much is it? | ਬਜਟ ਘੱਟੋ-ਘੱਟ {min} ਰੁਪਏ ਚਾਹੀਦਾ। ਕਿੰਨਾ? | bajat ghto-ght {min} rupae chaaheedaa kinnaa? |
| voice.tools.smart:TEXT[budget_high] | The budget can be at most {max} rupees. How much is it? | ਬਜਟ ਵੱਧ ਤੋਂ ਵੱਧ {max} ਰੁਪਏ। ਕਿੰਨਾ? | bajat vdh tom vdh {max} rupae kinnaa? |
| voice.tools.smart:TEXT[within_budget] | Your plan is already within budget. | ਤੁਹਾਡਾ ਪਲਾਨ ਪਹਿਲਾਂ ਹੀ ਬਜਟ ਵਿੱਚ ਹੈ। | tuhaadaa palaan pahilaam hee bajat vich hai |
| voice.tools.smart:TEXT[no_savings] | I couldn't find cheaper options. | ਇਸ ਤੋਂ ਸਸਤਾ ਆਪਸ਼ਨ ਨਹੀਂ ਲੱਭਿਆ। | is tom sasataa aapasan naheem lbhiaa |
| voice.tools.smart:TEXT[no_activities] | There are no activities on that day. | ਉਸ ਦਿਨ ਕੋਈ ਐਕਟੀਵਿਟੀ ਨਹੀਂ। | us din koee aikateevitee naheem |
| voice.tools.smart:TEXT[stale] | The plan had already changed, so nothing was changed. | ਪਲਾਨ ਵਿੱਚੋਂ ਹੀ ਬਦਲ ਗਿਆ, ਇਸ ਲਈ ਕੁਝ ਨਹੀਂ ਬਦਲਿਆ। | palaan vichom hee badal giaa, is laee kujh naheem badaliaa |
| voice.tools.smart:TEXT[weather_q] | {when} the forecast is {cond}. Shall I {what}? | {when} {cond} ਦੇ ਆਸਾਰ ਨੇ। {what}? | {when} {cond} de aasaar ne {what}? |
| voice.tools.smart:TEXT[budget_q] | To save {saving}, shall I {what}? | {saving} ਬਚਾਉਣ ਲਈ {what}? | {saving} bachaaun laee {what}? |
| voice.tools.smart:TEXT[day_q_MINIMIZE_TRAVEL_TIME] | Shall I reorder day {n} to cut travel time? | ਸਫ਼ਰ ਦਾ ਟਾਈਮ ਘਟਾਉਣ ਲਈ ਦਿਨ {n} ਦੁਬਾਰਾ ਸੈੱਟ ਕਰੀਏ? | saphar daa taaeem ghataaun laee din {n} dubaaraa sait kareee? |
| voice.tools.smart:TEXT[day_q_RELAXED] | Shall I make day {n} more relaxed? | ਦਿਨ {n} ਥੋੜ੍ਹਾ ਹਲਕਾ ਕਰੀਏ? | din {n} thorhaa halakaa kareee? |
| voice.tools.smart:TEXT[day_q_MORE_SIGHTS] | Shall I reorder day {n} to fit in more sights? | ਹੋਰ ਥਾਵਾਂ ਦੇਖਣ ਲਈ ਦਿਨ {n} ਬਦਲੀਏ? | hor thaavaam dekhan laee din {n} badaleee? |
| voice.tools.smart:TEXT[applied] | Done. {what} | ਹੋ ਗਿਆ। {what} | ho giaa {what} |
| voice.tools.smart:TEXT[day_applied] | Day {n} is now: {titles}. | ਦਿਨ {n} ਹੁਣ ਇੰਜ ਹੈ: {titles}। | din {n} hun inj hai: {titles} |
| voice.tools.smart:TEXT[cancelled] | Okay, nothing was changed. | ਠੀਕ ਹੈ, ਕੁਝ ਨਹੀਂ ਬਦਲਦੇ। | theek hai, kujh naheem badalade |
| voice.tools.smart:TEXT[budget_ask_amount] | What should the budget be? | ਬਜਟ ਕਿੰਨਾ ਰੱਖੀਏ? | bajat kinnaa rkheee? |
| voice.tools.smart:TEXT[budget_same] | The budget is already {amount}. | ਬਜਟ ਪਹਿਲਾਂ ਹੀ {amount} ਹੈ। | bajat pahilaam hee {amount} hai |
| voice.tools.smart:TEXT[budget_change_q] | Change the trip budget from {old} to {new}? | ਟ੍ਰਿਪ ਦਾ ਬਜਟ {old} ਤੋਂ {new} ਕਰੀਏ? | trip daa bajat {old} tom {new} kareee? |
| voice.tools.smart:TEXT[budget_set_q] | Set the trip budget to {new}? | ਟ੍ਰਿਪ ਦਾ ਬਜਟ {new} ਰੱਖੀਏ? | trip daa bajat {new} rkheee? |
| voice.tools.smart:TEXT[budget_set_done] | Done. The budget is now {new}. | ਹੋ ਗਿਆ। ਬਜਟ ਹੁਣ {new}। | ho giaa bajat hun {new} |
| tour_guide_service:VOICE_DECLINE | I can only help with your trip. | ਮੈਂ ਸਿਰਫ਼ ਤੁਹਾਡੀ ਟ੍ਰਿਪ ਵਿੱਚ ਮਦਦ ਕਰ ਸਕਦੇ ਆਂ। | maim siraph tuhaadee trip vich madad kar sakade aam |
| tour_guide_service:VOICE_LANG_RULE | Reply in simple English. | Reply in natural, simple, colloquial spoken Punjabi written in its own script (not formal or literary). Keep it short. | Reply in natural, simple, colloquial spoken Punjabi written in its own script (not formal or literary). Keep it short. |
| voice.agent:OK_NO_REPLY | Okay. | ਠੀਕ ਹੈ। | theek hai |
| voice.agent:PLAN_DECLINED | Okay. | ਠੀਕ ਹੈ। | theek hai |
| voice.languages:OR_WORD |  or  |  ਜਾਂ  |  jaam  |
| voice.languages:AND_WORD |  and  |  ਤੇ  |  te  |
| voice.tools.actions:OR_WORD |  or  |  ਜਾਂ  |  jaam  |
| voice.tools.actions:AND_WORD |  and  |  ਤੇ  |  te  |
| voice.tools.lookups:OR_WORD |  or  |  ਜਾਂ  |  jaam  |
| voice.tools.lookups:AND_WORD |  and  |  ਤੇ  |  te  |
| voice.languages:_RULE_OVERRIDE |  | - Always reply in colloquial spoken Punjabi (its own script, not formal or literary), whatever language the user speaks. Keep it short. | - Always reply in colloquial spoken Punjabi (its own script, not formal or literary), whatever language the user speaks. Keep it short. |

## Inline replies

| key | English meaning | Punjabi | Roman (approx.) |
|---|---|---|---|
| actions.add_expense.1 | Add ₹{amount} for {title} under {word} to your {trip_label(ctx)} trip? | {trip_label} ਟ੍ਰਿਪ ਵਿੱਚ {word} ਹੇਠ {title} ਲਈ ₹{amount:,} ਜੋੜੀਏ? | {trip_label} trip vich {word} heth {title} laee ₹{amount:,} joreee? |
| actions.add_expense.2 | Add ₹{amount} for {title} under {word}? | {word} ਹੇਠ {title} ਲਈ ₹{amount:,} ਜੋੜੀਏ? | {word} heth {title} laee ₹{amount:,} joreee? |
| actions.mark_activity_done.1 | In your {trip_label(ctx)} trip,  | {trip_label} ਟ੍ਰਿਪ ਵਿੱਚ | {trip_label} trip vich |
| actions.mark_activity_done.2 | {where}marked {act.title} as done. | {where} {act_title} ਪੂਰਾ ਹੋਇਆ ਲਗਾ ਦਿੱਤਾ। | {where} {act_title} pooraa hoiaa lagaa ditaa |
| actions.mark_activity_done.3 | {where}{act.title} is no longer marked done. | {where} {act_title} ਤੋਂ ਪੂਰੇ ਦਾ ਨਿਸ਼ਾਨ ਹਟਾ ਦਿੱਤਾ। | {where} {act_title} tom poore daa nisaan hataa ditaa |
| actions.regenerate_itinerary.1 | Rebuild your {trip_label(ctx)} trip's whole itinerary? It will take a little time. | {trip_label} ਟ੍ਰਿਪ ਦੀ ਸਾਰੀ ਇਟਿਨਰਰੀ ਦੁਬਾਰਾ ਬਣਾਈਏ? ਥੋੜ੍ਹਾ ਟਾਈਮ ਲੱਗੇਗਾ। | {trip_label} trip dee saaree itinararee dubaaraa banaaeee? thorhaa taaeem lgegaa |
| actions.run_add_expense.1 | Added ₹{amount} under {word}. | {word} ਹੇਠ ₹{amount:,} ਜੋੜ ਦਿੱਤੇ। | {word} heth ₹{amount:,} jor dite |
| actions.save_place.1 | {name} is already saved. | {name} ਪਹਿਲਾਂ ਹੀ ਸੇਵ ਹੈ। | {name} pahilaam hee sev hai |
| actions.save_place.2 | Saved {name}. | {name} ਸੇਵ ਕਰ ਦਿੱਤਾ। | {name} sev kar ditaa |
| actions.swap_activity.1 | Here are options instead of {act.title}. Pick one. | {act_title} ਦੀ ਥਾਂ ਕੁਝ ਆਪਸ਼ਨ ਦਿਖਾ ਰਹੇ ਆਂ। ਜੋ ਚੰਗਾ ਲੱਗੇ ਚੁਣੋ। | {act_title} dee thaam kujh aapasan dikhaa rahe aam jo chngaa lge chuno |
| actions.unsave_place.1 | Which one: {names}? | ਕਿਹੜਾ: {names}? | kihraa: {names}? |
| actions.unsave_place.2 | Removed {name} from saved places. | {name} ਸੇਵ ਲਿਸਟ ਤੋਂ ਹਟਾ ਦਿੱਤਾ। | {name} sev lisat tom hataa ditaa |
| agent.run_agent.1 | Showing {name} on the map. | {name} ਮੈਪ 'ਤੇ ਦਿਖਾ ਦਿੱਤਾ। | {name} maip 'te dikhaa ditaa |
| booking_flow.person_label.1 | Child {n} | ਬੱਚਾ {n} | bchaa {n} |
| booking_flow.person_label.2 | Traveller {n} | ਮੁਸਾਫ਼ਰ {n} | musaaphar {n} |
| booking_flow.spoken_review.1 | Cheapest flight | ਸਭ ਤੋਂ ਸਸਤੀ ਫ਼ਲਾਈਟ | sabh tom sasatee phalaaeet |
| draft.question_for.1 | From which date? | ਕਿਹੜੀ ਤਰੀਕ ਤੋਂ ਜਾਣਾ ਹੈ? | kihree tareek tom jaanaa hai? |
| lookups.choice_reply.1 | Did you mean {joined}? | ਤੁਹਾਡਾ ਮਤਲਬ {joined}? | tuhaadaa matalab {joined}? |
| lookups.days.1 | {n} days | {n} ਦਿਨ | {n} din |
| lookups.get_travel_time.1 | Distance to which place? | ਕਿਹੜੀ ਥਾਂ ਦੀ ਦੂਰੀ? | kihree thaam dee dooree? |
| lookups.get_travel_time.2 | I couldn't find that place. | ਉਹ ਥਾਂ ਨਹੀਂ ਲੱਭੀ। | uh thaam naheem lbhee |
| lookups.get_travel_time.3 | You're at {name}. | ਤੁਸੀਂ {name} 'ਤੇ ਹੀ ਓ। | tuseem {name} 'te hee o |
| lookups.get_travel_time.4 | You're far from {name}: {km} km in a straight line. | ਤੁਸੀਂ {name} ਤੋਂ ਦੂਰ ਓ, ਸਿੱਧੀ ਦੂਰੀ {km} ਕਿ.ਮੀ. | tuseem {name} tom door o, sidhee dooree {km} ki.mee. |
| lookups.get_travel_time.5 | I couldn't find a route there. In a straight line it's {straight}. | ਉੱਥੇ ਜਾਣ ਦਾ ਰੂਟ ਨਹੀਂ ਲੱਭਿਆ। ਸਿੱਧੀ ਦੂਰੀ {straight}। | uthe jaan daa root naheem lbhiaa sidhee dooree {straight} |
| lookups.get_weather.1 | For which day? | ਕਿਹੜੇ ਦਿਨ ਦਾ ਮੌਸਮ? | kihre din daa mausam? |
| lookups.get_weather.2 | There's no forecast that far ahead yet. | ਇੰਨੀ ਅੱਗੇ ਦਾ ਮੌਸਮ ਹਾਲੇ ਨਹੀਂ ਪਤਾ। | innee age daa mausam haale naheem pataa |
| lookups.get_weather.3 | I couldn't find that place. | ਉਹ ਥਾਂ ਨਹੀਂ ਲੱਭੀ। | uh thaam naheem lbhee |
| lookups.get_weather.4 | Weather for which place? | ਕਿਹੜੀ ਥਾਂ ਦਾ ਮੌਸਮ ਦੱਸੀਏ? | kihree thaam daa mausam dseee? |
| lookups.get_weather.5 | I couldn't get the weather right now. | ਹਾਲੇ ਮੌਸਮ ਨਹੀਂ ਮਿਲ ਰਿਹਾ। | haale mausam naheem mil rihaa |
| lookups.get_weather.6 | I couldn't get the weather right now. | ਹਾਲੇ ਮੌਸਮ ਨਹੀਂ ਮਿਲ ਰਿਹਾ। | haale mausam naheem mil rihaa |
| lookups.list_my_trips.1 | You have no past trips. | ਤੁਹਾਡੀ ਕੋਈ ਪੁਰਾਣੀ ਟ੍ਰਿਪ ਨਹੀਂ। | tuhaadee koee puraanee trip naheem |
| lookups.list_my_trips.2 | You don't have any trips yet. Want to plan one? | ਹਾਲੇ ਤੁਹਾਡੀ ਕੋਈ ਟ੍ਰਿਪ ਨਹੀਂ। ਨਵੀਂ ਪਲਾਨ ਕਰੀਏ? | haale tuhaadee koee trip naheem naveem palaan kareee? |
| lookups.open_trip.1 | You don't have any trips yet. | ਹਾਲੇ ਤੁਹਾਡੀ ਕੋਈ ਟ੍ਰਿਪ ਨਹੀਂ। | haale tuhaadee koee trip naheem |
| lookups.open_trip.2 | Opened your {_short_name(t)} trip. | {short_name} ਟ੍ਰਿਪ ਖੋਲ੍ਹ ਦਿੱਤੀ। | {short_name} trip kholh ditee |
| lookups.rough_distance.1 | about {m} metres | ਲਗਭਗ {m} ਮੀਟਰ | lagabhag {m} meetar |
| lookups.rough_distance.2 | about {txt} km | ਲਗਭਗ {txt} ਕਿਲੋਮੀਟਰ | lagabhag {txt} kilomeetar |
| lookups.search_nearby.1 | What should I look for? A restaurant, cafe or hotel? | ਕੀ ਲੱਭੀਏ? ਰੈਸਟੋਰੈਂਟ, ਕੈਫ਼ੇ, ਜਾਂ ਹੋਟਲ? | kee lbheee? raisatoraimt, kaiphe, jaam hotal? |
| lookups.search_nearby.2 | Near which place should I look? | ਕਿਸ ਦੇ ਨੇੜੇ ਦੇਖੀਏ? | kis de nere dekheee? |
| lookups.search_place.1 | Which place? | ਕਿਹੜੀ ਥਾਂ? | kihree thaam? |
| lookups.search_place.2 | I couldn't find that place. | ਉਹ ਥਾਂ ਨਹੀਂ ਲੱਭੀ। | uh thaam naheem lbhee |
| lookups.search_place.3 | Showing {label} on the map. | {label} ਮੈਪ 'ਤੇ ਦਿਖਾ ਦਿੱਤਾ। | {label} maip 'te dikhaa ditaa |
| lookups.search_place.4 | {name} is in {where}. Shall I show it on the map? | {name} {where} ਵਿੱਚ ਹੈ। ਮੈਪ 'ਤੇ ਦਿਖਾਈਏ? | {name} {where} vich hai maip 'te dikhaaeee? |
| lookups.search_place.5 | I found {name}. Shall I show it on the map? | {name} ਲੱਭ ਗਿਆ। ਮੈਪ 'ਤੇ ਦਿਖਾਈਏ? | {name} lbh giaa maip 'te dikhaaeee? |
| lookups.when.1 | from {day} | {day} ਤੋਂ | {day} tom |

## Day words and months

| key | English meaning | Punjabi | Roman (approx.) |
|---|---|---|---|
| day 0 | today | ਅੱਜ | aj |
| day 1 | tomorrow | ਭਲਕੇ | bhalake |
| day 2 | day after tomorrow | ਪਰਸੋਂ | parasom |
| month 1 | 1 | ਜਨਵਰੀ | janavaree |
| month 2 | 2 | ਫ਼ਰਵਰੀ | pharavaree |
| month 3 | 3 | ਮਾਰਚ | maarach |
| month 4 | 4 | ਅਪ੍ਰੈਲ | aprail |
| month 5 | 5 | ਮਈ | maee |
| month 6 | 6 | ਜੂਨ | joon |
| month 7 | 7 | ਜੁਲਾਈ | julaaee |
| month 8 | 8 | ਅਗਸਤ | agasat |
| month 9 | 9 | ਸਤੰਬਰ | satnbar |
| month 10 | 10 | ਅਕਤੂਬਰ | akatoobar |
| month 11 | 11 | ਨਵੰਬਰ | navnbar |
| month 12 | 12 | ਦਸੰਬਰ | dasnbar |

## Pre-made audio lines (make_acks.py)

| key | English meaning | Punjabi | Roman (approx.) |
|---|---|---|---|
| ack | One second. (after a slow turn) | ਇੱਕ ਮਿੰਟ। | ik mint |
| stt_failed | Sorry, I didn't catch that. | ਸੌਰੀ, ਠੀਕ ਤਰ੍ਹਾਂ ਸੁਣਿਆ ਨਹੀਂ। ਇੱਕ ਵਾਰ ਫਿਰ ਦੱਸੋ। | sauree, theek tarhaam suniaa naheem ik vaar phir dso |
| backend_failed | Sorry, no answer right now. Try again shortly. | ਸੌਰੀ, ਹਾਲੇ ਜਵਾਬ ਨਹੀਂ ਮਿਲ ਰਿਹਾ। ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ। | sauree, haale javaab naheem mil rihaa thorhee der baaad dubaaraa kosis karo |
| stt_limit | This voice session reached its limit; the mic is turning off. | ਇਸ ਸੈਸ਼ਨ ਦੀ ਲਿਮਟ ਪੂਰੀ ਹੋ ਗਈ, ਇਸ ਲਈ ਮਾਈਕ ਬੰਦ ਹੋ ਰਿਹਾ। ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਦੁਬਾਰਾ ਸ਼ੁਰੂ ਕਰੋ। | is saisan dee limat pooree ho gaee, is laee maaeek bnd ho rihaa thorhee der baaad dubaaraa suroo karo |

## Phrases to speak when testing

| key | English meaning | Punjabi | Roman (approx.) |
|---|---|---|---|
| travel | Plan a trip to Jaipur | ਜੈਪੁਰ ਦੀ ਇੱਕ ਟ੍ਰਿਪ ਪਲਾਨ ਕਰੋ | jaipur dee ik trip palaan karo |
| date | 25 December to 2 January | ਪੱਚੀ ਦਸੰਬਰ ਤੋਂ ਦੋ ਜਨਵਰੀ | pchee dasnbar tom do janavaree |
| people | Two adults, no children | ਦੋ ਵੱਡੇ, ਬੱਚੇ ਨਹੀਂ | do vde, bche naheem |
| budget | Budget fifty thousand | ਬਜਟ ਪੰਜਾਹ ਹਜ਼ਾਰ | bajat pnjaah hajaar |
| yes | Yes, fine | ਹਾਂ ਜੀ, ਠੀਕ ਹੈ | haam jee, theek hai |
| no | No | ਨਹੀਂ ਜੀ | naheem jee |
| weather | Will it rain tomorrow? | ਭਲਕੇ ਮੀਂਹ ਪਵੇਗਾ | bhalake meemh pavegaa |
| nearby | Is there a good restaurant nearby? | ਨੇੜੇ ਕੋਈ ਵਧੀਆ ਰੈਸਟੋਰੈਂਟ ਹੈ | nere koee vadheeaa raisatoraimt hai |
| map | Show it on the map | ਮੈਪ 'ਤੇ ਦਿਖਾਓ | maip 'te dikhaao |
| cancel | Cancel the booking | ਬੁਕਿੰਗ ਕੈਂਸਲ ਕਰੋ | buking kaimsal karo |
| unclear | I don't get this (should be asked again) | ਮੈਨੂੰ ਇਹ ਸਮਝ ਨਹੀਂ ਆਇਆ | mainoon ih samajh naheem aaiaa |

## Word lists (what the app listens for)

The key names the list in the code. Long number lists are cut.

| list | words |
|---|---|
| voice.agent:_CANCEL_FIRST_WORDS | ਕੈਂਸਲ ਰੱਦ |
| voice.agent:_DECLINE_FOLLOWUP_BLOCK | ਹੋਟਲ ਖਾਣਾ ਟਿਕਟ ਮੈਪ ਥਾਂ ਬਜਟ ਬੱਸ ਟ੍ਰੇਨ ਟੈਕਸੀ ਆਟੋ ਬੀਚ ਜਹਾਜ਼ ਏਅਰਪੋਰਟ ਮੀਂਹ ਮੌਸਮ ਖੋਲ੍ਹੋ ਦਿਖਾਓ ਬੁੱਕ ਅੱਜ ਭਲਕੇ meenh ਟ੍ਰਿਪ ਸਫ਼ਰ ਸਫਰ ਘੁੰਮਣ ਪਲਾਨ ਇਟਿਨਰਰੀ ghumman |
| voice.agent:_DECLINE_FOLLOWUP_REFS | ਇਹ ਇਸ ਇਹਨੂੰ ਇਸਨੂੰ ਉਹ ਉਸ ਉਹਨੂੰ ਉਸਨੂੰ ohnu ehnu |
| voice.agent:_DELETE_WORDS_BN | ਡਿਲੀਟ ਹਟਾਓ ਹਟਾ ਮਿਟਾਓ delete |
| voice.agent:_NO | ਨਹੀਂ ਨਹੀ ਨਾ ਨਾਂਹ ਗਲਤ ਗ਼ਲਤ ਰੱਦ ਕੈਂਸਲ ਬੰਦ ਰਹਿਣ ਨੋ galat rehan ਕਰੋ ਲੋੜ ਧੰਨਵਾਦ ਥੈਂਕਸ ਟ੍ਰਿਪ ਜੀ ਪਲੀਜ਼ lor dhanvaad |
| voice.agent:_NO_BN | ਨਹੀਂ ਨਹੀ ਨਾ ਨਾਂਹ ਗਲਤ ਗ਼ਲਤ ਰੱਦ ਕੈਂਸਲ ਬੰਦ ਰਹਿਣ ਨੋ galat rehan ਕਰੋ ਲੋੜ ਧੰਨਵਾਦ ਥੈਂਕਸ ਟ੍ਰਿਪ ਜੀ ਪਲੀਜ਼ lor dhanvaad |
| voice.agent:_NO_BN_CORE | ਨਹੀਂ ਨਹੀ ਨਾ ਨਾਂਹ ਗਲਤ ਗ਼ਲਤ ਰੱਦ ਕੈਂਸਲ ਬੰਦ ਰਹਿਣ ਨੋ galat rehan |
| voice.agent:_NO_CORE | ਨਹੀਂ ਨਹੀ ਨਾ ਨਾਂਹ ਗਲਤ ਗ਼ਲਤ ਰੱਦ ਕੈਂਸਲ ਬੰਦ ਰਹਿਣ ਨੋ galat rehan |
| voice.agent:_ORIGIN_SKIP_FILLER | ਮੈਨੂੰ ਮੇਰਾ ਹਾਲੇ ਸ਼ਹਿਰ ਥਾਂ ਪਤਾ ਇਹ ਉਹ ਸਿਟੀ ਜਾਵਾਂ ਦੱਸਾਂ ਥੋੜ੍ਹਾ ਰਹਿਣ ਨਹੀਂ ਠੀਕ mainu haale ਕਿੱਥੋਂ ਕਿਥੋਂ ਸ਼ੁਰੂਆਤ ਸਟਾਰਟ ਚੱਲਣਾ kithon |
| voice.agent:_ORIGIN_SKIP_PHRASES | (ਪਤਾ ਨਹੀਂ) (ਮੈਨੂੰ ਪਤਾ ਨਹੀਂ) (ਯਾਦ ਨਹੀਂ) (ਰਹਿਣ ਦਿਓ) (ਹਾਲੇ ਨਹੀਂ) (ਬਾਅਦ ਵਿੱਚ ਦੇਖਾਂਗੇ) (ਸਕਿੱਪ) (pata nahin ji) (rehan dio) |
| voice.agent:_ORIGIN_START | ਕਿੱਥੋਂ ਕਿਥੋਂ ਸ਼ੁਰੂਆਤ ਸਟਾਰਟ ਚੱਲਣਾ kithon |
| voice.agent:_ORIGIN_WHEN | ਕਦੋਂ ਤਰੀਕ ਦਿਨ kadon |
| voice.agent:_PLAN_START | ਸ਼ੁਰੂ ਸਟਾਰਟ ਉਸ ਇਸ ਤੋਂ ਕਰੋ ਕਰੀਏ ਪਲਾਨ ਚੰਗਾ ਪਲੀਜ਼ karie |
| voice.agent:_REQUEST_WORDS | ਕਰੋ ਕਰੀਏ ਬਣਾਓ ਪਲਾਨ ਬੁੱਕ ਬੁਕਿੰਗ ਕਨਫ਼ਰਮ ਸ਼ੁਰੂ banao ਟ੍ਰਿਪ ਸਫ਼ਰ ਸਫਰ ਘੁੰਮਣ ਪਲਾਨ ਇਟਿਨਰਰੀ ghumman |
| voice.agent:_SAVE_WORDS_BN | ਸੇਵ ਸੇਵਡ |
| voice.agent:_THANKS_WORDS | ਧੰਨਵਾਦ ਸ਼ੁਕਰੀਆ ਥੈਂਕਸ ਸੁਪਰ ਵਧੀਆ ਚੰਗਾ ਓਕੇ ਬਾਈ ਭੈਣ ਸਰ ਬੱਸ ਏਨਾ ਹੋ ਗਿਆ dhanvaad vadhiya |
| voice.agent:_TRIP_WORDS_BN | ਟ੍ਰਿਪ ਸਫ਼ਰ ਸਫਰ ਘੁੰਮਣ ਪਲਾਨ ਇਟਿਨਰਰੀ ghumman |
| voice.agent:_YES | ਹਾਂ ਹਾਂਜੀ ਆਹੋ ਜੀ ਠੀਕ ਸਹੀ ਚੰਗਾ ਚੱਲੇਗਾ ਬਿਲਕੁਲ ਪੱਕਾ ਓਕੇ ਕਨਫ਼ਰਮ ਕਨਫਰਮ ਦਿਖਾਓ ਦਿਖਾ haanji aaho challega ਕਰੋ ਕਰ ਦਿਓ ਦਿਉ ਜੀ ਹੈ ਪਲੀਜ਼ kardo kardio |
| voice.agent:_YES_BN | ਹਾਂ ਹਾਂਜੀ ਆਹੋ ਜੀ ਠੀਕ ਸਹੀ ਚੰਗਾ ਚੱਲੇਗਾ ਬਿਲਕੁਲ ਪੱਕਾ ਓਕੇ ਕਨਫ਼ਰਮ ਕਨਫਰਮ ਦਿਖਾਓ ਦਿਖਾ haanji aaho challega ਕਰੋ ਕਰ ਦਿਓ ਦਿਉ ਜੀ ਹੈ ਪਲੀਜ਼ kardo kardio |
| voice.agent:_YES_BN_CORE | ਹਾਂ ਹਾਂਜੀ ਆਹੋ ਜੀ ਠੀਕ ਸਹੀ ਚੰਗਾ ਚੱਲੇਗਾ ਬਿਲਕੁਲ ਪੱਕਾ ਓਕੇ ਕਨਫ਼ਰਮ ਕਨਫਰਮ ਦਿਖਾਓ ਦਿਖਾ haanji aaho challega |
| voice.agent:_YES_CORE | ਹਾਂ ਹਾਂਜੀ ਆਹੋ ਜੀ ਠੀਕ ਸਹੀ ਚੰਗਾ ਚੱਲੇਗਾ ਬਿਲਕੁਲ ਪੱਕਾ ਓਕੇ ਕਨਫ਼ਰਮ ਕਨਫਰਮ ਦਿਖਾਓ ਦਿਖਾ haanji aaho challega |
| voice.bn_words:BN_DAY_WORDS | ਅੱਜ=0 ajj=0 ਭਲਕੇ=1 ਕੱਲ੍ਹ=1 ਕੱਲ=1 bhalke=1 ਪਰਸੋਂ=2 |
| voice.bn_words:BN_MONTH_VARIANTS | ਜਨਵਰੀ=1 ਫ਼ਰਵਰੀ=2 ਮਾਰਚ=3 ਅਪ੍ਰੈਲ=4 ਮਈ=5 ਜੂਨ=6 ਜੁਲਾਈ=7 ਅਗਸਤ=8 ਸਤੰਬਰ=9 ਅਕਤੂਬਰ=10 ਨਵੰਬਰ=11 ਦਸੰਬਰ=12 ਫਰਵਰੀ=2 ਅਪਰੈਲ=4 ਦਿਸੰਬਰ=12 |
| voice.bn_words:BN_MULTIPLIERS | ਹਜ਼ਾਰ=1000 ਹਜਾਰ=1000 ਲੱਖ=100000 lakkh=100000 ਕਰੋੜ=10000000 |
| voice.bn_words:BN_NUMBER_VARIANTS | ਸਿਫ਼ਰ=0 ਇੱਕ=1 ਦੋ=2 ਤਿੰਨ=3 ਚਾਰ=4 ਪੰਜ=5 ਛੇ=6 ਸੱਤ=7 ਅੱਠ=8 ਨੌਂ=9 ਦਸ=10 ਗਿਆਰਾਂ=11 ਬਾਰਾਂ=12 ਤੇਰਾਂ=13 ਚੌਦਾਂ=14 ਪੰਦਰਾਂ=15 ਸੋਲਾਂ=16 ਸਤਾਰਾਂ=17 ਅਠਾਰਾਂ=18 ਉੱਨੀ=19 ਵੀਹ=20 ਇੱਕੀ=21 ਬਾਈ=22 ਤੇਈ=23 ਚੌਵੀ=24 ਪੱਚੀ=25 ਛੱਬੀ=26 ਸਤਾਈ=27 ਅਠਾਈ=28 ਉਣੱਤੀ=29 ਤੀਹ=30 ਇਕੱਤੀ=31 ਬੱਤੀ=32 ਤੇਤੀ=33 ਚੌਂਤੀ=34 ਪੈਂਤੀ=35 ਛੱਤੀ=36 ਸੈਂਤੀ=37 ਅਠੱਤੀ=38 ਉਣਤਾਲੀ=39 ਚਾਲੀ=40 ਇਕਤਾਲੀ=41 ਬਿਆਲੀ=42 ਤਰਤਾਲੀ=43 ਚੁਤਾਲੀ=44 ਪੰਤਾਲੀ=45 ਛਿਆਲੀ=46 ਸੰਤਾਲੀ=47 ਅਠਤਾਲੀ=48 ਉਣੰਜਾ=49 ਪੰਜਾਹ=50 ਇਕਵੰਜਾ=51 ਬਵੰਜਾ=52 ਤਰਵੰਜਾ=53 ਚੁਰੰਜਾ=54 ਪਚਵੰਜਾ=55 ਛਪੰਜਾ=56 ਸਤਵੰਜਾ=57 ਅਠਵੰਜਾ=58 ਉਣਾਹਠ=59 ਸੱਠ=60 ਇਕਾਹਠ=61 ਬਾਹਠ=62 ਤਰੇਂਹਠ=63 ਚੌਂਹਠ=64 ਪੈਂਹਠ=65 ਛਿਆਹਠ=66 ਸਤਾਹਠ=67 ਅਠਾਹਠ=68 ਉਣੱਤਰ=69 ਸੱਤਰ=70 ਇਕਹੱਤਰ=71 ਬਹੱਤਰ=72 ਤਿਹੱਤਰ=73 ਚੁਹੱਤਰ=74 ਪੰਝੱਤਰ=75 ਛਿਹੱਤਰ=76 ਸਤੱਤਰ=77 ਅਠੱਤਰ=78 ਉਣਾਸੀ=79 ਅੱਸੀ=80 ਇਕਾਸੀ=81 ਬਿਆਸੀ=82 ਤਿਰਾਸੀ=83 ਚੁਰਾਸੀ=84 ਪਚਾਸੀ=85 ਛਿਆਸੀ=86 ਸਤਾਸੀ=87 ਅਠਾਸੀ=88 ਉਣਾਨਵੇਂ=89 ਨੱਬੇ=90 ਇਕਾਨਵੇਂ=91 ਬਾਨਵੇਂ=92 ਤਿਰਾਨਵੇਂ=93 ਚੁਰਾਨਵੇਂ=94 ਪਚਾਨਵੇਂ=95 ਛਿਆਨਵੇਂ=96 ਸਤਾਨਵੇਂ=97 ਅਠਾਨਵੇਂ=98 ਨੜਿੰਨਵੇਂ=99 ਸੌ=100 ਇਕ=… |
| voice.bn_words:BN_ZERO_ANSWERS | ਕੋਈ ਨਹੀਂ ਬੱਚੇ ਨਹੀਂ ਨਹੀਂ ਹੈ ਕੋਈ ਵੀ ਨਹੀਂ bachche nahin ne |
| voice.booking_voice:NUMBER_WORDS | ਸਿਫ਼ਰ=0 ਇੱਕ=1 ਦੋ=2 ਤਿੰਨ=3 ਚਾਰ=4 ਪੰਜ=5 ਛੇ=6 ਸੱਤ=7 ਅੱਠ=8 ਨੌਂ=9 ਦਸ=10 ਗਿਆਰਾਂ=11 ਬਾਰਾਂ=12 ਤੇਰਾਂ=13 ਚੌਦਾਂ=14 ਪੰਦਰਾਂ=15 ਸੋਲਾਂ=16 ਸਤਾਰਾਂ=17 ਅਠਾਰਾਂ=18 ਉੱਨੀ=19 ਵੀਹ=20 ਇੱਕੀ=21 ਬਾਈ=22 ਤੇਈ=23 ਚੌਵੀ=24 ਪੱਚੀ=25 ਛੱਬੀ=26 ਸਤਾਈ=27 ਅਠਾਈ=28 ਉਣੱਤੀ=29 ਤੀਹ=30 ਇਕੱਤੀ=31 ਬੱਤੀ=32 ਤੇਤੀ=33 ਚੌਂਤੀ=34 ਪੈਂਤੀ=35 ਛੱਤੀ=36 ਸੈਂਤੀ=37 ਅਠੱਤੀ=38 ਉਣਤਾਲੀ=39 ਚਾਲੀ=40 ਇਕਤਾਲੀ=41 ਬਿਆਲੀ=42 ਤਰਤਾਲੀ=43 ਚੁਤਾਲੀ=44 ਪੰਤਾਲੀ=45 ਛਿਆਲੀ=46 ਸੰਤਾਲੀ=47 ਅਠਤਾਲੀ=48 ਉਣੰਜਾ=49 ਪੰਜਾਹ=50 ਇਕਵੰਜਾ=51 ਬਵੰਜਾ=52 ਤਰਵੰਜਾ=53 ਚੁਰੰਜਾ=54 ਪਚਵੰਜਾ=55 ਛਪੰਜਾ=56 ਸਤਵੰਜਾ=57 ਅਠਵੰਜਾ=58 ਉਣਾਹਠ=59 ਸੱਠ=60 ਇਕਾਹਠ=61 ਬਾਹਠ=62 ਤਰੇਂਹਠ=63 ਚੌਂਹਠ=64 ਪੈਂਹਠ=65 ਛਿਆਹਠ=66 ਸਤਾਹਠ=67 ਅਠਾਹਠ=68 ਉਣੱਤਰ=69 ਸੱਤਰ=70 ਇਕਹੱਤਰ=71 ਬਹੱਤਰ=72 ਤਿਹੱਤਰ=73 ਚੁਹੱਤਰ=74 ਪੰਝੱਤਰ=75 ਛਿਹੱਤਰ=76 ਸਤੱਤਰ=77 ਅਠੱਤਰ=78 ਉਣਾਸੀ=79 ਅੱਸੀ=80 ਇਕਾਸੀ=81 ਬਿਆਸੀ=82 ਤਿਰਾਸੀ=83 ਚੁਰਾਸੀ=84 ਪਚਾਸੀ=85 ਛਿਆਸੀ=86 ਸਤਾਸੀ=87 ਅਠਾਸੀ=88 ਉਣਾਨਵੇਂ=89 ਨੱਬੇ=90 ਇਕਾਨਵੇਂ=91 ਬਾਨਵੇਂ=92 ਤਿਰਾਨਵੇਂ=93 ਚੁਰਾਨਵੇਂ=94 ਪਚਾਨਵੇਂ=95 ਛਿਆਨਵੇਂ=96 ਸਤਾਨਵੇਂ=97 ਅਠਾਨਵੇਂ=98 ਨੜਿੰਨਵੇਂ=99 ਸੌ=100 ਇਕ=… |
| voice.booking_voice:_AC | ਏਸੀ ਕਲਾਸ ਟਿਅਰ |
| voice.booking_voice:_AGE_LABELS | ਉਮਰ |
| voice.booking_voice:_AGE_UNITS | ਉਮਰ ਸਾਲ ਵਰ੍ਹੇ |
| voice.booking_voice:_AIRLINE_FILLER | ਏਅਰਲਾਈਨ ਏਅਰਲਾਈਨਜ਼ ਫ਼ਲਾਈਟ ਚਾਹੀਦੀ ਕੋਈ ਵੀ ਸਿਰਫ਼ chahidi |
| voice.booking_voice:_AIRLINE_PHRASES | ਇੰਡੀਗੋ → IndiGo ਏਅਰ ਇੰਡੀਆ → Air India ਸਪਾਈਸਜੈੱਟ → SpiceJet ਵਿਸਤਾਰਾ → Vistara ਅਕਾਸਾ ਏਅਰ → Akasa Air ਏਅਰ ਇੰਡੀਆ ਐਕਸਪ੍ਰੈੱਸ → Air India Express ਅਲਾਇੰਸ ਏਅਰ → Alliance Air |
| voice.booking_voice:_SAID_PHRASES | ਇੰਡੀਗੋ → IndiGo ਏਅਰ ਇੰਡੀਆ → Air India ਸਪਾਈਸਜੈੱਟ → SpiceJet ਵਿਸਤਾਰਾ → Vistara ਅਕਾਸਾ ਏਅਰ → Akasa Air ਏਅਰ ਇੰਡੀਆ ਐਕਸਪ੍ਰੈੱਸ → Air India Express ਅਲਾਇੰਸ ਏਅਰ → Alliance Air |
| voice.booking_voice:_BN_AIRLINE_PHRASES | ਇੰਡੀਗੋ → IndiGo ਏਅਰ ਇੰਡੀਆ → Air India ਸਪਾਈਸਜੈੱਟ → SpiceJet ਵਿਸਤਾਰਾ → Vistara ਅਕਾਸਾ ਏਅਰ → Akasa Air ਏਅਰ ਇੰਡੀਆ ਐਕਸਪ੍ਰੈੱਸ → Air India Express ਅਲਾਇੰਸ ਏਅਰ → Alliance Air |
| voice.booking_voice:_ALL_SERVICES | ਸਾਰੇ ਸਾਰਾ ਤਿੰਨੋਂ sare tinno |
| voice.booking_voice:_ALL_TIME_WORDS | ਸਵੇਰੇ ਸਵੇਰ ਤੜਕੇ savere tadke ਦੁਪਹਿਰੇ ਦੁਪਹਿਰ dupehre ਸ਼ਾਮੀਂ ਸ਼ਾਮ shamin ਰਾਤੀਂ ਰਾਤ ਨਾਈਟ ratin |
| voice.booking_voice:_BOOK | ਬੁੱਕ ਬੁਕਿੰਗ |
| voice.booking_voice:_BUDGET | ਬਜਟ ਚੀਪ ਸਸਤਾ ਸਸਤੀ ਘੱਟ |
| voice.booking_voice:_CHEAPEST | ਬਜਟ ਚੀਪ ਸਸਤਾ ਸਸਤੀ ਘੱਟ |
| voice.booking_voice:_CANCEL_PHRASES | (ਹਾਲੇ ਨਹੀਂ) (ਬੁਕਿੰਗ ਰੱਦ) (ਬੁਕਿੰਗ ਕੈਂਸਲ) (ਬੰਦ ਕਰੋ) (ਰਹਿਣ ਦਿਓ) (booking cancel) (rehan dio) (band karo ji) |
| voice.booking_voice:_CANCEL_WORDS | ਕੈਂਸਲ ਰੱਦ ਬੰਦ ਰਹਿਣਦਿਓ |
| voice.booking_voice:_CLASS_NUM | ਫ਼ਸਟ=1A ਪਹਿਲਾ=1A ਇੱਕ=1A pehla=1A ਸੈਕੰਡ=2A ਦੂਜਾ=2A ਦੋ=2A dooja=2A ਥਰਡ=3A ਤੀਜਾ=3A ਤਿੰਨ=3A teeja=3A |
| voice.booking_voice:_CLASS_NUM_STAR | ਤਿੰਨ=3 ਥ੍ਰੀ=3 tinn=3 ਚਾਰ=4 ਫ਼ੋਰ=4 ਪੰਜ=5 ਫ਼ਾਈਵ=5 panj=5 |
| voice.booking_voice:_DECIDE_PHRASES | (ਤੁਸੀਂ ਹੀ ਦੇਖ ਲਓ) (ਤੁਸੀਂ ਦੱਸੋ) (ਕੁਝ ਵੀ ਚੱਲੇਗਾ) (ਕੋਈ ਵੀ ਚੱਲੇਗਾ) (ਤੁਹਾਡੀ ਮਰਜ਼ੀ) (tusi hi dekh lao) (kujh vi challega) |
| voice.booking_voice:_DECIDE_WORDS | ਮਰਜ਼ੀ ਕੁਝ ਦੇਖ |
| voice.booking_voice:_DIGIT_WORDS | ਸਿਫ਼ਰ=0 ਇੱਕ=1 ਦੋ=2 ਤਿੰਨ=3 ਚਾਰ=4 ਪੰਜ=5 ਛੇ=6 ਸੱਤ=7 ਅੱਠ=8 ਨੌਂ=9 ਇਕ=1 tinn=3 panj=5 |
| voice.booking_voice:_DONT_KNOW | ਪਤਾ |
| voice.booking_voice:_FIX_NAME | ਨਾਂ ਨਾਮ ਨੇਮ |
| voice.booking_voice:_FIX_NEG | ਨਹੀਂ ਨਹੀ ਨਾ ਨਾਂਹ ਗਲਤ ਗ਼ਲਤ ਰੱਦ ਕੈਂਸਲ ਬੰਦ ਰਹਿਣ ਨੋ galat rehan |
| voice.booking_voice:_F_AIRLINE | ਏਅਰਲਾਈਨ ਏਅਰਲਾਈਨਜ਼ |
| voice.booking_voice:_F_CLASS | ਕਲਾਸ ਕੋਚ ਸਲੀਪਰ ਟਿਅਰ |
| voice.booking_voice:_F_NUMBER | ਨੰਬਰ |
| voice.booking_voice:_F_PEOPLE | ਮੁਸਾਫ਼ਰ ਮੁਸਾਫ਼ਰਾਂ ਪੈਸੰਜਰ ਸਵਾਰੀ ਸਵਾਰੀਆਂ swari |
| voice.booking_voice:_F_PEOPLE_WITH | ਬਦਲੋ ਬਦਲਣਾ ਬਦਲਾਅ ਨਾਂ ਨਾਮ ਨੇਮ ਉਮਰ |
| voice.booking_voice:_F_PHONE | ਫ਼ੋਨ ਫੋਨ ਮੋਬਾਈਲ |
| voice.booking_voice:_F_ROOMS | ਕਮਰਾ ਕਮਰੇ ਰੂਮ |
| voice.booking_voice:_F_TATKAL | ਤਤਕਾਲ |
| voice.booking_voice:_F_TIME | ਟਾਈਮ ਵੇਲਾ ਸਮਾਂ vela |
| voice.booking_voice:_LEAD_LINK | ਦਾ ਦੀ ਦੇ |
| voice.booking_voice:_LUXURY | ਲਗਜ਼ਰੀ ਆਲੀਸ਼ਾਨ ਪ੍ਰੀਮੀਅਮ |
| voice.booking_voice:_NAME_EXTRA_FILLER | ਬਾਈ ਭੈਣ ਸਿਰਫ਼ |
| voice.booking_voice:_NAME_FILLER | ਮੇਰਾ ਮੇਰੀ ਪਹਿਲਾ ਦੂਜਾ ਨਾਂ ਮੁਸਾਫ਼ਰ ਬੱਚਾ ਮੁੰਡਾ ਕੁੜੀ ਹੈ |
| voice.booking_voice:_NAME_MARKERS | ਨਾਂ ਨਾਮ ਨੇਮ |
| voice.booking_voice:_NOT_OURS | ਆਟੋ ਉਬਰ ਓਲਾ ਕੈਬ ਟੇਬਲ ਟੈਕਸੀ ਰੈਸਟੋਰੈਂਟ |
| voice.booking_voice:_NO_WORDS | ਨਹੀਂ ਨਹੀ ਨਾ ਨਾਂਹ ਗਲਤ ਗ਼ਲਤ ਰੱਦ ਕੈਂਸਲ ਬੰਦ ਰਹਿਣ ਨੋ galat rehan |
| voice.booking_voice:_PARTS | services: ਸਰਵਿਸ ਸੇਵਾ; flight: ਫ਼ਲਾਈਟ ਫਲਾਈਟ ਜਹਾਜ਼ jahaz; train: ਟ੍ਰੇਨ ਰੇਲ ਗੱਡੀ; hotel: ਹੋਟਲ ਰਹਿਣਾ; travellers: ਮੁਸਾਫ਼ਰ ਨਾਂ ਉਮਰ ਬੰਦੇ bande; phone: ਫ਼ੋਨ ਫੋਨ ਮੋਬਾਈਲ |
| voice.booking_voice:_PHONE_FILLER | ਫ਼ੋਨ ਫੋਨ ਮੋਬਾਈਲ ਨੰਬਰ |
| voice.booking_voice:_REPEAT | ਡਬਲ=2 ਟ੍ਰਿਪਲ=3 |
| voice.booking_voice:_SERVICE_WORDS | flight: ਫ਼ਲਾਈਟ ਫਲਾਈਟ ਜਹਾਜ਼ jahaz; train: ਟ੍ਰੇਨ ਰੇਲ ਗੱਡੀ; hotel: ਹੋਟਲ ਰਹਿਣਾ |
| voice.booking_voice:_SLEEPER | ਸਲੀਪਰ |
| voice.booking_voice:_STAR | ਸਟਾਰ |
| voice.booking_voice:_TIMES | morning: ਸਵੇਰੇ ਸਵੇਰ ਤੜਕੇ savere tadke; afternoon: ਦੁਪਹਿਰੇ ਦੁਪਹਿਰ dupehre; evening: ਸ਼ਾਮੀਂ ਸ਼ਾਮ shamin; night: ਰਾਤੀਂ ਰਾਤ ਨਾਈਟ ratin |
| voice.booking_voice:_WHO | ਮੁਸਾਫ਼ਰ ਮੁਸਾਫ਼ਰਾਂ ਪੈਸੰਜਰ ਸਵਾਰੀ ਸਵਾਰੀਆਂ swari |
| voice.booking_voice:_YATRI_LIKE | ਮੁਸਾਫ਼ਰ ਮੁਸਾਫ਼ਰਾਂ ਪੈਸੰਜਰ ਸਵਾਰੀ ਸਵਾਰੀਆਂ swari |
| voice.booking_voice:_YES_EXTRA | ਹਾਂ ਹਾਂਜੀ ਆਹੋ ਜੀ ਠੀਕ ਸਹੀ ਚੰਗਾ ਚੱਲੇਗਾ ਬਿਲਕੁਲ ਪੱਕਾ ਓਕੇ ਕਨਫ਼ਰਮ ਕਨਫਰਮ ਦਿਖਾਓ ਦਿਖਾ haanji aaho challega |
| voice.confirm_words:_FILLER | ਇਹ ਉਹ ਤੁਸੀਂ ਹਾਲੇ ਫਿਰ ਪਲੀਜ਼ ਕਿਰਪਾ ਵੇਰਵਾ ਸਾਰਾ ਸਾਰੇ ਨੂੰ tusi ਟ੍ਰਿਪ ਸਫ਼ਰ ਸਫਰ ਘੁੰਮਣ ਪਲਾਨ ਇਟਿਨਰਰੀ ghumman ਧੰਨਵਾਦ ਸ਼ੁਕਰੀਆ ਥੈਂਕਸ dhanvaad |
| voice.confirm_words:_NEGATIVE | ਨਹੀਂ ਨਹੀ ਨਾ ਨਾਂਹ ਗਲਤ ਗ਼ਲਤ ਰੱਦ ਕੈਂਸਲ ਬੰਦ ਰਹਿਣ ਨੋ galat rehan ਬਦਲੋ ਬਦਲਣਾ ਬਦਲਾਅ badlo badalna ਹੋਰ ਰੁਕੋ ਠਹਿਰੋ ruko thehro |
| voice.confirm_words:_POSITIVE | ਹਾਂ ਹਾਂਜੀ ਆਹੋ ਜੀ ਠੀਕ ਸਹੀ ਚੰਗਾ ਚੱਲੇਗਾ ਬਿਲਕੁਲ ਪੱਕਾ ਓਕੇ ਕਨਫ਼ਰਮ ਕਨਫਰਮ ਦਿਖਾਓ ਦਿਖਾ haanji aaho challega ਕਰੋ ਕਰੀਏ ਪਾਓ ਬਣਾਓ ਚੱਲੀਏ banao challiye |
| voice.confirm_words:_POSITIVE_PHRASES | (ਕਰ ਦਿਓ) (ਸ਼ੁਰੂ ਕਰੀਏ) (ਚਲੋ ਚੱਲੀਏ) (ਹਾਂ ਕਰੋ) (kar dio) (chalo challiye) |
| voice.draft:NOT_A_CITY_WORDS | ਮੈਨੂੰ ਮੇਰਾ ਹਾਲੇ ਸ਼ਹਿਰ ਥਾਂ ਪਤਾ ਇਹ ਉਹ ਸਿਟੀ ਜਾਵਾਂ ਦੱਸਾਂ ਥੋੜ੍ਹਾ ਰਹਿਣ ਨਹੀਂ ਠੀਕ mainu haale ਨਹੀਂ ਨਹੀ ਨਾ ਨਾਂਹ ਗਲਤ ਗ਼ਲਤ ਰੱਦ ਕੈਂਸਲ ਬੰਦ ਰਹਿਣ ਨੋ galat rehan ਪਤਾ |
| voice.tools.lookups:DAY_WORDS | ਅੱਜ=0 ajj=0 ਭਲਕੇ=1 ਕੱਲ੍ਹ=1 ਕੱਲ=1 bhalke=1 ਪਰਸੋਂ=2 |
| trip_purpose:_LABELS_BN | hackathon: ਹੈਕਾਥਾਨ; conference: ਕਾਨਫ਼ਰੰਸ; wedding: ਵਿਆਹ; workshop: ਵਰਕਸ਼ਾਪ; interview: ਇੰਟਰਵਿਊ; exam: ਪੇਪਰ ਇਮਤਿਹਾਨ; event: ਇਵੈਂਟ; work: ਕੰਮ; office: ਦਫ਼ਤਰ; meeting: ਮੀਟਿੰਗ; client: ਕਲਾਇੰਟ; business: ਬਿਜ਼ਨਸ ਕਾਰੋਬਾਰ; seminar: ਸੈਮੀਨਾਰ |
| trip_purpose:_SKIP_PHRASES_BN | ਪਤਾ ਨਹੀਂ ਕੁਝ ਨਹੀਂ ਰਹਿਣ ਦਿਓ ਬਾਅਦ ਵਿੱਚ ਸਕਿੱਪ ਨਹੀਂ |
| trip_purpose:_TYPE_WORDS_BN | event: ਹੈਕਾਥਾਨ ਇਵੈਂਟ ਪ੍ਰੋਗਰਾਮ ਕਾਨਫ਼ਰੰਸ ਸੈਮੀਨਾਰ ਵਿਆਹ ਵਰਕਸ਼ਾਪ ਇੰਟਰਵਿਊ ਪੇਪਰ ਇਮਤਿਹਾਨ; business: ਕੰਮ ਬਿਜ਼ਨਸ ਕਾਰੋਬਾਰ ਮੀਟਿੰਗ ਦਫ਼ਤਰ ਕਲਾਇੰਟ; pilgrimage: ਗੁਰਦੁਆਰਾ ਮੰਦਰ ਦਰਸ਼ਨ ਯਾਤਰਾ ਮੱਥਾ; leisure: ਘੁੰਮਣ ਛੁੱਟੀਆਂ ਟੂਰ ਹਾਲੀਡੇ |
