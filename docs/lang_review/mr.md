# Marathi (mr) strings for review

From `backend/voice/lang_packs/mr.py`. **Not reviewed by a native speaker.** Voice: `nilesh_mr_conversation`.
Please check: is it the way people speak (not bookish), is it short, and do the word lists have the words you
would say? The Roman column is a letter-by-letter reading aid. `{x}` is filled in while the app runs.

## Fixed replies

| key | English meaning | Marathi | Roman (approx.) |
|---|---|---|---|
| booking_flow:ALREADY | Your request {no} is already saved. | तुमची रिक्वेस्ट {no} आधीच सेव्ह आहे. | tumachee rikvest {no} aadheech sevh aahe. |
| booking_flow:CANCELLED | Okay. | बरं. | baram. |
| booking_flow:DONE | This is a test for now. Nothing was sent. | हे सध्या फक्त टेस्ट आहे. काहीही पाठवलं नाही. | he sadhyaa phakt test aahe. kaaheehee paathavalam naahee. |
| booking_flow:SAVED | Your request is saved: {no}. This is a test for now; it was not sent to the partner. | तुमची रिक्वेस्ट सेव्ह झाली: {no}. हे सध्या टेस्ट आहे, पार्टनरला पाठवलं नाही. | tumachee rikvest sevh jhaalee: {no}. he sadhyaa test aahe, paartanaralaa paathavalam naahee. |
| booking_flow:SENDING | Your request is saved: {no}. We are sending it to the partner. | तुमची रिक्वेस्ट सेव्ह झाली: {no}. पार्टनरला पाठवत आहोत. | tumachee rikvest sevh jhaalee: {no}. paartanaralaa paathavat aahot. |
| booking_flow:SEND_FAILED | Your request is saved ({no}), but sending it to the partner failed. We will try again. | तुमची रिक्वेस्ट सेव्ह झाली ({no}), पण पार्टनरला पाठवता आली नाही. पुन्हा प्रयत्न करू. | tumachee rikvest sevh jhaalee ({no}), pan paartanaralaa paathavataa aalee naahee. punhaa prayatn karoo. |
| booking_flow:SENT | Your request is saved: {no}. It has been sent to the partner; they will contact you within {hours} hours. | तुमची रिक्वेस्ट सेव्ह झाली: {no}. पार्टनरला पाठवली, {hours} तासांत ते कॉल करतील. | tumachee rikvest sevh jhaalee: {no}. paartanaralaa paathavalee, {hours} taasaamt te kl karateel. |
| voice.agent:DECLINE_REPLY | I can only help with your trip. | मी फक्त तुमच्या ट्रिपसाठी मदत करू शकतो. | mee phakt tumachyaa tripasaathee madat karoo shakato. |
| tour_guide_service:VOICE_NOTE | Details may vary. | माहिती बदलू शकते. | maahitee badaloo shakate. |
| tour_guide_service:VOICE_NO_FACTS | I couldn't find reliable info right now. | आत्ता खात्रीची माहिती मिळाली नाही. | aattaa khaatreechee maahitee milaalee naahee. |
| voice.agent:ACK_REPLY | Okay. | बरं. | baram. |
| voice.agent:ANSWER_FAILED | I couldn't get an answer right now, please ask again in a moment. | आत्ता उत्तर मिळालं नाही, थोड्या वेळाने विचारा. | aattaa uttar milaalam naahee, thodyaa velaane vichaaraa. |
| voice.agent:CANCELLED_REPLY | Okay, no trip was created. Nothing was saved. | बरं, ट्रिप बनवत नाही. काहीही सेव्ह झालं नाही. | baram, trip banavat naahee. kaaheehee sevh jhaalam naahee. |
| voice.agent:CONFIRMED_REPLY | Creating your trip. | तुमची ट्रिप बनवत आहे. | tumachee trip banavat aahe. |
| voice.agent:DATE_AGAIN | Okay, from which date to which date? | बरं, कोणत्या तारखेपासून कोणत्या तारखेपर्यंत? | baram, konatyaa taarakhepaasoon konatyaa taarakheparyamt? |
| voice.agent:DAYS_LENGTH | , {n} days | , {n} दिवस | , {n} divas |
| voice.agent:DELETE_REPLY | To delete a trip, please tap the delete button yourself, carefully. | ट्रिप डिलीट करायला, बघून डिलीट बटण तुम्हीच दाबा. | trip dileet karaayalaa, baghoon dileet batan tumheech daabaa. |
| voice.agent:EDIT_UNSUPPORTED_REPLY | I can't change an existing trip by voice yet. You can edit it on the trip screen with Swap or Optimize Day, add a place from the map with Add to Itinerary, or I can plan a new trip. | आहे ती ट्रिप आवाजाने बदलता येत नाही अजून. ट्रिप स्क्रीनवर स्वॅप किंवा ऑप्टिमाइझ डे वापरा, मॅपवरून जागा जोडा, नाहीतर नवीन ट्रिप प्लॅन करू. | aahe tee trip aavaajaane badalataa yet naahee ajoon. trip skreenavar svp kimvaa ptimaaijh de vaaparaa, mpavaroon jaagaa jodaa, naaheetar naveen trip pln karoo. |
| voice.agent:FALLBACK_BY_LANG | Sorry, I didn't get that. Please say it again. | सॉरी, समजलं नाही. पुन्हा सांगा. | sree, samajalam naahee. punhaa saamgaa. |
| voice.agent:NOTHING_CHANGED | Okay, nothing changed. | बरं, काहीही बदललं नाही. | baram, kaaheehee badalalam naahee. |
| voice.agent:NOTHING_TO_CONFIRM | There's nothing to confirm right now. | आत्ता कन्फर्म करायला काही नाही. | aattaa kanpharm karaayalaa kaahee naahee. |
| voice.agent:ORIGIN_SKIPPED | Okay, without a starting city. | बरं, निघायचं शहर न घेता करतो. | baram, nighaayacham shahar n ghetaa karato. |
| voice.agent:PLAN_ACCEPTED | Okay, we'll start from the checked plan. | बरं, तपासलेल्या प्लॅनपासून सुरू करू. | baram, tapaasalelyaa plnapaasoon suroo karoo. |
| voice.agent:PLAN_OFFER | There's a checked plan for {name}. Shall we start with it? | {name} साठी तपासलेला एक प्लॅन आहे. त्यापासून सुरू करू का? | {name} saathee tapaasalelaa ek pln aahe. tyaapaasoon suroo karoo kaa? |
| voice.agent:READY_REPLY | All details are on the review page. Check them and tap Proceed, or say yes. | सगळी माहिती रिव्ह्यू पेजवर आहे. बघून प्रोसीड दाबा, किंवा होय म्हणा. | sagalee maahitee rivhyoo pejavar aahe. baghoon proseed daabaa, kimvaa hoy mhanaa. |
| voice.agent:REPLACED_NOTE | I dropped the previous trip draft. | जुना ट्रिप ड्राफ्ट काढला. | junaa trip draapht kaadhalaa. |
| voice.agent:TRY_LATER_REPLY | I can't answer right now, please try again in a little while. | आत्ता सांगता येत नाही, थोड्या वेळाने प्रयत्न करा. | aattaa saamgataa yet naahee, thodyaa velaane prayatn karaa. |
| voice.agent:UNCLEAR_REPLY | Samajh nahi aaya, phir se boliye. | समजलं नाही, पुन्हा सांगा. | samajalam naahee, punhaa saamgaa. |
| voice.booking_voice:AGE_GUESS | Is the age {age}? Is that right? | वय {age} का? | vay {age} kaa? |
| voice.booking_voice:AIRLINE_ASK | {name} airline? Is that right? | {name} एअरलाइन का? | {name} earalaain kaa? |
| voice.booking_voice:DECIDE_OFFER | Shall I take it as 'you decide'? | 'तुम्हीच ठरवा' असं धरू का? | 'tumheech tharavaa' asam dharoo kaa? |
| voice.booking_voice:NAME_UNCLEAR | I didn't get the name. Please say it again, or type it on the screen. | नाव समजलं नाही. पुन्हा सांगा, नाहीतर स्क्रीनवर टाइप करा. | naav samajalam naahee. punhaa saamgaa, naaheetar skreenavar taaip karaa. |
| voice.booking_voice:NO_TRIP | Please open a trip first. | आधी एक ट्रिप उघडा. | aadhee ek trip ughadaa. |
| voice.booking_voice:RESUMED | Continuing the booking: | बुकिंग पुढे सुरू करतो: | bukimg pudhe suroo karato: |
| voice.booking_voice:SAY_NAME | Please say the correct name. | बरोबर नाव सांगा. | barobar naav saamgaa. |
| voice.booking_voice:SCREEN_HINT | You can also tap a button on the screen. | स्क्रीनवरचं बटणही दाबू शकता. | skreenavaracham batanahee daaboo shakataa. |
| voice.booking_voice:TYPE_HINT | You can also type it on the screen. | स्क्रीनवर टाइपही करू शकता. | skreenavar taaipahee karoo shakataa. |
| voice.booking_voice:TYPE_ONLY | Please type it on the screen. | स्क्रीनवर टाइप करा. | skreenavar taaip karaa. |
| voice.booking_voice:UNCLEAR | I didn't get that. | समजलं नाही. | samajalam naahee. |
| voice.draft:AREA_GIVE_UP | I couldn't find {name} either, so we'll go on without an area. | {name} पण सापडलं नाही, म्हणून एरिया न घेता करतो. | {name} pan saapadalam naahee, mhanoon eriyaa n ghetaa karato. |
| voice.draft:AREA_RETRY | I couldn't find {name} near {city}. Say the area again, or say skip? | {city} जवळ {name} सापडलं नाही. एरिया पुन्हा सांगा, किंवा स्किप म्हणा? | {city} javal {name} saapadalam naahee. eriyaa punhaa saamgaa, kimvaa skip mhanaa? |
| voice.draft:NEAR_AREA | , near {area} | , {area} जवळ | , {area} javal |
| voice.draft:ORIGIN_CHECK | Starting from {name}? Is that right? | {name} मधून निघताय का? | {name} madhoon nighataay kaa? |
| voice.draft:ORIGIN_GIVE_UP | I couldn't find {name} either, so we'll go on without a starting city. | {name} पण सापडलं नाही, म्हणून निघायचं शहर न घेता करतो. | {name} pan saapadalam naahee, mhanoon nighaayacham shahar n ghetaa karato. |
| voice.draft:ORIGIN_RETRY | I couldn't find {name}. Say it again, or say skip? | {name} सापडलं नाही. पुन्हा सांगा, किंवा स्किप म्हणा? | {name} saapadalam naahee. punhaa saamgaa, kimvaa skip mhanaa? |
| voice.draft:ORIGIN_SAME | Starting from {name} and going to {name}? Is that right? | {name} मधून {name} लाच जाताय का? | {name} madhoon {name} laach jaataay kaa? |
| voice.draft:OWN_PURPOSE | for your {text} | तुमच्या {text} साठी | tumachyaa {text} saathee |
| voice.draft:READBACK | {start} to {end}, {nights}{why}. Is that right? | {start} ते {end}, {nights}{why}. बरोबर? | {start} te {end}, {nights}{why}. barobar? |
| voice.draft:READBACK_FROM | {frm} to {to}, {start} to {end}, {nights}, {who}{why}. Is that right? | {frm} हून {to} ला, {start} ते {end}, {nights}, {who}{why}. बरोबर? | {frm} hoon {to} laa, {start} te {end}, {nights}, {who}{why}. barobar? |
| voice.draft:SUMMARY | {dest}{origin}, {start} to {end}, {who}, budget ₹{budget:,}. Confirm saves what's on the review page. A trip can't be undone by voice. | {dest}{origin}, {start} ते {end}, {who}, बजेट ₹{budget:,}. कन्फर्म केल्यावर रिव्ह्यू पेजवरची माहिती सेव्ह होईल. आवाजाने ट्रिप परत घेता येणार नाही. | {dest}{origin}, {start} te {end}, {who}, bajet ₹{budget:,}. kanpharm kelyaavar rivhyoo pejavarachee maahitee sevh hoeel. aavaajaane trip parat ghetaa yenaar naahee. |
| voice.pages:NO_TRIP_REPLY | No trip is open, opening your trips. | कोणतीही ट्रिप उघडी नाही, तुमच्या ट्रिप्स उघडतो. | konateehee trip ughadee naahee, tumachyaa trips ughadato. |
| voice.pages:WHICH_PAGE_REPLY | Which page should I open? | कोणतं पेज उघडू? | konatam pej ughadoo? |
| voice.pipeline:EMPTY_BY_LANG | I didn't hear anything. Please say it again. | काहीच ऐकू आलं नाही. पुन्हा सांगा. | kaaheech aikoo aalam naahee. punhaa saamgaa. |
| voice.tools.actions:ASK_WHICH | Which one: {names}? | कोणतं: {names}? | konatam: {names}? |
| voice.tools.actions:DAY_TAG | {title} (day {n}) | {title} (दिवस {n}) | {title} (divas {n}) |
| voice.tools.lookups:DAY_ON | On {day} {mon} | {day} {mon} ला | {day} {mon} laa |
| voice.tools.lookups:MAPS_UNAVAILABLE | Map search isn't available right now. | मॅप सर्च आत्ता उपलब्ध नाही. | mp sarch aattaa upalabdh naahee. |
| voice.tools.lookups:NEARBY_FOUND | {Plural} {where}: {names}. Showing them on the map. | {where} हे {Plural} सापडले: {names}. मॅपवर दाखवतो. | {where} he {Plural} saapadale: {names}. mpavar daakhavato. |
| voice.tools.lookups:NEARBY_NONE | I couldn't find {plural} {where}. | {where} कोणतेही {plural} सापडले नाहीत. | {where} konatehee {plural} saapadale naaheet. |
| voice.tools.lookups:NO_LOCATION | I couldn't get your location. Please turn location on. | तुमचं लोकेशन मिळालं नाही. लोकेशन चालू करा. | tumacham lokeshan milaalam naahee. lokeshan chaaloo karaa. |
| voice.tools.lookups:NO_SUCH_TRIP | I couldn't find a trip like that. | अशी ट्रिप दिसली नाही. | ashee trip disalee naahee. |
| voice.tools.lookups:RAIN_CHANCE | {p}% chance of rain | पावसाची शक्यता {p}% | paavasaachee shakyataa {p}% |
| voice.tools.lookups:ROUTE_NONE_STRAIGHT | {unavailable} In a straight line it's {straight}. | {unavailable} सरळ अंतर {straight}. | {unavailable} saral amtar {straight}. |
| voice.tools.lookups:ROUTE_UNAVAILABLE | Routes aren't available right now. | रूट आत्ता मिळत नाही. | root aattaa milat naahee. |
| voice.tools.lookups:TEMP_HIGH | high {t}°C | जास्तीत जास्त तापमान {t}°C | jaasteet jaast taapamaan {t}°C |
| voice.tools.lookups:TRAVEL_REPLY | {name} is {dist} from your location, {dur} {words}. | {name} तुमच्या लोकेशनपासून {dist}, {words} {dur} लागतील. | {name} tumachyaa lokeshanapaasoon {dist}, {words} {dur} laagateel. |
| voice.tools.lookups:WEATHER_REPLY | {when} in {name}: {parts}. | {when} {name} मध्ये {parts}. | {when} {name} madhye {parts}. |
| voice.tools.lookups:WHERE_HERE | around you | तुमच्या जवळ | tumachyaa javal |
| voice.tools.lookups:WHERE_NEAR | near {spoken} | {spoken} जवळ | {spoken} javal |
| voice.tools.lookups:WHICH_MONTH | the {mo} one | {mo} महिन्यातली | {mo} mahinyaatalee |
| voice.tools.smart:ONE_STOP | one stop | एक जागा | ek jaagaa |
| booking_flow:ERRORS[services_empty] | Pick at least one: flight, train or hotel. | फ्लाइट, ट्रेन, हॉटेल: किमान एक निवडा. | phlaait, tren, htel: kimaan ek nivadaa. |
| booking_flow:ERRORS[choice_invalid] | I didn't get that. | समजलं नाही. | samajalam naahee. |
| booking_flow:ERRORS[name_invalid] | A name can only have letters, 2 to 60 of them. | नावात फक्त अक्षरं हवीत, 2 ते 60. | naavaat phakt aksharam haveet, 2 te 60. |
| booking_flow:ERRORS[name_script] | Please write the name in English or Hindi. | नाव मराठी, इंग्रजी किंवा हिंदीत लिहा. | naav maraathee, imgrajee kimvaa himdeet lihaa. |
| booking_flow:ERRORS[airline_invalid] | Please say the airline's name in letters only. | एअरलाइनचं नाव फक्त अक्षरांत सांगा. | earalaainacham naav phakt aksharaamt saamgaa. |
| booking_flow:ERRORS[airline_script] | Please write the airline's name in English or Hindi. | एअरलाइनचं नाव मराठी, इंग्रजी किंवा हिंदीत लिहा. | earalaainacham naav maraathee, imgrajee kimvaa himdeet lihaa. |
| booking_flow:ERRORS[airline_name_needed] | Which airline? | कोणती एअरलाइन? | konatee earalaain? |
| booking_flow:ERRORS[age_mismatch] | Check and confirm ages that differ from the trip’s adult and child categories. | ट्रिपमधल्या मोठ्या आणि लहानांच्या संख्येशी न जुळणारी वयं तपासून कन्फर्म करा. | tripamadhalyaa mothyaa aani lahaanaamchyaa samkhyeshee n julanaaree vayam tapaasoon kanpharm karaa. |
| booking_flow:ERRORS[age_invalid] | Please give an age as a whole number from 0 to 110. | वय 0 ते 110 मधली पूर्ण संख्या सांगा. | vay 0 te 110 madhalee poorn samkhyaa saamgaa. |
| booking_flow:ERRORS[rooms_invalid] | Rooms can be 1 to 9. | रूम 1 ते 9 असू शकतात. | room 1 te 9 asoo shakataat. |
| booking_flow:ERRORS[phone_invalid] | That number doesn't look right. Please give a 10-digit mobile number starting with 6, 7, 8 or 9. | तो नंबर बरोबर नाही. 6, 7, 8 किंवा 9 ने सुरू होणारा 10 अंकी मोबाइल नंबर सांगा. | to nambar barobar naahee. 6, 7, 8 kimvaa 9 ne suroo honaaraa 10 amkee mobaail nambar saamgaa. |
| booking_flow:ERRORS[decide_not_allowed] | I need this one from you. | हे तुम्हीच सांगायला हवं. | he tumheech saamgaayalaa havam. |
| booking_flow:ERRORS[stale] | This question has changed. | हा प्रश्न बदलला आहे. | haa prashn badalalaa aahe. |
| booking_flow:ERRORS[trip_past] | This trip is already over. | ही ट्रिप संपली आहे. | hee trip sampalee aahe. |
| booking_flow:ERRORS[save_failed] | The request couldn't be saved. Please try again in a little while. | रिक्वेस्ट सेव्ह झाली नाही. थोड्या वेळाने पुन्हा प्रयत्न करा. | rikvest sevh jhaalee naahee. thodyaa velaane punhaa prayatn karaa. |
| booking_flow:ERRORS[no_travellers] | This trip has no travellers. | या ट्रिपमध्ये कोणी प्रवासी नाही. | yaa tripamadhye konee pravaasee naahee. |
| booking_flow:PROMPTS[services] | Flight, train or hotel? Pick one or more. | फ्लाइट, ट्रेन, हॉटेल: काय हवं? एक किंवा जास्त सांगा. | phlaait, tren, htel: kaay havam? ek kimvaa jaast saamgaa. |
| booking_flow:PROMPTS[flight_time] | What time for the flight? Morning, afternoon, evening or night? | फ्लाइट कोणत्या वेळी? सकाळी, दुपारी, संध्याकाळी, रात्री? | phlaait konatyaa velee? sakaalee, dupaaree, samdhyaakaalee, raatree? |
| booking_flow:PROMPTS[flight_airline] | Any particular airline, or the cheapest? | ठराविक एअरलाइन हवी, की सगळ्यात स्वस्त चालेल? | tharaavik earalaain havee, kee sagalyaat svast chaalel? |
| booking_flow:PROMPTS[train_class] | Which train class? Sleeper, 3AC, 2AC or 1AC? | ट्रेनमध्ये कोणता क्लास? स्लीपर, 3AC, 2AC, की 1AC? | trenamadhye konataa klaas? sleepar, 3AC, 2AC, kee 1AC? |
| booking_flow:PROMPTS[train_time] | What time for the train? Morning, afternoon, evening or night? | ट्रेन कोणत्या वेळी? सकाळी, दुपारी, संध्याकाळी, रात्री? | tren konatyaa velee? sakaalee, dupaaree, samdhyaakaalee, raatree? |
| booking_flow:PROMPTS[train_tatkal] | Is Tatkal okay? | तत्काळ चालेल का? | tatkaal chaalel kaa? |
| booking_flow:PROMPTS[hotel_type] | What kind of hotel? Budget, 3-star or 4-star and above? | कसं हॉटेल? बजेट, 3-स्टार, की 4-स्टार आणि वर? | kasam htel? bajet, 3-staar, kee 4-staar aani var? |
| booking_flow:PROMPTS[hotel_rooms] | How many rooms? 1 to 9. | किती रूम? 1 ते 9. | kitee room? 1 te 9. |
| booking_flow:PROMPTS[name_adult] | Traveller {n}'s name? | प्रवासी {n} चं नाव काय? | pravaasee {n} cham naav kaay? |
| booking_flow:PROMPTS[name_child] | Child {n}'s name? | मूल {n} चं नाव काय? | mool {n} cham naav kaay? |
| booking_flow:PROMPTS[travellers_intro] | Now the travellers' names and ages. | आता प्रवाशांची नावं आणि वयं सांगा. | aataa pravaashaamchee naavam aani vayam saamgaa. |
| booking_flow:PROMPTS[age] | How old is {name}? | {name} चं वय किती? | {name} cham vay kitee? |
| booking_flow:PROMPTS[age_child_check] | {name} is {age}? This is a child's place. Is that right? | {name} चं वय {age} आहे का? ही लहान मुलाची सीट आहे. बरोबर? | {name} cham vay {age} aahe kaa? hee lahaan mulaachee seet aahe. barobar? |
| booking_flow:PROMPTS[age_adult_check] | {name} is {age}? This is an adult's place. Is that right? | {name} चं वय {age} आहे का? ही मोठ्यांची सीट आहे. बरोबर? | {name} cham vay {age} aahe kaa? hee mothyaamchee seet aahe. barobar? |
| booking_flow:PROMPTS[phone] | Please give one mobile number, 10 digits. | 10 अंकी मोबाइल नंबर सांगा. | 10 amkee mobaail nambar saamgaa. |
| booking_flow:PROMPTS[phone_ok] | Number: {digits}. Is that right? | नंबर: {digits}. बरोबर? | nambar: {digits}. barobar? |
| booking_flow:PROMPTS[review] | Is that right? | बरोबर आहे का? | barobar aahe kaa? |
| booking_flow:PROMPTS[review_screen] | Please check the details. | माहिती बघा. | maahitee baghaa. |
| booking_flow:PROMPTS[change] | What should I change? Flight, train, hotel, travellers or phone? | काय बदलायचं? फ्लाइट, ट्रेन, हॉटेल, प्रवासी, की फोन? | kaay badalaayacham? phlaait, tren, htel, pravaasee, kee phon? |
| booking_flow:_SPOKEN[morning] | morning | सकाळी | sakaalee |
| booking_flow:_SPOKEN[afternoon] | afternoon | दुपारी | dupaaree |
| booking_flow:_SPOKEN[evening] | evening | संध्याकाळी | samdhyaakaalee |
| booking_flow:_SPOKEN[night] | night | रात्री | raatree |
| booking_flow:_SPOKEN[any] | any | कधीही चालेल | kadheehee chaalel |
| booking_flow:_SPOKEN[SL] | sleeper | स्लीपर | sleepar |
| booking_flow:_SPOKEN[3A] | 3AC | 3AC | 3AC |
| booking_flow:_SPOKEN[2A] | 2AC | 2AC | 2AC |
| booking_flow:_SPOKEN[1A] | 1AC | 1AC | 1AC |
| booking_flow:_SPOKEN[budget] | budget | बजेट | bajet |
| booking_flow:_SPOKEN[3star] | 3-star | 3-स्टार | 3-staar |
| booking_flow:_SPOKEN[4plus] | 4-star or above | 4-स्टार किंवा वर | 4-staar kimvaa var |
| booking_flow:_SPOKEN[cheapest] | cheapest | सगळ्यात स्वस्त | sagalyaat svast |
| booking_flow:_SPOKEN[tatkal_yes] | Tatkal okay | तत्काळ चालेल | tatkaal chaalel |
| booking_flow:_SPOKEN[tatkal_no] | no Tatkal | तत्काळ नको | tatkaal nako |
| booking_flow:_SPOKEN[room] | room | रूम | room |
| booking_flow:_SPOKEN[rooms] | rooms | रूम | room |
| booking_flow:_SPOKEN[traveller] | traveller | प्रवासी | pravaasee |
| booking_flow:_SPOKEN[travellers] | travellers | प्रवासी | pravaasee |
| booking_flow:_SPOKEN[consent] | Details go to our booking partner. | माहिती आमच्या बुकिंग पार्टनरकडे जाईल. | maahitee aamachyaa bukimg paartanarakade jaaeel. |
| voice.draft:PROBLEMS[place_not_found] | I couldn't find {name} in India. Which place? | {name} भारतात सापडलं नाही. कोणती जागा? | {name} bhaarataat saapadalam naahee. konatee jaagaa? |
| voice.draft:PROBLEMS[date_unclear] | I didn't get the date. | तारीख समजली नाही. | taareekh samajalee naahee. |
| voice.draft:PROBLEMS[days_range] | A trip can be 1 to 30 days. | ट्रिप 1 ते 30 दिवसांची असू शकते. | trip 1 te 30 divasaamchee asoo shakate. |
| voice.draft:PROBLEMS[past_date] | That date has passed. Please say a future date. | ती तारीख होऊन गेली. पुढची तारीख सांगा. | tee taareekh hooon gelee. pudhachee taareekh saamgaa. |
| voice.draft:PROBLEMS[too_far_ahead] | Trips can start at most a year ahead. | ट्रिप जास्तीत जास्त एक वर्ष आधी प्लॅन करता येते. | trip jaasteet jaast ek varsh aadhee pln karataa yete. |
| voice.draft:PROBLEMS[end_before_start] | The end date is before the start date. | शेवटची तारीख सुरुवातीच्या तारखेआधी आहे. | shevatachee taareekh suruvaateechyaa taarakheaadhee aahe. |
| voice.draft:PROBLEMS[too_long] | A trip can be at most 30 days. | ट्रिप जास्तीत जास्त 30 दिवसांची. | trip jaasteet jaast 30 divasaamchee. |
| voice.draft:PROBLEMS[start_first] | Please tell me the start date first. | आधी सुरुवातीची तारीख सांगा. | aadhee suruvaateechee taareekh saamgaa. |
| voice.draft:PROBLEMS[adults_min] | At least one adult must travel. | किमान एक मोठी व्यक्ती हवी. | kimaan ek mothee vyaktee havee. |
| voice.draft:PROBLEMS[children_unclear] | I didn't get the number of children. | मुलांची संख्या समजली नाही. | mulaamchee samkhyaa samajalee naahee. |
| voice.draft:PROBLEMS[too_many] | A trip can have at most {n} travelers. | एका ट्रिपमध्ये जास्तीत जास्त {n} प्रवासी. | ekaa tripamadhye jaasteet jaast {n} pravaasee. |
| voice.draft:PROBLEMS[budget_unclear] | I didn't get the budget. | बजेट समजलं नाही. | bajet samajalam naahee. |
| voice.draft:PROBLEMS[budget_min] | The budget must be at least ₹{n:,}. | बजेट किमान ₹{n:,} हवं. | bajet kimaan ₹{n:,} havam. |
| voice.draft:PURPOSE_WORDS[leisure] | for a holiday | फिरायला | phiraayalaa |
| voice.draft:PURPOSE_WORDS[business] | for work | कामासाठी | kaamaasaathee |
| voice.draft:PURPOSE_WORDS[event] | for an event | एका कार्यक्रमासाठी | ekaa kaaryakramaasaathee |
| voice.draft:PURPOSE_WORDS[pilgrimage] | for a pilgrimage | देवदर्शनासाठी | devadarshanaasaathee |
| voice.draft:PURPOSE_WORDS[other] | for the reason you gave | तुम्ही सांगितलेल्या कामासाठी | tumhee saamgitalelyaa kaamaasaathee |
| voice.draft:QUESTIONS[destination] | Where do you want to go? | कुठे जायचं आहे? | kuthe jaayacham aahe? |
| voice.draft:QUESTIONS[start_date] | From which date to which date? | कोणत्या तारखेपासून कोणत्या तारखेपर्यंत? | konatyaa taarakhepaasoon konatyaa taarakheparyamt? |
| voice.draft:QUESTIONS[end_date] | Until which date? | कोणत्या तारखेपर्यंत? | konatyaa taarakheparyamt? |
| voice.draft:QUESTIONS[adults] | How many adults are going? | किती मोठी माणसं? | kitee mothee maanasam? |
| voice.draft:QUESTIONS[children] | Any children coming along? | सोबत लहान मुलं आहेत का? | sobat lahaan mulam aahet kaa? |
| voice.draft:QUESTIONS[budget_inr] | What's the total budget? | एकूण बजेट किती? | ekoon bajet kitee? |
| voice.draft:QUESTIONS[origin_city] | Where are you starting from? | कोणत्या शहरातून निघणार? | konatyaa shaharaatoon nighanaar? |
| voice.draft:QUESTIONS[purpose] | What's the trip for? A holiday, work or business, an event like a hackathon, a pilgrimage, or something else? | ट्रिप कशासाठी? फिरायला, काम, हॅकेथॉनसारखा कार्यक्रम, देवदर्शन, की आणखी काही? | trip kashaasaathee? phiraayalaa, kaam, hkethnasaarakhaa kaaryakram, devadarshan, kee aanakhee kaahee? |
| voice.draft:QUESTIONS[base_area] | Which area will you mostly be in? For example Electronic City. | जास्त वेळ कोणत्या एरियात असणार? उदाहरणार्थ इलेक्ट्रॉनिक सिटी. | jaast vel konatyaa eriyaat asanaar? udaaharanaarth ilektrnik sitee. |
| voice.pages:CONFIRM[home] | Opened home. | होम उघडलं. | hom ughadalam. |
| voice.pages:CONFIRM[my_trips] | Opened your trips. | तुमच्या ट्रिप्स उघडल्या. | tumachyaa trips ughadalyaa. |
| voice.pages:CONFIRM[trip] | Opened your trip. | तुमची ट्रिप उघडली. | tumachee trip ughadalee. |
| voice.pages:CONFIRM[itinerary] | Opened your itinerary. | इटिनररी उघडली. | itinararee ughadalee. |
| voice.pages:CONFIRM[itinerary_day] | Opened day {n}. | दिवस {n} उघडला. | divas {n} ughadalaa. |
| voice.pages:CONFIRM[map] | Opened the map. | मॅप उघडला. | mp ughadalaa. |
| voice.pages:CONFIRM[food] | Opened food places. | खाण्याच्या जागा उघडल्या. | khaanyaachyaa jaagaa ughadalyaa. |
| voice.pages:CONFIRM[rides] | Opened rides. | राइड्स उघडल्या. | raaids ughadalyaa. |
| voice.pages:CONFIRM[expenses] | Opened your expenses. | खर्च उघडले. | kharch ughadale. |
| voice.pages:CONFIRM[explore] | Opened explore. | एक्सप्लोर उघडलं. | eksaplor ughadalam. |
| voice.pages:CONFIRM[guide] | Opened the tour guide. | टूर गाइड उघडला. | toor gaaid ughadalaa. |
| voice.pages:CONFIRM[saved_places] | Opened your saved places. | सेव्ह केलेल्या जागा उघडल्या. | sevh kelelyaa jaagaa ughadalyaa. |
| voice.pages:CONFIRM[more] | Opened more options. | आणखी पर्याय उघडले. | aanakhee paryaay ughadale. |
| voice.pages:CONFIRM[plan_trip] | Opened a new trip. | नवीन ट्रिप उघडली. | naveen trip ughadalee. |
| voice.tools.actions:CATEGORY_WORD[food] | food | खाणं | khaanam |
| voice.tools.actions:CATEGORY_WORD[transport] | transport | प्रवास | pravaas |
| voice.tools.actions:CATEGORY_WORD[stay] | stay | राहणं | raahanam |
| voice.tools.actions:CATEGORY_WORD[shopping] | shopping | खरेदी | kharedee |
| voice.tools.actions:CATEGORY_WORD[tickets] | tickets | तिकीट | tikeet |
| voice.tools.actions:CATEGORY_WORD[other] | other | इतर | itar |
| voice.tools.actions:T[no_trip] | Which trip? | कोणत्या ट्रिपमध्ये? | konatyaa tripamadhye? |
| voice.tools.actions:T[trip_changed] | A different trip is open now, so nothing changed. Please say it again. | आता दुसरी ट्रिप उघडी आहे, म्हणून काही बदललं नाही. पुन्हा सांगा. | aataa dusaree trip ughadee aahe, mhanoon kaahee badalalam naahee. punhaa saamgaa. |
| voice.tools.actions:T[no_itinerary] | This trip's itinerary isn't ready yet. | या ट्रिपची इटिनररी अजून तयार नाही. | yaa tripachee itinararee ajoon tayaar naahee. |
| voice.tools.actions:T[which_activity] | Which activity? I couldn't find that name in the itinerary. | कोणती ॲक्टिव्हिटी? इटिनररीत ते नाव दिसलं नाही. | konatee ktivhitee? itinarareet te naav disalam naahee. |
| voice.tools.actions:T[no_activity_named] | Which activity? | कोणती ॲक्टिव्हिटी? | konatee ktivhitee? |
| voice.tools.actions:T[no_place] | Which place? Search for it or open it first, then say save. | कोणती जागा? आधी शोधा किंवा उघडा, मग सेव्ह म्हणा. | konatee jaagaa? aadhee shodhaa kimvaa ughadaa, mag sevh mhanaa. |
| voice.tools.actions:T[not_saved] | That place isn't saved. | ती जागा सेव्ह नाही. | tee jaagaa sevh naahee. |
| voice.tools.actions:T[bad_amount] | How much was it, in rupees? | किती रुपये झाले? | kitee rupaye jhaale? |
| voice.tools.actions:T[regen_ask] | Rebuild the whole itinerary? It will take a little time. | पूर्ण इटिनररी पुन्हा बनवू का? थोडा वेळ लागेल. | poorn itinararee punhaa banavoo kaa? thodaa vel laagel. |
| voice.tools.actions:T[regen_busy] | The itinerary is already being rebuilt, please wait. | इटिनररी बनत आहे, थोडं थांबा. | itinararee banat aahe, thodam thaambaa. |
| voice.tools.actions:T[regen_done] | Rebuilding the itinerary. I'll tell you when it's ready. | इटिनररी पुन्हा बनवत आहे. तयार झाली की सांगतो. | itinararee punhaa banavat aahe. tayaar jhaalee kee saamgato. |
| voice.tools.actions:T[rate_limited] | Too many requests right now, please try again in a bit. | आता खूप रिक्वेस्ट येत आहेत, थोड्या वेळाने प्रयत्न करा. | aataa khoop rikvest yet aahet, thodyaa velaane prayatn karaa. |
| voice.tools.actions:T[failed] | That didn't work, please try again. | ते झालं नाही, पुन्हा प्रयत्न करा. | te jhaalam naahee, punhaa prayatn karaa. |
| voice.tools.actions:T[gone] | That trip isn't available any more; nothing changed. | ती ट्रिप आता नाही; काही बदललं नाही. | tee trip aataa naahee; kaahee badalalam naahee. |
| voice.tools.lookups:MODE_WORDS[drive] | by car | गाडीने | gaadeene |
| voice.tools.lookups:MODE_WORDS[two_wheeler] | by bike | बाइकने | baaikane |
| voice.tools.lookups:MODE_WORDS[walk] | on foot | चालत | chaalat |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_yes] | Yes, rain is likely. | होय, पाऊस पडू शकतो. | hoy, paaoos padoo shakato. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_maybe] | Maybe, it could rain. | कदाचित पाऊस पडेल. | kadaachit paaoos padel. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_no] | No, rain is unlikely. | नाही, पावसाची शक्यता कमी आहे. | naahee, paavasaachee shakyataa kamee aahe. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_fine] | Yes, the weather looks fine. | होय, हवामान छान आहे. | hoy, havaamaan chhaan aahe. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_rain] | There's a high chance of rain. | पावसाची शक्यता जास्त आहे. | paavasaachee shakyataa jaast aahe. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_hot] | It will be very hot. | खूप गरम असेल. | khoop garam asel. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_cold] | It will be quite cold. | चांगलीच थंडी असेल. | chaamgaleech thamdee asel. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_okay] | The weather is okay. | हवामान ठीक आहे. | havaamaan theek aahe. |
| voice.tools.smart:TEXT[no_trip] | Open a trip first. | आधी एक ट्रिप उघडा. | aadhee ek trip ughadaa. |
| voice.tools.smart:TEXT[no_itinerary] | Your itinerary isn't ready yet. | इटिनररी अजून तयार नाही. | itinararee ajoon tayaar naahee. |
| voice.tools.smart:TEXT[not_found] | I couldn't find that trip. | ती ट्रिप दिसली नाही. | tee trip disalee naahee. |
| voice.tools.smart:TEXT[need_day] | Which day? Say the day number, or today or tomorrow. | कोणता दिवस? दिवसाचा नंबर सांगा, किंवा आज, उद्या म्हणा. | konataa divas? divasaachaa nambar saamgaa, kimvaa aaj, udyaa mhanaa. |
| voice.tools.smart:TEXT[outside_trip] | The trip runs from {start} to {end}. Which day? | ट्रिप {start} ते {end} आहे. कोणता दिवस? | trip {start} te {end} aahe. konataa divas? |
| voice.tools.smart:TEXT[past_day] | That day has already passed. | तो दिवस होऊन गेला. | to divas hooon gelaa. |
| voice.tools.smart:TEXT[too_far] | There's no forecast that far ahead yet. | इतक्या पुढचा हवामान अंदाज अजून नाही. | itakyaa pudhachaa havaamaan amdaaj ajoon naahee. |
| voice.tools.smart:TEXT[forecast_unavailable] | I couldn't get the weather right now. | आत्ता हवामान मिळत नाही. | aattaa havaamaan milat naahee. |
| voice.tools.smart:TEXT[no_bad_weather_day] | {when}, the weather looks fine, so there's no need to change the plan. | {when} हवामान छान आहे, प्लॅन बदलायची गरज नाही. | {when} havaamaan chhaan aahe, pln badalaayachee garaj naahee. |
| voice.tools.smart:TEXT[no_bad_weather_trip] | The weather looks fine for your trip, so there's no need to change the plan. | तुमच्या ट्रिपसाठी हवामान छान आहे, प्लॅन बदलायची गरज नाही. | tumachyaa tripasaathee havaamaan chhaan aahe, pln badalaayachee garaj naahee. |
| voice.tools.smart:TEXT[no_indoor_needed] | The weather is bad, but none of your plans need changing. | हवामान खराब आहे, पण प्लॅनमध्ये काही बदलायला नको. | havaamaan kharaab aahe, pan plnamadhye kaahee badalaayalaa nako. |
| voice.tools.smart:TEXT[rate_limited] | Please try again in a little while. | थोड्या वेळाने प्रयत्न करा. | thodyaa velaane prayatn karaa. |
| voice.tools.smart:TEXT[failed] | I couldn't change the plan right now, please try again in a bit. | आत्ता प्लॅन बदलता आला नाही, थोड्या वेळाने प्रयत्न करा. | aattaa pln badalataa aalaa naahee, thodyaa velaane prayatn karaa. |
| voice.tools.smart:TEXT[need_budget] | First tell me your budget. How much is it? | आधी बजेट सांगा. किती? | aadhee bajet saamgaa. kitee? |
| voice.tools.smart:TEXT[budget_low] | The budget must be at least {min} rupees. How much is it? | बजेट किमान {min} रुपये हवं. किती? | bajet kimaan {min} rupaye havam. kitee? |
| voice.tools.smart:TEXT[budget_high] | The budget can be at most {max} rupees. How much is it? | बजेट जास्तीत जास्त {max} रुपये. किती? | bajet jaasteet jaast {max} rupaye. kitee? |
| voice.tools.smart:TEXT[within_budget] | Your plan is already within budget. | तुमचा प्लॅन आधीच बजेटमध्ये आहे. | tumachaa pln aadheech bajetamadhye aahe. |
| voice.tools.smart:TEXT[no_savings] | I couldn't find cheaper options. | याहून स्वस्त पर्याय सापडला नाही. | yaahoon svast paryaay saapadalaa naahee. |
| voice.tools.smart:TEXT[no_activities] | There are no activities on that day. | त्या दिवशी कोणतीही ॲक्टिव्हिटी नाही. | tyaa divashee konateehee ktivhitee naahee. |
| voice.tools.smart:TEXT[stale] | The plan had already changed, so nothing was changed. | प्लॅन दरम्यान बदलला, म्हणून काही बदललं नाही. | pln daramyaan badalalaa, mhanoon kaahee badalalam naahee. |
| voice.tools.smart:TEXT[weather_q] | {when} the forecast is {cond}. Shall I {what}? | {when} {cond} चा अंदाज आहे. {what}? | {when} {cond} chaa amdaaj aahe. {what}? |
| voice.tools.smart:TEXT[budget_q] | To save {saving}, shall I {what}? | {saving} वाचवायला {what}? | {saving} vaachavaayalaa {what}? |
| voice.tools.smart:TEXT[day_q_MINIMIZE_TRAVEL_TIME] | Shall I reorder day {n} to cut travel time? | प्रवासाचा वेळ कमी करायला दिवस {n} पुन्हा लावू का? | pravaasaachaa vel kamee karaayalaa divas {n} punhaa laavoo kaa? |
| voice.tools.smart:TEXT[day_q_RELAXED] | Shall I make day {n} more relaxed? | दिवस {n} थोडा निवांत करू का? | divas {n} thodaa nivaamt karoo kaa? |
| voice.tools.smart:TEXT[day_q_MORE_SIGHTS] | Shall I reorder day {n} to fit in more sights? | जास्त जागा बघायला दिवस {n} बदलू का? | jaast jaagaa baghaayalaa divas {n} badaloo kaa? |
| voice.tools.smart:TEXT[applied] | Done. {what} | झालं. {what} | jhaalam. {what} |
| voice.tools.smart:TEXT[day_applied] | Day {n} is now: {titles}. | दिवस {n} आता असा: {titles}. | divas {n} aataa asaa: {titles}. |
| voice.tools.smart:TEXT[cancelled] | Okay, nothing was changed. | बरं, काही बदलत नाही. | baram, kaahee badalat naahee. |
| voice.tools.smart:TEXT[budget_ask_amount] | What should the budget be? | बजेट किती ठेवू? | bajet kitee thevoo? |
| voice.tools.smart:TEXT[budget_same] | The budget is already {amount}. | बजेट आधीच {amount} आहे. | bajet aadheech {amount} aahe. |
| voice.tools.smart:TEXT[budget_change_q] | Change the trip budget from {old} to {new}? | ट्रिपचं बजेट {old} वरून {new} करू का? | tripacham bajet {old} varoon {new} karoo kaa? |
| voice.tools.smart:TEXT[budget_set_q] | Set the trip budget to {new}? | ट्रिपचं बजेट {new} ठेवू का? | tripacham bajet {new} thevoo kaa? |
| voice.tools.smart:TEXT[budget_set_done] | Done. The budget is now {new}. | झालं. बजेट आता {new}. | jhaalam. bajet aataa {new}. |
| tour_guide_service:VOICE_DECLINE | I can only help with your trip. | मी फक्त तुमच्या ट्रिपसाठी मदत करू शकतो. | mee phakt tumachyaa tripasaathee madat karoo shakato. |
| tour_guide_service:VOICE_LANG_RULE | Reply in simple English. | Reply in natural, simple, colloquial spoken Marathi written in its own script (not formal or literary). Keep it short. | Reply in natural, simple, colloquial spoken Marathi written in its own script (not formal or literary). Keep it short. |
| voice.agent:OK_NO_REPLY | Okay. | बरं. | baram. |
| voice.agent:PLAN_DECLINED | Okay. | बरं. | baram. |
| voice.languages:OR_WORD |  or  |  की  |  kee  |
| voice.languages:AND_WORD |  and  |  आणि  |  aani  |
| voice.tools.actions:OR_WORD |  or  |  की  |  kee  |
| voice.tools.actions:AND_WORD |  and  |  आणि  |  aani  |
| voice.tools.lookups:OR_WORD |  or  |  की  |  kee  |
| voice.tools.lookups:AND_WORD |  and  |  आणि  |  aani  |
| voice.languages:_RULE_OVERRIDE |  | - Always reply in colloquial spoken Marathi (its own script, not formal or literary), whatever language the user speaks. Keep it short. | - Always reply in colloquial spoken Marathi (its own script, not formal or literary), whatever language the user speaks. Keep it short. |

## Inline replies

| key | English meaning | Marathi | Roman (approx.) |
|---|---|---|---|
| actions.add_expense.1 | Add ₹{amount} for {title} under {word} to your {trip_label(ctx)} trip? | {trip_label} ट्रिपमध्ये {word} खाली {title} साठी ₹{amount:,} जोडू का? | {trip_label} tripamadhye {word} khaalee {title} saathee ₹{amount:,} jodoo kaa? |
| actions.add_expense.2 | Add ₹{amount} for {title} under {word}? | {word} खाली {title} साठी ₹{amount:,} जोडू का? | {word} khaalee {title} saathee ₹{amount:,} jodoo kaa? |
| actions.mark_activity_done.1 | In your {trip_label(ctx)} trip,  | {trip_label} ट्रिपमध्ये | {trip_label} tripamadhye |
| actions.mark_activity_done.2 | {where}marked {act.title} as done. | {where} {act_title} झालं म्हणून खूण केली. | {where} {act_title} jhaalam mhanoon khoon kelee. |
| actions.mark_activity_done.3 | {where}{act.title} is no longer marked done. | {where} {act_title} वरची झालं ही खूण काढली. | {where} {act_title} varachee jhaalam hee khoon kaadhalee. |
| actions.regenerate_itinerary.1 | Rebuild your {trip_label(ctx)} trip's whole itinerary? It will take a little time. | {trip_label} ट्रिपची पूर्ण इटिनररी पुन्हा बनवू का? थोडा वेळ लागेल. | {trip_label} tripachee poorn itinararee punhaa banavoo kaa? thodaa vel laagel. |
| actions.run_add_expense.1 | Added ₹{amount} under {word}. | {word} खाली ₹{amount:,} जोडले. | {word} khaalee ₹{amount:,} jodale. |
| actions.save_place.1 | {name} is already saved. | {name} आधीच सेव्ह आहे. | {name} aadheech sevh aahe. |
| actions.save_place.2 | Saved {name}. | {name} सेव्ह केलं. | {name} sevh kelam. |
| actions.swap_activity.1 | Here are options instead of {act.title}. Pick one. | {act_title} ऐवजी काही पर्याय दाखवतो. आवडेल तो निवडा. | {act_title} aivajee kaahee paryaay daakhavato. aavadel to nivadaa. |
| actions.unsave_place.1 | Which one: {names}? | कोणतं: {names}? | konatam: {names}? |
| actions.unsave_place.2 | Removed {name} from saved places. | {name} सेव्ह यादीतून काढलं. | {name} sevh yaadeetoon kaadhalam. |
| agent.run_agent.1 | Showing {name} on the map. | {name} मॅपवर दाखवलं. | {name} mpavar daakhavalam. |
| booking_flow.person_label.1 | Child {n} | मूल {n} | mool {n} |
| booking_flow.person_label.2 | Traveller {n} | प्रवासी {n} | pravaasee {n} |
| booking_flow.spoken_review.1 | Cheapest flight | सगळ्यात स्वस्त फ्लाइट | sagalyaat svast phlaait |
| draft.question_for.1 | From which date? | कोणत्या तारखेपासून जायचं? | konatyaa taarakhepaasoon jaayacham? |
| lookups.choice_reply.1 | Did you mean {joined}? | तुम्हाला {joined} म्हणायचं आहे का? | tumhaalaa {joined} mhanaayacham aahe kaa? |
| lookups.days.1 | {n} days | {n} दिवस | {n} divas |
| lookups.get_travel_time.1 | Distance to which place? | कोणत्या जागेचं अंतर? | konatyaa jaagecham amtar? |
| lookups.get_travel_time.2 | I couldn't find that place. | ती जागा सापडली नाही. | tee jaagaa saapadalee naahee. |
| lookups.get_travel_time.3 | You're at {name}. | तुम्ही {name} लाच आहात. | tumhee {name} laach aahaat. |
| lookups.get_travel_time.4 | You're far from {name}: {km} km in a straight line. | तुम्ही {name} पासून लांब आहात, सरळ अंतर {km} कि.मी. | tumhee {name} paasoon laamb aahaat, saral amtar {km} ki.mee. |
| lookups.get_travel_time.5 | I couldn't find a route there. In a straight line it's {straight}. | तिथे जायला रूट मिळाला नाही. सरळ अंतर {straight}. | tithe jaayalaa root milaalaa naahee. saral amtar {straight}. |
| lookups.get_weather.1 | For which day? | कोणत्या दिवसाचं हवामान? | konatyaa divasaacham havaamaan? |
| lookups.get_weather.2 | There's no forecast that far ahead yet. | इतक्या पुढचा हवामान अंदाज अजून नाही. | itakyaa pudhachaa havaamaan amdaaj ajoon naahee. |
| lookups.get_weather.3 | I couldn't find that place. | ती जागा सापडली नाही. | tee jaagaa saapadalee naahee. |
| lookups.get_weather.4 | Weather for which place? | कोणत्या जागेचं हवामान सांगू? | konatyaa jaagecham havaamaan saamgoo? |
| lookups.get_weather.5 | I couldn't get the weather right now. | आत्ता हवामान मिळत नाही. | aattaa havaamaan milat naahee. |
| lookups.get_weather.6 | I couldn't get the weather right now. | आत्ता हवामान मिळत नाही. | aattaa havaamaan milat naahee. |
| lookups.list_my_trips.1 | You have no past trips. | तुमची कोणतीही जुनी ट्रिप नाही. | tumachee konateehee junee trip naahee. |
| lookups.list_my_trips.2 | You don't have any trips yet. Want to plan one? | आत्ता तुमची कोणतीही ट्रिप नाही. नवीन प्लॅन करू का? | aattaa tumachee konateehee trip naahee. naveen pln karoo kaa? |
| lookups.open_trip.1 | You don't have any trips yet. | आत्ता तुमची कोणतीही ट्रिप नाही. | aattaa tumachee konateehee trip naahee. |
| lookups.open_trip.2 | Opened your {_short_name(t)} trip. | {short_name} ट्रिप उघडली. | {short_name} trip ughadalee. |
| lookups.rough_distance.1 | about {m} metres | साधारण {m} मीटर | saadhaaran {m} meetar |
| lookups.rough_distance.2 | about {txt} km | साधारण {txt} किलोमीटर | saadhaaran {txt} kilomeetar |
| lookups.search_nearby.1 | What should I look for? A restaurant, cafe or hotel? | काय शोधू? रेस्टॉरंट, कॅफे, की हॉटेल? | kaay shodhoo? restramt, kphe, kee htel? |
| lookups.search_nearby.2 | Near which place should I look? | कशाच्या जवळ बघू? | kashaachyaa javal baghoo? |
| lookups.search_place.1 | Which place? | कोणती जागा? | konatee jaagaa? |
| lookups.search_place.2 | I couldn't find that place. | ती जागा सापडली नाही. | tee jaagaa saapadalee naahee. |
| lookups.search_place.3 | Showing {label} on the map. | {label} मॅपवर दाखवलं. | {label} mpavar daakhavalam. |
| lookups.search_place.4 | {name} is in {where}. Shall I show it on the map? | {name} {where} मध्ये आहे. मॅपवर दाखवू का? | {name} {where} madhye aahe. mpavar daakhavoo kaa? |
| lookups.search_place.5 | I found {name}. Shall I show it on the map? | {name} सापडलं. मॅपवर दाखवू का? | {name} saapadalam. mpavar daakhavoo kaa? |
| lookups.when.1 | from {day} | {day} पासून | {day} paasoon |

## Day words and months

| key | English meaning | Marathi | Roman (approx.) |
|---|---|---|---|
| day 0 | today | आज | aaj |
| day 1 | tomorrow | उद्या | udyaa |
| day 2 | day after tomorrow | परवा | paravaa |
| month 1 | 1 | जानेवारी | jaanevaaree |
| month 2 | 2 | फेब्रुवारी | phebruvaaree |
| month 3 | 3 | मार्च | maarch |
| month 4 | 4 | एप्रिल | epril |
| month 5 | 5 | मे | me |
| month 6 | 6 | जून | joon |
| month 7 | 7 | जुलै | julai |
| month 8 | 8 | ऑगस्ट | gast |
| month 9 | 9 | सप्टेंबर | saptembar |
| month 10 | 10 | ऑक्टोबर | ktobar |
| month 11 | 11 | नोव्हेंबर | novhembar |
| month 12 | 12 | डिसेंबर | disembar |

## Pre-made audio lines (make_acks.py)

| key | English meaning | Marathi | Roman (approx.) |
|---|---|---|---|
| ack | One second. (after a slow turn) | एक मिनिट. | ek minit. |
| stt_failed | Sorry, I didn't catch that. | सॉरी, नीट ऐकू आलं नाही. एकदा पुन्हा सांगा. | sree, neet aikoo aalam naahee. ekadaa punhaa saamgaa. |
| backend_failed | Sorry, no answer right now. Try again shortly. | सॉरी, आत्ता उत्तर मिळत नाही. थोड्या वेळाने पुन्हा प्रयत्न करा. | sree, aattaa uttar milat naahee. thodyaa velaane punhaa prayatn karaa. |
| stt_limit | This voice session reached its limit; the mic is turning off. | या सेशनची मर्यादा संपली, म्हणून माइक बंद होत आहे. थोड्या वेळाने पुन्हा सुरू करा. | yaa seshanachee maryaadaa sampalee, mhanoon maaik bamd hot aahe. thodyaa velaane punhaa suroo karaa. |

## Phrases to speak when testing

| key | English meaning | Marathi | Roman (approx.) |
|---|---|---|---|
| travel | Plan a trip to Jaipur | जयपूरची एक ट्रिप प्लॅन करा | jayapoorachee ek trip pln karaa |
| date | 25 December to 2 January | पंचवीस डिसेंबर ते दोन जानेवारी | pamchavees disembar te don jaanevaaree |
| people | Two adults, no children | दोन मोठी माणसं, मुलं नाहीत | don mothee maanasam, mulam naaheet |
| budget | Budget fifty thousand | बजेट पन्नास हजार | bajet pannaas hajaar |
| yes | Yes, fine | हो, चालेल | ho, chaalel |
| no | No, don't | नाही, नको | naahee, nako |
| weather | Will it rain tomorrow? | उद्या पाऊस पडेल का | udyaa paaoos padel kaa |
| nearby | Is there a good restaurant nearby? | जवळ चांगलं रेस्टॉरंट आहे का | javal chaamgalam restramt aahe kaa |
| map | Show it on the map | मॅपवर दाखवा | mpavar daakhavaa |
| cancel | Cancel the booking | बुकिंग कॅन्सल करा | bukimg knsal karaa |
| unclear | I don't get this (should be asked again) | मला हे समजलं नाही | malaa he samajalam naahee |

## Word lists (what the app listens for)

The key names the list in the code. Long number lists are cut.

| list | words |
|---|---|
| voice.agent:_CANCEL_FIRST_WORDS | रद्द कॅन्सल कॅन्सेल |
| voice.agent:_DECLINE_FOLLOWUP_BLOCK | हॉटेल जेवण तिकीट मॅप जागा बजेट ट्रेन टॅक्सी ऑटो बीच विमान एअरपोर्ट पाऊस हवामान उघडा दाखवा बुक उद्या jevan paaus ट्रिप सहल प्रवास प्लॅन इटिनररी sahal pravas |
| voice.agent:_DECLINE_FOLLOWUP_REFS | ह्याला याला ते त्याला त्याचं ह्याचं hyala tyala |
| voice.agent:_DELETE_WORDS_BN | डिलीट हटवा काढून काढा पुसा delete hatva pusaa |
| voice.agent:_NO | नाही नाय नको नकोय नकोच नो चूक चुकीचं थांबवा पुरे रद्द कॅन्सल nahi naahi nako nakoy chuk thambva pure करू नका नका गरज धन्यवाद थंक्स ट्रिप प्लीज naka garaj dhanyavad |
| voice.agent:_NO_BN | नाही नाय नको नकोय नकोच नो चूक चुकीचं थांबवा पुरे रद्द कॅन्सल nahi naahi nako nakoy chuk thambva pure करू नका नका गरज धन्यवाद थंक्स ट्रिप प्लीज naka garaj dhanyavad |
| voice.agent:_NO_BN_CORE | नाही नाय नको नकोय नकोच नो चूक चुकीचं थांबवा पुरे रद्द कॅन्सल nahi naahi nako nakoy chuk thambva pure |
| voice.agent:_NO_CORE | नाही नाय नको नकोय नकोच नो चूक चुकीचं थांबवा पुरे रद्द कॅन्सल nahi naahi nako nakoy chuk thambva pure |
| voice.agent:_ORIGIN_SKIP_FILLER | माझं मला आत्ता शहर जागा माहित माहीत ठाऊक ते सिटी जातोय सांगतो थोडं राहू नाही बरं majha mala aatta mahit कुठून कुठे पासून मधून सुरुवात निघणार kuthun kuthe suruvat |
| voice.agent:_ORIGIN_SKIP_PHRASES | (माहित नाही) (माहीत नाही) (मला माहित नाही) (आठवत नाही) (राहू द्या) (सोडा) (आत्ता नको) (नंतर बघू) (स्किप) (mahit nahi) (rahu dya) (aatta nako) |
| voice.agent:_ORIGIN_START | कुठून कुठे पासून मधून सुरुवात निघणार kuthun kuthe suruvat |
| voice.agent:_ORIGIN_WHEN | कधी तारीख दिवस kadhi tarikh divas |
| voice.agent:_PLAN_START | सुरू स्टार्ट त्यापासून ह्यापासून करूया प्लॅन बरं प्लीज suru karuya |
| voice.agent:_REQUEST_WORDS | करूया बनवा प्लॅन बुक बुकिंग कन्फर्म सुरू banva ट्रिप सहल प्रवास प्लॅन इटिनररी sahal pravas |
| voice.agent:_SAVE_WORDS_BN | सेव्ह सेव्हड |
| voice.agent:_THANKS_WORDS | धन्यवाद थंक्स सुपर छान भारी मस्त बरं ओके दादा ताई पुरे एवढंच झालं dhanyavad chhaan bhaari mast |
| voice.agent:_TRIP_WORDS_BN | ट्रिप सहल प्रवास प्लॅन इटिनररी sahal pravas |
| voice.agent:_YES | होय होयच हां बरं बरोबर चालेल ठीकए ओके नक्की नक्कीच कन्फर्म दाखवा दाखव hoy barobar chalel nakki dakhva करूया करून द्या टाका आहे प्लीज karuya takaa aahe |
| voice.agent:_YES_BN | होय होयच हां बरं बरोबर चालेल ठीकए ओके नक्की नक्कीच कन्फर्म दाखवा दाखव hoy barobar chalel nakki dakhva करूया करून द्या टाका आहे प्लीज karuya takaa aahe |
| voice.agent:_YES_BN_CORE | होय होयच हां बरं बरोबर चालेल ठीकए ओके नक्की नक्कीच कन्फर्म दाखवा दाखव hoy barobar chalel nakki dakhva |
| voice.agent:_YES_CORE | होय होयच हां बरं बरोबर चालेल ठीकए ओके नक्की नक्कीच कन्फर्म दाखवा दाखव hoy barobar chalel nakki dakhva |
| voice.bn_words:BN_DAY_WORDS | उद्या=1 उद्याचा=1 udya=1 parva=2 |
| voice.bn_words:BN_MONTH_VARIANTS | जानेवारी=1 फेब्रुवारी=2 मार्च=3 एप्रिल=4 मे=5 जून=6 जुलै=7 ऑगस्ट=8 सप्टेंबर=9 ऑक्टोबर=10 नोव्हेंबर=11 डिसेंबर=12 janevari=1 februvari=2 ऑगष्ट=8 सप्टेम्बर=9 डिसेम्बर=12 disembar=12 |
| voice.bn_words:BN_MULTIPLIERS | हजार=1000 हज्जार=1000 लाख=100000 लक्ष=100000 कोटी=10000000 |
| voice.bn_words:BN_NUMBER_VARIANTS | शून्य=0 दोन=2 तीन=3 चार=4 पाच=5 आठ=8 नऊ=9 दहा=10 अकरा=11 तेरा=13 चौदा=14 पंधरा=15 सोळा=16 सतरा=17 अठरा=18 एकोणीस=19 वीस=20 एकवीस=21 बावीस=22 तेवीस=23 चोवीस=24 पंचवीस=25 सव्वीस=26 सत्तावीस=27 अठ्ठावीस=28 एकोणतीस=29 तीस=30 एकतीस=31 बत्तीस=32 तेहतीस=33 चौतीस=34 पस्तीस=35 छत्तीस=36 सदतीस=37 अडतीस=38 एकोणचाळीस=39 चाळीस=40 एक्केचाळीस=41 बेचाळीस=42 त्रेचाळीस=43 चव्वेचाळीस=44 पंचेचाळीस=45 सेहेचाळीस=46 सत्तेचाळीस=47 अठ्ठेचाळीस=48 एकोणपन्नास=49 पन्नास=50 एक्कावन्न=51 बावन्न=52 त्रेपन्न=53 चोपन्न=54 पंचावन्न=55 छप्पन्न=56 सत्तावन्न=57 अठ्ठावन्न=58 एकोणसाठ=59 साठ=60 एकसष्ट=61 बासष्ट=62 त्रेसष्ट=63 चौसष्ट=64 पासष्ट=65 सहासष्ट=66 सदुसष्ट=67 अडुसष्ट=68 एकोणसत्तर=69 सत्तर=70 एक्काहत्तर=71 बाहत्तर=72 त्र्याहत्तर=73 चौऱ्याहत्तर=74 पंच्याहत्तर=75 शहात्तर=76 सत्त्याहत्तर=77 अठ्ठ्याहत्तर=78 एकोणऐंशी=79 ऐंशी=80 एक्क्याऐंशी=81 ब्याऐंशी=82 त्र्याऐंशी=83 चौऱ्याऐंशी=84 पंच्याऐंशी=85 शहाऐंशी=86 सत्त्याऐंशी=87 अठ्ठ… |
| voice.bn_words:BN_ZERO_ANSWERS | कोणी नाही कोणीच नाही मुलं नाहीत मुलं नाही नाही नको koni nahi mula nahit |
| voice.booking_voice:NUMBER_WORDS | शून्य=0 दोन=2 तीन=3 चार=4 पाच=5 आठ=8 नऊ=9 दहा=10 अकरा=11 तेरा=13 चौदा=14 पंधरा=15 सोळा=16 सतरा=17 अठरा=18 एकोणीस=19 वीस=20 एकवीस=21 बावीस=22 तेवीस=23 चोवीस=24 पंचवीस=25 सव्वीस=26 सत्तावीस=27 अठ्ठावीस=28 एकोणतीस=29 तीस=30 एकतीस=31 बत्तीस=32 तेहतीस=33 चौतीस=34 पस्तीस=35 छत्तीस=36 सदतीस=37 अडतीस=38 एकोणचाळीस=39 चाळीस=40 एक्केचाळीस=41 बेचाळीस=42 त्रेचाळीस=43 चव्वेचाळीस=44 पंचेचाळीस=45 सेहेचाळीस=46 सत्तेचाळीस=47 अठ्ठेचाळीस=48 एकोणपन्नास=49 पन्नास=50 एक्कावन्न=51 बावन्न=52 त्रेपन्न=53 चोपन्न=54 पंचावन्न=55 छप्पन्न=56 सत्तावन्न=57 अठ्ठावन्न=58 एकोणसाठ=59 साठ=60 एकसष्ट=61 बासष्ट=62 त्रेसष्ट=63 चौसष्ट=64 पासष्ट=65 सहासष्ट=66 सदुसष्ट=67 अडुसष्ट=68 एकोणसत्तर=69 सत्तर=70 एक्काहत्तर=71 बाहत्तर=72 त्र्याहत्तर=73 चौऱ्याहत्तर=74 पंच्याहत्तर=75 शहात्तर=76 सत्त्याहत्तर=77 अठ्ठ्याहत्तर=78 एकोणऐंशी=79 ऐंशी=80 एक्क्याऐंशी=81 ब्याऐंशी=82 त्र्याऐंशी=83 चौऱ्याऐंशी=84 पंच्याऐंशी=85 शहाऐंशी=86 सत्त्याऐंशी=87 अठ्ठ… |
| voice.booking_voice:_AC | एसी क्लास टियर |
| voice.booking_voice:_AGE_LABELS | वय वयाचं |
| voice.booking_voice:_AGE_UNITS | वय वयाचं vay वर्ष वर्षं वर्षांचा varsha |
| voice.booking_voice:_AIRLINE_FILLER | एअरलाइन एअरलाइन्स फ्लाइट हवी हवं पाहिजे कोणतीही फक्त pahije havi |
| voice.booking_voice:_AIRLINE_PHRASES | इंडिगो → IndiGo एअर इंडिया → Air India स्पाइसजेट → SpiceJet विस्तारा → Vistara आकासा एअर → Akasa Air एअर इंडिया एक्सप्रेस → Air India Express अलायन्स एअर → Alliance Air |
| voice.booking_voice:_SAID_PHRASES | इंडिगो → IndiGo एअर इंडिया → Air India स्पाइसजेट → SpiceJet विस्तारा → Vistara आकासा एअर → Akasa Air एअर इंडिया एक्सप्रेस → Air India Express अलायन्स एअर → Alliance Air |
| voice.booking_voice:_BN_AIRLINE_PHRASES | इंडिगो → IndiGo एअर इंडिया → Air India स्पाइसजेट → SpiceJet विस्तारा → Vistara आकासा एअर → Akasa Air एअर इंडिया एक्सप्रेस → Air India Express अलायन्स एअर → Alliance Air |
| voice.booking_voice:_ALL_SERVICES | सगळं सगळे तिन्ही sagla tinhi |
| voice.booking_voice:_ALL_TIME_WORDS | सकाळी सकाळ पहाटे sakali pahate दुपारी दुपार dupari संध्याकाळी संध्याकाळ सायंकाळी sandhyakali रात्री रात्रीचं नाईट ratri |
| voice.booking_voice:_BOOK | बुक बुकिंग |
| voice.booking_voice:_BUDGET | बजेट चीप स्वस्त कमी swast |
| voice.booking_voice:_CHEAPEST | बजेट चीप स्वस्त कमी swast |
| voice.booking_voice:_CANCEL_PHRASES | (आत्ता नको) (बुकिंग रद्द) (बुकिंग कॅन्सल) (थांबवा) (नको राहू द्या) (राहू द्या) (aatta nako) (booking cancel) (rahu dya) |
| voice.booking_voice:_CANCEL_WORDS | रद्द कॅन्सल कॅन्सेल थांबवा सोडा thambva sodaa |
| voice.booking_voice:_CLASS_NUM | फर्स्ट=1A पहिला=1A पहिलं=1A pahila=1A सेकंड=2A दुसरा=2A दोन=2A dusra=2A थर्ड=3A तिसरा=3A tisra=3A |
| voice.booking_voice:_CLASS_NUM_STAR | तीन=3 थ्री=3 चार=4 फोर=4 पाच=5 फाइव्ह=5 paach=5 |
| voice.booking_voice:_DECIDE_PHRASES | (तुम्हीच ठरवा) (तुम्हीच बघा) (काहीही चालेल) (कोणतंही चालेल) (तुमची मर्जी) (tumhich tharva) (kahihi chalel) |
| voice.booking_voice:_DECIDE_WORDS | काहीही कोणतंही ठरवा tharva |
| voice.booking_voice:_DIGIT_WORDS | शून्य=0 दोन=2 तीन=3 चार=4 पाच=5 आठ=8 नऊ=9 shunya=0 paach=5 saha=6 |
| voice.booking_voice:_DONT_KNOW | माहित माहीत ठाऊक mahit |
| voice.booking_voice:_FIX_NAME | नाव नेम |
| voice.booking_voice:_FIX_NEG | नाही नाय नको नकोय नकोच नो चूक चुकीचं थांबवा पुरे रद्द कॅन्सल nahi naahi nako nakoy chuk thambva pure |
| voice.booking_voice:_F_AIRLINE | एअरलाइन एअरलाइन्स |
| voice.booking_voice:_F_CLASS | क्लास कोच स्लीपर टियर |
| voice.booking_voice:_F_NUMBER | नंबर क्रमांक |
| voice.booking_voice:_F_PEOPLE | प्रवासी प्रवाशांची प्रवाशाचं पॅसेंजर pravasi |
| voice.booking_voice:_F_PEOPLE_WITH | बदला बदलायचं बदल नाव नेम वय वयाचं |
| voice.booking_voice:_F_PHONE | फोन मोबाइल |
| voice.booking_voice:_F_ROOMS | रूम खोली खोल्या kholi |
| voice.booking_voice:_F_TATKAL | तत्काळ तत्काल |
| voice.booking_voice:_F_TIME | वेळ टाइम vel |
| voice.booking_voice:_LEAD_LINK | चं चा ची |
| voice.booking_voice:_LUXURY | लक्झरी आलिशान प्रीमियम |
| voice.booking_voice:_NAME_EXTRA_FILLER | दादा ताई राव फक्त |
| voice.booking_voice:_NAME_FILLER | माझं माझा पहिला दुसरा नाव प्रवासी मूल मुलगा मुलगी आहे |
| voice.booking_voice:_NAME_MARKERS | नाव नेम |
| voice.booking_voice:_NOT_OURS | ऑटो उबर ओला कॅब टेबल टॅक्सी रेस्टॉरंट |
| voice.booking_voice:_NO_WORDS | नाही नाय नको नकोय नकोच नो चूक चुकीचं थांबवा पुरे रद्द कॅन्सल nahi naahi nako nakoy chuk thambva pure |
| voice.booking_voice:_PARTS | services: सर्व्हिस सेवा; flight: फ्लाइट विमान viman; train: ट्रेन रेल्वे आगगाडी railway; hotel: हॉटेल राहण्याची; travellers: प्रवासी नावं वय माणसं pravasi mansa; phone: फोन मोबाइल |
| voice.booking_voice:_PHONE_FILLER | फोन मोबाइल नंबर क्रमांक |
| voice.booking_voice:_REPEAT | डबल=2 ट्रिपल=3 |
| voice.booking_voice:_SERVICE_WORDS | flight: फ्लाइट विमान viman; train: ट्रेन रेल्वे आगगाडी railway; hotel: हॉटेल राहण्याची |
| voice.booking_voice:_SLEEPER | स्लीपर |
| voice.booking_voice:_STAR | स्टार तारांकित |
| voice.booking_voice:_TIMES | morning: सकाळी सकाळ पहाटे sakali pahate; afternoon: दुपारी दुपार dupari; evening: संध्याकाळी संध्याकाळ सायंकाळी sandhyakali; night: रात्री रात्रीचं नाईट ratri |
| voice.booking_voice:_WHO | प्रवासी प्रवाशांची प्रवाशाचं पॅसेंजर pravasi |
| voice.booking_voice:_YATRI_LIKE | प्रवासी प्रवाशांची प्रवाशाचं पॅसेंजर pravasi |
| voice.booking_voice:_YES_EXTRA | होय होयच हां बरं बरोबर चालेल ठीकए ओके नक्की नक्कीच कन्फर्म दाखवा दाखव hoy barobar chalel nakki dakhva |
| voice.confirm_words:_FILLER | ते त्या तुम्ही आत्ता नंतर प्लीज कृपया माहिती सगळं सगळे tumhi aatta nantar ट्रिप सहल प्रवास प्लॅन इटिनररी sahal pravas धन्यवाद थंक्स सुपर dhanyavad |
| voice.confirm_words:_NEGATIVE | नाही नाय नको नकोय नकोच नो चूक चुकीचं थांबवा पुरे रद्द कॅन्सल nahi naahi nako nakoy chuk thambva pure बदला बदलायचं बदल badla badlaycha दुसरं थांबा वेगळं dusra thamba |
| voice.confirm_words:_POSITIVE | होय होयच हां बरं बरोबर चालेल ठीकए ओके नक्की नक्कीच कन्फर्म दाखवा दाखव hoy barobar chalel nakki dakhva करूया टाका बनवा जाऊया karuya banva jauya |
| voice.confirm_words:_POSITIVE_PHRASES | (करून टाका) (सुरू करूया) (जाऊया) (बरं करा) (karun taka) (jauya) |
| voice.draft:NOT_A_CITY_WORDS | माझं मला आत्ता शहर जागा माहित माहीत ठाऊक ते सिटी जातोय सांगतो थोडं राहू नाही बरं majha mala aatta mahit नाही नाय नको नकोय नकोच नो चूक चुकीचं थांबवा पुरे रद्द कॅन्सल nahi naahi nako nakoy chuk thambva pure माहित माहीत ठाऊक mahit |
| voice.tools.lookups:DAY_WORDS | उद्या=1 उद्याचा=1 udya=1 parva=2 |
| trip_purpose:_LABELS_BN | hackathon: हॅकेथॉन; conference: कॉन्फरन्स; wedding: लग्न लग्नाला; workshop: वर्कशॉप; interview: इंटरव्ह्यू; exam: परीक्षा एक्झाम; event: इव्हेंट; work: कामासाठी; office: ऑफिस; meeting: मीटिंग; client: क्लायंट; business: बिझनेस; seminar: सेमिनार |
| trip_purpose:_SKIP_PHRASES_BN | माहित नाही काही नाही राहू द्या नंतर स्किप नको |
| trip_purpose:_TYPE_WORDS_BN | event: हॅकेथॉन इव्हेंट कार्यक्रम कॉन्फरन्स सेमिनार लग्न लग्नाला वर्कशॉप इंटरव्ह्यू परीक्षा एक्झाम; business: काम कामासाठी कामानिमित्त बिझनेस मीटिंग ऑफिस क्लायंट; pilgrimage: देऊळ मंदिर देवदर्शन दर्शन यात्रा पूजा; leisure: फिरायला सुट्टी सहल टूर हॉलिडे |
