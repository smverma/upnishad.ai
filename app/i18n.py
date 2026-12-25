"""Server-side localization for English (en), Hindi (hi), Marathi (mr), and Gujarati (gu).

Powers zero-token contextual welcome messages, crisis helpline responses,
deterministic fallback answers, and language prompt directives.
"""

from datetime import datetime
from typing import Any, Dict, List

SUPPORTED_LANGUAGES = ("en", "hi", "mr", "gu")

LANGUAGE_NAMES: Dict[str, str] = {
    "en": "English",
    "hi": "Hindi (हिन्दी)",
    "mr": "Marathi (मराठी)",
    "gu": "Gujarati (ગુજરાતી)",
}

FOCUS_LABELS: Dict[str, Dict[str, str]] = {
    "mental_clarity": {
        "en": "Mental Clarity & Calm",
        "hi": "मानसिक स्पष्टता और शांति",
        "mr": "मानसिक स्पष्टता व शांतता",
        "gu": "માનસિક સ્પષ્ટતા અને શાંતિ",
    },
    "dharma_purpose": {
        "en": "Dharma & Purpose",
        "hi": "धर्म और जीवन-उद्देश्य",
        "mr": "धर्म आणि जीवनध्येय",
        "gu": "ધર્મ અને જીવન-ઉદ્દેશ્ય",
    },
    "advaita_philosophy": {
        "en": "Advaita & Upanishads",
        "hi": "अद्वैत और उपनिषद दर्शन",
        "mr": "अद्वैत व उपनिषद तत्त्वज्ञान",
        "gu": "અદ્વૈત અને ઉપનિષદ દર્શન",
    },
    "daily_verse": {
        "en": "Daily Contemplation",
        "hi": "दैनिक स्वाध्याय",
        "mr": "दैनिक स्वाध्याय",
        "gu": "દૈનિક સ્વાધ્યાય",
    },
}

GREETINGS: Dict[str, Dict[str, str]] = {
    "morning": {
        "en": "Good morning",
        "hi": "सुप्रभात",
        "mr": "शुभ सकाळ",
        "gu": "સુપ્રભાત",
    },
    "afternoon": {
        "en": "Good afternoon",
        "hi": "नमस्ते",
        "mr": "नमस्कार",
        "gu": "નમસ્તે",
    },
    "evening": {
        "en": "Good evening",
        "hi": "शुभ संध्या",
        "mr": "शुभ संध्याकाळ",
        "gu": "શુભ સાંજ",
    },
}

STARTER_CHIPS: Dict[str, Dict[str, List[str]]] = {
    "mental_clarity": {
        "en": [
            "How do I calm an anxious, overthinking mind?",
            "What is the Chariot metaphor in Katha Upanishad?",
            "How to deal with anger and attachment (BG 2.62)?",
            "How can the mind become my friend (BG 6.5)?",
        ],
        "hi": [
            "अशांत और चंचल मन को कैसे शांत करें?",
            "कठोपनिषद का रथ रूपक (Katha 1.3.3) क्या सिखाता है?",
            "क्रोध और आसक्ति से कैसे बाहर निकलें (BG 2.62)?",
            "मन को अपना मित्र कैसे बनाएँ (BG 6.5)?",
        ],
        "mr": [
            "चंचल आणि अस्वस्थ मन कसे शांत करावे?",
            "कठोपनिषदातील रथ रूपक (Katha 1.3.3) काय शिकवते?",
            "राग आणि आसक्तीवर नियंत्रण कसे मिळवावे (BG 2.62)?",
            "मन स्वतःचा मित्र कसे बनवावे (BG 6.5)?",
        ],
        "gu": [
            "અશાંત અને ચંચળ મનને કેવી રીતે શાંત કરવું?",
            "કઠોપનિષદનું રથ રૂપક (Katha 1.3.3) શું શીખવે છે?",
            "ક્રોધ અને આસક્તિમાંથી કેવી રીતે બહાર આવવું (BG 2.62)?",
            "મનને પોતાનો મિત્ર કેવી રીતે બનાવવું (BG 6.5)?",
        ],
    },
    "dharma_purpose": {
        "en": [
            "How do I work with excellence without burnout (BG 2.47)?",
            "Does Isha Upanishad reject worldly action (Isha 2)?",
            "How to choose the enduring good over short-term pleasure (Katha 1.2.1)?",
            "What does Svadharma mean in career decisions (BG 3.35)?",
        ],
        "hi": [
            "फल की चिंता किए बिना श्रेष्ठ कर्म कैसे करें (BG 2.47)?",
            "क्या ईशोपनिषद सांसारिक कर्म का त्याग कहता है (Isha 2)?",
            "श्रेय और प्रेय में विवेक कैसे करें (Katha 1.2.1)?",
            "करियर और जीवन में स्वधर्म का क्या अर्थ है (BG 3.35)?",
        ],
        "mr": [
            "फळाची चिंता न करता उत्तम कर्म कसे करावे (BG 2.47)?",
            "ईशोपनिषद सांसारिक कर्माबद्दल काय सांगते (Isha 2)?",
            "श्रेय आणि प्रेय यातील फरक कसा ओळखावा (Katha 1.2.1)?",
            "करिअर आणि जीवनात स्वधर्म म्हणजे काय (BG 3.35)?",
        ],
        "gu": [
            "ફળની ચિંતા વગર શ્રેષ્ઠ કર્મ કેવી રીતે કરવું (BG 2.47)?",
            "શું ઈશોપનિષદ સાંસારિક કર્મનો ત્યાગ કહે છે (Isha 2)?",
            "શ્રેય અને પ્રેય વચ્ચે વિવેક કેવી રીતે કરવો (Katha 1.2.1)?",
            "કારકિર્દી અને જીવનમાં સ્વધર્મનો અર્થ શું છે (BG 3.35)?",
        ],
    },
    "advaita_philosophy": {
        "en": [
            "Explain Atman = Brahman without mysticism (Mandukya 2)",
            "What is Turiya across waking, dream, and deep sleep?",
            "What does Isha Upanishad 1 mean by non-clinging?",
            "How do Gita 2.20 and Katha 1.2.18 describe the Self?",
        ],
        "hi": [
            "अयमात्मा ब्रह्म (Mandukya 2) को सरल तर्क से समझाइए",
            "जाग्रत, स्वप्न, सुषुप्ति और तुरीय अवस्था क्या है?",
            "ईशोपनिषद मंत्र 1 में 'तेन त्यक्तेन भुञ्जीथा' का क्या अर्थ है?",
            "गीता 2.20 और कठोपनिषद 1.2.18 आत्मा का क्या वर्णन करते हैं?",
        ],
        "mr": [
            "'अयमात्मा ब्रह्म' (Mandukya 2) आधुनिक भाषेत समजावून सांगा",
            "जागृत, स्वप्न, सुषुप्ती आणि तुरीय अवस्था काय आहेत?",
            "ईशोपनिषद मंत्र १ मधील अनासक्त उपभोगाचा अर्थ काय?",
            "गीता २.२० आणि कठोपनिषद १.२.१८ आत्म्याबद्दल काय सांगतात?",
        ],
        "gu": [
            "'અયમાત્મા બ્રહ્મ' (Mandukya 2) સરળ ભાષામાં સમજાવો",
            "જાગ્રત, સ્વપ્ન, સુષુપ્તિ અને તુરીય અવસ્થા શું છે?",
            "ઈશોપનિષદ મંત્ર ૧ માં ત્યાગપૂર્વક ઉપભોગનો અર્થ શું છે?",
            "ગીતા ૨.૨૦ અને કઠોપનિષદ ૧.૨.૧૮ આત્માનું શું વર્ણન કરે છે?",
        ],
    },
    "daily_verse": {
        "en": [
            "What is Karma Yoga in daily life (BG 2.47)?",
            "Explain Isha Upanishad Mantra 1",
            "How do I steady a restless mind (BG 6.26)?",
            "What is the significance of Om in Mandukya Upanishad?",
        ],
        "hi": [
            "दैनिक जीवन में कर्मयोग का क्या अर्थ है (BG 2.47)?",
            "ईशोपनिषद का पहला मंत्र समझाइए",
            "अशांत मन को स्थिर कैसे करें (BG 6.26)?",
            "मांडूक्य उपनिषद में ॐ का क्या महत्व है?",
        ],
        "mr": [
            "दैनंदिन जीवनात कर्मयोग कसा आचरावा (BG 2.47)?",
            "ईशोपनिषदाचा पहिला मंत्र समजावून सांगा",
            "चंचल मन स्थिर कसे करावे (BG 6.26)?",
            "मांडूक्य उपनिषदात ॐ चे काय महत्त्व आहे?",
        ],
        "gu": [
            "દૈનિક જીવનમાં કર્મયોગનો અર્થ શું છે (BG 2.47)?",
            "ઈશોપનિષદનો પ્રથમ મંત્ર સમજાવો",
            "ચંચળ મનને સ્થિર કેવી રીતે કરવું (BG 6.26)?",
            "માંડૂક્ય ઉપનિષદમાં ॐ નું શું મહત્વ છે?",
        ],
    },
}

CRISIS_MESSAGES: Dict[str, str] = {
    "en": (
        "It sounds like you may be going through a very difficult moment. "
        "Upnishad.ai is a philosophical study tool—not a therapist, crisis counselor, or medical service—and you deserve real human support right now.\n\n"
        "**Immediate Free & Confidential Help:**\n"
        "- **India (Tele-MANAS 24/7)**: Call **14416** or **1-800-891-4416**\n"
        "- **India (KIRAN Mental Health)**: Call **1800-599-0019**\n"
        "- **US & Canada**: Call or text **988**\n"
        "- **UK**: Call **111** or Samaritans **116 123**\n\n"
        "Please reach out to someone you trust or call one of these helplines right now."
    ),
    "hi": (
        "ऐसा लगता है कि आप इस समय बहुत कठिन दौर से गुज़र रहे हैं। "
        "Upnishad.ai केवल एक दार्शनिक अध्ययन माध्यम है—कोई चिकित्सक या संकट परामर्शदाता नहीं। इस समय आपको वास्तविक मानवीय सहायता की आवश्यकता है।\n\n"
        "**तत्काल नि:शुल्क और गोपनीय सहायता (24/7):**\n"
        "- **भारत (Tele-MANAS)**: कॉल करें **14416** या **1-800-891-4416**\n"
        "- **भारत (KIRAN हेल्पलाइन)**: कॉल करें **1800-599-0019**\n"
        "- **अंतरराष्ट्रीय (US/Canada)**: कॉल या टेक्स्ट **988**\n\n"
        "कृपया अभी किसी विश्वसनीय व्यक्ति से बात करें या इन हेल्पलाइन नंबरों पर संपर्क करें।"
    ),
    "mr": (
        "तुम्ही सध्या खूप कठीण मानसिक परिस्थितीतून जात आहात असे वाटते. "
        "Upnishad.ai हे केवळ तत्त्वज्ञान अभ्यासाचे साधन आहे—वैद्यकीय किंवा मानसोपचार सेवा नाही. तुम्हाला आत्ता प्रत्यक्ष मानवी आधाराची गरज आहे.\n\n"
        "**तातडीची मोफत व गोपनीय मदत (24/7):**\n"
        "- **भारत (Tele-MANAS)**: कॉल करा **14416** किंवा **1-800-891-4416**\n"
        "- **भारत (KIRAN हेल्पलाइन)**: कॉल करा **1800-599-0019**\n"
        "- **US/Canada**: कॉल किंवा टेक्स्ट **988**\n\n"
        "कृपया आत्ताच तुमच्या जवळच्या विश्वासू व्यक्तीशी बोला किंवा वरील हेल्पलाइनवर संपर्क साधा."
    ),
    "gu": (
        "એવું લાગે છે કે તમે અત્યારે ખૂબ જ મુશ્કેલ સમયમાંથી પસાર થઈ રહ્યા છો. "
        "Upnishad.ai માત્ર એક દાર્શનિક અભ્યાસનું સાધન છે—કોઈ તબીબી કે માનસિક સારવાર સેવા નથી. તમને અત્યારે સાચા માનવીય સહારાની જરૂર છે.\n\n"
        "**તાત્કાલિક નિઃશુલ્ક અને ગોપનીય મદદ (24/7):**\n"
        "- **ભારત (Tele-MANAS)**: કૉલ કરો **14416** અથવા **1-800-891-4416**\n"
        "- **ભારત (KIRAN હેલ્પલાઇન)**: કૉલ કરો **1800-599-0019**\n"
        "- **US/Canada**: કૉલ અથવા ટેક્સ્ટ **988**\n\n"
        "કૃપા કરીને અત્યારે જ કોઈ વિશ્વાસુ વ્યક્તિ સાથે વાત કરો અથવા આ હેલ્પલાઇન પર સંપર્ક કરો."
    ),
}


def normalize_lang(lang: str) -> str:
    code = (lang or "en").strip().lower()[:2]
    return code if code in SUPPORTED_LANGUAGES else "en"


def build_contextual_welcome(
    *,
    is_authenticated: bool,
    first_name: str = "",
    preferences: Dict[str, Any] | None = None,
    last_verse: str = "",
    streak_days: int = 0,
    hour_local: int | None = None,
) -> Dict[str, Any]:
    """Deterministic zero-LLM-token contextual welcome banner in EN/HI/MR/GU."""
    prefs = preferences or {}
    lang = normalize_lang(prefs.get("language", "en"))
    focus = prefs.get("focus", "daily_verse")
    if focus not in FOCUS_LABELS:
        focus = "daily_verse"

    hr = hour_local if hour_local is not None else datetime.now().hour
    period = "morning" if hr < 12 else ("afternoon" if hr < 17 else "evening")
    greeting = GREETINGS[period][lang]
    focus_lbl = FOCUS_LABELS[focus][lang]

    if not is_authenticated:
        guest_titles = {
            "en": "Explore the Upanishads & Bhagavad Gita — grounded in primary Sanskrit texts.",
            "hi": "उपनिषद और भगवद्गीता का प्रामाणिक अध्ययन — मूल संस्कृत श्लोकों पर आधारित।",
            "mr": "उपनिषदे आणि भगवद्गीतेचा प्रामाणिक अभ्यास — मूळ संस्कृत श्लोकांवर आधारित.",
            "gu": "ઉપનિષદ અને ભગવદ્ગીતાનો પ્રામાણિક અભ્યાસ — મૂળ સંસ્કૃત શ્લોકો પર આધારિત.",
        }
        guest_subs = {
            "en": "No sign-in needed to browse or ask free questions. Sign in with Google to unlock personalized study tracks, saved verses, and higher daily limits.",
            "hi": "ब्राउज़ करने या प्रश्न पूछने के लिए लॉगिन आवश्यक नहीं है। व्यक्तिगत स्वाध्याय, सहेजे गए श्लोक और अधिक दैनिक प्रश्नों के लिए Google से साइन इन करें।",
            "mr": "ब्राउझ करण्यासाठी किंवा प्रश्न विचारण्यासाठी लॉगिन आवश्यक नाही. वैयक्तिक अभ्यासक्रम, जतन केलेले श्लोक व अधिक प्रश्नांसाठी Google ने साइन इन करा.",
            "gu": "બ્રાઉઝ કરવા કે પ્રશ્ન પૂછવા માટે લૉગિન જરૂરી નથી. વ્યક્તિગત અભ્યાસ, સાચવેલા શ્લોકો અને વધુ દૈનિક પ્રશ્નો માટે Google થી સાઇન ઇન કરો.",
        }
        return {
            "headline": guest_titles[lang],
            "subtext": guest_subs[lang],
            "focus_label": focus_lbl,
            "tokens_used": 0,
        }

    name = (first_name or "").strip() or {"en": "Seeker", "hi": "साधक", "mr": "साधक", "gu": "સાધક"}[lang]
    headlines = {
        "en": f"{greeting}, {name} — welcome back to your {focus_lbl} study.",
        "hi": f"{greeting}, {name} — आपके '{focus_lbl}' स्वाध्याय में पुनः स्वागत है।",
        "mr": f"{greeting}, {name} — तुमच्या '{focus_lbl}' अभ्यासात पुन्हा स्वागत आहे.",
        "gu": f"{greeting}, {name} — તમારા '{focus_lbl}' અભ્યાસમાં ફરી સ્વાગત છે.",
    }

    if last_verse:
        subs = {
            "en": f"Last studied: {last_verse}. Continue your rhythm ({max(streak_days, 1)}-day streak) or ask a fresh question below.",
            "hi": f"पिछला अध्ययन: {last_verse}। अपनी {max(streak_days, 1)}-दिवसीय निरंतरता जारी रखें या नीचे नया प्रश्न पूछें।",
            "mr": f"मागील अभ्यास: {last_verse}. तुमची {max(streak_days, 1)} दिवसांची मालिका सुरू ठेवा किंवा खाली नवा प्रश्न विचारा.",
            "gu": f"છેલ્લો અભ્યાસ: {last_verse}. તમારી {max(streak_days, 1)} દિવસની નિયમિતતા ચાલુ રાખો અથવા નીચે નવો પ્રશ્ન પૂછો.",
        }
    else:
        subs = {
            "en": f"Your daily mantra and starter questions are tailored for {focus_lbl}.",
            "hi": f"आपका दैनिक मंत्र और सुझाव प्रश्न '{focus_lbl}' के अनुसार तैयार किए गए हैं।",
            "mr": f"तुमचा दैनिक मंत्र आणि सुचवलेले प्रश्न '{focus_lbl}' नुसार तयार केले आहेत.",
            "gu": f"તમારો દૈનિક મંત્ર અને સૂચિત પ્રશ્નો '{focus_lbl}' મુજબ તૈયાર કરવામાં આવ્યા છે.",
        }

    return {
        "headline": headlines[lang],
        "subtext": subs[lang],
        "focus_label": focus_lbl,
        "tokens_used": 0,
    }


def get_starter_chips(focus: str, lang: str) -> List[str]:
    lang_code = normalize_lang(lang)
    focus_key = focus if focus in STARTER_CHIPS else "daily_verse"
    return STARTER_CHIPS[focus_key][lang_code]
