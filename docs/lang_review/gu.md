# Gujarati (gu) strings for review

From `backend/voice/lang_packs/gu.py`. **Not reviewed by a native speaker.** Voice: `bhavik_gu_conversation`.
Please check: is it the way people speak (not bookish), is it short, and do the word lists have the words you
would say? The Roman column is a letter-by-letter reading aid. `{x}` is filled in while the app runs.

## Fixed replies

| key | English meaning | Gujarati | Roman (approx.) |
|---|---|---|---|
| booking_flow:ALREADY | Your request {no} is already saved. | તમારી રિક્વેસ્ટ {no} પહેલેથી સેવ છે. | tamaaree rikvest {no} pahelethee sev chhe. |
| booking_flow:CANCELLED | Okay. | સારું. | saarum. |
| booking_flow:DONE | This is a test for now. Nothing was sent. | આ હમણાં ફક્ત ટેસ્ટ છે. કશું મોકલ્યું નથી. | aa hamanaam phakt test chhe. kashum mokalyum nathee. |
| booking_flow:SAVED | Your request is saved: {no}. This is a test for now; it was not sent to the partner. | તમારી રિક્વેસ્ટ સેવ થઈ ગઈ: {no}. આ હમણાં ટેસ્ટ છે, પાર્ટનરને મોકલી નથી. | tamaaree rikvest sev thaee gaee: {no}. aa hamanaam test chhe, paartanarane mokalee nathee. |
| booking_flow:SENDING | Your request is saved: {no}. We are sending it to the partner. | તમારી રિક્વેસ્ટ સેવ થઈ ગઈ: {no}. પાર્ટનરને મોકલી રહ્યા છીએ. | tamaaree rikvest sev thaee gaee: {no}. paartanarane mokalee rahyaa chheee. |
| booking_flow:SEND_FAILED | Your request is saved ({no}), but sending it to the partner failed. We will try again. | તમારી રિક્વેસ્ટ સેવ થઈ ({no}), પણ પાર્ટનરને મોકલી શકાઈ નથી. ફરી પ્રયત્ન કરીશું. | tamaaree rikvest sev thaee ({no}), pan paartanarane mokalee shakaaee nathee. pharee prayatn kareeshum. |
| booking_flow:SENT | Your request is saved: {no}. It has been sent to the partner; they will contact you within {hours} hours. | તમારી રિક્વેસ્ટ સેવ થઈ: {no}. પાર્ટનરને મોકલી દીધી, {hours} કલાકમાં એ લોકો કોલ કરશે. | tamaaree rikvest sev thaee: {no}. paartanarane mokalee deedhee, {hours} kalaakamaam e loko kol karashe. |
| voice.agent:DECLINE_REPLY | I can only help with your trip. | હું ફક્ત તમારી ટ્રિપ માટે મદદ કરી શકું. | hum phakt tamaaree trip maate madad karee shakum. |
| tour_guide_service:VOICE_NOTE | Details may vary. | વિગતો બદલાઈ શકે છે. | vigato badalaaee shake chhe. |
| tour_guide_service:VOICE_NO_FACTS | I couldn't find reliable info right now. | અત્યારે ભરોસાપાત્ર માહિતી મળી નથી. | atyaare bharosaapaatr maahitee malee nathee. |
| voice.agent:ACK_REPLY | Okay. | સારું. | saarum. |
| voice.agent:ANSWER_FAILED | I couldn't get an answer right now, please ask again in a moment. | અત્યારે જવાબ મળ્યો નથી, થોડી વાર પછી પૂછો. | atyaare javaab malyo nathee, thodee vaar pachhee poochho. |
| voice.agent:CANCELLED_REPLY | Okay, no trip was created. Nothing was saved. | સારું, ટ્રિપ નથી બનાવતા. કશું સેવ થયું નથી. | saarum, trip nathee banaavataa. kashum sev thayum nathee. |
| voice.agent:CONFIRMED_REPLY | Creating your trip. | તમારી ટ્રિપ બનાવી રહ્યા છીએ. | tamaaree trip banaavee rahyaa chheee. |
| voice.agent:DATE_AGAIN | Okay, from which date to which date? | સારું, કઈ તારીખથી કઈ તારીખ સુધી? | saarum, kaee taareekhathee kaee taareekh sudhee? |
| voice.agent:DAYS_LENGTH | , {n} days | , {n} દિવસ | , {n} divas |
| voice.agent:DELETE_REPLY | To delete a trip, please tap the delete button yourself, carefully. | ટ્રિપ ડિલીટ કરવા, જોઈને ડિલીટ બટન તમે જ દબાવો. | trip dileet karavaa, joeene dileet batan tame j dabaavo. |
| voice.agent:EDIT_UNSUPPORTED_REPLY | I can't change an existing trip by voice yet. You can edit it on the trip screen with Swap or Optimize Day, add a place from the map with Add to Itinerary, or I can plan a new trip. | હાલની ટ્રિપ અવાજથી હજી બદલી શકાતી નથી. ટ્રિપ સ્ક્રીન પર સ્વેપ અથવા ઓપ્ટિમાઇઝ ડે વાપરો, મેપ પરથી જગ્યા ઉમેરો, નહીં તો નવી ટ્રિપ પ્લાન કરીએ. | haalanee trip avaajathee hajee badalee shakaatee nathee. trip skreen par svep athavaa optimaaijh de vaaparo, mep parathee jagyaa umero, naheem to navee trip plaan kareee. |
| voice.agent:FALLBACK_BY_LANG | Sorry, I didn't get that. Please say it again. | સોરી, સમજાયું નહીં. ફરી કહો. | soree, samajaayum naheem. pharee kaho. |
| voice.agent:NOTHING_CHANGED | Okay, nothing changed. | સારું, કશું બદલ્યું નથી. | saarum, kashum badalyum nathee. |
| voice.agent:NOTHING_TO_CONFIRM | There's nothing to confirm right now. | અત્યારે કન્ફર્મ કરવા જેવું કશું નથી. | atyaare kanpharm karavaa jevum kashum nathee. |
| voice.agent:ORIGIN_SKIPPED | Okay, without a starting city. | સારું, નીકળવાનું શહેર લીધા વગર કરું છું. | saarum, neekalavaanum shaher leedhaa vagar karum chhum. |
| voice.agent:PLAN_ACCEPTED | Okay, we'll start from the checked plan. | સારું, ચેક કરેલા પ્લાનથી શરૂ કરીએ. | saarum, chek karelaa plaanathee sharoo kareee. |
| voice.agent:PLAN_OFFER | There's a checked plan for {name}. Shall we start with it? | {name} માટે ચેક કરેલો એક પ્લાન છે. એનાથી શરૂ કરું? | {name} maate chek karelo ek plaan chhe. enaathee sharoo karum? |
| voice.agent:READY_REPLY | All details are on the review page. Check them and tap Proceed, or say yes. | બધી વિગતો રિવ્યૂ પેજ પર છે. જોઈને પ્રોસીડ દબાવો, અથવા હા કહો. | badhee vigato rivyoo pej par chhe. joeene proseed dabaavo, athavaa haa kaho. |
| voice.agent:REPLACED_NOTE | I dropped the previous trip draft. | જૂનો ટ્રિપ ડ્રાફ્ટ કાઢી નાખ્યો. | joono trip draapht kaadhee naakhyo. |
| voice.agent:TRY_LATER_REPLY | I can't answer right now, please try again in a little while. | અત્યારે કહી શકાતું નથી, થોડી વાર પછી પ્રયત્ન કરો. | atyaare kahee shakaatum nathee, thodee vaar pachhee prayatn karo. |
| voice.agent:UNCLEAR_REPLY | Samajh nahi aaya, phir se boliye. | સમજાયું નહીં, ફરી કહો. | samajaayum naheem, pharee kaho. |
| voice.booking_voice:AGE_GUESS | Is the age {age}? Is that right? | ઉંમર {age}? | ummar {age}? |
| voice.booking_voice:AIRLINE_ASK | {name} airline? Is that right? | {name} એરલાઇન? | {name} eralaain? |
| voice.booking_voice:DECIDE_OFFER | Shall I take it as 'you decide'? | 'તમે જ નક્કી કરો' એમ ગણું? | 'tame j nakkee karo' em ganum? |
| voice.booking_voice:NAME_UNCLEAR | I didn't get the name. Please say it again, or type it on the screen. | નામ સમજાયું નહીં. ફરી કહો, નહીં તો સ્ક્રીન પર ટાઇપ કરો. | naam samajaayum naheem. pharee kaho, naheem to skreen par taaip karo. |
| voice.booking_voice:NO_TRIP | Please open a trip first. | પહેલાં એક ટ્રિપ ખોલો. | pahelaam ek trip kholo. |
| voice.booking_voice:RESUMED | Continuing the booking: | બુકિંગ આગળ ચલાવું છું: | bukimg aagal chalaavum chhum: |
| voice.booking_voice:SAY_NAME | Please say the correct name. | સાચું નામ કહો. | saachum naam kaho. |
| voice.booking_voice:SCREEN_HINT | You can also tap a button on the screen. | સ્ક્રીન પરનું બટન પણ દબાવી શકો. | skreen paranum batan pan dabaavee shako. |
| voice.booking_voice:TYPE_HINT | You can also type it on the screen. | સ્ક્રીન પર ટાઇપ પણ કરી શકો. | skreen par taaip pan karee shako. |
| voice.booking_voice:TYPE_ONLY | Please type it on the screen. | સ્ક્રીન પર ટાઇપ કરો. | skreen par taaip karo. |
| voice.booking_voice:UNCLEAR | I didn't get that. | સમજાયું નહીં. | samajaayum naheem. |
| voice.draft:AREA_GIVE_UP | I couldn't find {name} either, so we'll go on without an area. | {name} પણ ન મળ્યું, એટલે એરિયા વગર કરું છું. | {name} pan n malyum, etale eriyaa vagar karum chhum. |
| voice.draft:AREA_RETRY | I couldn't find {name} near {city}. Say the area again, or say skip? | {city} પાસે {name} ન મળ્યું. એરિયા ફરી કહો, કે સ્કિપ કહો? | {city} paase {name} n malyum. eriyaa pharee kaho, ke skip kaho? |
| voice.draft:NEAR_AREA | , near {area} | , {area} પાસે | , {area} paase |
| voice.draft:ORIGIN_CHECK | Starting from {name}? Is that right? | {name} થી નીકળો છો? | {name} thee neekalo chho? |
| voice.draft:ORIGIN_GIVE_UP | I couldn't find {name} either, so we'll go on without a starting city. | {name} પણ ન મળ્યું, એટલે નીકળવાનું શહેર લીધા વગર કરું છું. | {name} pan n malyum, etale neekalavaanum shaher leedhaa vagar karum chhum. |
| voice.draft:ORIGIN_RETRY | I couldn't find {name}. Say it again, or say skip? | {name} ન મળ્યું. ફરી કહો, કે સ્કિપ કહો? | {name} n malyum. pharee kaho, ke skip kaho? |
| voice.draft:ORIGIN_SAME | Starting from {name} and going to {name}? Is that right? | {name} થી {name} જ જવું છે? | {name} thee {name} j javum chhe? |
| voice.draft:OWN_PURPOSE | for your {text} | તમારા {text} માટે | tamaaraa {text} maate |
| voice.draft:READBACK | {start} to {end}, {nights}{why}. Is that right? | {start} થી {end}, {nights}{why}. બરાબર? | {start} thee {end}, {nights}{why}. baraabar? |
| voice.draft:READBACK_FROM | {frm} to {to}, {start} to {end}, {nights}, {who}{why}. Is that right? | {frm} થી {to}, {start} થી {end}, {nights}, {who}{why}. બરાબર? | {frm} thee {to}, {start} thee {end}, {nights}, {who}{why}. baraabar? |
| voice.draft:SUMMARY | {dest}{origin}, {start} to {end}, {who}, budget ₹{budget:,}. Confirm saves what's on the review page. A trip can't be undone by voice. | {dest}{origin}, {start} થી {end}, {who}, બજેટ ₹{budget:,}. કન્ફર્મ કરશો તો રિવ્યૂ પેજની વિગતો સેવ થશે. અવાજથી ટ્રિપ પાછી લઈ શકાશે નહીં. | {dest}{origin}, {start} thee {end}, {who}, bajet ₹{budget:,}. kanpharm karasho to rivyoo pejanee vigato sev thashe. avaajathee trip paachhee laee shakaashe naheem. |
| voice.pages:NO_TRIP_REPLY | No trip is open, opening your trips. | કોઈ ટ્રિપ ખુલ્લી નથી, તમારી ટ્રિપ્સ ખોલું છું. | koee trip khullee nathee, tamaaree trips kholum chhum. |
| voice.pages:WHICH_PAGE_REPLY | Which page should I open? | કયું પેજ ખોલું? | kayum pej kholum? |
| voice.pipeline:EMPTY_BY_LANG | I didn't hear anything. Please say it again. | કશું સંભળાયું નહીં. ફરી કહો. | kashum sambhalaayum naheem. pharee kaho. |
| voice.tools.actions:ASK_WHICH | Which one: {names}? | કયું: {names}? | kayum: {names}? |
| voice.tools.actions:DAY_TAG | {title} (day {n}) | {title} (દિવસ {n}) | {title} (divas {n}) |
| voice.tools.lookups:DAY_ON | On {day} {mon} | {day} {mon} એ | {day} {mon} e |
| voice.tools.lookups:MAPS_UNAVAILABLE | Map search isn't available right now. | મેપ સર્ચ અત્યારે ઉપલબ્ધ નથી. | mep sarch atyaare upalabdh nathee. |
| voice.tools.lookups:NEARBY_FOUND | {Plural} {where}: {names}. Showing them on the map. | {where} આ {Plural} મળ્યાં: {names}. મેપ પર બતાવું છું. | {where} aa {Plural} malyaam: {names}. mep par bataavum chhum. |
| voice.tools.lookups:NEARBY_NONE | I couldn't find {plural} {where}. | {where} કોઈ {plural} ન મળ્યાં. | {where} koee {plural} n malyaam. |
| voice.tools.lookups:NO_LOCATION | I couldn't get your location. Please turn location on. | તમારું લોકેશન ન મળ્યું. લોકેશન ચાલુ કરો. | tamaarum lokeshan n malyum. lokeshan chaalu karo. |
| voice.tools.lookups:NO_SUCH_TRIP | I couldn't find a trip like that. | એવી ટ્રિપ ન દેખાઈ. | evee trip n dekhaaee. |
| voice.tools.lookups:RAIN_CHANCE | {p}% chance of rain | વરસાદની શક્યતા {p}% | varasaadanee shakyataa {p}% |
| voice.tools.lookups:ROUTE_NONE_STRAIGHT | {unavailable} In a straight line it's {straight}. | {unavailable} સીધું અંતર {straight}. | {unavailable} seedhum amtar {straight}. |
| voice.tools.lookups:ROUTE_UNAVAILABLE | Routes aren't available right now. | રૂટ અત્યારે મળતો નથી. | root atyaare malato nathee. |
| voice.tools.lookups:TEMP_HIGH | high {t}°C | વધુમાં વધુ તાપમાન {t}°C | vadhumaam vadhu taapamaan {t}°C |
| voice.tools.lookups:TRAVEL_REPLY | {name} is {dist} from your location, {dur} {words}. | {name} તમારા લોકેશનથી {dist}, {words} {dur} લાગશે. | {name} tamaaraa lokeshanathee {dist}, {words} {dur} laagashe. |
| voice.tools.lookups:WEATHER_REPLY | {when} in {name}: {parts}. | {when} {name} માં {parts}. | {when} {name} maam {parts}. |
| voice.tools.lookups:WHERE_HERE | around you | તમારી આસપાસ | tamaaree aasapaas |
| voice.tools.lookups:WHERE_NEAR | near {spoken} | {spoken} પાસે | {spoken} paase |
| voice.tools.lookups:WHICH_MONTH | the {mo} one | {mo} મહિનાવાળી | {mo} mahinaavaalee |
| voice.tools.smart:ONE_STOP | one stop | એક જગ્યા | ek jagyaa |
| booking_flow:ERRORS[services_empty] | Pick at least one: flight, train or hotel. | ફ્લાઇટ, ટ્રેન, હોટેલ: ઓછામાં ઓછું એક પસંદ કરો. | phlaait, tren, hotel: ochhaamaam ochhum ek pasamd karo. |
| booking_flow:ERRORS[choice_invalid] | I didn't get that. | સમજાયું નહીં. | samajaayum naheem. |
| booking_flow:ERRORS[name_invalid] | A name can only have letters, 2 to 60 of them. | નામમાં ફક્ત અક્ષરો હોવા જોઈએ, 2 થી 60. | naamamaam phakt aksharo hovaa joeee, 2 thee 60. |
| booking_flow:ERRORS[name_script] | Please write the name in English or Hindi. | નામ ગુજરાતી, અંગ્રેજી કે હિન્દીમાં લખો. | naam gujaraatee, amgrejee ke hindeemaam lakho. |
| booking_flow:ERRORS[airline_invalid] | Please say the airline's name in letters only. | એરલાઇનનું નામ ફક્ત અક્ષરોમાં કહો. | eralaainanum naam phakt aksharomaam kaho. |
| booking_flow:ERRORS[airline_script] | Please write the airline's name in English or Hindi. | એરલાઇનનું નામ ગુજરાતી, અંગ્રેજી કે હિન્દીમાં લખો. | eralaainanum naam gujaraatee, amgrejee ke hindeemaam lakho. |
| booking_flow:ERRORS[airline_name_needed] | Which airline? | કઈ એરલાઇન? | kaee eralaain? |
| booking_flow:ERRORS[age_mismatch] | Check and confirm ages that differ from the trip’s adult and child categories. | ટ્રિપના મોટા અને બાળકોની સંખ્યા સાથે ન મળતી ઉંમરો તપાસીને કન્ફર્મ કરો. | tripanaa motaa ane baalakonee samkhyaa saathe n malatee ummaro tapaaseene kanpharm karo. |
| booking_flow:ERRORS[age_invalid] | Please give an age as a whole number from 0 to 110. | ઉંમર 0 થી 110 વચ્ચેની પૂરી સંખ્યામાં કહો. | ummar 0 thee 110 vachchenee pooree samkhyaamaam kaho. |
| booking_flow:ERRORS[rooms_invalid] | Rooms can be 1 to 9. | રૂમ 1 થી 9 હોઈ શકે. | room 1 thee 9 hoee shake. |
| booking_flow:ERRORS[phone_invalid] | That number doesn't look right. Please give a 10-digit mobile number starting with 6, 7, 8 or 9. | એ નંબર બરાબર નથી. 6, 7, 8 કે 9 થી શરૂ થતો 10 આંકડાનો મોબાઇલ નંબર કહો. | e nambar baraabar nathee. 6, 7, 8 ke 9 thee sharoo thato 10 aamkadaano mobaail nambar kaho. |
| booking_flow:ERRORS[decide_not_allowed] | I need this one from you. | આ તમારે જ કહેવું પડશે. | aa tamaare j kahevum padashe. |
| booking_flow:ERRORS[stale] | This question has changed. | આ પ્રશ્ન બદલાઈ ગયો છે. | aa prashn badalaaee gayo chhe. |
| booking_flow:ERRORS[trip_past] | This trip is already over. | આ ટ્રિપ પૂરી થઈ ગઈ છે. | aa trip pooree thaee gaee chhe. |
| booking_flow:ERRORS[save_failed] | The request couldn't be saved. Please try again in a little while. | રિક્વેસ્ટ સેવ ન થઈ. થોડી વાર પછી ફરી પ્રયત્ન કરો. | rikvest sev n thaee. thodee vaar pachhee pharee prayatn karo. |
| booking_flow:ERRORS[no_travellers] | This trip has no travellers. | આ ટ્રિપમાં કોઈ મુસાફર નથી. | aa tripamaam koee musaaphar nathee. |
| booking_flow:PROMPTS[services] | Flight, train or hotel? Pick one or more. | ફ્લાઇટ, ટ્રેન, હોટેલ: શું જોઈએ? એક કે વધારે કહો. | phlaait, tren, hotel: shum joeee? ek ke vadhaare kaho. |
| booking_flow:PROMPTS[flight_time] | What time for the flight? Morning, afternoon, evening or night? | ફ્લાઇટ કયા સમયે? સવારે, બપોરે, સાંજે, રાત્રે? | phlaait kayaa samaye? savaare, bapore, saamje, raatre? |
| booking_flow:PROMPTS[flight_airline] | Any particular airline, or the cheapest? | કોઈ ખાસ એરલાઇન જોઈએ, કે સૌથી સસ્તી ચાલશે? | koee khaas eralaain joeee, ke sauthee sastee chaalashe? |
| booking_flow:PROMPTS[train_class] | Which train class? Sleeper, 3AC, 2AC or 1AC? | ટ્રેનમાં કયો ક્લાસ? સ્લીપર, 3AC, 2AC, કે 1AC? | trenamaam kayo klaas? sleepar, 3AC, 2AC, ke 1AC? |
| booking_flow:PROMPTS[train_time] | What time for the train? Morning, afternoon, evening or night? | ટ્રેન કયા સમયે? સવારે, બપોરે, સાંજે, રાત્રે? | tren kayaa samaye? savaare, bapore, saamje, raatre? |
| booking_flow:PROMPTS[train_tatkal] | Is Tatkal okay? | તત્કાલ ચાલશે? | tatkaal chaalashe? |
| booking_flow:PROMPTS[hotel_type] | What kind of hotel? Budget, 3-star or 4-star and above? | કેવી હોટેલ? બજેટ, 3-સ્ટાર, કે 4-સ્ટાર અને ઉપર? | kevee hotel? bajet, 3-staar, ke 4-staar ane upar? |
| booking_flow:PROMPTS[hotel_rooms] | How many rooms? 1 to 9. | કેટલા રૂમ? 1 થી 9. | ketalaa room? 1 thee 9. |
| booking_flow:PROMPTS[name_adult] | Traveller {n}'s name? | મુસાફર {n} નું નામ શું છે? | musaaphar {n} num naam shum chhe? |
| booking_flow:PROMPTS[name_child] | Child {n}'s name? | બાળક {n} નું નામ શું છે? | baalak {n} num naam shum chhe? |
| booking_flow:PROMPTS[travellers_intro] | Now the travellers' names and ages. | હવે મુસાફરોનાં નામ અને ઉંમર કહો. | have musaapharonaam naam ane ummar kaho. |
| booking_flow:PROMPTS[age] | How old is {name}? | {name} ની ઉંમર કેટલી? | {name} nee ummar ketalee? |
| booking_flow:PROMPTS[age_child_check] | {name} is {age}? This is a child's place. Is that right? | {name} ની ઉંમર {age} છે? આ બાળકની સીટ છે. બરાબર? | {name} nee ummar {age} chhe? aa baalakanee seet chhe. baraabar? |
| booking_flow:PROMPTS[age_adult_check] | {name} is {age}? This is an adult's place. Is that right? | {name} ની ઉંમર {age} છે? આ મોટાની સીટ છે. બરાબર? | {name} nee ummar {age} chhe? aa motaanee seet chhe. baraabar? |
| booking_flow:PROMPTS[phone] | Please give one mobile number, 10 digits. | 10 આંકડાનો મોબાઇલ નંબર કહો. | 10 aamkadaano mobaail nambar kaho. |
| booking_flow:PROMPTS[phone_ok] | Number: {digits}. Is that right? | નંબર: {digits}. બરાબર? | nambar: {digits}. baraabar? |
| booking_flow:PROMPTS[review] | Is that right? | બરાબર છે? | baraabar chhe? |
| booking_flow:PROMPTS[review_screen] | Please check the details. | વિગતો જુઓ. | vigato juo. |
| booking_flow:PROMPTS[change] | What should I change? Flight, train, hotel, travellers or phone? | શું બદલવું છે? ફ્લાઇટ, ટ્રેન, હોટેલ, મુસાફરો, કે ફોન? | shum badalavum chhe? phlaait, tren, hotel, musaapharo, ke phon? |
| booking_flow:_SPOKEN[morning] | morning | સવારે | savaare |
| booking_flow:_SPOKEN[afternoon] | afternoon | બપોરે | bapore |
| booking_flow:_SPOKEN[evening] | evening | સાંજે | saamje |
| booking_flow:_SPOKEN[night] | night | રાત્રે | raatre |
| booking_flow:_SPOKEN[any] | any | ગમે ત્યારે | game tyaare |
| booking_flow:_SPOKEN[SL] | sleeper | સ્લીપર | sleepar |
| booking_flow:_SPOKEN[3A] | 3AC | 3AC | 3AC |
| booking_flow:_SPOKEN[2A] | 2AC | 2AC | 2AC |
| booking_flow:_SPOKEN[1A] | 1AC | 1AC | 1AC |
| booking_flow:_SPOKEN[budget] | budget | બજેટ | bajet |
| booking_flow:_SPOKEN[3star] | 3-star | 3-સ્ટાર | 3-staar |
| booking_flow:_SPOKEN[4plus] | 4-star or above | 4-સ્ટાર કે ઉપર | 4-staar ke upar |
| booking_flow:_SPOKEN[cheapest] | cheapest | સૌથી સસ્તી | sauthee sastee |
| booking_flow:_SPOKEN[tatkal_yes] | Tatkal okay | તત્કાલ ચાલશે | tatkaal chaalashe |
| booking_flow:_SPOKEN[tatkal_no] | no Tatkal | તત્કાલ નહીં | tatkaal naheem |
| booking_flow:_SPOKEN[room] | room | રૂમ | room |
| booking_flow:_SPOKEN[rooms] | rooms | રૂમ | room |
| booking_flow:_SPOKEN[traveller] | traveller | મુસાફર | musaaphar |
| booking_flow:_SPOKEN[travellers] | travellers | મુસાફરો | musaapharo |
| booking_flow:_SPOKEN[consent] | Details go to our booking partner. | વિગતો અમારા બુકિંગ પાર્ટનરને જશે. | vigato amaaraa bukimg paartanarane jashe. |
| voice.draft:PROBLEMS[place_not_found] | I couldn't find {name} in India. Which place? | {name} ભારતમાં ન મળ્યું. કઈ જગ્યા? | {name} bhaaratamaam n malyum. kaee jagyaa? |
| voice.draft:PROBLEMS[date_unclear] | I didn't get the date. | તારીખ સમજાઈ નહીં. | taareekh samajaaee naheem. |
| voice.draft:PROBLEMS[days_range] | A trip can be 1 to 30 days. | ટ્રિપ 1 થી 30 દિવસની હોઈ શકે. | trip 1 thee 30 divasanee hoee shake. |
| voice.draft:PROBLEMS[past_date] | That date has passed. Please say a future date. | એ તારીખ જતી રહી. આવનારી તારીખ કહો. | e taareekh jatee rahee. aavanaaree taareekh kaho. |
| voice.draft:PROBLEMS[too_far_ahead] | Trips can start at most a year ahead. | ટ્રિપ વધુમાં વધુ એક વર્ષ પહેલાં પ્લાન કરી શકાય. | trip vadhumaam vadhu ek varsh pahelaam plaan karee shakaay. |
| voice.draft:PROBLEMS[end_before_start] | The end date is before the start date. | છેલ્લી તારીખ શરૂઆતની તારીખ પહેલાંની છે. | chhellee taareekh sharooaatanee taareekh pahelaamnee chhe. |
| voice.draft:PROBLEMS[too_long] | A trip can be at most 30 days. | ટ્રિપ વધુમાં વધુ 30 દિવસની. | trip vadhumaam vadhu 30 divasanee. |
| voice.draft:PROBLEMS[start_first] | Please tell me the start date first. | પહેલાં શરૂઆતની તારીખ કહો. | pahelaam sharooaatanee taareekh kaho. |
| voice.draft:PROBLEMS[adults_min] | At least one adult must travel. | ઓછામાં ઓછી એક મોટી વ્યક્તિ જોઈએ. | ochhaamaam ochhee ek motee vyakti joeee. |
| voice.draft:PROBLEMS[children_unclear] | I didn't get the number of children. | બાળકોની સંખ્યા સમજાઈ નહીં. | baalakonee samkhyaa samajaaee naheem. |
| voice.draft:PROBLEMS[too_many] | A trip can have at most {n} travelers. | એક ટ્રિપમાં વધુમાં વધુ {n} મુસાફરો. | ek tripamaam vadhumaam vadhu {n} musaapharo. |
| voice.draft:PROBLEMS[budget_unclear] | I didn't get the budget. | બજેટ સમજાયું નહીં. | bajet samajaayum naheem. |
| voice.draft:PROBLEMS[budget_min] | The budget must be at least ₹{n:,}. | બજેટ ઓછામાં ઓછું ₹{n:,} જોઈએ. | bajet ochhaamaam ochhum ₹{n:,} joeee. |
| voice.draft:PURPOSE_WORDS[leisure] | for a holiday | ફરવા માટે | pharavaa maate |
| voice.draft:PURPOSE_WORDS[business] | for work | કામ માટે | kaam maate |
| voice.draft:PURPOSE_WORDS[event] | for an event | એક કાર્યક્રમ માટે | ek kaaryakram maate |
| voice.draft:PURPOSE_WORDS[pilgrimage] | for a pilgrimage | દર્શન માટે | darshan maate |
| voice.draft:PURPOSE_WORDS[other] | for the reason you gave | તમે કહ્યું એ કામ માટે | tame kahyum e kaam maate |
| voice.draft:QUESTIONS[destination] | Where do you want to go? | ક્યાં જવું છે? | kyaam javum chhe? |
| voice.draft:QUESTIONS[start_date] | From which date to which date? | કઈ તારીખથી કઈ તારીખ સુધી? | kaee taareekhathee kaee taareekh sudhee? |
| voice.draft:QUESTIONS[end_date] | Until which date? | કઈ તારીખ સુધી? | kaee taareekh sudhee? |
| voice.draft:QUESTIONS[adults] | How many adults are going? | કેટલા મોટા લોકો? | ketalaa motaa loko? |
| voice.draft:QUESTIONS[children] | Any children coming along? | બાળકો સાથે છે? | baalako saathe chhe? |
| voice.draft:QUESTIONS[budget_inr] | What's the total budget? | કુલ બજેટ કેટલું? | kul bajet ketalum? |
| voice.draft:QUESTIONS[origin_city] | Where are you starting from? | કયા શહેરથી નીકળશો? | kayaa shaherathee neekalasho? |
| voice.draft:QUESTIONS[purpose] | What's the trip for? A holiday, work or business, an event like a hackathon, a pilgrimage, or something else? | ટ્રિપ શેના માટે? ફરવા, કામ, હેકેથોન જેવો કાર્યક્રમ, દર્શન, કે બીજું કંઈ? | trip shenaa maate? pharavaa, kaam, hekethon jevo kaaryakram, darshan, ke beejum kamee? |
| voice.draft:QUESTIONS[base_area] | Which area will you mostly be in? For example Electronic City. | મોટા ભાગે કયા એરિયામાં રહેશો? જેમ કે ઇલેક્ટ્રોનિક સિટી. | motaa bhaage kayaa eriyaamaam rahesho? jem ke ilektronik sitee. |
| voice.pages:CONFIRM[home] | Opened home. | હોમ ખોલ્યું. | hom kholyum. |
| voice.pages:CONFIRM[my_trips] | Opened your trips. | તમારી ટ્રિપ્સ ખોલી. | tamaaree trips kholee. |
| voice.pages:CONFIRM[trip] | Opened your trip. | તમારી ટ્રિપ ખોલી. | tamaaree trip kholee. |
| voice.pages:CONFIRM[itinerary] | Opened your itinerary. | ઇટિનરરી ખોલી. | itinararee kholee. |
| voice.pages:CONFIRM[itinerary_day] | Opened day {n}. | દિવસ {n} ખોલ્યો. | divas {n} kholyo. |
| voice.pages:CONFIRM[map] | Opened the map. | મેપ ખોલ્યો. | mep kholyo. |
| voice.pages:CONFIRM[food] | Opened food places. | ખાવાની જગ્યાઓ ખોલી. | khaavaanee jagyaao kholee. |
| voice.pages:CONFIRM[rides] | Opened rides. | રાઇડ્સ ખોલી. | raaids kholee. |
| voice.pages:CONFIRM[expenses] | Opened your expenses. | ખર્ચા ખોલ્યા. | kharchaa kholyaa. |
| voice.pages:CONFIRM[explore] | Opened explore. | એક્સપ્લોર ખોલ્યું. | eksaplor kholyum. |
| voice.pages:CONFIRM[guide] | Opened the tour guide. | ટૂર ગાઇડ ખોલ્યો. | toor gaaid kholyo. |
| voice.pages:CONFIRM[saved_places] | Opened your saved places. | સેવ કરેલી જગ્યાઓ ખોલી. | sev karelee jagyaao kholee. |
| voice.pages:CONFIRM[more] | Opened more options. | વધુ ઓપ્શન ખોલ્યા. | vadhu opshan kholyaa. |
| voice.pages:CONFIRM[plan_trip] | Opened a new trip. | નવી ટ્રિપ ખોલી. | navee trip kholee. |
| voice.tools.actions:CATEGORY_WORD[food] | food | ખાવાનું | khaavaanum |
| voice.tools.actions:CATEGORY_WORD[transport] | transport | મુસાફરી | musaapharee |
| voice.tools.actions:CATEGORY_WORD[stay] | stay | રહેવાનું | rahevaanum |
| voice.tools.actions:CATEGORY_WORD[shopping] | shopping | શોપિંગ | shopimg |
| voice.tools.actions:CATEGORY_WORD[tickets] | tickets | ટિકિટ | tikit |
| voice.tools.actions:CATEGORY_WORD[other] | other | બીજું | beejum |
| voice.tools.actions:T[no_trip] | Which trip? | કઈ ટ્રિપમાં? | kaee tripamaam? |
| voice.tools.actions:T[trip_changed] | A different trip is open now, so nothing changed. Please say it again. | હવે બીજી ટ્રિપ ખુલ્લી છે, એટલે કશું બદલ્યું નથી. ફરી કહો. | have beejee trip khullee chhe, etale kashum badalyum nathee. pharee kaho. |
| voice.tools.actions:T[no_itinerary] | This trip's itinerary isn't ready yet. | આ ટ્રિપની ઇટિનરરી હજી તૈયાર નથી. | aa tripanee itinararee hajee taiyaar nathee. |
| voice.tools.actions:T[which_activity] | Which activity? I couldn't find that name in the itinerary. | કઈ એક્ટિવિટી? ઇટિનરરીમાં એ નામ ન દેખાયું. | kaee ektivitee? itinarareemaam e naam n dekhaayum. |
| voice.tools.actions:T[no_activity_named] | Which activity? | કઈ એક્ટિવિટી? | kaee ektivitee? |
| voice.tools.actions:T[no_place] | Which place? Search for it or open it first, then say save. | કઈ જગ્યા? પહેલાં શોધો કે ખોલો, પછી સેવ કહો. | kaee jagyaa? pahelaam shodho ke kholo, pachhee sev kaho. |
| voice.tools.actions:T[not_saved] | That place isn't saved. | એ જગ્યા સેવ નથી. | e jagyaa sev nathee. |
| voice.tools.actions:T[bad_amount] | How much was it, in rupees? | કેટલા રૂપિયા થયા? | ketalaa roopiyaa thayaa? |
| voice.tools.actions:T[regen_ask] | Rebuild the whole itinerary? It will take a little time. | આખી ઇટિનરરી ફરી બનાવું? થોડો સમય લાગશે. | aakhee itinararee pharee banaavum? thodo samay laagashe. |
| voice.tools.actions:T[regen_busy] | The itinerary is already being rebuilt, please wait. | ઇટિનરરી બની રહી છે, થોડી રાહ જુઓ. | itinararee banee rahee chhe, thodee raah juo. |
| voice.tools.actions:T[regen_done] | Rebuilding the itinerary. I'll tell you when it's ready. | ઇટિનરરી ફરી બનાવી રહ્યા છીએ. તૈયાર થાય એટલે કહીશું. | itinararee pharee banaavee rahyaa chheee. taiyaar thaay etale kaheeshum. |
| voice.tools.actions:T[rate_limited] | Too many requests right now, please try again in a bit. | અત્યારે ઘણી રિક્વેસ્ટ આવે છે, થોડી વાર પછી પ્રયત્ન કરો. | atyaare ghanee rikvest aave chhe, thodee vaar pachhee prayatn karo. |
| voice.tools.actions:T[failed] | That didn't work, please try again. | એ ન થયું, ફરી પ્રયત્ન કરો. | e n thayum, pharee prayatn karo. |
| voice.tools.actions:T[gone] | That trip isn't available any more; nothing changed. | એ ટ્રિપ હવે નથી; કશું બદલ્યું નથી. | e trip have nathee; kashum badalyum nathee. |
| voice.tools.lookups:MODE_WORDS[drive] | by car | ગાડીમાં | gaadeemaam |
| voice.tools.lookups:MODE_WORDS[two_wheeler] | by bike | બાઇક પર | baaik par |
| voice.tools.lookups:MODE_WORDS[walk] | on foot | ચાલીને | chaaleene |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_yes] | Yes, rain is likely. | હા, વરસાદ પડી શકે. | haa, varasaad padee shake. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_maybe] | Maybe, it could rain. | કદાચ વરસાદ પડે. | kadaach varasaad pade. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_no] | No, rain is unlikely. | ના, વરસાદની શક્યતા ઓછી છે. | naa, varasaadanee shakyataa ochhee chhe. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_fine] | Yes, the weather looks fine. | હા, હવામાન સરસ છે. | haa, havaamaan saras chhe. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_rain] | There's a high chance of rain. | વરસાદની શક્યતા વધારે છે. | varasaadanee shakyataa vadhaare chhe. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_hot] | It will be very hot. | બહુ ગરમી હશે. | bahu garamee hashe. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_cold] | It will be quite cold. | સારી એવી ઠંડી હશે. | saaree evee thamdee hashe. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_okay] | The weather is okay. | હવામાન ઠીકઠાક છે. | havaamaan theekathaak chhe. |
| voice.tools.smart:TEXT[no_trip] | Open a trip first. | પહેલાં એક ટ્રિપ ખોલો. | pahelaam ek trip kholo. |
| voice.tools.smart:TEXT[no_itinerary] | Your itinerary isn't ready yet. | ઇટિનરરી હજી તૈયાર નથી. | itinararee hajee taiyaar nathee. |
| voice.tools.smart:TEXT[not_found] | I couldn't find that trip. | એ ટ્રિપ ન દેખાઈ. | e trip n dekhaaee. |
| voice.tools.smart:TEXT[need_day] | Which day? Say the day number, or today or tomorrow. | કયો દિવસ? દિવસનો નંબર કહો, કે આજે, કાલે કહો. | kayo divas? divasano nambar kaho, ke aaje, kaale kaho. |
| voice.tools.smart:TEXT[outside_trip] | The trip runs from {start} to {end}. Which day? | ટ્રિપ {start} થી {end} સુધી છે. કયો દિવસ? | trip {start} thee {end} sudhee chhe. kayo divas? |
| voice.tools.smart:TEXT[past_day] | That day has already passed. | એ દિવસ જતો રહ્યો. | e divas jato rahyo. |
| voice.tools.smart:TEXT[too_far] | There's no forecast that far ahead yet. | એટલા આગળની હવામાન આગાહી હજી નથી. | etalaa aagalanee havaamaan aagaahee hajee nathee. |
| voice.tools.smart:TEXT[forecast_unavailable] | I couldn't get the weather right now. | અત્યારે હવામાન મળતું નથી. | atyaare havaamaan malatum nathee. |
| voice.tools.smart:TEXT[no_bad_weather_day] | {when}, the weather looks fine, so there's no need to change the plan. | {when} હવામાન સરસ છે, પ્લાન બદલવાની જરૂર નથી. | {when} havaamaan saras chhe, plaan badalavaanee jaroor nathee. |
| voice.tools.smart:TEXT[no_bad_weather_trip] | The weather looks fine for your trip, so there's no need to change the plan. | તમારી ટ્રિપ માટે હવામાન સરસ છે, પ્લાન બદલવાની જરૂર નથી. | tamaaree trip maate havaamaan saras chhe, plaan badalavaanee jaroor nathee. |
| voice.tools.smart:TEXT[no_indoor_needed] | The weather is bad, but none of your plans need changing. | હવામાન ખરાબ છે, પણ પ્લાનમાં કશું બદલવાની જરૂર નથી. | havaamaan kharaab chhe, pan plaanamaam kashum badalavaanee jaroor nathee. |
| voice.tools.smart:TEXT[rate_limited] | Please try again in a little while. | થોડી વાર પછી પ્રયત્ન કરો. | thodee vaar pachhee prayatn karo. |
| voice.tools.smart:TEXT[failed] | I couldn't change the plan right now, please try again in a bit. | અત્યારે પ્લાન બદલી શકાયો નહીં, થોડી વાર પછી પ્રયત્ન કરો. | atyaare plaan badalee shakaayo naheem, thodee vaar pachhee prayatn karo. |
| voice.tools.smart:TEXT[need_budget] | First tell me your budget. How much is it? | પહેલાં બજેટ કહો. કેટલું? | pahelaam bajet kaho. ketalum? |
| voice.tools.smart:TEXT[budget_low] | The budget must be at least {min} rupees. How much is it? | બજેટ ઓછામાં ઓછું {min} રૂપિયા જોઈએ. કેટલું? | bajet ochhaamaam ochhum {min} roopiyaa joeee. ketalum? |
| voice.tools.smart:TEXT[budget_high] | The budget can be at most {max} rupees. How much is it? | બજેટ વધુમાં વધુ {max} રૂપિયા. કેટલું? | bajet vadhumaam vadhu {max} roopiyaa. ketalum? |
| voice.tools.smart:TEXT[within_budget] | Your plan is already within budget. | તમારો પ્લાન પહેલેથી બજેટમાં છે. | tamaaro plaan pahelethee bajetamaam chhe. |
| voice.tools.smart:TEXT[no_savings] | I couldn't find cheaper options. | આનાથી સસ્તો ઓપ્શન ન મળ્યો. | aanaathee sasto opshan n malyo. |
| voice.tools.smart:TEXT[no_activities] | There are no activities on that day. | એ દિવસે કોઈ એક્ટિવિટી નથી. | e divase koee ektivitee nathee. |
| voice.tools.smart:TEXT[stale] | The plan had already changed, so nothing was changed. | પ્લાન વચ્ચે બદલાઈ ગયો, એટલે કશું બદલ્યું નથી. | plaan vachche badalaaee gayo, etale kashum badalyum nathee. |
| voice.tools.smart:TEXT[weather_q] | {when} the forecast is {cond}. Shall I {what}? | {when} {cond} ની આગાહી છે. {what}? | {when} {cond} nee aagaahee chhe. {what}? |
| voice.tools.smart:TEXT[budget_q] | To save {saving}, shall I {what}? | {saving} બચાવવા {what}? | {saving} bachaavavaa {what}? |
| voice.tools.smart:TEXT[day_q_MINIMIZE_TRAVEL_TIME] | Shall I reorder day {n} to cut travel time? | મુસાફરીનો સમય ઘટાડવા દિવસ {n} ફરી ગોઠવું? | musaaphareeno samay ghataadavaa divas {n} pharee gothavum? |
| voice.tools.smart:TEXT[day_q_RELAXED] | Shall I make day {n} more relaxed? | દિવસ {n} થોડો હળવો કરું? | divas {n} thodo halavo karum? |
| voice.tools.smart:TEXT[day_q_MORE_SIGHTS] | Shall I reorder day {n} to fit in more sights? | વધુ જગ્યાઓ જોવા દિવસ {n} બદલું? | vadhu jagyaao jovaa divas {n} badalum? |
| voice.tools.smart:TEXT[applied] | Done. {what} | થઈ ગયું. {what} | thaee gayum. {what} |
| voice.tools.smart:TEXT[day_applied] | Day {n} is now: {titles}. | દિવસ {n} હવે આમ છે: {titles}. | divas {n} have aam chhe: {titles}. |
| voice.tools.smart:TEXT[cancelled] | Okay, nothing was changed. | સારું, કશું બદલતા નથી. | saarum, kashum badalataa nathee. |
| voice.tools.smart:TEXT[budget_ask_amount] | What should the budget be? | બજેટ કેટલું રાખું? | bajet ketalum raakhum? |
| voice.tools.smart:TEXT[budget_same] | The budget is already {amount}. | બજેટ પહેલેથી {amount} છે. | bajet pahelethee {amount} chhe. |
| voice.tools.smart:TEXT[budget_change_q] | Change the trip budget from {old} to {new}? | ટ્રિપનું બજેટ {old} થી {new} કરું? | tripanum bajet {old} thee {new} karum? |
| voice.tools.smart:TEXT[budget_set_q] | Set the trip budget to {new}? | ટ્રિપનું બજેટ {new} રાખું? | tripanum bajet {new} raakhum? |
| voice.tools.smart:TEXT[budget_set_done] | Done. The budget is now {new}. | થઈ ગયું. બજેટ હવે {new}. | thaee gayum. bajet have {new}. |
| tour_guide_service:VOICE_DECLINE | I can only help with your trip. | હું ફક્ત તમારી ટ્રિપ માટે મદદ કરી શકું. | hum phakt tamaaree trip maate madad karee shakum. |
| tour_guide_service:VOICE_LANG_RULE | Reply in simple English. | Reply in natural, simple, colloquial spoken Gujarati written in its own script (not formal or literary). Keep it short. | Reply in natural, simple, colloquial spoken Gujarati written in its own script (not formal or literary). Keep it short. |
| voice.agent:OK_NO_REPLY | Okay. | સારું. | saarum. |
| voice.agent:PLAN_DECLINED | Okay. | સારું. | saarum. |
| voice.languages:OR_WORD |  or  |  કે  |  ke  |
| voice.languages:AND_WORD |  and  |  અને  |  ane  |
| voice.tools.actions:OR_WORD |  or  |  કે  |  ke  |
| voice.tools.actions:AND_WORD |  and  |  અને  |  ane  |
| voice.tools.lookups:OR_WORD |  or  |  કે  |  ke  |
| voice.tools.lookups:AND_WORD |  and  |  અને  |  ane  |
| voice.languages:_RULE_OVERRIDE |  | - Always reply in colloquial spoken Gujarati (its own script, not formal or literary), whatever language the user speaks. Keep it short. | - Always reply in colloquial spoken Gujarati (its own script, not formal or literary), whatever language the user speaks. Keep it short. |

## Inline replies

| key | English meaning | Gujarati | Roman (approx.) |
|---|---|---|---|
| actions.add_expense.1 | Add ₹{amount} for {title} under {word} to your {trip_label(ctx)} trip? | {trip_label} ટ્રિપમાં {word} ખાતે {title} માટે ₹{amount:,} ઉમેરું? | {trip_label} tripamaam {word} khaate {title} maate ₹{amount:,} umerum? |
| actions.add_expense.2 | Add ₹{amount} for {title} under {word}? | {word} ખાતે {title} માટે ₹{amount:,} ઉમેરું? | {word} khaate {title} maate ₹{amount:,} umerum? |
| actions.mark_activity_done.1 | In your {trip_label(ctx)} trip,  | {trip_label} ટ્રિપમાં | {trip_label} tripamaam |
| actions.mark_activity_done.2 | {where}marked {act.title} as done. | {where} {act_title} પૂરું થયું એમ નિશાન કર્યું. | {where} {act_title} poorum thayum em nishaan karyum. |
| actions.mark_activity_done.3 | {where}{act.title} is no longer marked done. | {where} {act_title} પરથી પૂરું થયાનું નિશાન કાઢ્યું. | {where} {act_title} parathee poorum thayaanum nishaan kaadhyum. |
| actions.regenerate_itinerary.1 | Rebuild your {trip_label(ctx)} trip's whole itinerary? It will take a little time. | {trip_label} ટ્રિપની આખી ઇટિનરરી ફરી બનાવું? થોડો સમય લાગશે. | {trip_label} tripanee aakhee itinararee pharee banaavum? thodo samay laagashe. |
| actions.run_add_expense.1 | Added ₹{amount} under {word}. | {word} ખાતે ₹{amount:,} ઉમેર્યા. | {word} khaate ₹{amount:,} umeryaa. |
| actions.save_place.1 | {name} is already saved. | {name} પહેલેથી સેવ છે. | {name} pahelethee sev chhe. |
| actions.save_place.2 | Saved {name}. | {name} સેવ કર્યું. | {name} sev karyum. |
| actions.swap_activity.1 | Here are options instead of {act.title}. Pick one. | {act_title} ને બદલે થોડા ઓપ્શન બતાવું છું. ગમે તે પસંદ કરો. | {act_title} ne badale thodaa opshan bataavum chhum. game te pasamd karo. |
| actions.unsave_place.1 | Which one: {names}? | કયું: {names}? | kayum: {names}? |
| actions.unsave_place.2 | Removed {name} from saved places. | {name} સેવ લિસ્ટમાંથી કાઢ્યું. | {name} sev listamaamthee kaadhyum. |
| agent.run_agent.1 | Showing {name} on the map. | {name} મેપ પર બતાવ્યું. | {name} mep par bataavyum. |
| booking_flow.person_label.1 | Child {n} | બાળક {n} | baalak {n} |
| booking_flow.person_label.2 | Traveller {n} | મુસાફર {n} | musaaphar {n} |
| booking_flow.spoken_review.1 | Cheapest flight | સૌથી સસ્તી ફ્લાઇટ | sauthee sastee phlaait |
| draft.question_for.1 | From which date? | કઈ તારીખથી જવું છે? | kaee taareekhathee javum chhe? |
| lookups.choice_reply.1 | Did you mean {joined}? | તમે {joined} કહો છો? | tame {joined} kaho chho? |
| lookups.days.1 | {n} days | {n} દિવસ | {n} divas |
| lookups.get_travel_time.1 | Distance to which place? | કઈ જગ્યાનું અંતર? | kaee jagyaanum amtar? |
| lookups.get_travel_time.2 | I couldn't find that place. | એ જગ્યા ન મળી. | e jagyaa n malee. |
| lookups.get_travel_time.3 | You're at {name}. | તમે {name} પર જ છો. | tame {name} par j chho. |
| lookups.get_travel_time.4 | You're far from {name}: {km} km in a straight line. | તમે {name} થી દૂર છો, સીધું અંતર {km} કિ.મી. | tame {name} thee door chho, seedhum amtar {km} ki.mee. |
| lookups.get_travel_time.5 | I couldn't find a route there. In a straight line it's {straight}. | ત્યાં જવાનો રૂટ ન મળ્યો. સીધું અંતર {straight}. | tyaam javaano root n malyo. seedhum amtar {straight}. |
| lookups.get_weather.1 | For which day? | કયા દિવસનું હવામાન? | kayaa divasanum havaamaan? |
| lookups.get_weather.2 | There's no forecast that far ahead yet. | એટલા આગળની હવામાન આગાહી હજી નથી. | etalaa aagalanee havaamaan aagaahee hajee nathee. |
| lookups.get_weather.3 | I couldn't find that place. | એ જગ્યા ન મળી. | e jagyaa n malee. |
| lookups.get_weather.4 | Weather for which place? | કઈ જગ્યાનું હવામાન કહું? | kaee jagyaanum havaamaan kahum? |
| lookups.get_weather.5 | I couldn't get the weather right now. | અત્યારે હવામાન મળતું નથી. | atyaare havaamaan malatum nathee. |
| lookups.get_weather.6 | I couldn't get the weather right now. | અત્યારે હવામાન મળતું નથી. | atyaare havaamaan malatum nathee. |
| lookups.list_my_trips.1 | You have no past trips. | તમારી કોઈ જૂની ટ્રિપ નથી. | tamaaree koee joonee trip nathee. |
| lookups.list_my_trips.2 | You don't have any trips yet. Want to plan one? | અત્યારે તમારી કોઈ ટ્રિપ નથી. નવી પ્લાન કરું? | atyaare tamaaree koee trip nathee. navee plaan karum? |
| lookups.open_trip.1 | You don't have any trips yet. | અત્યારે તમારી કોઈ ટ્રિપ નથી. | atyaare tamaaree koee trip nathee. |
| lookups.open_trip.2 | Opened your {_short_name(t)} trip. | {short_name} ટ્રિપ ખોલી. | {short_name} trip kholee. |
| lookups.rough_distance.1 | about {m} metres | આશરે {m} મીટર | aashare {m} meetar |
| lookups.rough_distance.2 | about {txt} km | આશરે {txt} કિલોમીટર | aashare {txt} kilomeetar |
| lookups.search_nearby.1 | What should I look for? A restaurant, cafe or hotel? | શું શોધું? રેસ્ટોરન્ટ, કેફે, કે હોટેલ? | shum shodhum? restorant, kephe, ke hotel? |
| lookups.search_nearby.2 | Near which place should I look? | શેની પાસે જોઉં? | shenee paase joum? |
| lookups.search_place.1 | Which place? | કઈ જગ્યા? | kaee jagyaa? |
| lookups.search_place.2 | I couldn't find that place. | એ જગ્યા ન મળી. | e jagyaa n malee. |
| lookups.search_place.3 | Showing {label} on the map. | {label} મેપ પર બતાવ્યું. | {label} mep par bataavyum. |
| lookups.search_place.4 | {name} is in {where}. Shall I show it on the map? | {name} {where} માં છે. મેપ પર બતાવું? | {name} {where} maam chhe. mep par bataavum? |
| lookups.search_place.5 | I found {name}. Shall I show it on the map? | {name} મળ્યું. મેપ પર બતાવું? | {name} malyum. mep par bataavum? |
| lookups.when.1 | from {day} | {day} થી | {day} thee |

## Day words and months

| key | English meaning | Gujarati | Roman (approx.) |
|---|---|---|---|
| day 0 | today | આજે | aaje |
| day 1 | tomorrow | કાલે | kaale |
| day 2 | day after tomorrow | પરમ દિવસે | param divase |
| month 1 | 1 | જાન્યુઆરી | jaanyuaaree |
| month 2 | 2 | ફેબ્રુઆરી | phebruaaree |
| month 3 | 3 | માર્ચ | maarch |
| month 4 | 4 | એપ્રિલ | epril |
| month 5 | 5 | મે | me |
| month 6 | 6 | જૂન | joon |
| month 7 | 7 | જુલાઈ | julaaee |
| month 8 | 8 | ઓગસ્ટ | ogast |
| month 9 | 9 | સપ્ટેમ્બર | saptembar |
| month 10 | 10 | ઓક્ટોબર | oktobar |
| month 11 | 11 | નવેમ્બર | navembar |
| month 12 | 12 | ડિસેમ્બર | disembar |

## Pre-made audio lines (make_acks.py)

| key | English meaning | Gujarati | Roman (approx.) |
|---|---|---|---|
| ack | One second. (after a slow turn) | એક મિનિટ. | ek minit. |
| stt_failed | Sorry, I didn't catch that. | સોરી, બરાબર સંભળાયું નહીં. એક વાર ફરી કહો. | soree, baraabar sambhalaayum naheem. ek vaar pharee kaho. |
| backend_failed | Sorry, no answer right now. Try again shortly. | સોરી, અત્યારે જવાબ મળતો નથી. થોડી વાર પછી ફરી પ્રયત્ન કરો. | soree, atyaare javaab malato nathee. thodee vaar pachhee pharee prayatn karo. |
| stt_limit | This voice session reached its limit; the mic is turning off. | આ સેશનની લિમિટ પૂરી થઈ, એટલે માઇક બંધ થાય છે. થોડી વાર પછી ફરી શરૂ કરો. | aa seshananee limit pooree thaee, etale maaik bamdh thaay chhe. thodee vaar pachhee pharee sharoo karo. |

## Phrases to speak when testing

| key | English meaning | Gujarati | Roman (approx.) |
|---|---|---|---|
| travel | Plan a trip to Jaipur | જયપુરની એક ટ્રિપ પ્લાન કરો | jayapuranee ek trip plaan karo |
| date | 25 December to 2 January | પચ્ચીસ ડિસેમ્બરથી બે જાન્યુઆરી | pachchees disembarathee be jaanyuaaree |
| people | Two adults, no children | બે મોટા, બાળકો નથી | be motaa, baalako nathee |
| budget | Budget fifty thousand | બજેટ પચાસ હજાર | bajet pachaas hajaar |
| yes | Yes, fine | હા, ચાલશે | haa, chaalashe |
| no | No | ના, નહીં | naa, naheem |
| weather | Will it rain tomorrow? | કાલે વરસાદ પડશે | kaale varasaad padashe |
| nearby | Is there a good restaurant nearby? | પાસે કોઈ સારી રેસ્ટોરન્ટ છે | paase koee saaree restorant chhe |
| map | Show it on the map | મેપ પર બતાવો | mep par bataavo |
| cancel | Cancel the booking | બુકિંગ કેન્સલ કરો | bukimg kensal karo |
| unclear | I don't get this (should be asked again) | મને આ સમજાયું નહીં | mane aa samajaayum naheem |

## Word lists (what the app listens for)

The key names the list in the code. Long number lists are cut.

| list | words |
|---|---|
| voice.agent:_CANCEL_FIRST_WORDS | રદ કેન્સલ કેન્સેલ |
| voice.agent:_DECLINE_FOLLOWUP_BLOCK | હોટેલ જમવાનું ટિકિટ મેપ જગ્યા બજેટ બસ ટ્રેન ટેક્સી ઓટો બીચ વિમાન એરપોર્ટ વરસાદ હવામાન ખોલો બતાવો બુક આજે કાલે jamvanu varsad ટ્રિપ પ્રવાસ મુસાફરી પ્લાન ઇટિનરરી pravas musafari |
| voice.agent:_DECLINE_FOLLOWUP_REFS | આ આને આના તે એ એને એના aane ene |
| voice.agent:_DELETE_WORDS_BN | ડિલીટ કાઢો કાઢી ભૂંસો delete kadho kadhi |
| voice.agent:_NO | ના નાં નહીં નહિ નથી નો ખોટું ભૂલ રદ કેન્સલ બંધ રહેવા nahi nathi khotu bhul bandh rehva કરશો નહીં કરતા જરૂર આભાર થેન્ક્સ ટ્રિપ પ્લીઝ karsho jarur aabhar |
| voice.agent:_NO_BN | ના નાં નહીં નહિ નથી નો ખોટું ભૂલ રદ કેન્સલ બંધ રહેવા nahi nathi khotu bhul bandh rehva કરશો નહીં કરતા જરૂર આભાર થેન્ક્સ ટ્રિપ પ્લીઝ karsho jarur aabhar |
| voice.agent:_NO_BN_CORE | ના નાં નહીં નહિ નથી નો ખોટું ભૂલ રદ કેન્સલ બંધ રહેવા nahi nathi khotu bhul bandh rehva |
| voice.agent:_NO_CORE | ના નાં નહીં નહિ નથી નો ખોટું ભૂલ રદ કેન્સલ બંધ રહેવા nahi nathi khotu bhul bandh rehva |
| voice.agent:_ORIGIN_SKIP_FILLER | હું મારું મને અત્યારે શહેર જગ્યા ખબર એ આ સિટી જાઉં કહું થોડું રહેવા નથી સારું maru mane atyare khabar ક્યાંથી ક્યાં થી શરૂઆત સ્ટાર્ટ નીકળવાનું kyanthi kyan |
| voice.agent:_ORIGIN_SKIP_PHRASES | (ખબર નથી) (મને ખબર નથી) (યાદ નથી) (રહેવા દો) (અત્યારે નહીં) (પછી જોઈશું) (સ્કિપ) (khabar nathi) (rehva do) |
| voice.agent:_ORIGIN_START | ક્યાંથી ક્યાં થી શરૂઆત સ્ટાર્ટ નીકળવાનું kyanthi kyan |
| voice.agent:_ORIGIN_WHEN | ક્યારે તારીખ દિવસ kyare tarikh divas |
| voice.agent:_PLAN_START | શરૂ સ્ટાર્ટ એનાથી આનાથી કરો કરીએ પ્લાન સારું પ્લીઝ sharu karie |
| voice.agent:_REQUEST_WORDS | કરો કરીએ બનાવો પ્લાન બુક બુકિંગ કન્ફર્મ શરૂ banavo ટ્રિપ પ્રવાસ મુસાફરી પ્લાન ઇટિનરરી pravas musafari |
| voice.agent:_SAVE_WORDS_BN | સેવ સેવ્ડ |
| voice.agent:_THANKS_WORDS | આભાર થેન્ક્સ સુપર સરસ મસ્ત સારું ઓકે ભાઈ બેન સર એટલું જ થઈ ગયું aabhar saras mast |
| voice.agent:_TRIP_WORDS_BN | ટ્રિપ પ્રવાસ મુસાફરી પ્લાન ઇટિનરરી pravas musafari |
| voice.agent:_YES | હા હાં હાજી જી બરાબર સારું ઠીક ઓકે ભલે ચાલશે ચોક્કસ પાક્કું કન્ફર્મ બતાવો બતાવ haa haji barabar saaru chalshe chokkas pakku batavo કરો કરી દો દો નાખો આપો છે પ્લીઝ ને karo karidyo aapo |
| voice.agent:_YES_BN | હા હાં હાજી જી બરાબર સારું ઠીક ઓકે ભલે ચાલશે ચોક્કસ પાક્કું કન્ફર્મ બતાવો બતાવ haa haji barabar saaru chalshe chokkas pakku batavo કરો કરી દો દો નાખો આપો છે પ્લીઝ ને karo karidyo aapo |
| voice.agent:_YES_BN_CORE | હા હાં હાજી જી બરાબર સારું ઠીક ઓકે ભલે ચાલશે ચોક્કસ પાક્કું કન્ફર્મ બતાવો બતાવ haa haji barabar saaru chalshe chokkas pakku batavo |
| voice.agent:_YES_CORE | હા હાં હાજી જી બરાબર સારું ઠીક ઓકે ભલે ચાલશે ચોક્કસ પાક્કું કન્ફર્મ બતાવો બતાવ haa haji barabar saaru chalshe chokkas pakku batavo |
| voice.bn_words:BN_DAY_WORDS | આજે=0 આજ=0 aaje=0 કાલે=1 આવતીકાલે=1 kale=1 aavtikale=1 પરમદિવસે=2 paramdivase=2 |
| voice.bn_words:BN_MONTH_VARIANTS | જાન્યુઆરી=1 ફેબ્રુઆરી=2 માર્ચ=3 એપ્રિલ=4 મે=5 જૂન=6 જુલાઈ=7 ઓગસ્ટ=8 સપ્ટેમ્બર=9 ઓક્ટોબર=10 નવેમ્બર=11 ડિસેમ્બર=12 janyuari=1 februari=2 જુન=6 ઑગસ્ટ=8 ઓગષ્ટ=8 ઑક્ટોબર=10 disembar=12 |
| voice.bn_words:BN_MULTIPLIERS | હજાર=1000 hajar=1000 લાખ=100000 કરોડ=10000000 karod=10000000 |
| voice.bn_words:BN_NUMBER_VARIANTS | શૂન્ય=0 એક=1 બે=2 ત્રણ=3 ચાર=4 પાંચ=5 છ=6 સાત=7 આઠ=8 નવ=9 દસ=10 અગિયાર=11 બાર=12 તેર=13 ચૌદ=14 પંદર=15 સોળ=16 સત્તર=17 અઢાર=18 ઓગણીસ=19 વીસ=20 એકવીસ=21 બાવીસ=22 ત્રેવીસ=23 ચોવીસ=24 પચ્ચીસ=25 છવ્વીસ=26 સત્તાવીસ=27 અઠ્ઠાવીસ=28 ઓગણત્રીસ=29 ત્રીસ=30 એકત્રીસ=31 બત્રીસ=32 તેત્રીસ=33 ચોત્રીસ=34 પાંત્રીસ=35 છત્રીસ=36 સાડત્રીસ=37 આડત્રીસ=38 ઓગણચાલીસ=39 ચાલીસ=40 એકતાલીસ=41 બેતાલીસ=42 ત્રેતાલીસ=43 ચુંમાલીસ=44 પિસ્તાલીસ=45 છેતાલીસ=46 સુડતાલીસ=47 અડતાલીસ=48 ઓગણપચાસ=49 પચાસ=50 એકાવન=51 બાવન=52 ત્રેપન=53 ચોપન=54 પંચાવન=55 છપ્પન=56 સત્તાવન=57 અઠ્ઠાવન=58 ઓગણસાઠ=59 સાઠ=60 એકસઠ=61 બાસઠ=62 ત્રેસઠ=63 ચોસઠ=64 પાંસઠ=65 છાસઠ=66 સડસઠ=67 અડસઠ=68 અગણોસિત્તેર=69 સિત્તેર=70 એકોતેર=71 બોતેર=72 તોતેર=73 ચુમોતેર=74 પંચોતેર=75 છોતેર=76 સિત્યોતેર=77 ઇઠ્યોતેર=78 ઓગણાએંસી=79 એંસી=80 એક્યાસી=81 બ્યાસી=82 ત્યાસી=83 ચોર્યાસી=84 પંચાસી=85 છ્યાસી=86 સત્યાસી=87 અઠ્યાસી=88 નેવ્યાસી=89 નેવું=90 એકાણું=91 બાણું=92 ત્રાણું=93 ચોરાણુ… |
| voice.bn_words:BN_ZERO_ANSWERS | કોઈ નથી કોઈ નહીં બાળકો નથી નથી ના koi nathi balko nathi |
| voice.booking_voice:NUMBER_WORDS | શૂન્ય=0 એક=1 બે=2 ત્રણ=3 ચાર=4 પાંચ=5 છ=6 સાત=7 આઠ=8 નવ=9 દસ=10 અગિયાર=11 બાર=12 તેર=13 ચૌદ=14 પંદર=15 સોળ=16 સત્તર=17 અઢાર=18 ઓગણીસ=19 વીસ=20 એકવીસ=21 બાવીસ=22 ત્રેવીસ=23 ચોવીસ=24 પચ્ચીસ=25 છવ્વીસ=26 સત્તાવીસ=27 અઠ્ઠાવીસ=28 ઓગણત્રીસ=29 ત્રીસ=30 એકત્રીસ=31 બત્રીસ=32 તેત્રીસ=33 ચોત્રીસ=34 પાંત્રીસ=35 છત્રીસ=36 સાડત્રીસ=37 આડત્રીસ=38 ઓગણચાલીસ=39 ચાલીસ=40 એકતાલીસ=41 બેતાલીસ=42 ત્રેતાલીસ=43 ચુંમાલીસ=44 પિસ્તાલીસ=45 છેતાલીસ=46 સુડતાલીસ=47 અડતાલીસ=48 ઓગણપચાસ=49 પચાસ=50 એકાવન=51 બાવન=52 ત્રેપન=53 ચોપન=54 પંચાવન=55 છપ્પન=56 સત્તાવન=57 અઠ્ઠાવન=58 ઓગણસાઠ=59 સાઠ=60 એકસઠ=61 બાસઠ=62 ત્રેસઠ=63 ચોસઠ=64 પાંસઠ=65 છાસઠ=66 સડસઠ=67 અડસઠ=68 અગણોસિત્તેર=69 સિત્તેર=70 એકોતેર=71 બોતેર=72 તોતેર=73 ચુમોતેર=74 પંચોતેર=75 છોતેર=76 સિત્યોતેર=77 ઇઠ્યોતેર=78 ઓગણાએંસી=79 એંસી=80 એક્યાસી=81 બ્યાસી=82 ત્યાસી=83 ચોર્યાસી=84 પંચાસી=85 છ્યાસી=86 સત્યાસી=87 અઠ્યાસી=88 નેવ્યાસી=89 નેવું=90 એકાણું=91 બાણું=92 ત્રાણું=93 ચોરાણુ… |
| voice.booking_voice:_AC | એસી ક્લાસ ટિયર |
| voice.booking_voice:_AGE_LABELS | ઉંમર ઉમર વય |
| voice.booking_voice:_AGE_UNITS | ઉંમર ઉમર વય વર્ષ વરસ varsh varas |
| voice.booking_voice:_AIRLINE_FILLER | એરલાઇન એરલાઇન્સ ફ્લાઇટ જોઈએ કોઈ પણ ફક્ત joie |
| voice.booking_voice:_AIRLINE_PHRASES | ઇન્ડિગો → IndiGo એર ઇન્ડિયા → Air India સ્પાઇસજેટ → SpiceJet વિસ્તારા → Vistara આકાસા એર → Akasa Air એર ઇન્ડિયા એક્સપ્રેસ → Air India Express એલાયન્સ એર → Alliance Air |
| voice.booking_voice:_SAID_PHRASES | ઇન્ડિગો → IndiGo એર ઇન્ડિયા → Air India સ્પાઇસજેટ → SpiceJet વિસ્તારા → Vistara આકાસા એર → Akasa Air એર ઇન્ડિયા એક્સપ્રેસ → Air India Express એલાયન્સ એર → Alliance Air |
| voice.booking_voice:_BN_AIRLINE_PHRASES | ઇન્ડિગો → IndiGo એર ઇન્ડિયા → Air India સ્પાઇસજેટ → SpiceJet વિસ્તારા → Vistara આકાસા એર → Akasa Air એર ઇન્ડિયા એક્સપ્રેસ → Air India Express એલાયન્સ એર → Alliance Air |
| voice.booking_voice:_ALL_SERVICES | બધું બધા ત્રણેય badhu trane |
| voice.booking_voice:_ALL_TIME_WORDS | સવારે સવાર વહેલી savare savar બપોરે બપોર bapore સાંજે સાંજ sanje saanj રાત્રે રાત નાઇટ ratre |
| voice.booking_voice:_BOOK | બુક બુકિંગ |
| voice.booking_voice:_BUDGET | બજેટ ચીપ સસ્તું સસ્તી ઓછા sastu sasti |
| voice.booking_voice:_CHEAPEST | બજેટ ચીપ સસ્તું સસ્તી ઓછા sastu sasti |
| voice.booking_voice:_CANCEL_PHRASES | (અત્યારે નહીં) (બુકિંગ રદ) (બુકિંગ કેન્સલ) (બંધ કરો) (રહેવા દો) (booking cancel) (rehva do) (bandh karo) |
| voice.booking_voice:_CANCEL_WORDS | રદ કેન્સલ કેન્સેલ બંધ રહેવાદો rad rehvado |
| voice.booking_voice:_CLASS_NUM | ફર્સ્ટ=1A પહેલો=1A એક=1A pahelo=1A સેકન્ડ=2A બીજો=2A બે=2A bijo=2A થર્ડ=3A ત્રીજો=3A ત્રણ=3A trijo=3A |
| voice.booking_voice:_CLASS_NUM_STAR | ત્રણ=3 થ્રી=3 tran=3 ચાર=4 ફોર=4 પાંચ=5 ફાઇવ=5 paanch=5 |
| voice.booking_voice:_DECIDE_PHRASES | (તમે જ નક્કી કરો) (તમે જ જુઓ) (કંઈ પણ ચાલશે) (ગમે તે ચાલશે) (તમારી મરજી) (tame j nakki karo) (game te chalshe) |
| voice.booking_voice:_DECIDE_WORDS | ગમે કંઈ નક્કી |
| voice.booking_voice:_DIGIT_WORDS | શૂન્ય=0 એક=1 બે=2 ત્રણ=3 ચાર=4 પાંચ=5 છ=6 સાત=7 આઠ=8 નવ=9 tran=3 paanch=5 |
| voice.booking_voice:_DONT_KNOW | ખબર khabar |
| voice.booking_voice:_FIX_NAME | નામ નેમ |
| voice.booking_voice:_FIX_NEG | ના નાં નહીં નહિ નથી નો ખોટું ભૂલ રદ કેન્સલ બંધ રહેવા nahi nathi khotu bhul bandh rehva |
| voice.booking_voice:_F_AIRLINE | એરલાઇન એરલાઇન્સ |
| voice.booking_voice:_F_CLASS | ક્લાસ કોચ સ્લીપર ટિયર |
| voice.booking_voice:_F_NUMBER | નંબર |
| voice.booking_voice:_F_PEOPLE | મુસાફર મુસાફરો મુસાફરોનાં પેસેન્જર musafar |
| voice.booking_voice:_F_PEOPLE_WITH | બદલો બદલવું ફેરફાર નામ નેમ ઉંમર ઉમર વય |
| voice.booking_voice:_F_PHONE | ફોન મોબાઇલ |
| voice.booking_voice:_F_ROOMS | રૂમ ઓરડો ઓરડા ordo |
| voice.booking_voice:_F_TATKAL | તત્કાલ તત્કાળ |
| voice.booking_voice:_F_TIME | સમય ટાઇમ samay |
| voice.booking_voice:_LEAD_LINK | નું ના ની |
| voice.booking_voice:_LUXURY | લક્ઝરી આલીશાન પ્રીમિયમ |
| voice.booking_voice:_NAME_EXTRA_FILLER | ભાઈ બેન ફક્ત |
| voice.booking_voice:_NAME_FILLER | મારું મારો હું પહેલો બીજો નામ મુસાફર બાળક દીકરો દીકરી છે |
| voice.booking_voice:_NAME_MARKERS | નામ નેમ |
| voice.booking_voice:_NOT_OURS | ઓટો ઉબર ઓલા કેબ ટેબલ ટેક્સી રેસ્ટોરન્ટ |
| voice.booking_voice:_NO_WORDS | ના નાં નહીં નહિ નથી નો ખોટું ભૂલ રદ કેન્સલ બંધ રહેવા nahi nathi khotu bhul bandh rehva |
| voice.booking_voice:_PARTS | services: સર્વિસ સેવા; flight: ફ્લાઇટ વિમાન viman; train: ટ્રેન રેલગાડી; hotel: હોટેલ રહેવાનું; travellers: મુસાફરો નામ ઉંમર લોકો musafaro loko; phone: ફોન મોબાઇલ |
| voice.booking_voice:_PHONE_FILLER | ફોન મોબાઇલ નંબર |
| voice.booking_voice:_REPEAT | ડબલ=2 ટ્રિપલ=3 |
| voice.booking_voice:_SERVICE_WORDS | flight: ફ્લાઇટ વિમાન viman; train: ટ્રેન રેલગાડી; hotel: હોટેલ રહેવાનું |
| voice.booking_voice:_SLEEPER | સ્લીપર |
| voice.booking_voice:_STAR | સ્ટાર |
| voice.booking_voice:_TIMES | morning: સવારે સવાર વહેલી savare savar; afternoon: બપોરે બપોર bapore; evening: સાંજે સાંજ sanje saanj; night: રાત્રે રાત નાઇટ ratre |
| voice.booking_voice:_WHO | મુસાફર મુસાફરો મુસાફરોનાં પેસેન્જર musafar |
| voice.booking_voice:_YATRI_LIKE | મુસાફર મુસાફરો મુસાફરોનાં પેસેન્જર musafar |
| voice.booking_voice:_YES_EXTRA | હા હાં હાજી જી બરાબર સારું ઠીક ઓકે ભલે ચાલશે ચોક્કસ પાક્કું કન્ફર્મ બતાવો બતાવ haa haji barabar saaru chalshe chokkas pakku batavo |
| voice.confirm_words:_FILLER | આ એ તે તમે અત્યારે પછી પ્લીઝ મહેરબાની વિગત બધું બધા ને tame atyare pachi ટ્રિપ પ્રવાસ મુસાફરી પ્લાન ઇટિનરરી pravas musafari આભાર થેન્ક્સ સુપર aabhar |
| voice.confirm_words:_NEGATIVE | ના નાં નહીં નહિ નથી નો ખોટું ભૂલ રદ કેન્સલ બંધ રહેવા nahi nathi khotu bhul bandh rehva બદલો બદલવું ફેરફાર badlo badalvu બીજું ઊભા થોભો bijun thobho |
| voice.confirm_words:_POSITIVE | હા હાં હાજી જી બરાબર સારું ઠીક ઓકે ભલે ચાલશે ચોક્કસ પાક્કું કન્ફર્મ બતાવો બતાવ haa haji barabar saaru chalshe chokkas pakku batavo કરો કરીએ નાખો બનાવો જઈએ karo banavo jaiye |
| voice.confirm_words:_POSITIVE_PHRASES | (કરી દો) (શરૂ કરીએ) (જઈએ) (હા કરો) (kari do) (jaiye) |
| voice.draft:NOT_A_CITY_WORDS | હું મારું મને અત્યારે શહેર જગ્યા ખબર એ આ સિટી જાઉં કહું થોડું રહેવા નથી સારું maru mane atyare khabar ના નાં નહીં નહિ નથી નો ખોટું ભૂલ રદ કેન્સલ બંધ રહેવા nahi nathi khotu bhul bandh rehva ખબર khabar |
| voice.tools.lookups:DAY_WORDS | આજે=0 આજ=0 aaje=0 કાલે=1 આવતીકાલે=1 kale=1 aavtikale=1 પરમદિવસે=2 paramdivase=2 |
| trip_purpose:_LABELS_BN | hackathon: હેકેથોન; conference: કોન્ફરન્સ; wedding: લગ્ન લગ્નમાં; workshop: વર્કશોપ; interview: ઇન્ટરવ્યૂ; exam: પરીક્ષા એક્ઝામ; event: ઇવેન્ટ; work: કામ કામથી; office: ઓફિસ; meeting: મીટિંગ; client: ક્લાયન્ટ; business: બિઝનેસ ધંધો; seminar: સેમિનાર |
| trip_purpose:_SKIP_PHRASES_BN | ખબર નથી કંઈ નહીં રહેવા દો પછી સ્કિપ ના |
| trip_purpose:_TYPE_WORDS_BN | event: હેકેથોન ઇવેન્ટ કાર્યક્રમ કોન્ફરન્સ સેમિનાર લગ્ન લગ્નમાં વર્કશોપ ઇન્ટરવ્યૂ પરીક્ષા એક્ઝામ; business: કામ કામથી ધંધો બિઝનેસ મીટિંગ ઓફિસ ક્લાયન્ટ; pilgrimage: મંદિર દર્શન યાત્રા જાત્રા પૂજા; leisure: ફરવા રજા ટૂર હોલિડે |
