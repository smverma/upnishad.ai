"""Curated, zero-LLM deep commentaries & practical daily-life insights for GitaSaar.

Provides:
1. Bespoke 4-language (EN / HI / MR / GU) deep explanations, practical daily-life
   applications, and reflection prompts for iconic Bhagavad Gita shlokas, all 8
   Famous Sanskrit Shlokas, and flagship Upanishad mantras.
2. Chapter-level context & practical takeaways for all 18 Bhagavad Gita chapters so
   even less-common verses (combined with the full 695-verse English/Hindi commentary
   imported into SQLite) always deliver genuine understanding — never just a bare translation.
"""

from typing import Dict

# Keyed by canonical verse ID -> {hook, explanation, daily_life, reflection} per language
CURATED_COMMENTARIES: Dict[str, Dict[str, Dict[str, str]]] = {
    "BG 2.47": {
        "en": {
            "explanation": (
                "When effort feels wasted or outcomes feel out of your hands, Krishna draws a sharp, liberating line: "
                "you have complete ownership over the quality of your **effort**, never over the final **outcome**.\n\n"
                "On the battlefield, Arjuna is paralysed by imagining everything that could go wrong. Krishna isn't telling him "
                "to stop caring or become passive (*akarma*) — he explicitly warns against inaction too. Instead, when your mind "
                "isn't constantly anxious about praise, promotion, or failure, 100% of your energy flows into the craft right in front of you. "
                "Detachment from the fruit actually makes your action sharper, calmer, and more resilient."
            ),
            "daily_life": "Pick one high-stakes task today (a meeting, exam, or difficult conversation). Write down the 2 things fully within your effort, do them wholeheartedly, and consciously release the uncontrollable result.",
            "reflection": "Where in your life right now is anxiety about the outcome quietly draining the quality of your present work?",
        },
        "hi": {
            "explanation": (
                "जब मेहनत व्यर्थ लगती हो या परिणाम की चिंता मन को बेचैन कर दे, तब श्रीकृष्ण जीवन का सबसे बड़ा सूत्र देते हैं: "
                "आपका पूरा अधिकार केवल अपने **कर्म की गुणवत्ता** पर है, **परिणाम** पर नहीं।\n\n"
                "कुरुक्षेत्र में अर्जुन भविष्य के परिणामों की कल्पना करके थम गया था। श्रीकृष्ण यहाँ आलस्य या निष्क्रियता (*अकर्म*) की बात नहीं कर रहे — "
                "वे कर्म न करने से भी स्पष्ट मना करते हैं। जब मन प्रशंसा, डर या फल की चिंता से मुक्त हो जाता है, तो आपकी पूरी ऊर्जा वर्तमान कार्य में लग जाती है। "
                "यही निष्काम कर्मयोग है, जो काम को बेहतर और मन को हल्का बनाता है।"
            ),
            "daily_life": "आज अपने किसी एक महत्वपूर्ण काम में केवल इस बात पर ध्यान दें कि आप अपना सर्वश्रेष्ठ प्रयास कैसे दे सकते हैं — परिणाम की चिंता को जानबूझकर एक तरफ रख दें।",
            "reflection": "आज किस काम में परिणाम का डर आपकी पूरी एकाग्रता और आनंद को कम कर रहा है?",
        },
        "mr": {
            "explanation": (
                "कष्टाचे फळ मिळेल का नाही या चिंतेने मन अस्वस्थ होते, तेव्हा श्रीकृष्ण एक मुक्त करणारा मार्ग दाखवतात: "
                "तुमचा पूर्ण अधिकार फक्त तुमच्या **कर्मावर** आहे, **फळावर** नाही.\n\n"
                "रणांगणावर अर्जुन भविष्यातील परिणामांची भीती बाळगून हताश झाला होता. श्रीकृष्ण त्याला कर्म सोडायला सांगत नाहीत — ते अकर्मण्यतेलाही विरोध करतात. "
                "यश-अपयशाच्या चिंतेतून मन मोकळे झाले की आपली संपूर्ण एकाग्रता सध्याच्या कामावर केंद्रित होते आणि कामाचा दर्जा आपोआप उंचावतो."
            ),
            "daily_life": "आजच्या एका महत्त्वाच्या कामात फळाचा विचार न करता केवळ 'मी हे काम किती प्रामाणिकपणे आणि उत्तम करू शकतो' यावर लक्ष केंद्रित करा.",
            "reflection": "कोणत्या कामात निकालाची भीती तुमची सध्याची शांतता आणि कार्यक्षमता कमी करत आहे?",
        },
        "gu": {
            "explanation": (
                "જ્યારે મહેનત વ્યર્થ લાગે અથવા પરિણામની ચિંતા મનને અશાંત કરે, ત્યારે શ્રીકૃષ્ણ જીવનનું અમૂલ્ય સૂત્ર આપે છે: "
                "તમારો સંપૂર્ણ અધિકાર માત્ર તમારા **કર્મની ગુણવત્તા** પર છે, **ફળ** પર નહીં.\n\n"
                "કુરુક્ષેત્રમાં અર્જુન ભવિષ્યના પરિણામોની કલ્પના કરીને અટકી ગયો હતો. શ્રીકૃષ્ણ આળસ કે નિષ્ક્રિયતાનો ઉપદેશ નથી આપતા — તેઓ કર્મ ન કરવાની પણ ના પાડે છે. "
                "જ્યારે મન વખાણ કે નિષ્ફળતાના ડરથી મુક્ત થાય છે, ત્યારે તમારી પૂરી ઊર્જા વર્તમાન કાર્યમાં લાગે છે અને કાર્ય શ્રેષ્ઠ બને છે."
            ),
            "daily_life": "આજે તમારા કોઈ એક મહત્વના કાર્યમાં પરિણામની ચિંતા છોડીને માત્ર તમારા શ્રેષ્ઠ પ્રયાસ પર ૧૦૦% ધ્યાન આપો.",
            "reflection": "તમારા જીવનમાં કઈ જગ્યાએ પરિણામનો ડર તમારા વર્તમાન કામનો આનંદ અને ગુણવત્તા ઘટાડી રહ્યો છે?",
        },
    },
    "BG 2.14": {
        "en": {
            "explanation": (
                "Read this whenever a hard phase feels like it will last forever. Krishna compares joy and sorrow, "
                "praise and criticism, to **summer and winter** — real while they are here, yet guaranteed to pass.\n\n"
                "Notice he doesn't ask you to pretend pain doesn't hurt. He uses the word *titikṣasva* — steady endurance without panic or collapse. "
                "Just as you don't fight winter by screaming at the sky (you simply put on a coat and wait for spring), "
                "emotional wisdom means recognizing that every intense feeling is temporary weather passing through the sky of your awareness."
            ),
            "daily_life": "The next time frustration or bad news hits today, pause for 10 seconds and silently tell yourself: 'This is a season, not my permanent state.'",
            "reflection": "What difficult phase from 2 years ago felt permanent at the time, yet eventually passed and made you steadier?",
        },
        "hi": {
            "explanation": (
                "जब कोई कठिन समय ऐसा लगे कि यह कभी खत्म नहीं होगा, तब यह श्लोक बहुत बड़ा सहारा देता है। "
                "श्रीकृष्ण सुख और दुख की तुलना **सर्दी और गर्मी के मौसम** से करते हैं — दोनों आते हैं, कुछ समय रहते हैं और फिर चले जाते हैं।\n\n"
                "यहाँ *तितिक्षस्व* का अर्थ दुख को अनदेखा करना नहीं, बल्कि बिना घबराए धैर्यपूर्वक सहन करना है। "
                "जैसे हम ठंड आने पर आकाश पर गुस्सा नहीं करते, बस गरम कपड़े पहनकर मौसम बदलने की प्रतीक्षा करते हैं — वैसे ही जीवन के उतार-चढ़ाव को अस्थायी मानकर शांत रहना ही सच्ची स्थिरता है।"
            ),
            "daily_life": "आज जब भी कोई बात मन को आहत करे या तनाव दे, 10 सेकंड रुककर मन में कहें: 'यह एक मौसम की तरह है — यह भी बीत जाएगा।'",
            "reflection": "क्या कोई ऐसी पुरानी परेशानी याद है जो उस समय बहुत बड़ी लगती थी, लेकिन समय के साथ अपने आप बीत गई?",
        },
        "mr": {
            "explanation": (
                "कठीण काळ कधीच संपणार नाही असे वाटते, तेव्हा हा श्लोक मनाला धीर देतो. श्रीकृष्ण सुख-दुःखाची तुलना **हिवाळा आणि उन्हाळ्याशी** करतात — "
                "दोन्ही ऋतू येतात आणि निघून जातात.\n\n"
                "*तितिक्षस्व* म्हणजे दुःख नाकारणे नव्हे, तर न घाबरता शांतपणे त्याला सामोरे जाणे. ऋतू बदलतात तसेच जीवनातील चांगले-वाईट प्रसंगही तात्पुरते असतात. "
                "हे लक्षात ठेवले की दुःखात खचून जाणे आणि सुखात हुरळून जाणे दोन्ही कमी होते."
            ),
            "daily_life": "आज कोणताही तणाव किंवा वाईट बातमी आली, तर १० सेकंद दीर्घ श्वास घ्या आणि मनाला सांगा: 'हा फक्त एक ऋतू आहे, हा नक्कीच निघून जाईल.'",
            "reflection": "दोन वर्षांपूर्वीची कोणती अडचण त्या वेळी कायमची वाटली होती, पण आज ती मागे पडली आहे?",
        },
        "gu": {
            "explanation": (
                "જ્યારે મુશ્કેલ સમય ક્યારેય પૂરો નહીં થાય એવું લાગે, ત્યારે આ શ્લોક ખૂબ મોટો આધાર આપે છે. "
                "શ્રીકૃષ્ણ સુખ અને દુઃખની સરખામણી **શિયાળા અને ઉનાળાની ઋતુ** સાથે કરે છે — બંને આવે છે અને ચાલ્યા જાય છે.\n\n"
                "*તિતિક્ષસ્વ* નો અર્થ દુઃખને નકારવું નહીં, પરંતુ ગભરાયા વિના ધીરજથી સહન કરવું છે. "
                "જેમ આપણે ઋતુ બદલાવાની રાહ શાંતિથી જોઈએ છીએ, તેમ જીવનના ઉતાર-ચઢાવને અસ્થાયી સમજીને સ્થિર રહેવું એ જ સાચી સમજણ છે."
            ),
            "daily_life": "આજે જ્યારે પણ કોઈ તણાવ કે નિરાશા આવે, ત્યારે ૧૦ સેકન્ડ થોભીને મનમાં કહો: 'આ એક ઋતુ જેવું છે — આ પણ પસાર થઈ જશે.'",
            "reflection": "ભૂતકાળની કઈ મુશ્કેલી તે સમયે કાયમી લાગતી હતી, પણ સમય જતાં પસાર થઈ ગઈ?",
        },
    },
    "BG 2.20": {
        "en": {
            "explanation": (
                "Beneath every anxious thought and changing role in life, there is a quiet, unchanging witness — the **Atman** (inner Self). "
                "Krishna reminds Arjuna that what is truly essential in us was never born and never dies; only outer forms change.\n\n"
                "This isn't merely a verse about physical death — it is a verse about **fearlessness**. Most human stress comes from confusing "
                "our deepest worth with fragile outer things: a job title, an opinion, an aging body, or a temporary loss. When you remember that your core "
                "awareness is unbroken and timeless, fear loses its grip over your decisions."
            ),
            "daily_life": "When criticism or loss rattles your confidence today, separate the temporary event from your deeper worth — notice the calm awareness watching the emotion.",
            "reflection": "What part of you has remained quietly the same through all the changing chapters of your life since childhood?",
        },
        "hi": {
            "explanation": (
                "जीवन की हर बदलती भूमिका, चिंता और उतार-चढ़ाव के भीतर एक शांत, अटल चेतना है — **आत्मा**। "
                "श्रीकृष्ण अर्जुन को याद दिलाते हैं कि जो हमारा वास्तविक स्वरूप है, वह न कभी जन्मता है और न कभी मरता है; बदलाव केवल बाहरी शरीर और परिस्थितियों में होता है।\n\n"
                "यह श्लोक केवल मृत्यु का नहीं, बल्कि **निर्भयता** का श्लोक है। हमारा अधिकतर तनाव इसलिए होता है क्योंकि हम अपने मूल्य को अस्थायी चीज़ों — पद, प्रशंसा या बाहरी सफलता — से जोड़ लेते हैं। "
                "जब भीतर के शाश्वत स्वरूप का बोध होता है, तो भय अपने आप कम होने लगता है।"
            ),
            "daily_life": "आज जब कोई आलोचना या नुकसान आपको विचलित करे, तो खुद को याद दिलाएँ कि बाहरी परिस्थिति बदल सकती है, पर आपका आंतरिक शांत स्वरूप अडिग है।",
            "reflection": "बचपन से आज तक आपके शरीर और परिस्थितियाँ सब बदल गईं, पर आपके भीतर वह कौन-सा साक्षी भाव है जो हमेशा एक-सा रहा है?",
        },
        "mr": {
            "explanation": (
                "जीवनातील प्रत्येक बदलत्या भूमिकेमागे आणि विचारांमागे एक शांत, शाश्वत साक्षी असतो — **आत्मा**. "
                "श्रीकृष्ण सांगतात की आपले खरे अस्तित्व कधीच जन्माला येत नाही आणि कधीच नष्ट होत नाही; बदल फक्त बाह्य शरीरात व परिस्थितीत होतो.\n\n"
                "हा श्लोक केवळ मृत्यूबद्दल नाही तर **निर्भयतेबद्दल** आहे. आपण स्वतःचे मूल्य तात्पुरत्या पद, प्रतिष्ठा किंवा यश-अपयशाशी जोडतो म्हणून आपल्याला भीती वाटते. "
                "आपला मूळ गाभा अविनाशी आहे ही जाणीव मनाला प्रचंड धैर्य देते."
            ),
            "daily_life": "आज एखादी टीका किंवा नुकसान मनाला लागले, तर त्या तात्पुरत्या घटनेला तुमच्या मूळ अस्तित्वापासून वेगळे करून शांतपणे पाहा.",
            "reflection": "लहानपणापासून आजपर्यंत सर्व काही बदलले, पण तुमच्या आत असा कोणता शांत साक्षी आहे जो कायम तसाच राहिला आहे?",
        },
        "gu": {
            "explanation": (
                "જીવનના દરેક બદલાતા સંજોગો અને ચિંતાઓની અંદર એક શાંત, અવિનાશી ચેતના છે — **આત્મા**. "
                "શ્રીકૃષ્ણ અર્જુનને યાદ અપાવે છે કે આપણું સાચું સ્વરૂપ ક્યારેય જન્મતું નથી અને મરતું પણ નથી; પરિવર્તન માત્ર બાહ્ય શરીર અને પરિસ્થિતિમાં થાય છે.\n\n"
                "આ શ્લોક માત્ર મૃત્યુનો નહીં પણ **નિર્ભયતા** નો શ્લોક છે. જ્યારે આપણે પોતાની કિંમત માત્ર કામચલાઉ પદ કે પરિણામો સાથે જોડીએ છીએ ત્યારે ડર લાગે છે. "
                "ભીતરના શાશ્વત સ્વરૂપની સમજ મનને અડગ હિંમત આપે છે."
            ),
            "daily_life": "આજે કોઈ ટીકા કે નુકસાન મનને અસર કરે, ત્યારે તે કામચલાઉ ઘટનાને તમારા મૂળ શાંત સ્વરૂપથી અલગ કરીને જુઓ.",
            "reflection": "બાળપણથી આજ સુધી બધું બદલાઈ ગયું, છતાં તમારી અંદર એ કઈ શાંત જાગૃતિ છે જે હંમેશા એકસરખી રહી છે?",
        },
    },
    "BG 2.22": {
        "en": {
            "explanation": (
                "Using one of the gentlest metaphors in world literature, Krishna compares transitions and even death to **changing worn-out clothes for fresh ones**.\n\n"
                "We rarely grieve when we outgrow an old shirt — we recognise it served its season and move forward. In daily life too, clinging to expired roles, "
                "old grudges, or yesterday's identity creates unnecessary suffering. Growth requires gracefully letting go of what has completed its purpose."
            ),
            "daily_life": "Identify one outdated habit, grudge, or expectation you've been carrying like a worn-out garment, and consciously let it go today.",
            "reflection": "What old chapter in your life has already served its purpose and is quietly asking to be released?",
        },
        "hi": {
            "explanation": (
                "विश्व साहित्य की सबसे कोमल उपमा देते हुए श्रीकृष्ण जीवन के बड़े परिवर्तनों और मृत्यु की तुलना **पुराने वस्त्र बदलकर नए वस्त्र पहनने** से करते हैं।\n\n"
                "जब कोई पुराना कपड़ा फट जाता है तो हम शोक नहीं करते — हम समझते हैं कि उसका समय पूरा हो गया। दैनिक जीवन में भी पुरानी शिकायतों, "
                "बीते समय की पहचान या व्यर्थ आदतों से चिपके रहना ही दुख बढ़ाता है। आगे बढ़ने के लिए जो पूरा हो चुका है उसे सहजता से छोड़ना आवश्यक है।"
            ),
            "daily_life": "आज अपनी किसी एक पुरानी शिकायत या ऐसी आदत को पहचानें जिसका समय पूरा हो चुका है, और उसे सहज भाव से छोड़ दें।",
            "reflection": "आपके जीवन का कौन-सा पुराना अध्याय अपना उद्देश्य पूरा कर चुका है जिसे अब शांत मन से विदा करने का समय है?",
        },
        "mr": {
            "explanation": (
                "श्रीकृष्ण जीवनातील मोठ्या बदलांची आणि मृत्यूची तुलना **जुनी वस्त्रे सोडून नवी वस्त्रे परिधान करण्याशी** करतात.\n\n"
                "जुने कपडे वापरून झाल्यावर आपण त्यांचा शोक करत नाही. तसेच जीवनातही ज्या जुन्या सवयी, राग किंवा कालबाह्य भूमिका पूर्ण झाल्या आहेत, "
                "त्यांना धरून ठेवल्यानेच दुःख वाढते. सहजतेने जुने सोडणे हीच प्रगतीची गुरुकिल्ली आहे."
            ),
            "daily_life": "आज एखादा जुना राग किंवा कालबाह्य अपेक्षा ओळखा आणि जुन्या वस्त्राप्रमाणे ती मनातून शांतपणे सोडून द्या.",
            "reflection": "तुमच्या आयुष्यातील कोणती जुनी गोष्ट आता पूर्ण झाली आहे आणि तिला शांतपणे निरोप देण्याची गरज आहे?",
        },
        "gu": {
            "explanation": (
                "શ્રીકૃષ્ણ જીવનના મોટા પરિવર્તનો અને મૃત્યુની સરખામણી **જૂનાં વસ્ત્રો બદલીને નવાં વસ્ત્રો પહેરવા** સાથે કરે છે.\n\n"
                "જેમ જૂનાં કપડાંનો સમય પૂરો થતાં આપણે તેનો શોક નથી કરતા, તેમ જીવનમાં પણ જૂની ફરિયાદો, ભૂતકાળના દુઃખ કે નિરર્થક આદતોને પકડી રાખવાથી જ પીડા વધે છે. "
                "જેનો સમય પૂરો થયો છે તેને સહજતાથી છોડવું એ જ સાચો વિકાસ છે."
            ),
            "daily_life": "આજે કોઈ એક જૂની ફરિયાદ કે આદતને ઓળખો જેનો સમય પૂરો થઈ ગયો છે અને તેને શાંતિથી મનમાંથી મુક્ત કરો.",
            "reflection": "તમારા જીવનનો કયો જૂનો અધ્યાય હવે પૂરો થઈ ચૂક્યો છે જેને સહજતાથી છોડી દેવાનો સમય આવી ગયો છે?",
        },
    },
    "BG 2.56": {
        "en": {
            "explanation": (
                "Krishna defines true inner maturity (*sthita-prajña* — steady wisdom) not by how much you know, "
                "but by how you stay **grounded in both setbacks and applause**.\n\n"
                "Notice the three quiet thieves of peace he names: **attachment** (*rāga* — clinging to praise), **fear** (*bhaya* — dreading loss), "
                "and **anger** (*krodha* — lashing out when things don't go your way). Steady wisdom doesn't make you cold or emotionless; "
                "it makes you like a deep ocean whose surface may ripple while its depths remain calm."
            ),
            "daily_life": "Notice today if praise inflates you or criticism deflates you — take one slow breath and return to a calm, balanced center.",
            "reflection": "Between clinging, fear, and anger, which one most often shakes your calm during a normal week?",
        },
        "hi": {
            "explanation": (
                "श्रीकृष्ण सच्ची परिपक्वता (*स्थितप्रज्ञ*) की पहचान ज्ञान की मात्रा से नहीं, बल्कि **सुख और दुख दोनों में मन के संतुलन** से बताते हैं।\n\n"
                "वे शांति चुराने वाले तीन सूक्ष्म कारण गिनवाते हैं — **राग** (प्रशंसा से चिपकना), **भय** (खोने का डर), और **क्रोध** (मनचाहा न होने पर उबल पड़ना)। "
                "स्थितप्रज्ञ होने का अर्थ भावशून्य होना नहीं, बल्कि उस गहरे समुद्र की तरह होना है जिसकी सतह पर लहरें होने पर भी भीतर शांति बनी रहती है।"
            ),
            "daily_life": "आज यदि कोई प्रशंसा करे या आलोचना करे, तो दोनों स्थितियों में तुरंत प्रतिक्रिया देने के बजाय एक गहरी साँस लेकर संतुलन बनाए रखें।",
            "reflection": "राग, भय और क्रोध — इन तीनों में से कौन-सा भाव इस सप्ताह आपकी मानसिक शांति को सबसे अधिक हिलाता है?",
        },
        "mr": {
            "explanation": (
                "श्रीकृष्ण खऱ्या परिपक्वतेची (*स्थितप्रज्ञ*) व्याख्या सुख-दुःखात **मनाचा समतोल टिकवणे** अशी करतात.\n\n"
                "ते शांतता हिरावून घेणारे तीन शत्रू सांगतात — **आसक्ती**, **भीती** आणि **राग**. स्थितप्रज्ञ असणे म्हणजे भावनाशून्य होणे नव्हे, "
                "तर खोल समुद्राप्रमाणे वर लाटा असल्या तरी आत शांत राहणे होय."
            ),
            "daily_life": "आज कौतुक असो वा टीका, लगेच प्रतिक्रिया न देता एक शांत श्वास घेऊन मनाचा समतोल टिकवा.",
            "reflection": "आसक्ती, भीती आणि राग यापैकी कोणती भावना तुमची शांतता सर्वाधिक बिघडवते?",
        },
        "gu": {
            "explanation": (
                "શ્રીકૃષ્ણ સાચી પરિપક્વતા (*સ્થિતપ્રજ્ઞ*) ની ઓળખ સુખ અને દુઃખ બંનેમાં **મનનું સંતુલન જાળવવું** એવી આપે છે.\n\n"
                "તેઓ શાંતિ છીનવી લેતા ત્રણ કારણો જણાવે છે — **આસક્તિ**, **ભય** અને **ક્રોધ**. સ્થિતપ્રજ્ઞ થવાનો અર્થ લાગણીશૂન્ય થવું નહીં, "
                "પણ ઊંડા સમુદ્ર જેવા બનવું — જ્યાં ઉપર મોજાં હોય છતાં ભીતર શાંતિ અકબંધ રહે છે."
            ),
            "daily_life": "આજે વખાણ થાય કે ટીકા, તરત પ્રતિક્રિયા આપવાને બદલે એક ઊંડો શ્વાસ લઈને મનનું સંતુલન જાળવો.",
            "reflection": "આસક્તિ, ભય અને ક્રોધમાંથી કઈ ભાવના તમારી રોજિંદી શાંતિને સૌથી વધુ અસર કરે છે?",
        },
    },
    "BG 2.62": {
        "en": {
            "explanation": (
                "This verse is ancient psychology at its sharpest: Krishna traces **anger** all the way back to its quiet seed — **obsessive rumination**.\n\n"
                "When we keep replaying a desire, slight, or expectation in our head (*dhyāyataḥ*), attachment forms; attachment hardens into craving (*kāma*); "
                "and whenever craving meets an obstacle, it instantly erupts as anger (*krodha*). Trying to suppress anger at the moment of explosion is hard — "
                "noticing the mental replay *early* is where real mastery begins."
            ),
            "daily_life": "Catch yourself the next time you replay an irritating conversation in your head. Interrupt the loop early with a short walk, water, or a shift in focus.",
            "reflection": "What recurring thought or expectation tends to quietly build up before you lose your temper?",
        },
        "hi": {
            "explanation": (
                "यह श्लोक प्राचीन मनोविज्ञान का अद्भुत विश्लेषण है: श्रीकृष्ण **क्रोध** की जड़ उसके सबसे सूक्ष्म बीज — **बार-बार एक ही विचार में उलझे रहने** — में दिखाते हैं।\n\n"
                "जब हम किसी इच्छा या अपेक्षा के बारे में लगातार सोचते रहते हैं, तो उससे आसक्ति बढ़ती है; आसक्ति प्रबल कामना बनती है; और कामना में थोड़ी-सी बाधा आते ही वह क्रोध में बदल जाती है। "
                "गुस्सा फूटने के बाद रोकना कठिन है, पर मन के उस शुरुआती विचार-चक्र को पहचान लेना ही असली समझदारी है।"
            ),
            "daily_life": "आज जब भी कोई पुरानी बात या चिढ़ मन में बार-बार घूमने लगे, तो उसे वहीं पहचानकर ध्यान किसी सार्थक काम या गहरी साँस पर ले जाएँ।",
            "reflection": "गुस्सा आने से ठीक पहले अक्सर कौन-सा विचार या अपेक्षा आपके मन में बार-बार घूमती रहती है?",
        },
        "mr": {
            "explanation": (
                "हा श्लोक मनाचे अचूक मानसशास्त्र सांगतो: श्रीकृष्ण **रागाचे** मूळ एकाच गोष्टीचा सतत विचार करत राहण्यात दाखवतात.\n\n"
                "एखाद्या अपेक्षेचा सतत ध्यास घेतल्याने आसक्ती निर्माण होते, आसक्तीतून तीव्र इच्छा बनते आणि त्या इच्छेत अडथळा आला की क्षणात राग येतो. "
                "राग आल्यावर तो आवरण्यापेक्षा मनातील विचारचक्र सुरुवातीलाच ओळखणे अधिक सोपे असते."
            ),
            "daily_life": "आज एखादा त्रासदायक विचार मनात पुन्हा पुन्हा येऊ लागला की लगेच थांबा, पाणी प्या आणि लक्ष दुसरीकडे वळवा.",
            "reflection": "राग येण्यापूर्वी कोणता विचार किंवा अपेक्षा तुमच्या मनात वारंवार घोळत असते?",
        },
        "gu": {
            "explanation": (
                "આ શ્લોક માનવ મનનું અદ્ભુત મનોવિજ્ઞાન દર્શાવે છે: શ્રીકૃષ્ણ **ક્રોધ** નું મૂળ એક જ વાતનું સતત ચિંતન કરવામાં બતાવે છે.\n\n"
                "કોઈ ઈચ્છા કે અપેક્ષા વિશે વારંવાર વિચારવાથી આસક્તિ જન્મે છે, આસક્તિમાંથી કામના બને છે અને તેમાં અડચણ આવતાં જ ક્રોધ ફૂટી નીકળે છે. "
                "ગુસ્સો આવ્યા પછી રોકવો અઘરો છે, પરંતુ મનના એ વિચારચક્રને શરૂઆતમાં જ પકડી લેવું એ સાચી કુશળતા છે."
            ),
            "daily_life": "આજે કોઈ ચીડ કે જૂની વાત મનમાં વારંવાર ઘૂમે, તો તરત તેને ઓળખીને ઊંડો શ્વાસ લો અને ધ્યાન બીજા કામ તરફ વાળો.",
            "reflection": "ગુસ્સો આવતા પહેલાં કયો વિચાર કે અપેક્ષા તમારા મનમાં વારંવાર ચાલતી રહે છે?",
        },
    },
    "BG 4.7": {
        "en": {
            "explanation": (
                "One of the most hopeful promises in Indian spirituality: whenever values erode and unfairness seems to dominate, "
                "**dharma** (moral balance and truth) inevitably renews itself.\n\n"
                "Beyond cosmic assurance, this verse carries a personal call: dharma doesn't only renew from outside — it renews every time "
                "an ordinary person chooses honesty over convenience, courage over silence, and fairness over ego."
            ),
            "daily_life": "Choose one small act of integrity today — keeping a quiet promise, speaking fairly, or standing up kindly for what is right.",
            "reflection": "Where in your own daily circle can you be a quiet force for fairness and dharma today?",
        },
        "hi": {
            "explanation": (
                "भारतीय आध्यात्मिक परंपरा का सबसे आशावान वचन: जब-जब मूल्यों का ह्रास होता है और अन्याय बढ़ता दिखता है, तब-तब **धर्म** (सत्य और संतुलन) पुनः जागृत होता है।\n\n"
                "यह केवल बाहरी आशा नहीं, बल्कि हमारे अपने भीतर का आह्वान भी है — धर्म हर उस क्षण पुनर्जीवित होता है जब कोई साधारण व्यक्ति सुविधा के बजाय ईमानदारी, "
                "डर के बजाय साहस और अहंकार के बजाय न्याय का चुनाव करता है।"
            ),
            "daily_life": "आज एक छोटा-सा ईमानदारी या करुणा का कार्य चुनें — अपना दिया वचन निभाना, निष्पक्ष बात कहना या किसी की निःस्वार्थ सहायता करना।",
            "reflection": "अपने परिवार या कार्यक्षेत्र में आज आप धर्म और संतुलन के छोटे-से वाहक कैसे बन सकते हैं?",
        },
        "mr": {
            "explanation": (
                "भारतीय तत्त्वज्ञानातील हे सर्वात आशादायक आश्वासन आहे: जेव्हा जेव्हा नीतिमूल्ये ढासळतात आणि अन्याय वाढतो, तेव्हा **धर्म** पुन्हा नव्याने उभा राहतो.\n\n"
                "या श्लोकाचा वैयक्तिक अर्थही तितकाच महत्त्वाचा आहे — जेव्हा आपण सोयीपेक्षा प्रामाणिकपणा आणि स्वार्थापेक्षा न्याय निवडतो, तेव्हा आपल्या कृतीतूनच धर्माचे रक्षण होते."
            ),
            "daily_life": "आज कोणतेही एक छोटे पण प्रामाणिक कृत्य निवडा — दिलेला शब्द पाळणे किंवा योग्य गोष्टीची बाजू शांतपणे घेणे.",
            "reflection": "तुमच्या दैनंदिन जीवनात आज तुम्ही सत्याची आणि न्यायाची बाजू कशी बळकट करू शकता?",
        },
        "gu": {
            "explanation": (
                "ભારતીય આધ્યાત્મિકતાનું આ સૌથી આશાસ્પદ વચન છે: જ્યારે જ્યારે મૂલ્યો ઘટે છે અને અન્યાય વધે છે, ત્યારે ત્યારે **ધર્મ** ફરીથી જાગૃત થાય છે.\n\n"
                "આ માત્ર બાહ્ય આશ્વાસન નથી પણ વ્યક્તિગત પ્રેરણા પણ છે — જ્યારે પણ આપણે સગવડ કરતાં પ્રામાણિકતા અને અહંકાર કરતાં ન્યાય પસંદ કરીએ છીએ, ત્યારે ધર્મનું રક્ષણ થાય છે."
            ),
            "daily_life": "આજે એક નાનું પણ સાચું કર્મ પસંદ કરો — આપેલું વચન નિભાવવું કે શાંતિથી સાચાનો પક્ષ લેવો.",
            "reflection": "તમારા પરિવાર કે કાર્યસ્થળમાં આજે તમે પ્રામાણિકતા અને ધર્મનું ઉદાહરણ કેવી રીતે બની શકો?",
        },
    },
    "BG 6.5": {
        "en": {
            "explanation": (
                "Read this when you feel stuck waiting for outside circumstances or other people to fix how you feel. "
                "Krishna gives the ultimate empowerment verse: **lift yourself by yourself** — because your own mind can be your greatest ally or your sharpest saboteur.\n\n"
                "An untrained mind magnifies small worries into crises and talks you out of good habits. A gently guided mind turns setbacks into stepping stones. "
                "Self-mastery isn't harsh self-criticism; it is becoming a loyal, encouraging friend to yourself."
            ),
            "daily_life": "Notice your inner self-talk once today. If it sounds harsh or defeatist, rephrase it the way you would speak to a close friend you genuinely want to see succeed.",
            "reflection": "In what area of your life is your mind acting as a friend right now, and where is it quietly acting like a critic?",
        },
        "hi": {
            "explanation": (
                "जब लगे कि बाहरी हालात या दूसरे लोग ही आपकी समस्या सुलझाएँगे, तब यह श्लोक अद्भुत आत्मबल देता है: "
                "**अपने मन से ही अपना उद्धार करो** — क्योंकि यही मन आपका सबसे बड़ा मित्र भी है और सबसे बड़ा शत्रु भी।\n\n"
                "अनियंत्रित मन छोटी चिंताओं को पहाड़ बना देता है और अच्छे संकल्पों से भटका देता है। लेकिन सधा हुआ मन कठिनाइयों को भी सीढ़ी बना लेता है। "
                "आत्म-उद्धार का अर्थ खुद को कोसना नहीं, बल्कि खुद का एक सच्चा और धैर्यवान मित्र बनना है।"
            ),
            "daily_life": "आज अपने भीतर के आत्म-संवाद पर ध्यान दें। यदि मन खुद की आलोचना करे, तो उससे वैसे ही प्रोत्साहन भरे स्वर में बात करें जैसे किसी प्रिय मित्र से करते हैं।",
            "reflection": "आज आपके जीवन के किस हिस्से में आपका मन आपका मित्र बना हुआ है और कहाँ वह अनजाने में बाधा बन रहा है?",
        },
        "mr": {
            "explanation": (
                "जेव्हा बाह्य परिस्थिती आपल्याला अडकवून ठेवल्यासारखी वाटते, तेव्हा हा श्लोक मोठे बळ देतो: **स्वतःच्या मनानेच स्वतःचा उद्धार करावा**, "
                "कारण आपले मनच आपला सर्वात मोठा मित्र किंवा शत्रू ठरते.\n\n"
                "अस्थिर मन लहान गोष्टींचा मोठा ताण करते, तर शांत व संयमित मन संकटांतूनही मार्ग काढते. स्वतःशी कठोर न वागता स्वतःचा विश्वासू मित्र होणे हाच खरा आत्मउद्धार आहे."
            ),
            "daily_life": "आज स्वतःशी बोलण्याची पद्धत तपासा — नकारात्मक विचारांऐवजी जसे जिवलग मित्राला धीर द्याल तसे स्वतःला धीर द्या.",
            "reflection": "तुमच्या आयुष्यातील कोणत्या बाबतीत तुमचे मन आज मित्र म्हणून सोबत आहे आणि कुठे ते अडथळा ठरत आहे?",
        },
        "gu": {
            "explanation": (
                "જ્યારે બહારના સંજોગો તમને અટકાવી રહ્યા હોય તેવું લાગે, ત્યારે આ શ્લોક અપાર આત્મબળ આપે છે: "
                "**પોતાના મનથી જ પોતાનો ઉદ્ધાર કરો** — કારણ કે તમારું મન જ તમારો સૌથી મોટો મિત્ર અને સૌથી મોટો શત્રુ છે.\n\n"
                "અનિયંત્રિત મન નાની ચિંતાઓને મોટી બનાવે છે, જ્યારે કેળવાયેલું મન મુશ્કેલીઓને પણ તક બનાવી દે છે. પોતાની ટીકા કરવાને બદલે પોતાના સાચા મિત્ર બનવું એ જ સાચો વિકાસ છે."
            ),
            "daily_life": "આજે તમારા મનના આંતરિક સંવાદ પર ધ્યાન આપો અને પોતાની સાથે એવી જ હિંમતથી વાત કરો જેવી તમે કોઈ ખાસ મિત્ર સાથે કરો.",
            "reflection": "તમારા જીવનમાં કઈ બાબતમાં તમારું મન આજે મિત્ર બનીને સાથ આપી રહ્યું છે અને ક્યાં તે અવરોધ બની રહ્યું છે?",
        },
    },
    "BG 6.26": {
        "en": {
            "explanation": (
                "If your mind wanders every 10 seconds when you try to focus or meditate, Krishna reassures you: **a wandering mind isn't failure — it's just the nature of the mind**.\n\n"
                "The practice isn't forcing your mind to never wander; the practice is **gently noticing and bringing it back**, again and again (*yato yato niścarati... tato niyamya*), "
                "without frustration. Every single time you catch a distraction and return to the present, you strengthen your inner steadiness."
            ),
            "daily_life": "Take 2 quiet minutes today to watch your breath. Whenever a thought pulls you away, smile inwardly and gently return — treat every return as a repetition at the gym for your mind.",
            "reflection": "What usually happens when you get distracted — do you beat yourself up, or can you gently guide your attention back?",
        },
        "hi": {
            "explanation": (
                "यदि ध्यान या पढ़ाई करते समय आपका मन हर 10 सेकंड में भटक जाता है, तो श्रीकृष्ण आपको आश्वस्त करते हैं: **मन का भटकना असफलता नहीं, उसका स्वभाव है**।\n\n"
                "अभ्यास यह नहीं कि मन कभी भटके ही नहीं — असली अभ्यास यह है कि जितनी बार वह भटके, बिना झल्लाए उसे **प्रेम और धैर्य से वापस ले आना**। "
                "हर बार जब आप भटके हुए मन को वापस वर्तमान में लाते हैं, आपकी एकाग्रता और भीतर की शांति और मजबूत होती है।"
            ),
            "daily_life": "आज केवल 2 मिनट शांत बैठकर अपनी साँस पर ध्यान दें। मन जितनी बार भटके, बिना गुस्सा किए उसे धीरे से वापस लाएँ।",
            "reflection": "जब आपका ध्यान भटकता है, तो क्या आप खुद पर चिढ़ते हैं या शांति से वापस काम पर लौट पाते हैं?",
        },
        "mr": {
            "explanation": (
                "ध्यान किंवा काम करताना मन वारंवार भटकते म्हणून निराश होऊ नका — श्रीकृष्ण सांगतात की **चंचलता हा मनाचा स्वभावच आहे**.\n\n"
                "मन कधीच भटकू नये असा अट्टहास करण्यापेक्षा, ते जिथे जिथे जाईल तिथून त्याला न रागावता **हळुवारपणे पुन्हा जागेवर आणणे** हाच खरा अभ्यास आहे."
            ),
            "daily_life": "आज फक्त २ मिनिटे शांत बसून श्वासावर लक्ष द्या; विचार भटकला की न चिडता शांतपणे पुन्हा श्वासावर परत या.",
            "reflection": "लक्ष विचलित झाल्यावर तुम्ही स्वतःवर चिडता की शांतपणे पुन्हा कामावर लक्ष केंद्रित करता?",
        },
        "gu": {
            "explanation": (
                "ધ્યાન કે કામ કરતી વખતે મન વારંવાર ભટકી જાય તો નિરાશ થવાની જરૂર નથી — શ્રીકૃષ્ણ કહે છે કે **ચંચળતા એ મનનો સ્વભાવ જ છે**.\n\n"
                "અભ્યાસ એ નથી કે મન ક્યારેય ભટકે જ નહીં; સાચો અભ્યાસ એ છે કે મન જ્યાં પણ જાય ત્યાંથી તેને અકળાયા વિના **શાંતિથી પાછું વાળી લાવવું**."
            ),
            "daily_life": "આજે માત્ર ૨ મિનિટ શાંત બેસીને શ્વાસ પર ધ્યાન આપો; વિચાર ભટકે તો ચીડાયા વિના હળવેથી ધ્યાન પાછું લાવો.",
            "reflection": "ધ્યાન ભટકી જાય ત્યારે તમે પોતાના પર અકળાઓ છો કે શાંતિથી ફરી વર્તમાનમાં પાછા ફરો છો?",
        },
    },
    "BG 12.13": {
        "en": {
            "explanation": (
                "When Arjuna asks what true spirituality looks like in everyday life, Krishna doesn't start with rituals or miracles — "
                "he starts with **character**: zero ill-will (*adveṣṭā*), warmth toward everyone (*maitraḥ*), compassion (*karuṇaḥ*), humility, and patience.\n\n"
                "A spiritual life is measured not by how loudly you speak about scripture, but by how safe, respected, and uplifted people feel around you."
            ),
            "daily_life": "Offer unexpected patience or warmth to one person today who usually tests your temper — without expecting anything back.",
            "reflection": "Who in your life right now could benefit most from a little extra gentleness and zero judgement from you?",
        },
        "hi": {
            "explanation": (
                "जब अर्जुन पूछते हैं कि सच्चा भक्त और आध्यात्मिक व्यक्ति कैसा होता है, तो श्रीकृष्ण किसी कठिन कर्मकांड से नहीं बल्कि **स्वभाव** से शुरुआत करते हैं: "
                "किसी से द्वेष न करना (*अद्वेष्टा*), सबके प्रति मित्रता और करुणा रखना, अहंकार से दूर रहना और क्षमाशील होना।\n\n"
                "आध्यात्मिकता की सच्ची कसौटी यह नहीं कि हम कितने श्लोक जानते हैं, बल्कि यह है कि हमारे आसपास लोग कितना शांत, सुरक्षित और सम्मानित महसूस करते हैं।"
            ),
            "daily_life": "आज किसी एक ऐसे व्यक्ति के प्रति अतिरिक्त धैर्य और विनम्रता दिखाएँ जिससे सामान्यतः आपका मन खिन्न हो जाता है।",
            "reflection": "आज आपके आसपास किस व्यक्ति को आपकी थोड़ी और करुणा व समझ की सबसे अधिक आवश्यकता है?",
        },
        "mr": {
            "explanation": (
                "खरा साधक कसा असतो हे सांगताना श्रीकृष्ण अवघड विधींपासून नव्हे तर **सद्गुणांपासून** सुरुवात करतात: "
                "कोणाचाही द्वेष न करणे, सर्वांशी मैत्री व करुणा ठेवणे, अहंकाररहित असणे आणि क्षमाशील राहणे.\n\n"
                "खऱ्या अध्यात्माची कसोटी आपण किती ग्रंथ वाचले यात नाही, तर आपल्या सहवासात इतरांना किती शांत आणि सुरक्षित वाटते यात आहे."
            ),
            "daily_life": "आज एखाद्या अवघड प्रसंगामध्ये राग न धरता शांतपणा आणि मैत्रीभाव दाखवून पाहा.",
            "reflection": "आज तुमच्या आजूबाजूच्या कोणत्या व्यक्तीला तुमच्या थोड्या अधिक समजूतदारपणाची गरज आहे?",
        },
        "gu": {
            "explanation": (
                "સાચો સાધક કેવો હોય તે સમજાવતાં શ્રીકૃષ્ણ કોઈ કઠિન ક્રિયાકાંડથી નહીં પણ **સ્વભાવ** થી શરૂઆત કરે છે: "
                "કોઈનો દ્વેષ ન કરવો, સૌ પ્રત્યે મૈત્રી અને કરુણા રાખવી, અહંકાર છોડવો અને ક્ષમાશીલ બનવું.\n\n"
                "સાચા અધ્યાત્મની ઓળખ એ નથી કે આપણે કેટલા શ્લોકો જાણીએ છીએ, પણ એ છે કે આપણી હાજરીમાં લોકો કેટલા શાંત અને સુરક્ષિત અનુભવે છે."
            ),
            "daily_life": "આજે કોઈ એક વ્યક્તિ પ્રત્યે વધારાની ધીરજ અને કરુણા બતાવો જેનાથી સામાન્ય રીતે તમને અકળામણ થાય છે.",
            "reflection": "આજે તમારા જીવનમાં કોને તમારી થોડી વધુ સહાનુભૂતિ અને પ્રેમની જરૂર છે?",
        },
    },
    "BG 18.66": {
        "en": {
            "explanation": (
                "At the close of 18 chapters of deep philosophy, Krishna gives his most reassuring embrace: "
                "when you have done your honest best and still feel crushed by guilt, perfectionism, or confusion, **let go of the heavy burden and trust — do not grieve (*mā śucaḥ*)**.\n\n"
                "Surrender (*śaraṇam*) here is not giving up responsibility; it is giving up the exhausting illusion that you alone carry the entire weight of the universe."
            ),
            "daily_life": "Before sleep tonight, mentally place one heavy worry you cannot fix overnight into trust — allow yourself to rest without guilt.",
            "reflection": "What heavy burden or past regret have you been carrying alone that you are ready to finally lay down?",
        },
        "hi": {
            "explanation": (
                "18 अध्यायों के गहन उपदेश के अंत में श्रीकृष्ण सबसे अधिक ढाढ़स बँधाने वाला आश्वासन देते हैं: "
                "जब आप अपना ईमानदार प्रयास कर चुके हों और फिर भी अपराधबोध या उलझन भारी लगे, तो **अनावश्यक बोझ छोड़ दो, शोक मत करो (*मा शुचः*)**।\n\n"
                "शरणागति का अर्थ कर्म छोड़ना नहीं है, बल्कि इस थका देने वाले भ्रम को छोड़ना है कि पूरे संसार का बोझ अकेले आपके कंधों पर है।"
            ),
            "daily_life": "आज रात सोने से पहले एक ऐसी बड़ी चिंता को, जिसे आप रातों-रात नहीं सुलझा सकते, विश्वास के साथ ईश्वर/प्रकृति को सौंपकर निश्चिंत होकर विश्राम करें।",
            "reflection": "ऐसा कौन-सा पुराना पश्चाताप या बोझ है जिसे अकेले ढोते-ढोते आप थक चुके हैं और अब छोड़ने का समय आ गया है?",
        },
        "mr": {
            "explanation": (
                "१८ अध्यायांच्या सखोल संवादानंतर श्रीकृष्ण सर्वात मोठा धीर देतात: प्रामाणिक प्रयत्न करूनही जेव्हा मन गोंधळलेले किंवा अपराधीपणाने जड होते, "
                "तेव्हा **सगळे ओझे बाजूला ठेवा आणि शोक करू नका (*मा शुचः*)**.\n\n"
                "शरणागती म्हणजे जबाबदारी टाळणे नव्हे, तर संपूर्ण जगाचा भार एकट्याने उचलण्याचा अट्टाहास सोडून विश्वासाने शांत होणे होय."
            ),
            "daily_life": "आज रात्री झोपण्यापूर्वी जी चिंता तुमच्या हातात नाही ती विश्वासाने सोडून द्या आणि शांत झोप घ्या.",
            "reflection": "कोणता जुना भार किंवा खंत तुम्ही एकटेच वाहत आहात जी आता शांतपणे खाली ठेवण्याची वेळ आली आहे?",
        },
        "gu": {
            "explanation": (
                "૧૮ અધ્યાયોના ઊંડા ઉપદેશના અંતે શ્રીકૃષ્ણ સૌથી મોટું આશ્વાસન આપે છે: પ્રામાણિક પ્રયાસ કર્યા પછી પણ જ્યારે મન મૂંઝવણ કે પસ્તાવાથી ભારે લાગે, "
                "ત્યારે **અકારણ ભાર છોડી દો અને શોક ન કરો (*મા શુચઃ*)**.\n\n"
                "શરણાગતિનો અર્થ જવાબદારી છોડવી નહીં, પરંતુ આખા વિશ્વનો ભાર એકલા પોતાના ખભા પર હોવાનો ભ્રમ છોડીને વિશ્વાસ રાખવો છે."
            ),
            "daily_life": "આજે રાત્રે સૂતા પહેલાં જે ચિંતાનો ઉકેલ અત્યારે તમારા હાથમાં નથી, તેને વિશ્વાસ સાથે છોડીને નિશ્ચિંત થઈને આરામ કરો.",
            "reflection": "એવો કયો જૂનો ભાર કે પસ્તાવો છે જેને એકલા ઊંચકીને તમે થાકી ગયા છો અને હવે મુક્ત કરવા માંગો છો?",
        },
    },
    "SHLOKA 1": {
        "en": {
            "explanation": (
                "**Asato Mā Sadgamaya** is one of India's most beloved universal prayers (from the *Brihadaranyaka Upanishad*). "
                "Notice it does not ask for wealth, victory over others, or comfort — it asks for three inner shifts:\n\n"
                "1. **From illusion to truth** (*asat → sat*): seeing clearly instead of living by ego or rumour.\n"
                "2. **From darkness to light** (*tamas → jyoti*): choosing clarity and kindness over confusion and anger.\n"
                "3. **From fear of decay to timeless awareness** (*mṛtyu → amṛtam*): grounding yourself in values that outlast temporary moods."
            ),
            "daily_life": "Before starting your morning routine today, whisper this prayer once and ask: 'Where can I choose clarity and truth over confusion today?'",
            "reflection": "In one situation you're facing this week, what would choosing 'light over darkness' look like in practice?",
        },
        "hi": {
            "explanation": (
                "**असतो मा सद्गमय** (बृहदारण्यक उपनिषद) भारत की सबसे प्रिय और सार्वभौमिक प्रार्थनाओं में से एक है। "
                "ध्यान दें कि इसमें धन, पद या किसी पर विजय नहीं माँगी गई — इसमें भीतर के तीन सुंदर रूपांतरण माँगे गए हैं:\n\n"
                "1. **असत्य से सत्य की ओर**: भ्रम और अहंकार से निकलकर सच्चाई को स्पष्ट देखना।\n"
                "2. **अंधकार से प्रकाश की ओर**: उलझन, आलस्य और क्रोध से निकलकर ज्ञान व करुणा चुनना।\n"
                "3. **मृत्यु (भय) से अमृत (निर्भयता) की ओर**: अस्थायी चिंताओं से ऊपर उठकर शाश्वत मूल्यों में टिकना।"
            ),
            "daily_life": "आज दिन की शुरुआत में इस प्रार्थना को एक बार शांत मन से दोहराएँ और तय करें कि आज किसी एक स्थिति में आप भ्रम नहीं, स्पष्ट सत्य चुनेंगे।",
            "reflection": "इस सप्ताह की किस परिस्थिति में 'अंधकार से प्रकाश की ओर' बढ़ने का अर्थ अधिक धैर्य और स्पष्टता चुनना होगा?",
        },
        "mr": {
            "explanation": (
                "**असतो मा सद्गमय** (बृहदारण्यक उपनिषद) ही भारतातील सर्वात लोकप्रिय प्रार्थना आहे. यात भौतिक सुख नव्हे तर अंतर्मनातील तीन सुंदर बदल मागितले आहेत:\n\n"
                "१. **असत्याकडून सत्याकडे** — भ्रम सोडून स्पष्ट सत्य पाहणे.\n"
                "२. **अंधाराकडून प्रकाशाकडे** — गोंधळ व रागातून शांत ज्ञानाकडे जाणे.\n"
                "३. **मृत्यूकडून अमृताकडे** — भीतीतून निर्भय व शाश्वत मूल्यांकडे वाटचाल करणे."
            ),
            "daily_life": "आज दिवसाची सुरुवात करताना ही प्रार्थना एकदा शांतपणे म्हणा आणि एका तरी निर्णयात पूर्ण स्पष्टता व सत्य निवडा.",
            "reflection": "या आठवड्यातील कोणत्या प्रसंगात 'अंधारातून प्रकाशाकडे' जाणे म्हणजे शांतपणा व विवेक निवडणे ठरेल?",
        },
        "gu": {
            "explanation": (
                "**અસતો મા સદ્ગમય** (બૃહદારણ્યક ઉપનિષદ) ભારતની સૌથી લોકપ્રિય સાર્વત્રિક પ્રાર્થના છે. તેમાં કોઈ ભૌતિક વસ્તુ નહીં પણ ભીતરના ત્રણ શુભ પરિવર્તનો માંગવામાં આવ્યા છે:\n\n"
                "૧. **અસત્યથી સત્ય તરફ** — ભ્રમ છોડીને સ્પષ્ટ સત્ય જોવું.\n"
                "૨. **અંધકારથી પ્રકાશ તરફ** — મૂંઝવણ અને ક્રોધમાંથી જ્ઞાન અને કરુણા તરફ વધવું.\n"
                "૩. **મૃત્યુથી અમૃત તરફ** — ડર છોડીને શાશ્વત મૂલ્યોમાં સ્થિર થવું."
            ),
            "daily_life": "આજે દિવસની શરૂઆતમાં આ પ્રાર્થના એકવાર શાંત મનથી બોલો અને કોઈ એક નિર્ણયમાં સ્પષ્ટ સત્ય અને ધીરજ પસંદ કરો.",
            "reflection": "આ અઠવાડિયાની કઈ પરિસ્થિતિમાં 'અંધકારથી પ્રકાશ તરફ' જવાનો અર્થ વધુ સમજણ અને શાંતિ પસંદ કરવી થશે?",
        },
    },
    "SHLOKA 2": {
        "en": {
            "explanation": (
                "**Sarve Bhavantu Sukhinaḥ** is one of humanity's widest blessings — it leaves nobody out. "
                "Instead of praying 'May only I and my circle prosper', it wishes happiness (*sukhinaḥ*), physical & mental health (*nirāmayāḥ*), "
                "goodness (*bhadrāṇi*), and freedom from suffering for **every single being**.\n\n"
                "Psychologically, wishing genuine well-being for others immediately dissolves envy, bitterness, and narrow comparison inside our own mind."
            ),
            "daily_life": "Silently wish genuine peace and good health to three people today — someone you love, a stranger you pass, and someone you find difficult.",
            "reflection": "How does your own mood shift when you pause comparison and sincerely wish well for others?",
        },
        "hi": {
            "explanation": (
                "**सर्वे भवन्तु सुखिनः** मानवता की सबसे उदार मंगल-कामना है — इसमें कोई भी छूटता नहीं है। "
                "केवल अपने या अपने परिवार के सुख की नहीं, बल्कि **सभी के सुख, आरोग्यता, शुभ दर्शन और दुख से मुक्ति** की प्रार्थना की गई है।\n\n"
                "जब हम सच्चे मन से सबका भला चाहते हैं, तो हमारे अपने भीतर की ईर्ष्या, तुलना और कड़वाहट तुरंत पिघलकर शांति में बदल जाती है।"
            ),
            "daily_life": "आज मन ही मन तीन लोगों के अच्छे स्वास्थ्य और शांति की कामना करें — एक प्रियजन, एक अनजान व्यक्ति, और कोई ऐसा व्यक्ति जिससे आपका मतभेद हो।",
            "reflection": "दूसरों के लिए सच्ची शुभकामना करने पर आपके अपने मन के हल्केपन में क्या अंतर महसूस होता है?",
        },
        "mr": {
            "explanation": (
                "**सर्वे भवन्तु सुखिनः** ही संपूर्ण विश्वासाठी केलेली अत्यंत उदार प्रार्थना आहे. यात केवळ स्वतःसाठी नव्हे, तर सर्वांसाठी सुख, निरोगी जीवन, "
                "चांगुलपणा आणि दुःखमुक्तीची कामना केली आहे.\n\n"
                "इतरांचे भले चिंतल्याने आपल्या स्वतःच्या मनातील मत्सर, तुलना आणि कटुता आपोआप कमी होते."
            ),
            "daily_life": "आज मनापासून तीन व्यक्तींसाठी चांगले आरोग्य व शांतता चिंता — एक आप्त, एक अनोळखी व्यक्ती आणि एक मतभेद असलेली व्यक्ती.",
            "reflection": "इतरांचे भले चिंतल्यावर तुमच्या स्वतःच्या मनात कोणती शांतता जाणवते?",
        },
        "gu": {
            "explanation": (
                "**સર્વે ભવન્તુ સુખિનઃ** એ સમગ્ર માનવજાત માટેની સૌથી ઉદાર મંગળકામના છે. તેમાં માત્ર પોતાના માટે નહીં, પણ સૌના સુખ, આરોગ્ય, "
                "શુભ દ્રષ્ટિ અને દુઃખમુક્તિની પ્રાર્થના છે.\n\n"
                "બીજાનું સાચા દિલથી ભલું ઈચ્છવાથી આપણા પોતાના મનની ઈર્ષ્યા, સરખામણી અને કડવાશ તરત ઓગળી જાય છે."
            ),
            "daily_life": "આજે મનમાં ત્રણ વ્યક્તિઓ માટે સાચા દિલથી શાંતિ અને આરોગ્યની પ્રાર્થના કરો — એક સ્વજન, એક અજાણી વ્યક્તિ અને એક એવી વ્યક્તિ જેની સાથે મતભેદ હોય.",
            "reflection": "બીજાનું ભલું ઈચ્છવાથી તમારા પોતાના મનની શાંતિમાં શું ફેરફાર અનુભવાય છે?",
        },
    },
    "SHLOKA 3": {
        "en": {
            "explanation": (
                "**Vasudhaiva Kuṭumbakam** (*The whole world is one family*, from the *Maha Upanishad*) begins with a sharp observation: "
                "only small-hearted thinking obsessively divides people into 'mine' and 'outsider'.\n\n"
                "For a generous, mature mind, shared humanity comes before narrow labels. In a noisy, polarized world, this shloka invites us to broaden our circle of empathy."
            ),
            "daily_life": "In one interaction today with someone from a different background or viewpoint, look for one shared human value before reacting to differences.",
            "reflection": "Where can you replace an 'us vs. them' habit with a wider, more generous perspective this week?",
        },
        "hi": {
            "explanation": (
                "**वसुधैव कुटुम्बकम्** (महोपनिषद) की शुरुआत एक तीखे सत्य से होती है: 'यह मेरा है, यह पराया है' — ऐसी गिनती संकीर्ण हृदय वाले करते हैं।\n\n"
                "उदार और परिपक्व हृदय के लिए पूरी धरती ही एक परिवार है। आज के बँटे हुए और तनावपूर्ण समय में यह श्लोक हमें संकीर्ण दायरे से निकलकर मानवता और सहानुभूति बढ़ाने की प्रेरणा देता है।"
            ),
            "daily_life": "आज किसी भिन्न विचार या पृष्ठभूमि वाले व्यक्ति से बात करते समय मतभेद देखने से पहले एक साझा मानवीय गुण पहचानें।",
            "reflection": "अपने व्यवहार में कहाँ आप 'अपना-पराया' के दायरे को थोड़ा और उदार बना सकते हैं?",
        },
        "mr": {
            "explanation": (
                "**वसुधैव कुटुम्बकम्** (महोपनिषद) सांगते की 'हा माझा, तो परका' असा विचार संकुचित मनाचे लोक करतात; विशाल मनासाठी संपूर्ण जगच एक कुटुंब आहे.\n\n"
                "आजच्या ध्रुवीकरणाच्या काळात हा श्लोक आपल्याला भेदभाव सोडून सहानुभूती आणि आपुलकी वाढवायला शिकवतो."
            ),
            "daily_life": "आज वेगळ्या विचारांच्या एखाद्या व्यक्तीशी बोलताना मतभेदांपेक्षा आपल्यातील समान माणुसकीवर लक्ष द्या.",
            "reflection": "तुमच्या दैनंदिन संवादात तुम्ही अधिक उदार आणि सर्वसमावेशक दृष्टिकोन कुठे आणू शकता?",
        },
        "gu": {
            "explanation": (
                "**વસુધૈવ કુટુમ્બકમ્** (મહોપનિષદ) કહે છે કે 'આ મારું છે અને આ પારકું છે' એવી ગણતરી સંકુચિત મનના લોકો કરે છે; ઉદાર હૃદય માટે આખી પૃથ્વી જ એક પરિવાર છે.\n\n"
                "આજના ભાગલા પાડતા સમયમાં આ શ્લોક આપણને ભેદભાવ ભૂલીને સહાનુભૂતિ અને આત્મીયતા વધારવાની પ્રેરણા આપે છે."
            ),
            "daily_life": "આજે કોઈ અલગ વિચારધારા ધરાવતી વ્યક્તિ સાથે વાત કરતી વખતે મતભેદ પહેલાં સમાન માનવતા પર ધ્યાન આપો.",
            "reflection": "તમારા રોજિંદા વ્યવહારમાં તમે 'મારું-પારકું' ની ભાવના ઘટાડીને વધુ ઉદારતા ક્યાં લાવી શકો?",
        },
    },
    "SHLOKA 4": {
        "en": {
            "explanation": (
                "**Satyameva Jayate** (*Truth alone triumphs*, from the *Mundaka Upanishad*) is India's national motto — yet its deeper meaning is profoundly personal.\n\n"
                "Shortcuts and half-truths may appear to win in the short run, but they constantly require more lies to sustain them. "
                "Truth aligns with reality itself, so it stands effortlessly over time and brings quiet inner peace."
            ),
            "daily_life": "Speak one honest, gentle truth today instead of taking a convenient shortcut or white lie.",
            "reflection": "Where in your life right now would complete honesty feel harder for five minutes, yet bring peace for months?",
        },
        "hi": {
            "explanation": (
                "**सत्यमेव जयते** (मुण्डक उपनिषद) भारत का राष्ट्रीय आदर्श वाक्य है, और इसका अर्थ हमारे व्यक्तिगत जीवन के लिए भी उतना ही गहरा है।\n\n"
                "झूठ या शॉर्टकट थोड़े समय के लिए जीतते दिख सकते हैं, पर उन्हें टिकाए रखने के लिए बार-बार नए झूठ और तनाव की जरूरत पड़ती है। "
                "सत्य वास्तविकता के साथ जुड़ा होता है, इसलिए अंततः वही टिकता है और भीतर निश्चिंत शांति देता है।"
            ),
            "daily_life": "आज किसी छोटी सुविधा के लिए टालमटोल या आधा सच बोलने के बजाय विनम्रता के साथ सीधा सत्य बोलें।",
            "reflection": "किस एक बात में सच्चाई स्वीकार करना आज थोड़ा कठिन लग सकता है, पर आगे चलकर वही सबसे बड़ी शांति देगा?",
        },
        "mr": {
            "explanation": (
                "**सत्यमेव जयते** (मुण्डक उपनिषद) हे भारताचे ब्रीदवाक्य असले तरी त्याचा संदेश दैनंदिन जीवनासाठी अत्यंत मोलाचा आहे.\n\n"
                "खोटेपणा किंवा शॉर्टकट तात्पुरते यश देतात, पण ते टिकवण्यासाठी सतत ताण येतो. सत्य वास्तवाशी जोडलेले असल्याने शेवटी तेच जिंकते आणि मनःशांती देते."
            ),
            "daily_life": "आज सोयीसाठी अर्धसत्य सांगण्याऐवजी नम्रपणे पण स्पष्ट सत्य मांडा.",
            "reflection": "कोणत्या एका गोष्टीत आज सत्य स्वीकारणे थोडे अवघड वाटले तरी दीर्घकाळ शांतता देईल?",
        },
        "gu": {
            "explanation": (
                "**સત્યમેવ જયતે** (મુણ્ડક ઉપનિષદ) ભારતનું રાષ્ટ્રીય સૂત્ર છે અને વ્યક્તિગત જીવન માટે પણ એટલું જ પ્રેરણાદાયી છે.\n\n"
                "અસત્ય કે શોર્ટકટ થોડા સમય માટે જીતતા દેખાય છે, પણ તેમને ટકાવી રાખવા સતત તણાવ રહે છે. સત્ય વાસ્તવિકતા સાથે જોડાયેલું હોવાથી અંતે એ જ જીતે છે અને સાચી શાંતિ આપે છે."
            ),
            "daily_life": "આજે સગવડ માટે અર્ધસત્ય બોલવાને બદલે વિનમ્રતાપૂર્વક સાચી વાત કહો.",
            "reflection": "કઈ એક બાબતમાં આજે સત્ય સ્વીકારવું થોડું અઘરું લાગે પણ લાંબા ગાળે સૌથી વધુ શાંતિ આપશે?",
        },
    },
    "SHLOKA 5": {
        "en": {
            "explanation": (
                "The **Gāyatrī Mantra** (from the *Rigveda*) is revered as a universal prayer for **clarity of intellect** (*dhiyo yo naḥ pracodayāt*). "
                "Notice the pronoun *naḥ* ('our', not just 'my') — it asks the radiant source of light to awaken wise discernment in **all** of us.\n\n"
                "Rather than asking for external possessions, it asks for the one gift that guides every other decision in life: a bright, clear, unclouded mind."
            ),
            "daily_life": "Pause for 60 seconds before your busiest work block today, repeat the Gayatri Mantra slowly 3 times, and ask for clarity before making decisions.",
            "reflection": "What decision on your mind right now needs less rushing and more calm clarity?",
        },
        "hi": {
            "explanation": (
                "**गायत्री मंत्र** (ऋग्वेद) को सद्बुद्धि और स्पष्ट विवेक की सर्वोत्तम प्रार्थना माना गया है। "
                "ध्यान दें इसमें *नः* ('हमारी', केवल 'मेरी' नहीं) शब्द आता है — अर्थात् हम उस तेजस्वी प्रकाश से प्रार्थना करते हैं कि वह **हम सबकी बुद्धि को शुभ मार्ग पर प्रेरित करे**।\n\n"
                "जब बुद्धि स्पष्ट और शांत होती है, तो जीवन के हर निर्णय में अपने आप सही दिशा मिल जाती है।"
            ),
            "daily_life": "आज अपने सबसे व्यस्त काम को शुरू करने से पहले 1 मिनट रुककर 3 बार शांत भाव से गायत्री मंत्र का स्मरण करें और स्पष्टता के साथ काम आरंभ करें।",
            "reflection": "आज कौन-सा निर्णय है जिसमें जल्दबाजी के बजाय थोड़ी और शांत स्पष्टता की आवश्यकता है?",
        },
        "mr": {
            "explanation": (
                "**गायत्री मंत्र** (ऋग्वेद) ही सद्बुद्धी आणि स्पष्ट विवेकासाठी केलेली श्रेष्ठ प्रार्थना आहे. यात केवळ स्वतःसाठी नव्हे तर *नः* — म्हणजेच **आपल्या सर्वांच्या** बुद्धीला योग्य दिशा मिळावी अशी प्रार्थना आहे.\n\n"
                "बुद्धी शांत व स्पष्ट असली की जीवनातील प्रत्येक निर्णय योग्य दिशेने जातो."
            ),
            "daily_life": "आज दिवसाचे महत्त्वाचे काम सुरू करण्यापूर्वी १ मिनिट शांत बसून ३ वेळा गायत्री मंत्राचे स्मरण करा.",
            "reflection": "सध्याच्या कोणत्या निर्णयात घाई करण्यापेक्षा शांत विवेकाची अधिक गरज आहे?",
        },
        "gu": {
            "explanation": (
                "**ગાયત્રી મંત્ર** (ઋગ્વેદ) એ સદ્બુદ્ધિ અને સ્પષ્ટ વિવેક માટેની શ્રેષ્ઠ પ્રાર્થના છે. તેમાં માત્ર મારી નહીં પરંતુ *નઃ* — એટલે કે **આપણા સૌની** બુદ્ધિ શુભ માર્ગે પ્રેરિત થાય તેવી પ્રાર્થના છે.\n\n"
                "જ્યારે બુદ્ધિ શાંત અને સ્પષ્ટ હોય, ત્યારે જીવનના દરેક નિર્ણયમાં સાચી દિશા આપમેળે મળી જાય છે."
            ),
            "daily_life": "આજે તમારું મહત્વનું કામ શરૂ કરતાં પહેલાં ૧ મિનિટ શાંતિથી ૩ વાર ગાયત્રી મંત્રનું સ્મરણ કરો.",
            "reflection": "તમારા કયા નિર્ણયમાં ઉતાવળ કરવાને બદલે થોડી વધુ શાંત સ્પષ્ટતાની જરૂર છે?",
        },
    },
    "SHLOKA 6": {
        "en": {
            "explanation": (
                "**Saha Nāvavatu** (from the *Katha* & *Taittiriya Upanishads*) is the timeless peace invocation spoken before learning together. "
                "It models the healthiest relationship between teacher and student, parent and child, or teammates: *May we be nourished together, work with energy together, "
                "let our learning shine, and may we never carry resentment toward one another (*mā vidviṣāvahai*).* \n\n"
                "Real learning flourishes in collaboration and mutual respect — never in ego clashes or rivalry."
            ),
            "daily_life": "Before a team meeting or study session today, intentionally set the tone of shared curiosity instead of proving who is right.",
            "reflection": "In which relationship (family, work, or learning) would letting go of ego make collaboration immediately joyful?",
        },
        "hi": {
            "explanation": (
                "**सह नाववतु** (कठ एवं तैत्तिरीय उपनिषद) साथ मिलकर सीखने से पहले बोला जाने वाला अत्यंत सुंदर शांति-मंत्र है। "
                "यह गुरु-शिष्य, माता-पिता व बच्चों, या सहकर्मियों के बीच सबसे स्वस्थ संबंध का आदर्श रखता है: हम साथ बढ़ें, साथ प्रयास करें, हमारा ज्ञान प्रकाशमान हो और **हमारे बीच कभी द्वेष न हो (*मा विद्विषावहै*)**।\n\n"
                "सच्चा ज्ञान अहंकार या होड़ में नहीं, बल्कि आपसी सम्मान और सहयोग में खिलता है।"
            ),
            "daily_life": "आज किसी मीटिंग, परिवार की बातचीत या अध्ययन में खुद को सही साबित करने के बजाय साथ मिलकर समाधान खोजने का भाव रखें।",
            "reflection": "किस रिश्ते या टीम में थोड़ा-सा अहंकार छोड़ने से सहयोग तुरंत सहज और आनंददायक बन सकता है?",
        },
        "mr": {
            "explanation": (
                "**सह नाववतु** (कठ व तैत्तिरीय उपनिषद) हा एकत्र शिकण्यापूर्वी म्हणायचा सुंदर शांतिमंत्र आहे. आपण सोबत वाढूया, सोबत प्रयत्न करूया, "
                "आपले ज्ञान तेजस्वी होवो आणि **आपल्यात कधीही द्वेष निर्माण न होवो**, हीच याची मूळ भावना आहे."
            ),
            "daily_life": "आज कुटुंबात किंवा कामाच्या ठिकाणी वादाऐवजी एकत्र शिकण्याचा आणि सहकार्याचा दृष्टिकोन ठेवा.",
            "reflection": "कोणत्या नात्यात किंवा टीममध्ये अहंकार बाजूला ठेवल्यास संवाद अधिक सुंदर होऊ शकतो?",
        },
        "gu": {
            "explanation": (
                "**સહ નાવવતુ** (કઠ અને તૈત્તિરીય ઉપનિષદ) એ સાથે મળીને શીખતા પહેલાં બોલાતો સુંદર શાંતિમંત્ર છે. આપણે સાથે આગળ વધીએ, "
                "સાથે પુરુષાર્થ કરીએ, આપણું જ્ઞાન તેજસ્વી બને અને **આપણી વચ્ચે ક્યારેય દ્વેષ ન થાય**, એ જ આ મંત્રનો સાર છે."
            ),
            "daily_life": "આજે કોઈ મીટિંગ કે પરિવારની ચર્ચામાં પોતાને સાચા સાબિત કરવાને બદલે સાથે મળીને ઉકેલ શોધવાનો ભાવ રાખો.",
            "reflection": "કયા સંબંધ કે ટીમમાં થોડો અહંકાર છોડવાથી સહકાર તરત સરળ અને આનંદદાયક બની શકે?",
        },
    },
    "SHLOKA 7": {
        "en": {
            "explanation": (
                "**Vidyā Dadāti Vinayam** (*True knowledge brings humility*) from the *Hitopadeśa* maps the complete chain of genuine success: "
                "real learning makes you humble (*vinaya*), humility earns competence and trust (*pātratā*), competence brings honest prosperity (*dhana*), "
                "and prosperity used with dharma brings lasting happiness (*sukham*).\n\n"
                "If knowledge makes someone arrogant, they have collected information — not yet wisdom."
            ),
            "daily_life": "Listen deeply to someone more junior or less experienced today — true competence never needs to boast.",
            "reflection": "Think of the wisest mentor you've ever met: what made their humility stand out?",
        },
        "hi": {
            "explanation": (
                "**विद्या ददाति विनयम्** (हितोपदेश) सच्ची सफलता की पूरी शृंखला समझाता है: सच्ची विद्या मनुष्य को **विनम्र** बनाती है, "
                "विनम्रता से **पात्रता (योग्यता)** आती है, पात्रता से सार्थक **धन** मिलता है, और धर्मपूर्वक उपयोग किए गए धन से ही स्थायी **सुख** मिलता है।\n\n"
                "यदि पढ़ाई या ज्ञान से अहंकार बढ़ रहा हो, तो वह केवल सूचना है — सच्ची विद्या नहीं।"
            ),
            "daily_life": "आज किसी कनिष्ठ या कम अनुभवी व्यक्ति की बात पूरे सम्मान और विनम्रता से सुनें — सच्चा ज्ञान कभी दिखावा नहीं करता।",
            "reflection": "आपके जीवन के सबसे समझदार गुरु या मार्गदर्शक की विनम्रता ने आपको क्या सिखाया है?",
        },
        "mr": {
            "explanation": (
                "**विद्या ददाति विनयम्** (हितोपदेश) खऱ्या यशाचा प्रवास सांगतो: खऱ्या ज्ञानाने **नम्रता** येते, नम्रतेमुळे **पात्रता** मिळते, "
                "पात्रतेतून सन्मार्गाने **धन** मिळते आणि धर्माचरणातून कायमचे **सुख** लाभते. ज्ञानाने अहंकार येत असेल तर ते पूर्ण ज्ञान नव्हे."
            ),
            "daily_life": "आज वयाने किंवा अनुभवाने लहान असलेल्या व्यक्तीचे मतही तितक्याच नम्रतेने आणि लक्षपूर्वक ऐका.",
            "reflection": "तुम्ही भेटलेल्या सर्वात ज्ञानी व्यक्तींच्या नम्रतेतून तुम्ही काय शिकलात?",
        },
        "gu": {
            "explanation": (
                "**વિદ્યા દદાતિ વિનયમ્** (હિતોપદેશ) સાચી સફળતાનો ક્રમ સમજાવે છે: સાચી વિદ્યા **વિનમ્રતા** આપે છે, વિનમ્રતાથી **પાત્રતા** આવે છે, "
                "પાત્રતાથી યોગ્ય **ધન** મળે છે અને ધર્મપૂર્વકના ધનથી જ સાચું **સુખ** પ્રાપ્ત થાય છે. જ્ઞાનથી અહંકાર આવે તો તે માત્ર માહિતી છે, વિદ્યા નહીં."
            ),
            "daily_life": "આજે તમારાથી નાની કે ઓછા અનુભવી વ્યક્તિની વાત પણ પૂરા આદર અને વિનમ્રતાથી સાંભળો.",
            "reflection": "તમે મળેલા સૌથી જ્ઞાની વ્યક્તિની કઈ વિનમ્ર આદત તમને હંમેશા યાદ રહે છે?",
        },
    },
    "SHLOKA 8": {
        "en": {
            "explanation": (
                "**Ahiṁsā Paramo Dharmaḥ** (*Non-violence is the highest dharma*, from the *Mahābhārata*) is far deeper than simply avoiding physical harm. "
                "It asks for gentleness in **words, thoughts, and intentions** — refusing to wound others through sarcasm, gossip, or cruelty, while still having the courage to stand for truth (*dharma-hiṁsā* protects the vulnerable)."
            ),
            "daily_life": "Notice one moment today where a sharp or sarcastic reply comes to mind, and choose a calm, constructive sentence instead.",
            "reflection": "How can you practice ahiṁsā (non-harming) in your speech — and even in how kindly you speak to yourself?",
        },
        "hi": {
            "explanation": (
                "**अहिंसा परमो धर्मः** (महाभारत) केवल शारीरिक हिंसा न करने तक सीमित नहीं है। "
                "इसका गहरा अर्थ है **मन, वाणी और कर्म से किसी को अकारण पीड़ा न पहुँचाना** — कटु वचन, निंदा या क्रूरता से बचना, और साथ ही सत्य व निर्बल की रक्षा का साहस रखना।"
            ),
            "daily_life": "आज जब मन में किसी को तीखा या व्यंग्यपूर्ण जवाब देने की इच्छा हो, तो एक पल रुककर शांत और रचनात्मक शब्द चुनें।",
            "reflection": "अपनी वाणी में — और स्वयं के प्रति अपने विचारों में — आप आज अहिंसा (करुणा) का अभ्यास कैसे कर सकते हैं?",
        },
        "mr": {
            "explanation": (
                "**अहिंसा परमो धर्मः** (महाभारत) म्हणजे फक्त शारीरिक इजा न करणे नव्हे, तर **विचार, शब्द आणि कृतीतून** कोणालाही अकारण दुःख न देणे — "
                "आणि त्याच वेळी सत्याच्या रक्षणासाठी धैर्याने उभे राहणे होय."
            ),
            "daily_life": "आज एखादे टोचणारे किंवा उपरोधिक वाक्य बोलण्याऐवजी शांत आणि समजूतदार शब्द निवडा.",
            "reflection": "आपल्या बोलण्यात आणि स्वतःबद्दलच्या विचारांत आज आपण अधिक सौम्यता कशी आणू शकतो?",
        },
        "gu": {
            "explanation": (
                "**અહિંસા પરમો ધર્મઃ** (મહાભારત) માત્ર શારીરિક હિંસા ન કરવા પૂરતું નથી, પણ **મન, વચન અને કર્મથી** કોઈને અકારણ પીડા ન પહોંચાડવી — "
                "અને સાથે જ સત્યની રક્ષા માટે હિંમત રાખવી એ તેનો સાચો અર્થ છે."
            ),
            "daily_life": "આજે કોઈને કડવો કે કટાક્ષભર્યો જવાબ આપવાનું મન થાય ત્યારે થોભીને શાંત અને પ્રેમાળ શબ્દો પસંદ કરો.",
            "reflection": "તમારી વાણીમાં અને પોતાના પ્રત્યેના વિચારોમાં તમે આજે અહિંસા (કરુણા) કેવી રીતે અપનાવી શકો?",
        },
    },
    "ISHA 1": {
        "en": {
            "explanation": (
                "Gandhi famously said that if every Indian scripture vanished except this single first mantra of the **Isha Upanishad**, "
                "the essence of Indian wisdom would survive.\n\n"
                "Its paradox — *tena tyaktena bhuñjīthāḥ* ('enjoy through letting go') — flips modern consumer stress on its head: "
                "when you treat your home, work, and relationships as sacred trusts rather than possessive trophies, you enjoy them **more deeply**, without the anxiety of clinging or coveting what belongs to others."
            ),
            "daily_life": "Enjoy one ordinary blessing today (a meal, a family moment, or quiet morning tea) with gratitude — as a gift held gently, not clenched tightly.",
            "reflection": "What in your life becomes immediately more joyful the moment you hold it with gratitude instead of possessiveness?",
        },
        "hi": {
            "explanation": (
                "महात्मा गांधी ने कहा था कि यदि सभी ग्रंथ लुप्त हो जाएँ और केवल **ईशोपनिषद का यह पहला मंत्र** बचा रहे, तो भारतीय ज्ञान का संपूर्ण सार सुरक्षित रहेगा।\n\n"
                "इसका अद्भुत सूत्र है — *तेन त्यक्तेन भुञ्जीथाः* (**त्यागभाव से भोग करो**)। जब हम घर, पद और संबंधों को अहंकार के स्वामित्व के बजाय ईश्वर की धरोहर मानकर जीते हैं, "
                "तो लालच और छिन जाने का डर मिट जाता है और जीवन का सच्चा आनंद बढ़ जाता है।"
            ),
            "daily_life": "आज अपने किसी एक साधारण सुख (भोजन, परिवार का साथ या सुबह की शांत चाय) को कृतज्ञता और सहजता से अनुभव करें।",
            "reflection": "जीवन की कौन-सी चीज़ 'मेरा-मेरा' की पकड़ ढीली करते ही अधिक सुंदर और आनंददायक लगने लगती है?",
        },
        "mr": {
            "explanation": (
                "**ईशोपनिषदातील हा पहिला मंत्र** सांगतो की संपूर्ण विश्वात चैतन्य भरलेले आहे; म्हणून **त्यागभावनेने जीवनाचा आनंद घ्या** आणि दुसऱ्याच्या धनाचा लोभ धरू नका.\n\n"
                "गोष्टींवर मालकी गाजवण्याऐवजी त्या कृतज्ञतेने स्वीकारल्या की लोभ व भीती संपून खरा आनंद मिळतो."
            ),
            "daily_life": "आज दिवसातील एखादा साधा क्षण — जेवण किंवा कुटुंबासोबतचा वेळ — पूर्ण कृतज्ञतेने अनुभवा.",
            "reflection": "कोणत्या गोष्टीवरचा अट्टाहास सोडल्यास तिचा आनंद अधिक मोकळेपणाने घेता येईल?",
        },
        "gu": {
            "explanation": (
                "**ઈશોપનિષદનો આ પ્રથમ મંત્ર** શીખવે છે કે આખા જગતમાં ઈશ્વર વ્યાપ્ત છે; તેથી **ત્યાગભાવનાથી જીવનનો આનંદ માણો** અને બીજાના ધનનો લોભ ન રાખો.\n\n"
                "જ્યારે આપણે વસ્તુઓને માલિકીભાવને બદલે કૃતજ્ઞતાથી સ્વીકારીએ છીએ, ત્યારે ચિંતા ઘટે છે અને સાચો આનંદ વધે છે."
            ),
            "daily_life": "આજે કોઈ એક સાધારણ સુખ (ભોજન કે પરિવાર સાથેનો સમય) પૂરી કૃતજ્ઞતા અને સહજતાથી માણો.",
            "reflection": "જીવનની કઈ બાબત પરથી પકડ ઢીલી કરતાં જ તે વધુ આનંદદાયક બની જાય છે?",
        },
    },
    "KATHA 1.3.3": {
        "en": {
            "explanation": (
                "The **Chariot Metaphor** of the *Katha Upanishad* is the clearest blueprint of the human mind ever drawn:\n\n"
                "Your **body** is the chariot, your **senses** are five energetic horses, your **mind** (*manas*) is the reins, your **intellect** (*buddhi*) is the charioteer, and your **inner Self** (*Atman*) is the passenger.\n\n"
                "When the charioteer (wise discernment) falls asleep and drops the reins, the horses pull the chariot wherever impulse goes. When your discernment stays awake and holds the reins gently, the very same energy carries you smoothly toward your purpose."
            ),
            "daily_life": "Before reaching automatically for your phone or an impulse distraction today, pause for 3 seconds — let your 'charioteer' (discernment) decide whether to pick up the reins.",
            "reflection": "Right now, who is driving your daily schedule — your conscious choices (the charioteer) or passing impulses (the horses)?",
        },
        "hi": {
            "explanation": (
                "**कठोपनिषद का रथ-रूपक** मानव मन को समझने का सबसे स्पष्ट चित्र है:\n\n"
                "आपका **शरीर** रथ है, पाँच **इंद्रियाँ** घोड़े हैं, **मन** लगाम है, **बुद्धि** सारथी है, और **आत्मा** रथ का स्वामी है।\n\n"
                "जब सारथी (विवेक) सो जाता है और लगाम ढीली पड़ जाती है, तो घोड़े रथ को कहीं भी खींच ले जाते हैं। लेकिन जब विवेक जागृत रहता है, तो वही ऊर्जा आपको शांतिपूर्वक आपके लक्ष्य तक पहुँचाती है।"
            ),
            "daily_life": "आज जब भी बिना सोचे फोन उठाने या किसी आदत के पीछे भागने का मन करे, 3 सेकंड रुककर अपने भीतर के 'सारथी' (विवेक) से पूछें कि क्या यह अभी उपयोगी है।",
            "reflection": "आज आपका समय कौन चला रहा है — आपका सजग विवेक (सारथी) या क्षणिक इच्छाएँ (घोड़े)?",
        },
        "mr": {
            "explanation": (
                "**कठोपनिषदातील रथ-रूपक** मानवी मनाची रचना अगदी सोप्या पद्धतीने समजावते: **शरीर** हा रथ, **इंद्रिये** घोडे, **मन** लगाम, **बुद्धी** सारथी आणि **आत्मा** रथी आहे.\n\n"
                "सारथी म्हणजेच आपला विवेक जागृत असेल, तरच इंद्रियांची शक्ती आपल्याला योग्य ध्येयाकडे नेते."
            ),
            "daily_life": "आज कोणतीही सवय किंवा फोन आपोआप उचलण्यापूर्वी ३ सेकंद थांबा आणि विवेकाच्या हातात लगाम घ्या.",
            "reflection": "सध्या तुमचा दिवस कोण चालवत आहे — तुमचा सुजाण विवेक की क्षणिक ओढ?",
        },
        "gu": {
            "explanation": (
                "**કઠોપનિષદનું રથ-રૂપક** માનવ મનને સમજવાનો સૌથી સરળ નકશો છે: **શરીર** રથ છે, **ઇન્દ્રિયો** ઘોડા છે, **મન** લગામ છે, **બુદ્ધિ** સારથિ છે અને **આત્મા** રથનો સ્વામી છે.\n\n"
                "જ્યારે સારથિ (વિવેક) જાગૃત હોય ત્યારે જ એ જ ઊર્જા તમને સાચા લક્ષ્ય સુધી શાંતિથી પહોંચાડે છે."
            ),
            "daily_life": "આજે વગર વિચાર્યે ફોન ઉઠાવતા કે કોઈ આદત પાછળ દોડતા પહેલાં ૩ સેકન્ડ થોભીને તમારા વિવેક (સારથિ) ને નિર્ણય લેવા દો.",
            "reflection": "અત્યારે તમારો દિવસ કોણ ચલાવી રહ્યું છે — તમારો સજાગ વિવેક કે ક્ષણિક આવેગો?",
        },
    },
}

# Chapter-level themes & practical applications for all 18 Bhagavad Gita chapters
# Used alongside the imported 695-verse CSV commentaries so EVERY Gita verse has a rich takeaway.
GITA_CHAPTER_TAKEAWAYS: Dict[int, Dict[str, str]] = {
    1: {
        "en": "Pause and acknowledge your confusion honestly before acting — clarity begins when we stop pretending we aren't overwhelmed.",
        "hi": "निर्णय लेने से पहले अपनी उलझन को ईमानदारी से स्वीकार करें — स्पष्टता की शुरुआत वहीं से होती है।",
        "mr": "कृती करण्यापूर्वी मनातील गोंधळ प्रामाणिकपणे स्वीकारा — स्पष्टतेची सुरुवात तिथूनच होते.",
        "gu": "નિર્ણય લેતા પહેલાં મનની મૂંઝવણ પ્રામાણિકપણે સ્વીકારો — સ્પષ્ટતાની શરૂઆત ત્યાંથી જ થાય છે.",
    },
    2: {
        "en": "Anchor yourself in steady wisdom today: give 100% to your present responsibility while holding outcomes lightly.",
        "hi": "आज स्थितप्रज्ञता का अभ्यास करें: वर्तमान कर्तव्य में पूरा मन लगाएँ और परिणामों के प्रति शांत संतुलन रखें।",
        "mr": "आज समत्वबुद्धीचा अभ्यास करा: सध्याच्या कर्तव्यावर पूर्ण लक्ष द्या आणि परिणामांचा ताण सोडून द्या.",
        "gu": "આજે સમત્વબુદ્ધિનો અભ્યાસ કરો: વર્તમાન કર્તવ્યમાં પૂરું ધ્યાન આપો અને પરિણામ પ્રત્યે શાંત રહો.",
    },
    3: {
        "en": "Turn one routine chore or task today into quiet Karma Yoga — do it cleanly for the good of others without seeking credit.",
        "hi": "आज अपने किसी एक सामान्य काम को निःस्वार्थ कर्मयोग बना लें — बिना श्रेय की अपेक्षा किए पूरी निष्ठा से करें।",
        "mr": "आज कोणतेही एक दैनंदिन काम श्रेयाची अपेक्षा न ठेवता प्रामाणिक कर्मयोग म्हणून करा.",
        "gu": "આજે કોઈ એક રોજિંદા કામને શ્રેયની અપેક્ષા વિના નિઃસ્વાર્થ કર્મયોગ બનાવીને પૂરી નિષ્ઠાથી કરો.",
    },
    4: {
        "en": "Approach today's challenge with a learner's humility — ask one honest question instead of defending an old assumption.",
        "hi": "आज की चुनौती को सीखने की विनम्रता के साथ देखें — पुरानी धारणा पर अड़ने के बजाय एक सार्थक प्रश्न पूछें।",
        "mr": "आजच्या आव्हानाकडे शिकण्याच्या नम्रतेने पाहा — जुन्या समजुतीपेक्षा स्पष्ट ज्ञानाला प्राधान्य द्या.",
        "gu": "આજના પડકારને શીખવાની વિનમ્રતાથી જુઓ — જૂની માન્યતા પકડી રાખવાને બદલે સાચી સમજણ અપનાવો.",
    },
    5: {
        "en": "Work wholeheartedly while staying inwardly light — like a lotus leaf that rests on water without getting soaked.",
        "hi": "कमल के पत्ते की तरह संसार के बीच पूरे मन से काम करें, पर चिंता और तनाव को भीतर न बैठने दें।",
        "mr": "कमळाच्या पानाप्रमाणे कामात पूर्ण सहभागी व्हा, पण त्याचा ताण मनावर चढू देऊ नका.",
        "gu": "કમળના પાનની જેમ કામમાં પૂરેપૂરા જોડાઓ, પણ ચિંતા અને તણાવને મન પર હાવી ન થવા દો.",
    },
    6: {
        "en": "Spend 3 quiet minutes today guiding a wandering mind gently back to stillness — consistency matters more than perfection.",
        "hi": "आज केवल 3 मिनट शांत बैठकर भटकते मन को धीरे से वापस लाएँ — पूर्णता से अधिक नियमित अभ्यास महत्वपूर्ण है।",
        "mr": "आज फक्त ३ मिनिटे शांत बसून भटकणाऱ्या मनाला हळुवारपणे स्थिर करा — सातत्य हेच महत्त्वाचे आहे.",
        "gu": "આજે માત્ર ૩ મિનિટ શાંત બેસીને ભટકતા મનને ધીરેથી સ્થિર કરો — પૂર્ણતા કરતાં નિયમિતતા વધુ મહત્વની છે.",
    },
    7: {
        "en": "Notice the quiet intelligence behind ordinary life today — gratitude turns routine moments into grounding awareness.",
        "hi": "आज रोज़मर्रा के जीवन में भी उस शांत चेतना के प्रति कृतज्ञता महसूस करें जो सबको जोड़कर रखती है।",
        "mr": "आज दैनंदिन जीवनातही सर्वांना जोडणाऱ्या चैतन्याबद्दल कृतज्ञता अनुभवा.",
        "gu": "આજે રોજિંદા જીવનમાં પણ સૌને જોડતી શાંત ચેતના પ્રત્યે કૃતજ્ઞતા અનુભવો.",
    },
    8: {
        "en": "What you repeatedly remember shapes who you become — choose one uplifting thought to return to several times today.",
        "hi": "हम बार-बार जिसका स्मरण करते हैं, हमारा मन वैसा ही बन जाता है — आज दिन में कई बार किसी एक शुभ विचार का स्मरण करें।",
        "mr": "आपण ज्याचे वारंवार स्मरण करतो तसेच आपले मन घडते — आज दिवसातून काही वेळा एका शुभ विचाराकडे परत या.",
        "gu": "આપણે વારંવાર જેનું સ્મરણ કરીએ છીએ તેવું જ આપણું મન બને છે — આજે દિવસમાં અનેક વાર એક શુભ વિચારને યાદ કરો.",
    },
    9: {
        "en": "Offer your ordinary daily work with sincerity and warmth — even a small act done with a pure heart carries immense value.",
        "hi": "आज अपना हर छोटा काम भी सच्चे और निर्मल भाव से करें — शुद्ध भावना से किया गया छोटा कार्य भी महान बन जाता है।",
        "mr": "आज कोणतेही लहान कामही शुद्ध आणि निखळ भावनेने करा — भावातील प्रामाणिकपणाच सर्वात मोठा असतो.",
        "gu": "આજે તમારું નાનું કાર્ય પણ નિર્મળ ભાવથી કરો — સાચા હૃદયથી કરેલું નાનું કર્મ પણ મહાન બને છે.",
    },
    10: {
        "en": "Pause once today to appreciate excellence, beauty, or kindness in someone around you — seeing goodness expands your own heart.",
        "hi": "आज अपने आसपास किसी व्यक्ति के गुण, करुणा या सौंदर्य की सच्चे मन से सराहना करें — शुभ देखने से मन विशाल होता है।",
        "mr": "आज आजूबाजूच्या एखाद्या व्यक्तीतील चांगुलपणा किंवा कौशल्याचे मनापासून कौतुक करा.",
        "gu": "આજે તમારી આસપાસની કોઈ વ્યક્તિના સદ્ગુણ કે કુશળતાની સાચા દિલથી પ્રશંસા કરો.",
    },
    11: {
        "en": "Step back from a small personal annoyance today and view it against the vast scale of life — humility restores perspective instantly.",
        "hi": "आज किसी छोटी नाराज़गी से एक कदम पीछे हटकर जीवन के विशाल रूप को देखें — विनम्रता तुरंत सही दृष्टिकोण लौटाती है।",
        "mr": "आज एखाद्या लहान चिडीतून थोडे मागे सरून जीवनाच्या विशालतेकडे पाहा — नम्रतेने मन शांत होते.",
        "gu": "આજે કોઈ નાની અકળામણમાંથી એક પગલું પાછળ હટીને જીવનની વિશાળતા જુઓ — વિનમ્રતાથી તરત શાંતિ મળશે.",
    },
    12: {
        "en": "Practice quiet friendliness and zero ill-will today — let gentleness be the clearest proof of your inner growth.",
        "hi": "आज किसी के प्रति द्वेष न रखकर शांत मित्रता और करुणा का व्यवहार करें — यही सच्ची साधना है।",
        "mr": "आज कोणाचाही द्वेष न करता मैत्री आणि शांतपणा जपा — हीच खरी साधना आहे.",
        "gu": "આજે કોઈનો દ્વેષ કર્યા વિના શાંત મૈત્રી અને કરુણા રાખો — એ જ સાચી સાધના છે.",
    },
    13: {
        "en": "Watch one strong emotion today as a calm observer rather than getting swept away by it — you are the witness, not the passing storm.",
        "hi": "आज किसी तीव्र भावना में बहने के बजाय उसे एक शांत साक्षी बनकर देखें — आप देखने वाले हैं, बीत जाने वाला तूफान नहीं।",
        "mr": "आज एखाद्या तीव्र भावनेत वाहून न जाता तिच्याकडे शांत साक्षीभावाने पाहा.",
        "gu": "આજે કોઈ તીવ્ર લાગણીમાં તણાઈ જવાને બદલે તેને શાંત સાક્ષી બનીને જુઓ.",
    },
    14: {
        "en": "Notice your energy today: gently trade sluggishness (tamas) or frantic restlessness (rajas) for calm clarity (sattva).",
        "hi": "आज अपनी ऊर्जा पर ध्यान दें: आलस्य (तमस) या भागदौड़ की बेचैनी (रजस) के बजाय शांत स्पष्टता (सत्त्व) चुनें।",
        "mr": "आज आळस (तमस) किंवा अति घाई (रजस) टाळून शांत स्पष्टता (सत्त्व) निवडण्याचा प्रयत्न करा.",
        "gu": "આજે આળસ (તમસ) કે ઉતાવળની બેચેની (રજસ) ને બદલે શાંત સ્પષ્ટતા (સત્ત્વ) પસંદ કરો.",
    },
    15: {
        "en": "Stay rooted in your deepest values while navigating daily branches of work and family — strong roots keep you steady in any wind.",
        "hi": "दैनिक व्यस्तताओं के बीच अपने मूल संस्कारों और शांति से जुड़े रहें — मजबूत जड़ें हर आँधी में स्थिर रखती हैं।",
        "mr": "दैनंदिन धावपळीतही आपल्या मूळ मूल्यांशी जोडलेले राहा — मजबूत मुळे कोणत्याही वाऱ्यात स्थिर ठेवतात.",
        "gu": "રોજિંદી દોડધામ વચ્ચે પણ તમારા મૂળ મૂલ્યો અને શાંતિ સાથે જોડાયેલા રહો.",
    },
    16: {
        "en": "Feed one noble quality today — fearlessness, honesty, or calm speech — and starve one draining habit like anger or comparison.",
        "hi": "आज किसी एक दैवी गुण (निर्भयता, सत्य या शांत वाणी) को पोषित करें और क्रोध या तुलना की आदत को कम करें।",
        "mr": "आज निर्भयता, प्रामाणिकपणा किंवा सौम्य बोलणे यांपैकी एका सद्गुणाचा सराव करा.",
        "gu": "આજે નિર્ભયતા, પ્રામાણિકતા કે શાંત વાણીમાંથી કોઈ એક સદ્ગુણને પોષો અને ક્રોધ કે સરખામણી ઘટાડો.",
    },
    17: {
        "en": "Choose speech today that is truthful, kind, and helpful — avoid words that unnecessarily wound or agitate.",
        "hi": "आज ऐसी वाणी बोलें जो सत्य, प्रिय और हितकारी हो — अनावश्यक चोट पहुँचाने वाले शब्दों से बचें।",
        "mr": "आज सत्य, गोड आणि उपयुक्त अशीच वाणी वापरा — विनाकारण दुखावणारे शब्द टाळा.",
        "gu": "આજે સત્ય, પ્રિય અને હિતકારી વાણી બોલો — અકારણ દુઃખ પહોંચાડે તેવા શબ્દો ટાળો.",
    },
    18: {
        "en": "Do your honest duty cleanly, release perfectionist guilt, and walk forward today with quiet courage and trust.",
        "hi": "अपना ईमानदार कर्तव्य निभाएँ, व्यर्थ अपराधबोध छोड़ें और आज शांत साहस व विश्वास के साथ आगे बढ़ें।",
        "mr": "आपले प्रामाणिक कर्तव्य पार पाडा, व्यर्थ अपराधीपणा सोडा आणि शांत धैर्याने पुढे जा.",
        "gu": "તમારું પ્રામાણિક કર્તવ્ય નિભાવો, વ્યર્થ પસ્તાવો છોડો અને શાંત હિંમત તથા વિશ્વાસ સાથે આગળ વધો.",
    },
}
