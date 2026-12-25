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
            "How can I let go of anger and frustration?",
            "How do I stop being my own worst critic?",
            "What helps build steady focus in a distracted world?",
        ],
        "hi": [
            "अशांत और चंचल मन को कैसे शांत करें?",
            "क्रोध और चिड़चिड़ेपन से कैसे बाहर निकलें?",
            "मन को अपना मित्र कैसे बनाएँ?",
            "भटकते मन में एकाग्रता कैसे लाएँ?",
        ],
        "mr": [
            "चंचल आणि अस्वस्थ मन कसे शांत करावे?",
            "राग आणि तणावावर नियंत्रण कसे मिळवावे?",
            "मन स्वतःचा मित्र कसे बनवावे?",
            "विचलित मनात एकाग्रता कशी वाढवावी?",
        ],
        "gu": [
            "અશાંત અને ચંચળ મનને કેવી રીતે શાંત કરવું?",
            "ક્રોધ અને તણાવમાંથી કેવી રીતે બહાર આવવું?",
            "મનને પોતાનો મિત્ર કેવી રીતે બનાવવું?",
            "વિચલિત મનમાં એકાગ્રતા કેવી રીતે લાવવી?",
        ],
    },
    "dharma_purpose": {
        "en": [
            "How do I work well without stressing over results?",
            "How do I choose what truly matters over quick comfort?",
            "Can I stay spiritual while living a busy daily life?",
            "How do I find my own path instead of comparing with others?",
        ],
        "hi": [
            "परिणाम की चिंता किए बिना अच्छा काम कैसे करें?",
            "तत्काल सुख और सच्चे हित में सही चुनाव कैसे करें?",
            "व्यस्त जीवन में रहते हुए भी शांति कैसे पाएँ?",
            "दूसरों से तुलना छोड़ अपना रास्ता कैसे चुनें?",
        ],
        "mr": [
            "फळाची चिंता न करता उत्तम काम कसे करावे?",
            "क्षणिक सुख आणि खरे हित यात योग्य निवड कशी करावी?",
            "व्यस्त जीवनात राहूनही मनःशांती कशी मिळवावी?",
            "इतरांशी तुलना सोडून स्वतःचा मार्ग कसा निवडावा?",
        ],
        "gu": [
            "પરિણામની ચિંતા વગર શ્રેષ્ઠ કામ કેવી રીતે કરવું?",
            "ક્ષણિક સુખ અને સાચા હિત વચ્ચે યોગ્ય પસંદગી કેવી રીતે કરવી?",
            "વ્યસ્ત જીવનમાં રહીને પણ શાંતિ કેવી રીતે મેળવવી?",
            "બીજા સાથે સરખામણી છોડી પોતાનો માર્ગ કેવી રીતે શોધવો?",
        ],
    },
    "advaita_philosophy": {
        "en": [
            "What do the Upanishads mean by the inner Self?",
            "What lies beyond waking, dreaming, and deep sleep?",
            "How can I enjoy life without clinging or fear of loss?",
            "How do the Gita and Upanishads describe what never changes?",
        ],
        "hi": [
            "उपनिषदों में 'आत्मा' और 'ब्रह्म' का सरल अर्थ क्या है?",
            "जाग्रत, स्वप्न और गहरी नींद से परे क्या है?",
            "बिना मोह और भय के जीवन का आनंद कैसे लें?",
            "गीता और उपनिषद अविनाशी सत्य को कैसे समझाते हैं?",
        ],
        "mr": [
            "उपनिषदांमध्ये 'आत्मा' आणि 'ब्रह्म' याचा सोपा अर्थ काय?",
            "जागृत, स्वप्न आणि गाढ झोपेपलीकडे काय आहे?",
            "आसक्ती आणि भीतीशिवाय जीवनाचा आनंद कसा घ्यावा?",
            "गीता आणि उपनिषदे न बदलणाऱ्या सत्याबद्दल काय सांगतात?",
        ],
        "gu": [
            "ઉપનિષદોમાં 'આત્મા' અને 'બ્રહ્મ' નો સરળ અર્થ શું છે?",
            "જાગ્રત, સ્વપ્ન અને ગાઢ નિદ્રાથી પર શું છે?",
            "આસક્તિ અને ભય વગર જીવનનો આનંદ કેવી રીતે માણવો?",
            "ગીતા અને ઉપનિષદો અવિનાશી સત્યને કેવી રીતે સમજાવે છે?",
        ],
    },
    "daily_verse": {
        "en": [
            "How do I do my best without worrying about outcomes?",
            "How can I calm a restless mind?",
            "How do I enjoy life without clinging?",
            "What does Om mean in simple words?",
        ],
        "hi": [
            "फल की चिंता छोड़ कर्म पर ध्यान कैसे दें?",
            "अशांत मन को स्थिर कैसे करें?",
            "मोह के बिना जीवन का आनंद कैसे लें?",
            "सरल शब्दों में ॐ का क्या अर्थ है?",
        ],
        "mr": [
            "फळाची चिंता सोडून कामावर लक्ष कसे द्यावे?",
            "चंचल मन स्थिर कसे करावे?",
            "आसक्तीशिवाय जीवनाचा आनंद कसा घ्यावा?",
            "सोप्या शब्दांत ॐ चा अर्थ काय आहे?",
        ],
        "gu": [
            "ફળની ચિંતા છોડી કર્મ પર ધ્યાન કેવી રીતે આપવું?",
            "ચંચળ મનને સ્થિર કેવી રીતે કરવું?",
            "મોહ વગર જીવનનો આનંદ કેવી રીતે લેવો?",
            "સરળ શબ્દોમાં ॐ નો અર્થ શું છે?",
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
            "en": "Clear wisdom from the Gita & Upanishads.",
            "hi": "गीता और उपनिषदों से जीवन के सरल उत्तर।",
            "mr": "गीता आणि उपनिषदांमधून जीवनाची सोपी उत्तरे.",
            "gu": "ગીતા અને ઉપનિષદોમાંથી જીવનના સરળ ઉત્તરો.",
        }
        guest_subs = {
            "en": "Ask any everyday question in plain language — no Sanskrit background needed.",
            "hi": "सरल भाषा में कोई भी प्रश्न पूछें — संस्कृत ज्ञान की आवश्यकता नहीं।",
            "mr": "सोप्या भाषेत कोणताही प्रश्न विचारा — संस्कृत ज्ञानाची गरज नाही.",
            "gu": "સરળ ભાષામાં કોઈપણ પ્રશ્ન પૂછો — સંસ્કૃત જ્ઞાનની જરૂર નથી.",
        }
        return {
            "headline": guest_titles[lang],
            "subtext": guest_subs[lang],
            "focus_label": focus_lbl,
            "tokens_used": 0,
        }

    name = (first_name or "").strip() or {"en": "Friend", "hi": "मित्र", "mr": "मित्र", "gu": "મિત્ર"}[lang]
    headlines = {
        "en": f"{greeting}, {name}.",
        "hi": f"{greeting}, {name}।",
        "mr": f"{greeting}, {name}.",
        "gu": f"{greeting}, {name}.",
    }

    if last_verse:
        subs = {
            "en": f"Your focus: {focus_lbl} · Last read: {last_verse}.",
            "hi": f"आपका विषय: {focus_lbl} · पिछला श्लोक: {last_verse}।",
            "mr": f"तुमचा विषय: {focus_lbl} · मागील श्लोक: {last_verse}.",
            "gu": f"તમારો વિષય: {focus_lbl} · છેલ્લો શ્લોક: {last_verse}.",
        }
    else:
        subs = {
            "en": f"Tailored for {focus_lbl}. Ask anything or explore today's reflection below.",
            "hi": f"'{focus_lbl}' के लिए तैयार। नीचे कोई भी प्रश्न पूछें या आज का विचार पढ़ें।",
            "mr": f"'{focus_lbl}' साठी तयार. खाली कोणताही प्रश्न विचारा किंवा आजचा विचार वाचा.",
            "gu": f"'{focus_lbl}' માટે તૈયાર. નીચે કોઈપણ પ્રશ્ન પૂછો અથવા આજનો વિચાર વાંચો.",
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
