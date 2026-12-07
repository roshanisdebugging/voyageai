# Tamil (ta) strings for review

From `backend/voice/lang_packs/ta.py`. **Not reviewed by a native speaker.** Voice: `vijay_ta_narration`.
Please check: is it the way people speak (not bookish), is it short, and do the word lists have the words you
would say? The Roman column is a letter-by-letter reading aid. `{x}` is filled in while the app runs.

## Fixed replies

| key | English meaning | Tamil | Roman (approx.) |
|---|---|---|---|
| booking_flow:ALREADY | Your request {no} is already saved. | உங்க கோரிக்கை {no} ஏற்கனவே சேவ் ஆயிடுச்சு. | ungka korikkai {no} erkanave chev aayituchchu. |
| booking_flow:CANCELLED | Okay. | சரி. | chari. |
| booking_flow:DONE | This is a test for now. Nothing was sent. | இது இப்போதைக்கு சோதனைதான். எதுவும் அனுப்பல. | itu ippotaikku chotanaitaan. etuvum anuppala. |
| booking_flow:ERRORS[services_empty] | Pick at least one: flight, train or hotel. | ஃப்ளைட், ட்ரெயின், ஹோட்டல் — குறைஞ்சது ஒண்ணு தேர்ந்தெடுங்க. | hplait, treyin, hottal — kurainjchatu onnu terntetungka. |
| booking_flow:ERRORS[choice_invalid] | I didn't get that. | புரியல. | puriyala. |
| booking_flow:ERRORS[name_invalid] | A name can only have letters, 2 to 60 of them. | பேர்ல எழுத்துக்கள் மட்டும் இருக்கணும், 2 முதல் 60 வரை. | perla ezhuttukkal mattum irukkanum, 2 mutal 60 varai. |
| booking_flow:ERRORS[name_script] | Please write the name in English or Hindi. | பேரை தமிழ், ஆங்கிலம் அல்லது இந்தியில எழுதுங்க. | perai tamizh, aangkilam allatu intiyila ezhutungka. |
| booking_flow:ERRORS[airline_invalid] | Please say the airline's name in letters only. | ஏர்லைன் பேரை எழுத்துல மட்டும் சொல்லுங்க. | erlain perai ezhuttula mattum chollungka. |
| booking_flow:ERRORS[airline_script] | Please write the airline's name in English or Hindi. | ஏர்லைன் பேரை தமிழ், ஆங்கிலம் அல்லது இந்தியில எழுதுங்க. | erlain perai tamizh, aangkilam allatu intiyila ezhutungka. |
| booking_flow:ERRORS[airline_name_needed] | Which airline? | எந்த ஏர்லைன்? | enta erlain? |
| booking_flow:ERRORS[age_mismatch] | Check and confirm ages that differ from the trip’s adult and child categories. | ட்ரிப்ல இருக்கற பெரியவங்க, குழந்தைங்க வகைக்கு மாறா இருக்கற வயசை சரிபாத்து உறுதி பண்ணுங்க. | tripla irukkara periyavangka, kuzhantaingka vakaikku maaraa irukkara vayachai charipaattu uruti pannungka. |
| booking_flow:ERRORS[age_invalid] | Please give an age as a whole number from 0 to 110. | வயசை 0 முதல் 110 வரை முழு எண்ணா சொல்லுங்க. | vayachai 0 mutal 110 varai muzhu ennaa chollungka. |
| booking_flow:ERRORS[rooms_invalid] | Rooms can be 1 to 9. | ரூம் 1 முதல் 9 வரை இருக்கலாம். | room 1 mutal 9 varai irukkalaam. |
| booking_flow:ERRORS[phone_invalid] | That number doesn't look right. Please give a 10-digit mobile number starting with 6, 7, 8 or 9. | அந்த நம்பர் சரியா இல்ல. 6, 7, 8 அல்லது 9-ல தொடங்கற 10 இலக்க மொபைல் நம்பர் சொல்லுங்க. | anta nampar chariyaa illa. 6, 7, 8 allatu 9-la totangkara 10 ilakka mopail nampar chollungka. |
| booking_flow:ERRORS[decide_not_allowed] | I need this one from you. | இதை நீங்களே சொல்லணும். | itai neengkale chollanum. |
| booking_flow:ERRORS[stale] | This question has changed. | இந்தக் கேள்வி மாறிடுச்சு. | intak kelvi maarituchchu. |
| booking_flow:ERRORS[trip_past] | This trip is already over. | இந்த ட்ரிப் முடிஞ்சிடுச்சு. | inta trip mutinjchituchchu. |
| booking_flow:ERRORS[save_failed] | The request couldn't be saved. Please try again in a little while. | கோரிக்கையை சேவ் பண்ண முடியல. கொஞ்ச நேரம் கழிச்சு திரும்ப முயற்சி பண்ணுங்க. | korikkaiyai chev panna mutiyala. konjcha neram kazhichchu tirumpa muyarchi pannungka. |
| booking_flow:ERRORS[no_travellers] | This trip has no travellers. | இந்த ட்ரிப்ல பயணிகள் யாருமில்ல. | inta tripla payanikal yaarumilla. |
| booking_flow:PROMPTS[services] | Flight, train or hotel? Pick one or more. | ஃப்ளைட், ட்ரெயின், ஹோட்டல் — எது வேணும்? ஒண்ணு அல்லது அதிகமா சொல்லுங்க. | hplait, treyin, hottal — etu venum? onnu allatu atikamaa chollungka. |
| booking_flow:PROMPTS[flight_time] | What time for the flight? Morning, afternoon, evening or night? | ஃப்ளைட் எந்த நேரம்? காலை, மதியம், சாயங்காலம், இரவு? | hplait enta neram? kaalai, matiyam, chaayangkaalam, iravu? |
| booking_flow:PROMPTS[flight_airline] | Any particular airline, or the cheapest? | ஏதாவது குறிப்பிட்ட ஏர்லைன் வேணுமா, இல்ல மலிவானது போதுமா? | etaavatu kurippitta erlain venumaa, illa malivaanatu potumaa? |
| booking_flow:PROMPTS[train_class] | Which train class? Sleeper, 3AC, 2AC or 1AC? | ட்ரெயின்ல எந்த கிளாஸ்? ஸ்லீப்பர், 3AC, 2AC, இல்ல 1AC? | treyinla enta kilaas? sleeppar, 3AC, 2AC, illa 1AC? |
| booking_flow:PROMPTS[train_time] | What time for the train? Morning, afternoon, evening or night? | ட்ரெயின் எந்த நேரம்? காலை, மதியம், சாயங்காலம், இரவு? | treyin enta neram? kaalai, matiyam, chaayangkaalam, iravu? |
| booking_flow:PROMPTS[train_tatkal] | Is Tatkal okay? | தட்கல் ஓகேவா? | tatkal okevaa? |
| booking_flow:PROMPTS[hotel_type] | What kind of hotel? Budget, 3-star or 4-star and above? | எந்த மாதிரி ஹோட்டல்? பட்ஜெட், 3-ஸ்டார், இல்ல 4-ஸ்டார் அதுக்கு மேல? | enta maatiri hottal? patjet, 3-staar, illa 4-staar atukku mela? |
| booking_flow:PROMPTS[hotel_rooms] | How many rooms? 1 to 9. | எத்தனை ரூம்? 1 முதல் 9 வரை. | ettanai room? 1 mutal 9 varai. |
| booking_flow:PROMPTS[name_adult] | Traveller {n}'s name? | {n}-வது பயணியோட பேர் என்ன? | {n}-vatu payaniyota per enna? |
| booking_flow:PROMPTS[name_child] | Child {n}'s name? | {n}-வது குழந்தையோட பேர் என்ன? | {n}-vatu kuzhantaiyota per enna? |
| booking_flow:PROMPTS[travellers_intro] | Now the travellers' names and ages. | இப்போ பயணிகளோட பேரும் வயசும் சொல்லுங்க. | ippo payanikalota perum vayachum chollungka. |
| booking_flow:PROMPTS[age] | How old is {name}? | {name}-க்கு எத்தனை வயசு? | {name}-kku ettanai vayachu? |
| booking_flow:PROMPTS[age_child_check] | {name} is {age}? This is a child's place. Is that right? | {name}-க்கு {age} வயசா? இது குழந்தைக்கான இடம். சரியா? | {name}-kku {age} vayachaa? itu kuzhantaikkaana itam. chariyaa? |
| booking_flow:PROMPTS[age_adult_check] | {name} is {age}? This is an adult's place. Is that right? | {name}-க்கு {age} வயசா? இது பெரியவங்களுக்கான இடம். சரியா? | {name}-kku {age} vayachaa? itu periyavangkalukkaana itam. chariyaa? |
| booking_flow:PROMPTS[phone] | Please give one mobile number, 10 digits. | ஒரு மொபைல் நம்பர் சொல்லுங்க, 10 இலக்கம். | oru mopail nampar chollungka, 10 ilakkam. |
| booking_flow:PROMPTS[phone_ok] | Number: {digits}. Is that right? | நம்பர்: {digits}. சரியா? | nampar: {digits}. chariyaa? |
| booking_flow:PROMPTS[review] | Is that right? | சரியா? | chariyaa? |
| booking_flow:PROMPTS[review_screen] | Please check the details. | விவரங்களை பாருங்க. | vivarangkalai paarungka. |
| booking_flow:PROMPTS[change] | What should I change? Flight, train, hotel, travellers or phone? | எதை மாத்தணும்? ஃப்ளைட், ட்ரெயின், ஹோட்டல், பயணிகள், இல்ல போன்? | etai maattanum? hplait, treyin, hottal, payanikal, illa pon? |
| booking_flow:SAVED | Your request is saved: {no}. This is a test for now; it was not sent to the partner. | உங்க கோரிக்கை சேவ் ஆயிடுச்சு: {no}. இது இப்போதைக்கு சோதனைதான், பார்ட்னருக்கு அனுப்பல. | ungka korikkai chev aayituchchu: {no}. itu ippotaikku chotanaitaan, paartnarukku anuppala. |
| booking_flow:SENDING | Your request is saved: {no}. We are sending it to the partner. | உங்க கோரிக்கை சேவ் ஆயிடுச்சு: {no}. பார்ட்னருக்கு அனுப்பிட்டு இருக்கோம். | ungka korikkai chev aayituchchu: {no}. paartnarukku anuppittu irukkom. |
| booking_flow:SEND_FAILED | Your request is saved ({no}), but sending it to the partner failed. We will try again. | உங்க கோரிக்கை சேவ் ஆயிடுச்சு ({no}), ஆனா பார்ட்னருக்கு அனுப்ப முடியல. திரும்ப முயற்சி பண்றோம். | ungka korikkai chev aayituchchu ({no}), aanaa paartnarukku anuppa mutiyala. tirumpa muyarchi panrom. |
| booking_flow:SENT | Your request is saved: {no}. It has been sent to the partner; they will contact you within {hours} hours. | உங்க கோரிக்கை சேவ் ஆயிடுச்சு: {no}. பார்ட்னருக்கு அனுப்பியாச்சு, {hours} மணி நேரத்துக்குள்ள உங்களை தொடர்பு கொள்வாங்க. | ungka korikkai chev aayituchchu: {no}. paartnarukku anuppiyaachchu, {hours} mani nerattukkulla ungkalai totarpu kolvaangka. |
| booking_flow:_SPOKEN[morning] | morning | காலை | kaalai |
| booking_flow:_SPOKEN[afternoon] | afternoon | மதியம் | matiyam |
| booking_flow:_SPOKEN[evening] | evening | சாயங்காலம் | chaayangkaalam |
| booking_flow:_SPOKEN[night] | night | இரவு | iravu |
| booking_flow:_SPOKEN[any] | any | எது கிடைக்குதோ அது | etu kitaikkuto atu |
| booking_flow:_SPOKEN[SL] | sleeper | ஸ்லீப்பர் | sleeppar |
| booking_flow:_SPOKEN[3A] | 3AC | 3AC | 3AC |
| booking_flow:_SPOKEN[2A] | 2AC | 2AC | 2AC |
| booking_flow:_SPOKEN[1A] | 1AC | 1AC | 1AC |
| booking_flow:_SPOKEN[budget] | budget | பட்ஜெட் | patjet |
| booking_flow:_SPOKEN[3star] | 3-star | 3-ஸ்டார் | 3-staar |
| booking_flow:_SPOKEN[4plus] | 4-star or above | 4-ஸ்டார் அல்லது அதுக்கு மேல | 4-staar allatu atukku mela |
| booking_flow:_SPOKEN[cheapest] | cheapest | மலிவானது | malivaanatu |
| booking_flow:_SPOKEN[tatkal_yes] | Tatkal okay | தட்கல் ஓகே | tatkal oke |
| booking_flow:_SPOKEN[tatkal_no] | no Tatkal | தட்கல் வேண்டாம் | tatkal ventaam |
| booking_flow:_SPOKEN[room] | room | ரூம் | room |
| booking_flow:_SPOKEN[rooms] | rooms | ரூம் | room |
| booking_flow:_SPOKEN[traveller] | traveller | பயணி | payani |
| booking_flow:_SPOKEN[travellers] | travellers | பயணிகள் | payanikal |
| booking_flow:_SPOKEN[consent] | Details go to our booking partner. | விவரங்கள் எங்க புக்கிங் பார்ட்னருக்கு போகும். | vivarangkal engka pukking paartnarukku pokum. |
| tour_guide_service:VOICE_DECLINE | I can only help with your trip. | நான் உங்க ட்ரிப்புக்கு மட்டும்தான் உதவ முடியும். | naan ungka trippukku mattumtaan utava mutiyum. |
| tour_guide_service:VOICE_LANG_RULE | Reply in simple English. | Reply in natural, simple, colloquial spoken Tamil written in Tamil script (not formal or literary Tamil). Keep it short. | Reply in natural, simple, colloquial spoken Tamil written in Tamil script (not formal or literary Tamil). Keep it short. |
| tour_guide_service:VOICE_NOTE | Details may vary. | விவரங்கள் மாறலாம். | vivarangkal maaralaam. |
| tour_guide_service:VOICE_NO_FACTS | I couldn't find reliable info right now. | இப்போ நம்பகமான தகவல் கிடைக்கல. | ippo nampakamaana takaval kitaikkala. |
| voice.agent:ACK_REPLY | Okay. | சரி. | chari. |
| voice.agent:ANSWER_FAILED | I couldn't get an answer right now, please ask again in a moment. | இப்போ பதில் கிடைக்கல, கொஞ்ச நேரம் கழிச்சு திரும்ப கேளுங்க. | ippo patil kitaikkala, konjcha neram kazhichchu tirumpa kelungka. |
| voice.agent:CANCELLED_REPLY | Okay, no trip was created. Nothing was saved. | சரி, ட்ரிப் உருவாக்கல. எதுவும் சேவ் ஆகல. | chari, trip uruvaakkala. etuvum chev aakala. |
| voice.agent:CONFIRMED_REPLY | Creating your trip. | உங்க ட்ரிப்பை உருவாக்கிட்டு இருக்கேன். | ungka trippai uruvaakkittu irukken. |
| voice.agent:DATE_AGAIN | Okay, from which date to which date? | சரி, எந்த தேதியில இருந்து எந்த தேதி வரை? | chari, enta tetiyila iruntu enta teti varai? |
| voice.agent:DAYS_LENGTH | , {n} days | , {n} நாள் | , {n} naal |
| voice.agent:DECLINE_REPLY | I can only help with your trip. | நான் உங்க ட்ரிப்புக்கு மட்டும்தான் உதவ முடியும். | naan ungka trippukku mattumtaan utava mutiyum. |
| voice.agent:DELETE_REPLY | To delete a trip, please tap the delete button yourself, carefully. | ட்ரிப்பை டெலீட் பண்ண, நீங்களே கவனமா டெலீட் பட்டனை அழுத்துங்க. | trippai teleet panna, neengkale kavanamaa teleet pattanai azhuttungka. |
| voice.agent:EDIT_UNSUPPORTED_REPLY | I can't change an existing trip by voice yet. You can edit it on the trip screen with Swap or Optimize Day, add a place from the map with Add to Itinerary, or I can plan a new trip. | இருக்கற ட்ரிப்பை குரல்ல மாத்த இன்னும் முடியாது. ட்ரிப் ஸ்கிரீன்ல ஸ்வாப் அல்லது ஆப்டிமைஸ் டே யூஸ் பண்ணலாம், மேப்ல இருந்து ஒரு இடத்தை இட்டினரில சேர்க்கலாம், இல்லன்னா புது ட்ரிப் பிளான் பண்றேன். | irukkara trippai kuralla maatta innum mutiyaatu. trip skireenla svaap allatu aaptimais te yoos pannalaam, mepla iruntu oru itattai ittinarila cherkkalaam, illannaa putu trip pilaan panren. |
| voice.agent:FALLBACK_BY_LANG | Sorry, I didn't get that. Please say it again. | சாரி, புரியல. திரும்ப சொல்லுங்க. | chaari, puriyala. tirumpa chollungka. |
| voice.agent:NOTHING_CHANGED | Okay, nothing changed. | சரி, எதுவும் மாறல. | chari, etuvum maarala. |
| voice.agent:NOTHING_TO_CONFIRM | There's nothing to confirm right now. | இப்போ உறுதி பண்ண எதுவும் இல்ல. | ippo uruti panna etuvum illa. |
| voice.agent:OK_NO_REPLY | Okay. | சரி. | chari. |
| voice.agent:ORIGIN_SKIPPED | Okay, without a starting city. | சரி, தொடங்கற ஊர் இல்லாம பண்றேன். | chari, totangkara oor illaama panren. |
| voice.agent:PLAN_ACCEPTED | Okay, we'll start from the checked plan. | சரி, செக் பண்ண பிளான்ல இருந்து ஆரம்பிக்கலாம். | chari, chek panna pilaanla iruntu aarampikkalaam. |
| voice.agent:PLAN_DECLINED | Okay. | சரி. | chari. |
| voice.agent:PLAN_OFFER | There's a checked plan for {name}. Shall we start with it? | {name}-க்கு செக் பண்ண பிளான் ஒண்ணு இருக்கு. அதுல இருந்து ஆரம்பிக்கலாமா? | {name}-kku chek panna pilaan onnu irukku. atula iruntu aarampikkalaamaa? |
| voice.agent:READY_REPLY | All details are on the review page. Check them and tap Proceed, or say yes. | எல்லா விவரமும் ரிவ்யூ பக்கத்துல இருக்கு. பாத்துட்டு ப்ரொசீட் அழுத்துங்க, இல்லன்னா ஆமான்னு சொல்லுங்க. | ellaa vivaramum rivyoo pakkattula irukku. paattuttu procheet azhuttungka, illannaa aamaannu chollungka. |
| voice.agent:REPLACED_NOTE | I dropped the previous trip draft. | முந்தைய ட்ரிப் டிராஃப்டை விட்டுட்டேன். | muntaiya trip tiraahptai vittutten. |
| voice.agent:TRY_LATER_REPLY | I can't answer right now, please try again in a little while. | இப்போ பதில் சொல்ல முடியல, கொஞ்ச நேரம் கழிச்சு திரும்ப முயற்சி பண்ணுங்க. | ippo patil cholla mutiyala, konjcha neram kazhichchu tirumpa muyarchi pannungka. |
| voice.agent:UNCLEAR_REPLY | Samajh nahi aaya, phir se boliye. | புரியல, திரும்ப சொல்லுங்க. | puriyala, tirumpa chollungka. |
| voice.booking_voice:AGE_GUESS | Is the age {age}? Is that right? | வயசு {age} ஆ? சரியா? | vayachu {age} aa? chariyaa? |
| voice.booking_voice:AIRLINE_ASK | {name} airline? Is that right? | {name} ஏர்லைனா? சரியா? | {name} erlainaa? chariyaa? |
| voice.booking_voice:DECIDE_OFFER | Shall I take it as 'you decide'? | 'நீங்களே முடிவு பண்ணுங்க'ன்னு எடுத்துக்கவா? | 'neengkale mutivu pannungka'nnu etuttukkavaa? |
| voice.booking_voice:NAME_UNCLEAR | I didn't get the name. Please say it again, or type it on the screen. | பேர் புரியல. திரும்ப சொல்லுங்க, இல்லன்னா ஸ்கிரீன்ல டைப் பண்ணுங்க. | per puriyala. tirumpa chollungka, illannaa skireenla taip pannungka. |
| voice.booking_voice:NO_TRIP | Please open a trip first. | முதல்ல ஒரு ட்ரிப்பை திறங்க. | mutalla oru trippai tirangka. |
| voice.booking_voice:RESUMED | Continuing the booking: | புக்கிங்கை தொடர்றேன்: | pukkingkai totarren: |
| voice.booking_voice:SAY_NAME | Please say the correct name. | சரியான பேரை சொல்லுங்க. | chariyaana perai chollungka. |
| voice.booking_voice:SCREEN_HINT | You can also tap a button on the screen. | ஸ்கிரீன்ல இருக்கற பட்டனையும் அழுத்தலாம். | skireenla irukkara pattanaiyum azhuttalaam. |
| voice.booking_voice:TYPE_HINT | You can also type it on the screen. | ஸ்கிரீன்லயும் டைப் பண்ணலாம். | skireenlayum taip pannalaam. |
| voice.booking_voice:TYPE_ONLY | Please type it on the screen. | ஸ்கிரீன்ல டைப் பண்ணுங்க. | skireenla taip pannungka. |
| voice.booking_voice:UNCLEAR | I didn't get that. | புரியல. | puriyala. |
| voice.draft:AREA_GIVE_UP | I couldn't find {name} either, so we'll go on without an area. | {name}-ம் கிடைக்கல, அதனால ஏரியா இல்லாம பண்றேன். | {name}-m kitaikkala, atanaala eriyaa illaama panren. |
| voice.draft:AREA_RETRY | I couldn't find {name} near {city}. Say the area again, or say skip? | {city} பக்கத்துல {name} கிடைக்கல. ஏரியாவை திரும்ப சொல்லுங்க, இல்லன்னா ஸ்கிப் சொல்லுங்க? | {city} pakkattula {name} kitaikkala. eriyaavai tirumpa chollungka, illannaa skip chollungka? |
| voice.draft:NEAR_AREA | , near {area} | , {area} பக்கத்துல | , {area} pakkattula |
| voice.draft:ORIGIN_CHECK | Starting from {name}? Is that right? | {name}-ல இருந்து தொடங்கறீங்களா? சரியா? | {name}-la iruntu totangkareengkalaa? chariyaa? |
| voice.draft:ORIGIN_GIVE_UP | I couldn't find {name} either, so we'll go on without a starting city. | {name}-ம் கிடைக்கல, அதனால தொடங்கற ஊர் இல்லாம பண்றேன். | {name}-m kitaikkala, atanaala totangkara oor illaama panren. |
| voice.draft:ORIGIN_RETRY | I couldn't find {name}. Say it again, or say skip? | {name} கிடைக்கல. திரும்ப சொல்லுங்க, இல்லன்னா ஸ்கிப் சொல்லுங்க? | {name} kitaikkala. tirumpa chollungka, illannaa skip chollungka? |
| voice.draft:ORIGIN_SAME | Starting from {name} and going to {name}? Is that right? | {name}-ல இருந்து {name}-க்கு போறீங்களா? சரியா? | {name}-la iruntu {name}-kku poreengkalaa? chariyaa? |
| voice.draft:OWN_PURPOSE | for your {text} | உங்க {text}-க்காக | ungka {text}-kkaaka |
| voice.draft:PROBLEMS[place_not_found] | I couldn't find {name} in India. Which place? | {name} இந்தியால கிடைக்கல. எந்த இடம்? | {name} intiyaala kitaikkala. enta itam? |
| voice.draft:PROBLEMS[date_unclear] | I didn't get the date. | தேதி புரியல. | teti puriyala. |
| voice.draft:PROBLEMS[days_range] | A trip can be 1 to 30 days. | ட்ரிப் 1 முதல் 30 நாள் வரை இருக்கலாம். | trip 1 mutal 30 naal varai irukkalaam. |
| voice.draft:PROBLEMS[past_date] | That date has passed. Please say a future date. | அந்த தேதி முடிஞ்சு போச்சு. வர்ற தேதியை சொல்லுங்க. | anta teti mutinjchu pochchu. varra tetiyai chollungka. |
| voice.draft:PROBLEMS[too_far_ahead] | Trips can start at most a year ahead. | ட்ரிப் அதிகபட்சம் ஒரு வருஷம் முன்னாடிதான் தொடங்கலாம். | trip atikapatcham oru varusham munnaatitaan totangkalaam. |
| voice.draft:PROBLEMS[end_before_start] | The end date is before the start date. | முடிவு தேதி தொடக்க தேதிக்கு முன்னாடி இருக்கு. | mutivu teti totakka tetikku munnaati irukku. |
| voice.draft:PROBLEMS[too_long] | A trip can be at most 30 days. | ட்ரிப் அதிகபட்சம் 30 நாள்தான். | trip atikapatcham 30 naaltaan. |
| voice.draft:PROBLEMS[start_first] | Please tell me the start date first. | முதல்ல தொடக்க தேதியை சொல்லுங்க. | mutalla totakka tetiyai chollungka. |
| voice.draft:PROBLEMS[adults_min] | At least one adult must travel. | குறைஞ்சது ஒரு பெரியவர் வரணும். | kurainjchatu oru periyavar varanum. |
| voice.draft:PROBLEMS[children_unclear] | I didn't get the number of children. | குழந்தைங்க எண்ணிக்கை புரியல. | kuzhantaingka ennikkai puriyala. |
| voice.draft:PROBLEMS[too_many] | A trip can have at most {n} travelers. | ஒரு ட்ரிப்புல அதிகபட்சம் {n} பயணிகள்தான். | oru trippula atikapatcham {n} payanikaltaan. |
| voice.draft:PROBLEMS[budget_unclear] | I didn't get the budget. | பட்ஜெட் புரியல. | patjet puriyala. |
| voice.draft:PROBLEMS[budget_min] | The budget must be at least ₹{n:,}. | பட்ஜெட் குறைஞ்சது ₹{n:,} இருக்கணும். | patjet kurainjchatu ₹{n:,} irukkanum. |
| voice.draft:PURPOSE_WORDS[leisure] | for a holiday | சுற்றுலாவுக்காக | churrulaavukkaaka |
| voice.draft:PURPOSE_WORDS[business] | for work | வேலைக்காக | velaikkaaka |
| voice.draft:PURPOSE_WORDS[event] | for an event | ஒரு நிகழ்ச்சிக்காக | oru nikazhchchikkaaka |
| voice.draft:PURPOSE_WORDS[pilgrimage] | for a pilgrimage | யாத்திரைக்காக | yaattiraikkaaka |
| voice.draft:PURPOSE_WORDS[other] | for the reason you gave | நீங்க சொன்ன காரணத்துக்காக | neengka chonna kaaranattukkaaka |
| voice.draft:QUESTIONS[destination] | Where do you want to go? | எங்க போகணும்? | engka pokanum? |
| voice.draft:QUESTIONS[start_date] | From which date to which date? | எந்த தேதியில இருந்து எந்த தேதி வரை? | enta tetiyila iruntu enta teti varai? |
| voice.draft:QUESTIONS[end_date] | Until which date? | எந்த தேதி வரை? | enta teti varai? |
| voice.draft:QUESTIONS[adults] | How many adults are going? | எத்தனை பெரியவங்க போறீங்க? | ettanai periyavangka poreengka? |
| voice.draft:QUESTIONS[children] | Any children coming along? | குழந்தைங்க யாராவது வராங்களா? | kuzhantaingka yaaraavatu varaangkalaa? |
| voice.draft:QUESTIONS[budget_inr] | What's the total budget? | மொத்த பட்ஜெட் எவ்வளவு? | motta patjet evvalavu? |
| voice.draft:QUESTIONS[origin_city] | Where are you starting from? | எந்த ஊர்ல இருந்து தொடங்கறீங்க? | enta oorla iruntu totangkareengka? |
| voice.draft:QUESTIONS[purpose] | What's the trip for? A holiday, work or business, an event like a hackathon, a pilgrimage, or something else? | ட்ரிப் எதுக்கு? சுற்றுலா, வேலை, ஹேக்கத்தான் மாதிரி நிகழ்ச்சி, யாத்திரை, இல்லன்னா வேற ஏதாவதா? | trip etukku? churrulaa, velai, hekkattaan maatiri nikazhchchi, yaattirai, illannaa vera etaavataa? |
| voice.draft:QUESTIONS[base_area] | Which area will you mostly be in? For example Electronic City. | நீங்க பெரும்பாலும் எந்த ஏரியால இருப்பீங்க? உதாரணமா எலக்ட்ரானிக் சிட்டி. | neengka perumpaalum enta eriyaala iruppeengka? utaaranamaa elaktraanik chitti. |
| voice.draft:READBACK | {start} to {end}, {nights}{why}. Is that right? | {start} முதல் {end} வரை, {nights}{why}. சரியா? | {start} mutal {end} varai, {nights}{why}. chariyaa? |
| voice.draft:READBACK_FROM | {frm} to {to}, {start} to {end}, {nights}, {who}{why}. Is that right? | {frm}-ல இருந்து {to}-க்கு, {start} முதல் {end} வரை, {nights}, {who}{why}. சரியா? | {frm}-la iruntu {to}-kku, {start} mutal {end} varai, {nights}, {who}{why}. chariyaa? |
| voice.draft:SUMMARY | {dest}{origin}, {start} to {end}, {who}, budget ₹{budget:,}. Confirm saves what's on the review page. A trip can't be undone by voice. | {dest}{origin}, {start} முதல் {end} வரை, {who}, பட்ஜெட் ₹{budget:,}. கன்பார்ம் பண்ணா ரிவ்யூ பக்கத்துல இருக்கற விவரம் சேவ் ஆகும். குரல்ல ட்ரிப்பை திரும்ப எடுக்க முடியாது. | {dest}{origin}, {start} mutal {end} varai, {who}, patjet ₹{budget:,}. kanpaarm pannaa rivyoo pakkattula irukkara vivaram chev aakum. kuralla trippai tirumpa etukka mutiyaatu. |
| voice.languages:AND_WORD |  and  |  அப்புறம்  |  appuram  |
| voice.languages:OR_WORD |  or  |  இல்லன்னா  |  illannaa  |
| voice.languages:_RULE_OVERRIDE |  | - Always reply in colloquial spoken Tamil (Tamil script, not formal or literary Tamil), whatever language the user speaks. Keep it short. | - Always reply in colloquial spoken Tamil (Tamil script, not formal or literary Tamil), whatever language the user speaks. Keep it short. |
| voice.pages:CONFIRM[home] | Opened home. | ஹோம் திறந்துட்டேன். | hom tirantutten. |
| voice.pages:CONFIRM[my_trips] | Opened your trips. | உங்க ட்ரிப்களை திறந்துட்டேன். | ungka tripkalai tirantutten. |
| voice.pages:CONFIRM[trip] | Opened your trip. | உங்க ட்ரிப்பை திறந்துட்டேன். | ungka trippai tirantutten. |
| voice.pages:CONFIRM[itinerary] | Opened your itinerary. | உங்க இட்டினரியை திறந்துட்டேன். | ungka ittinariyai tirantutten. |
| voice.pages:CONFIRM[itinerary_day] | Opened day {n}. | நாள் {n}-ஐ திறந்துட்டேன். | naal {n}-ai tirantutten. |
| voice.pages:CONFIRM[map] | Opened the map. | மேப்பை திறந்துட்டேன். | meppai tirantutten. |
| voice.pages:CONFIRM[food] | Opened food places. | சாப்பாடு இடங்களை திறந்துட்டேன். | chaappaatu itangkalai tirantutten. |
| voice.pages:CONFIRM[rides] | Opened rides. | ரைட்ஸை திறந்துட்டேன். | raitsai tirantutten. |
| voice.pages:CONFIRM[expenses] | Opened your expenses. | உங்க செலவுகளை திறந்துட்டேன். | ungka chelavukalai tirantutten. |
| voice.pages:CONFIRM[explore] | Opened explore. | எக்ஸ்ப்ளோரை திறந்துட்டேன். | eksplorai tirantutten. |
| voice.pages:CONFIRM[guide] | Opened the tour guide. | டூர் கைடை திறந்துட்டேன். | toor kaitai tirantutten. |
| voice.pages:CONFIRM[saved_places] | Opened your saved places. | நீங்க சேவ் பண்ண இடங்களை திறந்துட்டேன். | neengka chev panna itangkalai tirantutten. |
| voice.pages:CONFIRM[more] | Opened more options. | மேலும் ஆப்ஷன்களை திறந்துட்டேன். | melum aapshankalai tirantutten. |
| voice.pages:CONFIRM[plan_trip] | Opened a new trip. | புது ட்ரிப்பை திறந்துட்டேன். | putu trippai tirantutten. |
| voice.pages:NO_TRIP_REPLY | No trip is open, opening your trips. | எந்த ட்ரிப்பும் திறந்து இல்ல, உங்க ட்ரிப்களை திறக்கறேன். | enta trippum tirantu illa, ungka tripkalai tirakkaren. |
| voice.pages:WHICH_PAGE_REPLY | Which page should I open? | எந்த பக்கத்தை திறக்கணும்? | enta pakkattai tirakkanum? |
| voice.pipeline:EMPTY_BY_LANG | I didn't hear anything. Please say it again. | எதுவும் கேக்கல. திரும்ப சொல்லுங்க. | etuvum kekkala. tirumpa chollungka. |
| voice.tools.actions:AND_WORD |  and  |  அப்புறம்  |  appuram  |
| voice.tools.actions:ASK_WHICH | Which one: {names}? | எது: {names}? | etu: {names}? |
| voice.tools.actions:CATEGORY_WORD[food] | food | சாப்பாடு | chaappaatu |
| voice.tools.actions:CATEGORY_WORD[transport] | transport | பயணம் | payanam |
| voice.tools.actions:CATEGORY_WORD[stay] | stay | தங்கறது | tangkaratu |
| voice.tools.actions:CATEGORY_WORD[shopping] | shopping | ஷாப்பிங் | shaapping |
| voice.tools.actions:CATEGORY_WORD[tickets] | tickets | டிக்கெட் | tikket |
| voice.tools.actions:CATEGORY_WORD[other] | other | மத்தது | mattatu |
| voice.tools.actions:DAY_TAG | {title} (day {n}) | {title} (நாள் {n}) | {title} (naal {n}) |
| voice.tools.actions:OR_WORD |  or  |  இல்லன்னா  |  illannaa  |
| voice.tools.actions:T[no_trip] | Which trip? | எந்த ட்ரிப்ல? | enta tripla? |
| voice.tools.actions:T[trip_changed] | A different trip is open now, so nothing changed. Please say it again. | இப்போ வேற ட்ரிப் திறந்திருக்கு, அதனால எதுவும் மாறல. திரும்ப சொல்லுங்க. | ippo vera trip tirantirukku, atanaala etuvum maarala. tirumpa chollungka. |
| voice.tools.actions:T[no_itinerary] | This trip's itinerary isn't ready yet. | இந்த ட்ரிப்போட இட்டினரி இன்னும் தயாராகல. | inta trippota ittinari innum tayaaraakala. |
| voice.tools.actions:T[which_activity] | Which activity? I couldn't find that name in the itinerary. | எந்த ஆக்டிவிட்டி? இட்டினரில அந்த பேர் கிடைக்கல. | enta aaktivitti? ittinarila anta per kitaikkala. |
| voice.tools.actions:T[no_activity_named] | Which activity? | எந்த ஆக்டிவிட்டி? | enta aaktivitti? |
| voice.tools.actions:T[no_place] | Which place? Search for it or open it first, then say save. | எந்த இடம்? முதல்ல தேடுங்க இல்லன்னா திறங்க, அப்புறம் சேவ்னு சொல்லுங்க. | enta itam? mutalla tetungka illannaa tirangka, appuram chevnu chollungka. |
| voice.tools.actions:T[not_saved] | That place isn't saved. | அந்த இடம் சேவ் ஆகல. | anta itam chev aakala. |
| voice.tools.actions:T[bad_amount] | How much was it, in rupees? | எவ்வளவு ஆச்சு, ரூபாயில? | evvalavu aachchu, roopaayila? |
| voice.tools.actions:T[regen_ask] | Rebuild the whole itinerary? It will take a little time. | முழு இட்டினரியையும் திரும்ப உருவாக்கவா? கொஞ்ச நேரம் ஆகும். | muzhu ittinariyaiyum tirumpa uruvaakkavaa? konjcha neram aakum. |
| voice.tools.actions:T[regen_busy] | The itinerary is already being rebuilt, please wait. | இட்டினரி ஏற்கனவே உருவாக்கிட்டு இருக்கு, கொஞ்சம் பொறுங்க. | ittinari erkanave uruvaakkittu irukku, konjcham porungka. |
| voice.tools.actions:T[regen_done] | Rebuilding the itinerary. I'll tell you when it's ready. | இட்டினரியை திரும்ப உருவாக்கிட்டு இருக்கேன். தயாரானதும் சொல்றேன். | ittinariyai tirumpa uruvaakkittu irukken. tayaaraanatum cholren. |
| voice.tools.actions:T[rate_limited] | Too many requests right now, please try again in a bit. | இப்போ நிறைய கோரிக்கை வருது, கொஞ்ச நேரம் கழிச்சு முயற்சி பண்ணுங்க. | ippo niraiya korikkai varutu, konjcha neram kazhichchu muyarchi pannungka. |
| voice.tools.actions:T[failed] | That didn't work, please try again. | அது நடக்கல, திரும்ப முயற்சி பண்ணுங்க. | atu natakkala, tirumpa muyarchi pannungka. |
| voice.tools.actions:T[gone] | That trip isn't available any more; nothing changed. | அந்த ட்ரிப் இப்போ இல்ல; எதுவும் மாறல. | anta trip ippo illa; etuvum maarala. |
| voice.tools.lookups:AND_WORD |  and  |  அப்புறம்  |  appuram  |
| voice.tools.lookups:DAY_ON | On {day} {mon} | {day} {mon}-ல | {day} {mon}-la |
| voice.tools.lookups:MAPS_UNAVAILABLE | Map search isn't available right now. | மேப் தேடல் இப்போ இல்ல. | mep tetal ippo illa. |
| voice.tools.lookups:MODE_WORDS[drive] | by car | காருல | kaarula |
| voice.tools.lookups:MODE_WORDS[two_wheeler] | by bike | பைக்குல | paikkula |
| voice.tools.lookups:MODE_WORDS[walk] | on foot | நடந்து | natantu |
| voice.tools.lookups:NEARBY_FOUND | {Plural} {where}: {names}. Showing them on the map. | {where} இந்த {Plural} கிடைச்சுது: {names}. மேப்ல காட்டறேன். | {where} inta {Plural} kitaichchutu: {names}. mepla kaattaren. |
| voice.tools.lookups:NEARBY_NONE | I couldn't find {plural} {where}. | {where} {plural} எதுவும் கிடைக்கல. | {where} {plural} etuvum kitaikkala. |
| voice.tools.lookups:NO_LOCATION | I couldn't get your location. Please turn location on. | உங்க லொகேஷன் கிடைக்கல. லொகேஷனை ஆன் பண்ணுங்க. | ungka lokeshan kitaikkala. lokeshanai aan pannungka. |
| voice.tools.lookups:NO_SUCH_TRIP | I couldn't find a trip like that. | அந்த மாதிரி ட்ரிப் கிடைக்கல. | anta maatiri trip kitaikkala. |
| voice.tools.lookups:OR_WORD |  or  |  இல்லன்னா  |  illannaa  |
| voice.tools.lookups:RAIN_CHANCE | {p}% chance of rain | மழை வர {p}% வாய்ப்பு | mazhai vara {p}% vaayppu |
| voice.tools.lookups:ROUTE_NONE_STRAIGHT | {unavailable} In a straight line it's {straight}. | {unavailable} நேர் தூரம் {straight}. | {unavailable} ner tooram {straight}. |
| voice.tools.lookups:ROUTE_UNAVAILABLE | Routes aren't available right now. | ரூட் இப்போ கிடைக்கல. | root ippo kitaikkala. |
| voice.tools.lookups:TEMP_HIGH | high {t}°C | அதிகபட்சம் {t}°C | atikapatcham {t}°C |
| voice.tools.lookups:TRAVEL_REPLY | {name} is {dist} from your location, {dur} {words}. | {name} உங்க லொகேஷன்ல இருந்து {dist}, {words} {dur} ஆகும். | {name} ungka lokeshanla iruntu {dist}, {words} {dur} aakum. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_yes] | Yes, rain is likely. | ஆமா, மழை வரலாம். | aamaa, mazhai varalaam. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_maybe] | Maybe, it could rain. | ஒருவேளை மழை வரலாம். | oruvelai mazhai varalaam. |
| voice.tools.lookups:WEATHER_JUDGEMENT[rain_no] | No, rain is unlikely. | இல்ல, மழை வர வாய்ப்பு கம்மி. | illa, mazhai vara vaayppu kammi. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_fine] | Yes, the weather looks fine. | ஆமா, வானிலை நல்லா இருக்கு. | aamaa, vaanilai nallaa irukku. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_rain] | There's a high chance of rain. | மழை வர வாய்ப்பு அதிகம். | mazhai vara vaayppu atikam. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_hot] | It will be very hot. | ரொம்ப வெயிலா இருக்கும். | rompa veyilaa irukkum. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_cold] | It will be quite cold. | நல்லா குளிரா இருக்கும். | nallaa kuliraa irukkum. |
| voice.tools.lookups:WEATHER_JUDGEMENT[go_okay] | The weather is okay. | வானிலை பரவாயில்ல. | vaanilai paravaayilla. |
| voice.tools.lookups:WEATHER_REPLY | {when} in {name}: {parts}. | {when} {name}-ல {parts}. | {when} {name}-la {parts}. |
| voice.tools.lookups:WHERE_HERE | around you | உங்க பக்கத்துல | ungka pakkattula |
| voice.tools.lookups:WHERE_NEAR | near {spoken} | {spoken} பக்கத்துல | {spoken} pakkattula |
| voice.tools.lookups:WHICH_MONTH | the {mo} one | {mo} மாசத்தது | {mo} maachattatu |
| voice.tools.smart:ONE_STOP | one stop | ஒரு இடம் | oru itam |
| voice.tools.smart:TEXT[no_trip] | Open a trip first. | முதல்ல ஒரு ட்ரிப்பை திறங்க. | mutalla oru trippai tirangka. |
| voice.tools.smart:TEXT[no_itinerary] | Your itinerary isn't ready yet. | உங்க இட்டினரி இன்னும் தயாராகல. | ungka ittinari innum tayaaraakala. |
| voice.tools.smart:TEXT[not_found] | I couldn't find that trip. | அந்த ட்ரிப் கிடைக்கல. | anta trip kitaikkala. |
| voice.tools.smart:TEXT[need_day] | Which day? Say the day number, or today or tomorrow. | எந்த நாள்? நாள் எண்ணை சொல்லுங்க, இல்லன்னா இன்னைக்கு, நாளைக்குன்னு சொல்லுங்க. | enta naal? naal ennai chollungka, illannaa innaikku, naalaikkunnu chollungka. |
| voice.tools.smart:TEXT[outside_trip] | The trip runs from {start} to {end}. Which day? | ட்ரிப் {start} முதல் {end} வரை. எந்த நாள்? | trip {start} mutal {end} varai. enta naal? |
| voice.tools.smart:TEXT[past_day] | That day has already passed. | அந்த நாள் முடிஞ்சு போச்சு. | anta naal mutinjchu pochchu. |
| voice.tools.smart:TEXT[too_far] | There's no forecast that far ahead yet. | அவ்ளோ தூரத்துக்கு இன்னும் வானிலை கணிப்பு இல்ல. | avlo toorattukku innum vaanilai kanippu illa. |
| voice.tools.smart:TEXT[forecast_unavailable] | I couldn't get the weather right now. | இப்போ வானிலை கிடைக்கல. | ippo vaanilai kitaikkala. |
| voice.tools.smart:TEXT[no_bad_weather_day] | {when}, the weather looks fine, so there's no need to change the plan. | {when} வானிலை நல்லா இருக்கு, பிளானை மாத்த தேவையில்ல. | {when} vaanilai nallaa irukku, pilaanai maatta tevaiyilla. |
| voice.tools.smart:TEXT[no_bad_weather_trip] | The weather looks fine for your trip, so there's no need to change the plan. | உங்க ட்ரிப்புக்கு வானிலை நல்லா இருக்கு, பிளானை மாத்த தேவையில்ல. | ungka trippukku vaanilai nallaa irukku, pilaanai maatta tevaiyilla. |
| voice.tools.smart:TEXT[no_indoor_needed] | The weather is bad, but none of your plans need changing. | வானிலை மோசம், ஆனா உங்க பிளான்ல எதையும் மாத்த தேவையில்ல. | vaanilai mocham, aanaa ungka pilaanla etaiyum maatta tevaiyilla. |
| voice.tools.smart:TEXT[rate_limited] | Please try again in a little while. | கொஞ்ச நேரம் கழிச்சு முயற்சி பண்ணுங்க. | konjcha neram kazhichchu muyarchi pannungka. |
| voice.tools.smart:TEXT[failed] | I couldn't change the plan right now, please try again in a bit. | இப்போ பிளானை மாத்த முடியல, கொஞ்ச நேரம் கழிச்சு முயற்சி பண்ணுங்க. | ippo pilaanai maatta mutiyala, konjcha neram kazhichchu muyarchi pannungka. |
| voice.tools.smart:TEXT[need_budget] | First tell me your budget. How much is it? | முதல்ல பட்ஜெட் சொல்லுங்க. எவ்வளவு? | mutalla patjet chollungka. evvalavu? |
| voice.tools.smart:TEXT[budget_low] | The budget must be at least {min} rupees. How much is it? | பட்ஜெட் குறைஞ்சது {min} ரூபாய் இருக்கணும். எவ்வளவு? | patjet kurainjchatu {min} roopaay irukkanum. evvalavu? |
| voice.tools.smart:TEXT[budget_high] | The budget can be at most {max} rupees. How much is it? | பட்ஜெட் அதிகபட்சம் {max} ரூபாய்தான். எவ்வளவு? | patjet atikapatcham {max} roopaaytaan. evvalavu? |
| voice.tools.smart:TEXT[within_budget] | Your plan is already within budget. | உங்க பிளான் ஏற்கனவே பட்ஜெட்டுக்குள்ள இருக்கு. | ungka pilaan erkanave patjettukkulla irukku. |
| voice.tools.smart:TEXT[no_savings] | I couldn't find cheaper options. | மலிவான ஆப்ஷன் கிடைக்கல. | malivaana aapshan kitaikkala. |
| voice.tools.smart:TEXT[no_activities] | There are no activities on that day. | அந்த நாள்ல எந்த ஆக்டிவிட்டியும் இல்ல. | anta naalla enta aaktivittiyum illa. |
| voice.tools.smart:TEXT[stale] | The plan had already changed, so nothing was changed. | பிளான் ஏற்கனவே மாறிடுச்சு, அதனால எதுவும் மாத்தல. | pilaan erkanave maarituchchu, atanaala etuvum maattala. |
| voice.tools.smart:TEXT[weather_q] | {when} the forecast is {cond}. Shall I {what}? | {when} {cond}ன்னு கணிப்பு இருக்கு. {what}? | {when} {cond}nnu kanippu irukku. {what}? |
| voice.tools.smart:TEXT[budget_q] | To save {saving}, shall I {what}? | {saving} மிச்சப்படுத்த {what}? | {saving} michchappatutta {what}? |
| voice.tools.smart:TEXT[day_q_MINIMIZE_TRAVEL_TIME] | Shall I reorder day {n} to cut travel time? | பயண நேரத்தை குறைக்க நாள் {n}-ஐ மாத்தி அமைக்கவா? | payana nerattai kuraikka naal {n}-ai maatti amaikkavaa? |
| voice.tools.smart:TEXT[day_q_RELAXED] | Shall I make day {n} more relaxed? | நாள் {n}-ஐ நிதானமா ஆக்கவா? | naal {n}-ai nitaanamaa aakkavaa? |
| voice.tools.smart:TEXT[day_q_MORE_SIGHTS] | Shall I reorder day {n} to fit in more sights? | அதிக இடங்கள் பாக்க நாள் {n}-ஐ மாத்தி அமைக்கவா? | atika itangkal paakka naal {n}-ai maatti amaikkavaa? |
| voice.tools.smart:TEXT[applied] | Done. {what} | முடிஞ்சுது. {what} | mutinjchutu. {what} |
| voice.tools.smart:TEXT[day_applied] | Day {n} is now: {titles}. | நாள் {n} இப்போ இப்படி: {titles}. | naal {n} ippo ippati: {titles}. |
| voice.tools.smart:TEXT[cancelled] | Okay, nothing was changed. | சரி, எதுவும் மாத்தல. | chari, etuvum maattala. |
| voice.tools.smart:TEXT[budget_ask_amount] | What should the budget be? | பட்ஜெட் எவ்வளவு வைக்கணும்? | patjet evvalavu vaikkanum? |
| voice.tools.smart:TEXT[budget_same] | The budget is already {amount}. | பட்ஜெட் ஏற்கனவே {amount} தான். | patjet erkanave {amount} taan. |
| voice.tools.smart:TEXT[budget_change_q] | Change the trip budget from {old} to {new}? | ட்ரிப் பட்ஜெட்டை {old}-ல இருந்து {new}-க்கு மாத்தவா? | trip patjettai {old}-la iruntu {new}-kku maattavaa? |
| voice.tools.smart:TEXT[budget_set_q] | Set the trip budget to {new}? | ட்ரிப் பட்ஜெட்டை {new}-ஆ வைக்கவா? | trip patjettai {new}-aa vaikkavaa? |
| voice.tools.smart:TEXT[budget_set_done] | Done. The budget is now {new}. | முடிஞ்சுது. இப்போ பட்ஜெட் {new}. | mutinjchutu. ippo patjet {new}. |

## Inline replies

| key | English meaning | Tamil | Roman (approx.) |
|---|---|---|---|
| actions.add_expense.1 | Add ₹{amount} for {title} under {word} to your {trip_label(ctx)} trip? | {trip_label} ட்ரிப்ல {word} கணக்குல {title}-க்கு ₹{amount:,} சேர்க்கவா? | {trip_label} tripla {word} kanakkula {title}-kku ₹{amount:,} cherkkavaa? |
| actions.add_expense.2 | Add ₹{amount} for {title} under {word}? | {word} கணக்குல {title}-க்கு ₹{amount:,} சேர்க்கவா? | {word} kanakkula {title}-kku ₹{amount:,} cherkkavaa? |
| actions.mark_activity_done.1 | In your {trip_label(ctx)} trip,  | {trip_label} ட்ரிப்ல  | {trip_label} tripla  |
| actions.mark_activity_done.2 | {where}marked {act.title} as done. | {where}{act_title} முடிஞ்சதுன்னு குறிச்சிட்டேன். | {where}{act_title} mutinjchatunnu kurichchitten. |
| actions.mark_activity_done.3 | {where}{act.title} is no longer marked done. | {where}{act_title} முடிஞ்சது குறியை எடுத்துட்டேன். | {where}{act_title} mutinjchatu kuriyai etuttutten. |
| actions.regenerate_itinerary.1 | Rebuild your {trip_label(ctx)} trip's whole itinerary? It will take a little time. | {trip_label} ட்ரிப்போட முழு இட்டினரியையும் திரும்ப உருவாக்கவா? கொஞ்ச நேரம் ஆகும். | {trip_label} trippota muzhu ittinariyaiyum tirumpa uruvaakkavaa? konjcha neram aakum. |
| actions.run_add_expense.1 | Added ₹{amount} under {word}. | {word} கணக்குல ₹{amount:,} சேர்த்துட்டேன். | {word} kanakkula ₹{amount:,} cherttutten. |
| actions.save_place.1 | {name} is already saved. | {name} ஏற்கனவே சேவ் ஆகியிருக்கு. | {name} erkanave chev aakiyirukku. |
| actions.save_place.2 | Saved {name}. | {name}-ஐ சேவ் பண்ணிட்டேன். | {name}-ai chev pannitten. |
| actions.swap_activity.1 | Here are options instead of {act.title}. Pick one. | {act_title}-க்கு பதிலா சில ஆப்ஷன்களை காட்டறேன். பிடிச்சதை தேர்ந்தெடுங்க. | {act_title}-kku patilaa chila aapshankalai kaattaren. pitichchatai terntetungka. |
| actions.unsave_place.1 | Which one: {names}? | எது: {names}? | etu: {names}? |
| actions.unsave_place.2 | Removed {name} from saved places. | {name}-ஐ சேவ் லிஸ்ட்ல இருந்து எடுத்துட்டேன். | {name}-ai chev listla iruntu etuttutten. |
| agent.run_agent.1 | Showing {name} on the map. | {name}-ஐ மேப்ல காட்டிட்டேன். | {name}-ai mepla kaattitten. |
| booking_flow.person_label.1 | Child {n} | குழந்தை {n} | kuzhantai {n} |
| booking_flow.person_label.2 | Traveller {n} | பயணி {n} | payani {n} |
| booking_flow.spoken_review.1 | Cheapest flight | மலிவான ஃப்ளைட் | malivaana hplait |
| draft.question_for.1 | From which date? | எந்த தேதியில இருந்து போகணும்? | enta tetiyila iruntu pokanum? |
| lookups.choice_reply.1 | Did you mean {joined}? | {joined}-ன்னு சொல்றீங்களா? | {joined}-nnu cholreengkalaa? |
| lookups.days.1 | {n} days | {n} நாள் | {n} naal |
| lookups.get_travel_time.1 | Distance to which place? | எந்த இடத்துக்கு தூரம்? | enta itattukku tooram? |
| lookups.get_travel_time.2 | I couldn't find that place. | அந்த இடம் கிடைக்கல. | anta itam kitaikkala. |
| lookups.get_travel_time.3 | You're at {name}. | நீங்க {name}-லயே இருக்கீங்க. | neengka {name}-laye irukkeengka. |
| lookups.get_travel_time.4 | You're far from {name}: {km} km in a straight line. | நீங்க {name}-ல இருந்து தூரமா இருக்கீங்க, நேர் தூரம் {km} கி.மீ. | neengka {name}-la iruntu tooramaa irukkeengka, ner tooram {km} ki.mee. |
| lookups.get_travel_time.5 | I couldn't find a route there. In a straight line it's {straight}. | அங்க போக ரூட் கிடைக்கல. நேர் தூரம் {straight}. | angka poka root kitaikkala. ner tooram {straight}. |
| lookups.get_weather.1 | For which day? | எந்த நாளுக்கு வானிலை? | enta naalukku vaanilai? |
| lookups.get_weather.2 | There's no forecast that far ahead yet. | அவ்ளோ தூரத்துக்கு இன்னும் வானிலை கணிப்பு இல்ல. | avlo toorattukku innum vaanilai kanippu illa. |
| lookups.get_weather.3 | I couldn't find that place. | அந்த இடம் கிடைக்கல. | anta itam kitaikkala. |
| lookups.get_weather.4 | Weather for which place? | எந்த இடத்து வானிலை சொல்லணும்? | enta itattu vaanilai chollanum? |
| lookups.get_weather.5 | I couldn't get the weather right now. | இப்போ வானிலை கிடைக்கல. | ippo vaanilai kitaikkala. |
| lookups.get_weather.6 | I couldn't get the weather right now. | இப்போ வானிலை கிடைக்கல. | ippo vaanilai kitaikkala. |
| lookups.list_my_trips.1 | You have no past trips. | உங்களுக்கு பழைய ட்ரிப் எதுவும் இல்ல. | ungkalukku pazhaiya trip etuvum illa. |
| lookups.list_my_trips.2 | You don't have any trips yet. Want to plan one? | இப்போ உங்களுக்கு ட்ரிப் எதுவும் இல்ல. புது ட்ரிப் பிளான் பண்ணவா? | ippo ungkalukku trip etuvum illa. putu trip pilaan pannavaa? |
| lookups.open_trip.1 | You don't have any trips yet. | இப்போ உங்களுக்கு ட்ரிப் எதுவும் இல்ல. | ippo ungkalukku trip etuvum illa. |
| lookups.open_trip.2 | Opened your {_short_name(t)} trip. | {short_name} ட்ரிப்பை திறந்துட்டேன். | {short_name} trippai tirantutten. |
| lookups.rough_distance.1 | about {m} metres | கிட்டத்தட்ட {m} மீட்டர் | kittattatta {m} meettar |
| lookups.rough_distance.2 | about {txt} km | கிட்டத்தட்ட {txt} கிலோமீட்டர் | kittattatta {txt} kilomeettar |
| lookups.search_nearby.1 | What should I look for? A restaurant, cafe or hotel? | என்ன தேடணும்? ரெஸ்டாரண்ட், கஃபே, இல்லன்னா ஹோட்டல்? | enna tetanum? restaarant, kahpe, illannaa hottal? |
| lookups.search_nearby.2 | Near which place should I look? | எந்த இடத்துக்கு பக்கத்துல தேடணும்? | enta itattukku pakkattula tetanum? |
| lookups.search_place.1 | Which place? | எந்த இடம்? | enta itam? |
| lookups.search_place.2 | I couldn't find that place. | அந்த இடம் கிடைக்கல. | anta itam kitaikkala. |
| lookups.search_place.3 | Showing {label} on the map. | {label}-ஐ மேப்ல காட்டிட்டேன். | {label}-ai mepla kaattitten. |
| lookups.search_place.4 | {name} is in {where}. Shall I show it on the map? | {name} {where}-ல இருக்கு. மேப்ல காட்டவா? | {name} {where}-la irukku. mepla kaattavaa? |
| lookups.search_place.5 | I found {name}. Shall I show it on the map? | {name} கிடைச்சுது. மேப்ல காட்டவா? | {name} kitaichchutu. mepla kaattavaa? |
| lookups.when.1 | from {day} | {day}-ல இருந்து | {day}-la iruntu |

## Day words and months

| key | English meaning | Tamil | Roman (approx.) |
|---|---|---|---|
| day 0 | today | இன்னைக்கு | innaikku |
| day 1 | tomorrow | நாளைக்கு | naalaikku |
| day 2 | day after tomorrow | நாளன்னைக்கு | naalannaikku |
| month 1 | 1 | ஜனவரி | janavari |
| month 2 | 2 | பிப்ரவரி | pipravari |
| month 3 | 3 | மார்ச் | maarch |
| month 4 | 4 | ஏப்ரல் | epral |
| month 5 | 5 | மே | me |
| month 6 | 6 | ஜூன் | joon |
| month 7 | 7 | ஜூலை | joolai |
| month 8 | 8 | ஆகஸ்ட் | aakast |
| month 9 | 9 | செப்டம்பர் | cheptampar |
| month 10 | 10 | அக்டோபர் | aktopar |
| month 11 | 11 | நவம்பர் | navampar |
| month 12 | 12 | டிசம்பர் | tichampar |

## Pre-made audio lines (make_acks.py)

| key | English meaning | Tamil | Roman (approx.) |
|---|---|---|---|
| ack | One second. (after a slow turn) | ஒரு நிமிஷம். | oru nimisham. |
| stt_failed | Sorry, I didn't catch that. | மன்னிக்கணும், சரியா கேக்கல. ஒரு தடவை திரும்ப சொல்லுங்க. | mannikkanum, chariyaa kekkala. oru tatavai tirumpa chollungka. |
| backend_failed | Sorry, no answer right now. Try again shortly. | மன்னிக்கணும், இப்போ பதில் கிடைக்கல. கொஞ்ச நேரம் கழிச்சு திரும்ப முயற்சி பண்ணுங்க. | mannikkanum, ippo patil kitaikkala. konjcha neram kazhichchu tirumpa muyarchi pannungka. |
| stt_limit | This voice session reached its limit; the mic is turning off. | இந்த செஷனோட வரம்பு முடிஞ்சிடுச்சு, அதனால மைக் ஆஃப் ஆகுது. கொஞ்ச நேரம் கழிச்சு திரும்ப தொடங்குங்க. | inta cheshanota varampu mutinjchituchchu, atanaala maik aahp aakutu. konjcha neram kazhichchu tirumpa totangkungka. |

## Phrases to speak when testing

| key | English meaning | Tamil | Roman (approx.) |
|---|---|---|---|
| travel | Plan a trip to Jaipur | ஜெய்ப்பூருக்கு ஒரு ட்ரிப் பிளான் பண்ணுங்க | jeyppoorukku oru trip pilaan pannungka |
| date | 25 December to 2 January | டிசம்பர் இருபத்தைந்து முதல் ஜனவரி ரெண்டு வரை | tichampar irupattaintu mutal janavari rentu varai |
| people | Two adults, no children | ரெண்டு பெரியவங்க, குழந்தைங்க யாரும் இல்ல | rentu periyavangka, kuzhantaingka yaarum illa |
| budget | Budget fifty thousand | பட்ஜெட் ஐம்பது ஆயிரம் | patjet aimpatu aayiram |
| yes | Yes, okay | ஆமா, சரி | aamaa, chari |
| no | No, don't | இல்ல, வேண்டாம் | illa, ventaam |
| weather | Will it rain tomorrow? | நாளைக்கு மழை வருமா | naalaikku mazhai varumaa |
| nearby | Is there a good restaurant nearby? | பக்கத்துல நல்ல ரெஸ்டாரண்ட் இருக்கா | pakkattula nalla restaarant irukkaa |
| map | Show it on the map | மேப்ல காட்டுங்க | mepla kaattungka |
| cancel | Cancel the booking | புக்கிங் ரத்து பண்ணுங்க | pukking rattu pannungka |
| unclear | I don't get this (should be asked again) | எனக்கு புரியல இது | enakku puriyala itu |

## Word lists (what the app listens for)

The key names the list in the code. Long number lists are cut.

| list | words |
|---|---|
| voice.agent:_CANCEL_FIRST_WORDS | ரத்து கேன்சல் கான்சல் raththu rathu cancel kensal |
| voice.agent:_DECLINE_FOLLOWUP_BLOCK | ட்ரிப் டிரிப் பயணம் ஹோட்டல் ஓட்டல் உணவு சாப்பாடு டிக்கெட் மேப் வரைபடம் இடம் பட்ஜெட் பஸ் ரயில் ட்ரெயின் டாக்சி கேப் ஆட்டோ பீச் கடற்கரை விமானம் ஏர்போர்ட் மழை வானிலை திற திறங்க காட்டு காட்டுங்க புக் புக்கிங் இன்னைக்கு நாளைக்கு payanam ottal unavu sappadu ticket idam budget rail taxi cab auto beach kadarkarai vimanam airport mazhai vaanilai thira kaattu booking |
| voice.agent:_DECLINE_FOLLOWUP_REFS | இது இதை இதுக்கு இதோட இத அது அதை அதுக்கு அதோட அத idhu ithu idhai ithai idhukku adhu athu adhai athai adhukku |
| voice.agent:_DELETE_WORDS_BN | அழி அழிங்க அழிச்சிடுங்க நீக்கு நீக்குங்க டெலீட் டெலிட் அகற்று azhi azhinga azhichidunga neekku neekkunga delete deleet akatru |
| voice.agent:_NO | இல்ல இல்லை இல்லைங்க இல்லீங்க இல்லங்க வேண்டாம் வேணாம் வேண்டா வேணா வேணாங்க வேண்டாங்க நோ கூடாது ரத்து கேன்சல் கான்சல் நிறுத்துங்க நிறுத்து போதும் தப்பு தவறு வேண்டாமே விடுங்க illa illai illainga illeenga illanga vendam venam vendaam venaam venda vena venaanga vendanga no nope koodadhu koodathu raththu rathu cancel kensal niruthunga niruthu podhum pothum thappu thavaru vendame vidunga பண்ணாதீங்க பண்ணாதே பண்ணாத செய்யாதீங்க செய்யாத தேவையில்ல தேவை நன்றி நன்றிங்க தேங்க்ஸ் ட்ரிப் டிரிப் ப்ளீஸ் pannadheenga pannaadheenga seyyadheenga thevai thevaiyilla nandri nanri thanks thank you please |
| voice.agent:_NO_BN | இல்ல இல்லை இல்லைங்க இல்லீங்க இல்லங்க வேண்டாம் வேணாம் வேண்டா வேணா வேணாங்க வேண்டாங்க நோ கூடாது ரத்து கேன்சல் கான்சல் நிறுத்துங்க நிறுத்து போதும் தப்பு தவறு வேண்டாமே விடுங்க illa illai illainga illeenga illanga vendam venam vendaam venaam venda vena venaanga vendanga no nope koodadhu koodathu raththu rathu cancel kensal niruthunga niruthu podhum pothum thappu thavaru vendame vidunga பண்ணாதீங்க பண்ணாதே பண்ணாத செய்யாதீங்க செய்யாத தேவையில்ல தேவை நன்றி நன்றிங்க தேங்க்ஸ் ட்ரிப் டிரிப் ப்ளீஸ் pannadheenga pannaadheenga seyyadheenga thevai thevaiyilla nandri nanri thanks thank you please |
| voice.agent:_NO_BN_CORE | இல்ல இல்லை இல்லைங்க இல்லீங்க இல்லங்க வேண்டாம் வேணாம் வேண்டா வேணா வேணாங்க வேண்டாங்க நோ கூடாது ரத்து கேன்சல் கான்சல் நிறுத்துங்க நிறுத்து போதும் தப்பு தவறு வேண்டாமே விடுங்க illa illai illainga illeenga illanga vendam venam vendaam venaam venda vena venaanga vendanga no nope koodadhu koodathu raththu rathu cancel kensal niruthunga niruthu podhum pothum thappu thavaru vendame vidunga |
| voice.agent:_NO_CORE | இல்ல இல்லை இல்லைங்க இல்லீங்க இல்லங்க வேண்டாம் வேணாம் வேண்டா வேணா வேணாங்க வேண்டாங்க நோ கூடாது ரத்து கேன்சல் கான்சல் நிறுத்துங்க நிறுத்து போதும் தப்பு தவறு வேண்டாமே விடுங்க illa illai illainga illeenga illanga vendam venam vendaam venaam venda vena venaanga vendanga no nope koodadhu koodathu raththu rathu cancel kensal niruthunga niruthu podhum pothum thappu thavaru vendame vidunga |
| voice.agent:_ORIGIN_SKIP_FILLER | நான் என் எனக்கு இப்போ ஊர் இடம் எங்க தெரியல தெரியாது இருந்து அது இது தான் சிட்டி ஊரு போறேன் போவேன் சொல்றேன் கொஞ்சம் வந்து ப்ளீஸ் விடுங்க இல்ல இல்லை ஆமா சரி இப்போதைக்கு naan enakku ippo oor idam enga theriyala theriyaadhu irundhu adhu idhu thaan city ooru poren poven solren konjam vandhu please vidunga illa illai aama ipodhaikku எங்கிருந்து எங்கே எங்க இருந்து ஆரம்பம் தொடக்கம் ஸ்டார்ட் புறப்பாடு புறப்படுற engirundhu enge enga irundhu arambam thodakkam start purappadu |
| voice.agent:_ORIGIN_SKIP_PHRASES | (தெரியல) (தெரியாது) (தெரியலங்க) (எனக்கு தெரியல) (எனக்கு தெரியாது) (ஞாபகம் இல்ல) (விடுங்க) (விட்டுடுங்க) (இப்போ வேண்டாம்) (பிறகு பார்க்கலாம்) (ஸ்கிப்) (theriyala) (theriyaadhu) (enakku theriyala) (vidunga) (ippo vendam) (skip) |
| voice.agent:_ORIGIN_START | எங்கிருந்து எங்கே எங்க இருந்து ஆரம்பம் தொடக்கம் ஸ்டார்ட் புறப்பாடு புறப்படுற engirundhu enge enga irundhu arambam thodakkam start purappadu |
| voice.agent:_ORIGIN_WHEN | எப்போ எப்ப தேதி தேதியை நாள் eppo eppa epo thethi theti naal |
| voice.agent:_PLAN_START | ஆரம்பிங்க ஆரம்பி தொடங்குங்க தொடங்கு இதுல இதை இதிலிருந்து இதுலேர்ந்து பண்ணுங்க செய்யுங்க ப்ளான் பிளான் சரி ப்ளீஸ் இருந்து arambinga arambi thodangunga thodangu idhula idhai idhulerndhu pannunga seiyunga please irundhu |
| voice.agent:_REQUEST_WORDS | பண்ணுங்க பண்ணு செய் செய்யுங்க உருவாக்கு உருவாக்குங்க போடு போடுங்க ப்ளான் பிளான் புக் புக்கிங் கன்பார்ம் ஆரம்பி ஆரம்பிங்க தொடங்கு தொடங்குங்க ட்ரிப் டிரிப் பயணம் pannunga pannu seiyunga seyyunga podunga booking confirm arambi arambinga thodangu thodangunga payanam |
| voice.agent:_SAVE_WORDS_BN | சேவ் சேவ்டு சேமி சேமிச்ச saved semi |
| voice.agent:_THANKS_WORDS | நன்றி நன்றிங்க தேங்க்ஸ் தேங்க்யூ சூப்பர் செம கலக்கல் அருமை ஓகே சரி நல்லது நல்லா நல்லாருக்கு ரொம்ப அண்ணா அண்ணே தம்பி சார் மேடம் போதும் அவ்ளோதான் முடிஞ்சுது ஆச்சு nandri nanri thanks thankyou super sema kalakkal arumai ok nalladhu nalla nallaruku romba annae thambi sir madam podhum avlodhan mudinjuthu aachu |
| voice.agent:_TRIP_WORDS_BN | ட்ரிப் டிரிப் ட்ரிப்பு பயணம் பயணத்தை ப்ளான் பிளான் இட்டினரி இட்டினெரி payanam payanathai itinerary |
| voice.agent:_YES | ஆமா ஆமாம் ஆம் ஆமாங்க ஆமாமா சரி சரிங்க சரிதான் சரியா சரியாதான் ஓகே ஒகே ஓக்கே ஓகேங்க ஓகே கண்டிப்பா கண்டிப்பாக கட்டாயம் கட்டாயமா நிச்சயமா நிச்சயம் உறுதி கன்பார்ம் கன்ஃபார்ம் உறுதிப்படுத்து காட்டுங்க காட்டு காமிங்க காமி தாராளமா உம் ஹ்ம் ஹும் aamaa aamam aamaam aama aamanga saringa seri sarithan saridhan sariya ok okay okey kandippa kandippaa kandipaa nichayama nischayama confirm kaattunga kaatunga kaattu kaamunga பண்ணுங்க பண்ணு பண்ணிடுங்க பண்ணிருங்க செய்ங்க செய்யுங்க செய்து போடுங்க போடு தாங்க குடுங்க கொடுங்க ப்ளீஸ் இருக்கு இருக்குங்க தான் ஒரு உருவாக்குங்க ஆக்குங்க அதான் இதான் pannunga pannu panunga pannidunga seiyunga seyyunga podunga podu thaanga kudunga please plz irukku irukkunga dhaan thaan |
| voice.agent:_YES_BN | ஆமா ஆமாம் ஆம் ஆமாங்க ஆமாமா சரி சரிங்க சரிதான் சரியா சரியாதான் ஓகே ஒகே ஓக்கே ஓகேங்க ஓகே கண்டிப்பா கண்டிப்பாக கட்டாயம் கட்டாயமா நிச்சயமா நிச்சயம் உறுதி கன்பார்ம் கன்ஃபார்ம் உறுதிப்படுத்து காட்டுங்க காட்டு காமிங்க காமி தாராளமா உம் ஹ்ம் ஹும் aamaa aamam aamaam aama aamanga saringa seri sarithan saridhan sariya ok okay okey kandippa kandippaa kandipaa nichayama nischayama confirm kaattunga kaatunga kaattu kaamunga பண்ணுங்க பண்ணு பண்ணிடுங்க பண்ணிருங்க செய்ங்க செய்யுங்க செய்து போடுங்க போடு தாங்க குடுங்க கொடுங்க ப்ளீஸ் இருக்கு இருக்குங்க தான் ஒரு உருவாக்குங்க ஆக்குங்க அதான் இதான் pannunga pannu panunga pannidunga seiyunga seyyunga podunga podu thaanga kudunga please plz irukku irukkunga dhaan thaan |
| voice.agent:_YES_BN_CORE | ஆமா ஆமாம் ஆம் ஆமாங்க ஆமாமா சரி சரிங்க சரிதான் சரியா சரியாதான் ஓகே ஒகே ஓக்கே ஓகேங்க ஓகே கண்டிப்பா கண்டிப்பாக கட்டாயம் கட்டாயமா நிச்சயமா நிச்சயம் உறுதி கன்பார்ம் கன்ஃபார்ம் உறுதிப்படுத்து காட்டுங்க காட்டு காமிங்க காமி தாராளமா உம் ஹ்ம் ஹும் aamaa aamam aamaam aama aamanga saringa seri sarithan saridhan sariya ok okay okey kandippa kandippaa kandipaa nichayama nischayama confirm kaattunga kaatunga kaattu kaamunga |
| voice.agent:_YES_CORE | ஆமா ஆமாம் ஆம் ஆமாங்க ஆமாமா சரி சரிங்க சரிதான் சரியா சரியாதான் ஓகே ஒகே ஓக்கே ஓகேங்க ஓகே கண்டிப்பா கண்டிப்பாக கட்டாயம் கட்டாயமா நிச்சயமா நிச்சயம் உறுதி கன்பார்ம் கன்ஃபார்ம் உறுதிப்படுத்து காட்டுங்க காட்டு காமிங்க காமி தாராளமா உம் ஹ்ம் ஹும் aamaa aamam aamaam aama aamanga saringa seri sarithan saridhan sariya ok okay okey kandippa kandippaa kandipaa nichayama nischayama confirm kaattunga kaatunga kaattu kaamunga |
| voice.bn_words:BN_DAY_WORDS | இன்னைக்கு=0 இன்னிக்கு=0 இன்று=0 இன்றைக்கு=0 நாளைக்கு=1 நாளை=1 நாளைய=1 நாளன்னைக்கு=2 நாளன்னிக்கு=2 நாளைமறுநாள்=2 மறுநாள்=1 innaikku=0 innikku=0 indru=0 indraikku=0 naalaikku=1 naalai=1 naalaiku=1 naalannaikku=2 naalannikku=2 naalaimarunaal=2 marunaal=1 |
| voice.bn_words:BN_MONTH_VARIANTS | ஜனவரி=1 பிப்ரவரி=2 மார்ச்=3 ஏப்ரல்=4 மே=5 ஜூன்=6 ஜூலை=7 ஆகஸ்ட்=8 செப்டம்பர்=9 அக்டோபர்=10 நவம்பர்=11 டிசம்பர்=12 பெப்ரவரி=2 ஃபிப்ரவரி=2 ஜன்வரி=1 ஆகஸ்டு=8 செப்டெம்பர்=9 ஜுன்=6 ஜுலை=7 மார்ச்சு=3 டிசெம்பர்=12 janavari=1 pebravari=2 pibravari=2 maarch=3 eapral=4 april=4 mei=5 joon=6 joolai=7 aagast=8 september=9 septembar=9 aktobar=10 navambar=11 disambar=12 disembar=12 |
| voice.bn_words:BN_MULTIPLIERS | ஆயிரம்=1000 ஆயிரத்து=1000 லட்சம்=100000 இலட்சம்=100000 லட்ச=100000 கோடி=10000000 aayiram=1000 ayiram=1000 latcham=100000 laksham=100000 lakh=100000 kodi=10000000 |
| voice.bn_words:BN_NUMBER_VARIANTS | பூஜ்யம்=0 ஒன்று=1 இரண்டு=2 மூன்று=3 நான்கு=4 ஐந்து=5 ஆறு=6 ஏழு=7 எட்டு=8 ஒன்பது=9 பத்து=10 பதினொன்று=11 பன்னிரண்டு=12 பதின்மூன்று=13 பதினான்கு=14 பதினைந்து=15 பதினாறு=16 பதினேழு=17 பதினெட்டு=18 பத்தொன்பது=19 இருபது=20 சுழியம்=0 ஜீரோ=0 ஒண்ணு=1 ஒன்னு=1 ஒரு=1 ரெண்டு=2 மூணு=3 நாலு=4 அஞ்சு=5 ஒம்பது=9 பதினொண்ணு=11 பன்னெண்டு=12 பன்னிரெண்டு=12 பதிமூணு=13 பதினாலு=14 பதினஞ்சு=15 பத்தொம்பது=19 நாப்பது=40 அம்பது=50 தொன்னூறு=90 poojyam=0 suzhiyam=0 zero=0 onru=1 onnu=1 ondru=1 irandu=2 rendu=2 moonru=3 moonu=3 naangu=4 naalu=4 ainthu=5 anju=5 ayndhu=5 aaru=6 ezhu=7 ettu=8 onbadhu=9 ombadhu=9 onbathu=9 pathu=10 patthu=10 padhinondru=11 pathinonnu=11 panirandu=12 panneendu=12 padhimoonu=13 pathimoonu=13 padhinaangu=14 padhinaalu=14 padhinaindhu=15 padhinanju=15 padhinaaru=16 padhinezhu=17 padhinettu=18 pathonbathu=19 pathombathu=19 irubadhu=20 irupathu=20 muppadhu=30 muppathu=30 naarpadhu=40 naappadhu=… |
| voice.bn_words:BN_ZERO_ANSWERS | யாரும் இல்ல யாருமில்ல யாரும் இல்லை யாருமில்லை யாரும் வரல குழந்தைங்க இல்ல குழந்தைகள் இல்ல குழந்தை இல்ல இல்ல இல்லை வேண்டாம் யாரும் இல்லீங்க illa illai yarum illa yarumilla |
| voice.booking_voice:NUMBER_WORDS | பூஜ்யம்=0 ஒன்று=1 இரண்டு=2 மூன்று=3 நான்கு=4 ஐந்து=5 ஆறு=6 ஏழு=7 எட்டு=8 ஒன்பது=9 பத்து=10 பதினொன்று=11 பன்னிரண்டு=12 பதின்மூன்று=13 பதினான்கு=14 பதினைந்து=15 பதினாறு=16 பதினேழு=17 பதினெட்டு=18 பத்தொன்பது=19 இருபது=20 சுழியம்=0 ஜீரோ=0 ஒண்ணு=1 ஒன்னு=1 ஒரு=1 ரெண்டு=2 மூணு=3 நாலு=4 அஞ்சு=5 ஒம்பது=9 பதினொண்ணு=11 பன்னெண்டு=12 பன்னிரெண்டு=12 பதிமூணு=13 பதினாலு=14 பதினஞ்சு=15 பத்தொம்பது=19 நாப்பது=40 அம்பது=50 தொன்னூறு=90 poojyam=0 suzhiyam=0 zero=0 onru=1 onnu=1 ondru=1 irandu=2 rendu=2 moonru=3 moonu=3 naangu=4 naalu=4 ainthu=5 anju=5 ayndhu=5 aaru=6 ezhu=7 ettu=8 onbadhu=9 ombadhu=9 onbathu=9 pathu=10 patthu=10 padhinondru=11 pathinonnu=11 panirandu=12 panneendu=12 padhimoonu=13 pathimoonu=13 padhinaangu=14 padhinaalu=14 padhinaindhu=15 padhinanju=15 padhinaaru=16 padhinezhu=17 padhinettu=18 pathonbathu=19 pathombathu=19 irubadhu=20 irupathu=20 muppadhu=30 muppathu=30 naarpadhu=40 naappadhu=… |
| voice.booking_voice:_AC | ஏசி கிளாஸ் டியர் ac class tier |
| voice.booking_voice:_AGE_LABELS | வயசு வயது வயசா |
| voice.booking_voice:_AGE_UNITS | வயசு வயது வருஷம் வருடம் ஆண்டு vayasu vayadhu varusham varudam aandu |
| voice.booking_voice:_AIRLINE_FILLER | ஏர்லைன் ஏர்லைன்ஸ் ஏர்வேஸ் ஃப்ளைட் வேணும் வேண்டும் ஏதாவது ஒரு குறிப்பிட்ட ப்ளீஸ் மட்டும் தான் airline airlines airways venum edhavadhu please mattum thaan |
| voice.booking_voice:_AIRLINE_PHRASES | இண்டிகோ → IndiGo இன்டிகோ → IndiGo ஏர் இந்தியா → Air India ஏர்இந்தியா → Air India ஸ்பைஸ் ஜெட் → SpiceJet ஸ்பைஸ்ஜெட் → SpiceJet விஸ்தாரா → Vistara ஆகாசா → Akasa Air ஆகாஸா → Akasa Air ஏர் இந்தியா எக்ஸ்பிரஸ் → Air India Express ஸ்டார் ஏர் → Star Air அலையன்ஸ் ஏர் → Alliance Air ஃபிளை பிக் → Fly Big |
| voice.booking_voice:_ALL_SERVICES | எல்லாம் எல்லாமே மூணும் மூன்றும் மூணுமே அனைத்தும் ellam ellame moonum moonrum anaithum |
| voice.booking_voice:_ALL_TIME_WORDS | காலை காலைல காலையில் காலத்தில் அதிகாலை விடியற்காலை kaalai kaalaila kaalaiyil athikaalai vidiyarkaalai morning மதியம் மத்தியானம் மதியத்தில் பகல் madhiyam mathiyaanam mathiyam pagal afternoon சாயங்காலம் சாயந்திரம் மாலை மாலையில் sayangaalam saayandhiram maalai maalaiyil evening இரவு ராத்திரி இரவில் இரவுல நைட் iravu raathiri iravil iravula night |
| voice.booking_voice:_BOOK | புக் புக்கிங் பதிவு booking |
| voice.booking_voice:_BUDGET | பட்ஜெட் மலிவு மலிவான குறைவான சீப் budget malivu malivaana kuraivaana cheap |
| voice.booking_voice:_CANCEL_PHRASES | (இப்போ வேண்டாம்) (புக்கிங் ரத்து) (புக்கிங் கேன்சல்) (நிறுத்துங்க) (விடுங்க) (வேண்டாம் விடுங்க) (ippo vendam) (booking raththu) (booking cancel) (niruthunga) (vidunga) |
| voice.booking_voice:_CANCEL_WORDS | ரத்து கேன்சல் கான்சல் நிறுத்து நிறுத்துங்க விடுங்க விடு raththu rathu cancel kensal niruthu niruthunga vidunga vidu |
| voice.booking_voice:_CHEAPEST | பட்ஜெட் மலிவு மலிவான குறைவான சீப் budget malivu malivaana kuraivaana cheap |
| voice.booking_voice:_CLASS_NUM | முதல்=1A ஒண்ணு=1A ஒன்று=1A ஃபர்ஸ்ட்=1A mudhal=1A onnu=1A ondru=1A first=1A இரண்டாம்=2A ரெண்டு=2A இரண்டு=2A செகண்ட்=2A irandaam=2A rendu=2A irandu=2A second=2A மூன்றாம்=3A மூணாம்=3A மூணு=3A மூன்று=3A தேர்ட்=3A moonraam=3A moonaam=3A moonu=3A moonru=3A third=3A |
| voice.booking_voice:_CLASS_NUM_STAR | மூணு=3 மூன்று=3 த்ரீ=3 moonu=3 moonru=3 நாலு=4 நான்கு=4 ஃபோர்=4 naalu=4 naangu=4 four=4 அஞ்சு=5 ஐந்து=5 ஃபைவ்=5 anju=5 ainthu=5 five=5 |
| voice.booking_voice:_DECIDE_PHRASES | (நீங்களே முடிவு பண்ணுங்க) (நீங்களே பாருங்க) (நீங்களே சொல்லுங்க) (எதுவா இருந்தாலும் சரி) (எதுவும் ஓகே) (உங்க இஷ்டம்) (neengale mudivu pannunga) (neengale paarunga) (edhuvaa irundhaalum sari) |
| voice.booking_voice:_DECIDE_WORDS | எதுவும் எதுவானாலும் எதுவா முடிவு decide edhuvum edhuvaanalum |
| voice.booking_voice:_DIGIT_WORDS | பூஜ்யம்=0 ஒன்று=1 இரண்டு=2 மூன்று=3 நான்கு=4 ஐந்து=5 ஆறு=6 ஏழு=7 எட்டு=8 ஒன்பது=9 சுழியம்=0 ஜீரோ=0 ஒண்ணு=1 ஒன்னு=1 ரெண்டு=2 மூணு=3 நாலு=4 அஞ்சு=5 ஒம்பது=9 poojyam=0 suzhiyam=0 zero=0 onru=1 onnu=1 ondru=1 irandu=2 rendu=2 moonru=3 moonu=3 naangu=4 naalu=4 ainthu=5 anju=5 ayndhu=5 aaru=6 ezhu=7 ettu=8 onbadhu=9 ombadhu=9 onbathu=9 ஒரு=1 |
| voice.booking_voice:_DONT_KNOW | தெரியல தெரியாது தெரியலங்க theriyala theriyaadhu theriyalanga |
| voice.booking_voice:_FIX_NAME | பேர் பெயர் நேம் |
| voice.booking_voice:_FIX_NEG | இல்ல இல்லை தப்பு தவறு வேண்டாம் illa illai thappu thavaru vendam |
| voice.booking_voice:_F_AIRLINE | ஏர்லைன் ஏர்லைன்ஸ் ஏர்வேஸ் airline airlines airways |
| voice.booking_voice:_F_CLASS | கிளாஸ் கோச் ஸ்லீப்பர் டியர் class coach sleeper tier |
| voice.booking_voice:_F_NUMBER | நம்பர் எண் enn |
| voice.booking_voice:_F_PEOPLE | பயணி பயணிகள் பயணிகளோட பாசஞ்சர் payani payanigal payanigalodu passenger |
| voice.booking_voice:_F_PEOPLE_WITH | மாத்து மாத்துங்க மாத்தணும் மாற்று பேர் பெயர் வயசு வயது தப்பு தவறு |
| voice.booking_voice:_F_PHONE | போன் மொபைல் நம்பர் mobile |
| voice.booking_voice:_F_ROOMS | ரூம் ரூம்கள் அறை அறைகள் rooms arai araigal |
| voice.booking_voice:_F_TATKAL | தட்கல் தத்கால் tatkal thatkal |
| voice.booking_voice:_F_TIME | டைம் நேரம் டைமிங் neram timing |
| voice.booking_voice:_LEAD_LINK | ஓட உடைய ஓடைய இன் |
| voice.booking_voice:_LUXURY | லக்ஷரி லக்சுரி ஆடம்பர பிரீமியம் luxury premium aadambara |
| voice.booking_voice:_NAME_EXTRA_FILLER | அண்ணா அக்கா தம்பி தங்கச்சி மட்டும் தான் ஜி |
| voice.booking_voice:_NAME_FILLER | என் எனது நான் இரண்டாவது முதல் மூணாவது பேர் பெயர் பயணி குழந்தை பையன் பொண்ணு மகன் மகள் மற்றும் உம் ஆ ஆவது |
| voice.booking_voice:_NAME_MARKERS | பேர் பெயர் நேம் |
| voice.booking_voice:_NOT_OURS | ஆட்டோ உபர் ஓலா கேப் டேபிள் டாக்சி ரெஸ்டாரண்ட் auto uber ola cab table taxi restaurant |
| voice.booking_voice:_NO_WORDS | இல்ல இல்லை வேண்டாம் வேணாம் நோ தப்பு தவறு illa illai vendam venam no thappu thavaru |
| voice.booking_voice:_BN_AIRLINE_PHRASES | இண்டிகோ → IndiGo இன்டிகோ → IndiGo ஏர் இந்தியா → Air India ஏர்இந்தியா → Air India ஸ்பைஸ் ஜெட் → SpiceJet ஸ்பைஸ்ஜெட் → SpiceJet விஸ்தாரா → Vistara ஆகாசா → Akasa Air ஆகாஸா → Akasa Air ஏர் இந்தியா எக்ஸ்பிரஸ் → Air India Express ஸ்டார் ஏர் → Star Air அலையன்ஸ் ஏர் → Alliance Air ஃபிளை பிக் → Fly Big |
| voice.booking_voice:_PARTS | services: சர்வீஸ் சேவை service seval; flight: ஃப்ளைட் ப்ளைட் விமானம் விமானத்துல ஃப்ளைட்ல plane vimanam; train: ட்ரெயின் ரயில் ரயில்ல ட்ரெயின்ல rail rayil; hotel: ஹோட்டல் ஓட்டல் ஹோட்டல்ல தங்குமிடம் ottal thangumidam; travellers: பயணி பயணிகள் பேர் வயசு ஆளுங்க payani payanigal vayasu; phone: போன் நம்பர் மொபைல் mobile |
| voice.booking_voice:_PHONE_FILLER | என் எனது நம்பர் எண் போன் மொபைல் பிளஸ் ப்ளஸ் மற்றும் தான் |
| voice.booking_voice:_REPEAT | டபுள்=2 இரட்டை=2 dabul=2 irattai=2 ட்ரிப்பிள்=3 டிரிபிள்=3 tripil=3 triple=3 |
| voice.booking_voice:_SAID_PHRASES | இண்டிகோ → IndiGo இன்டிகோ → IndiGo ஏர் இந்தியா → Air India ஏர்இந்தியா → Air India ஸ்பைஸ் ஜெட் → SpiceJet ஸ்பைஸ்ஜெட் → SpiceJet விஸ்தாரா → Vistara ஆகாசா → Akasa Air ஆகாஸா → Akasa Air ஏர் இந்தியா எக்ஸ்பிரஸ் → Air India Express ஸ்டார் ஏர் → Star Air அலையன்ஸ் ஏர் → Alliance Air ஃபிளை பிக் → Fly Big |
| voice.booking_voice:_SERVICE_WORDS | flight: ஃப்ளைட் ப்ளைட் விமானம் விமானத்துல ஃப்ளைட்ல plane vimanam; train: ட்ரெயின் ரயில் ரயில்ல ட்ரெயின்ல rail rayil; hotel: ஹோட்டல் ஓட்டல் ஹோட்டல்ல தங்குமிடம் ottal thangumidam |
| voice.booking_voice:_SLEEPER | ஸ்லீப்பர் sleeper |
| voice.booking_voice:_STAR | ஸ்டார் நட்சத்திரம் star natchathiram |
| voice.booking_voice:_TIMES | morning: காலை காலைல காலையில் காலத்தில் அதிகாலை விடியற்காலை kaalai kaalaila kaalaiyil athikaalai vidiyarkaalai morning; afternoon: மதியம் மத்தியானம் மதியத்தில் பகல் madhiyam mathiyaanam mathiyam pagal afternoon; evening: சாயங்காலம் சாயந்திரம் மாலை மாலையில் sayangaalam saayandhiram maalai maalaiyil evening; night: இரவு ராத்திரி இரவில் இரவுல நைட் iravu raathiri iravil iravula night |
| voice.booking_voice:_WHO | பயணி பயணிகள் payani |
| voice.booking_voice:_YATRI_LIKE | பயணி பயணிகள் பாசஞ்சர் payani payanigal passenger |
| voice.booking_voice:_YES_EXTRA | ஆமா ஆமாம் ஆம் சரி சரிங்க ஓகே கண்டிப்பா நிச்சயமா சரிதான் பரவாயில்ல இருக்கலாம் aamaa aamam saringa ok kandippa nichayama saridhan paravaayila |
| voice.confirm_words:_FILLER | இது இந்த அது அந்த தான் நீங்க நீங்கள் இப்போ அப்புறம் ப்ளீஸ் தயவுசெய்து ட்ரிப் டிரிப் விவரம் நன்றி சூப்பர் செம கலக்கல் ரொம்ப ஒரு எல்லாம் எல்லாத்தையும் அண்ணா தம்பி சார் idhu indha adhu andha thaan neenga ippo appuram please nandri super sema romba ellam |
| voice.confirm_words:_NEGATIVE | இல்ல இல்லை இல்லைங்க இல்லீங்க இல்லங்க வேண்டாம் வேணாம் வேண்டா வேணா வேணாங்க வேண்டாங்க நோ கூடாது ரத்து கேன்சல் கான்சல் நிறுத்துங்க நிறுத்து போதும் தப்பு தவறு வேண்டாமே விடுங்க illa illai illainga illeenga illanga vendam venam vendaam venaam venda vena venaanga vendanga no nope koodadhu koodathu raththu rathu cancel kensal niruthunga niruthu podhum pothum thappu thavaru vendame vidunga மாத்து மாத்துங்க மாத்தணும் மாற்று வேற நில்லுங்க நில்லு பொறுங்க நிறுத்தி maathu maathunga maatrunga vera nillunga nillu porunga |
| voice.confirm_words:_POSITIVE | ஆமா ஆமாம் ஆம் ஆமாங்க ஆமாமா சரி சரிங்க சரிதான் சரியா சரியாதான் ஓகே ஒகே ஓக்கே ஓகேங்க ஓகே கண்டிப்பா கண்டிப்பாக கட்டாயம் கட்டாயமா நிச்சயமா நிச்சயம் உறுதி கன்பார்ம் கன்ஃபார்ம் உறுதிப்படுத்து காட்டுங்க காட்டு காமிங்க காமி தாராளமா உம் ஹ்ம் ஹும் aamaa aamam aamaam aama aamanga saringa seri sarithan saridhan sariya ok okay okey kandippa kandippaa kandipaa nichayama nischayama confirm kaattunga kaatunga kaattu kaamunga பண்ணுங்க செய்யுங்க போடுங்க ஆக்குங்க உருவாக்குங்க தொடங்குங்க ஆரம்பிங்க போகலாம் பண்ணிடுங்க pannunga seiyunga podunga aakkunga uruvaakkunga thodangunga arambinga pogalam pannidunga |
| voice.confirm_words:_POSITIVE_PHRASES | (பண்ணிடுங்க) (பண்ணுங்க சரி) (பண்ணி விடுங்க) (ஆரம்பிக்கலாம்) (போகலாம்) (சரி பண்ணுங்க) (pannidunga) (arambikkalam pogalam) (sari pannunga) |
| voice.draft:NOT_A_CITY_WORDS | நான் என் எனக்கு இப்போ ஊர் இடம் எங்க எங்கே தெரியல தெரியாது இருந்து அது இது தான் சிட்டி சிட்டிக்கு ஒண்ணும் இல்ல இல்லை வேண்டாம் விடுங்க பிறகு ஸ்கிப் ஏதாவது எதுவும் naan enakku ippo oor idam enga enge theriyala theriyaadhu irundhu adhu idhu thaan city onnum illa illai vendam vidunga piragu skip |
| voice.tools.lookups:DAY_WORDS | இன்னைக்கு=0 இன்னிக்கு=0 இன்று=0 இன்றைக்கு=0 நாளைக்கு=1 நாளை=1 நாளைய=1 நாளன்னைக்கு=2 நாளன்னிக்கு=2 நாளைமறுநாள்=2 மறுநாள்=1 innaikku=0 innikku=0 indru=0 indraikku=0 naalaikku=1 naalai=1 naalaiku=1 naalannaikku=2 naalannikku=2 naalaimarunaal=2 marunaal=1 |
| trip_purpose:_LABELS_BN | hackathon: ஹேக்கத்தான் ஹாக்கத்தான்; conference: கான்ஃபரன்ஸ்; wedding: கல்யாணம் திருமணம்; workshop: ஒர்க்ஷாப்; interview: இன்டர்வியூ; exam: எக்ஸாம் பரீட்சை தேர்வு; event: ஈவென்ட்; work: வேலை வேலைக்கு வேலையா; office: ஆபீஸ் அலுவலகம்; meeting: மீட்டிங்; client: க்ளையன்ட்; business: பிசினஸ் தொழில்; seminar: கருத்தரங்கு |
| trip_purpose:_SKIP_PHRASES_BN | தெரியல தெரியாது ஒண்ணும் இல்ல ஒன்னுமில்ல விடுங்க பிறகு ஸ்கிப் வேண்டாம் |
| trip_purpose:_TYPE_WORDS_BN | event: ஹேக்கத்தான் ஹாக்கத்தான் ஈவென்ட் நிகழ்ச்சி கான்ஃபரன்ஸ் கருத்தரங்கு கல்யாணம் கல்யாணத்துக்கு திருமணம் ஒர்க்ஷாப் இன்டர்வியூ பரீட்சை தேர்வு எக்ஸாம்; business: வேலை வேலைக்கு வேலையா பிசினஸ் மீட்டிங் ஆபீஸ் க்ளையன்ட் அலுவலகம் தொழில்; pilgrimage: கோயில் கோவில் கோயிலுக்கு கோவிலுக்கு தரிசனம் யாத்திரை புனித பூஜை சாமி; leisure: சுத்திப்பார்க்க சுற்றுலா சுற்றிப்பார்க்க விடுமுறை லீவு ஊர்சுத்த ஜாலியா ஹாலிடே |
