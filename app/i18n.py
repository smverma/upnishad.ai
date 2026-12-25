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
            "What does Karmanye Vadhikaraste (BG 2.47) mean in daily life?",
            "How does the Bhagavad Gita calm an anxious, restless mind?",
            "How can I control anger and overthinking?",
            "Explain Asato Ma Sadgamaya in simple words",
        ],
        "hi": [
            "कर्मण्येवाधिकारस्ते (गीता 2.47) का दैनिक जीवन में क्या अर्थ है?",
            "भगवद्गीता के अनुसार अशांत मन को कैसे शांत करें?",
            "क्रोध और चिंता से कैसे बाहर निकलें?",
            "'असतो मा सद्गमय' श्लोक का सरल अर्थ बताएँ",
        ],
        "mr": [
            "'कर्मण्येवाधिकारस्ते' (गीता २.४७) चा दैनंदिन जीवनात अर्थ काय?",
            "भगवद्गीतेनुसार चंचल व अस्वस्थ मन कसे शांत करावे?",
            "राग आणि चिंतेवर नियंत्रण कसे मिळवावे?",
            "'असतो मा सद्गमय' श्लोकाचा सोपा अर्थ सांगा",
        ],
        "gu": [
            "'કર્મણ્યેવાધિકારસ્તે' (ગીતા ૨.૪૭) નો દૈનિક જીવનમાં અર્થ શું છે?",
            "ભગવદ્ગીતા મુજબ અશાંત મનને કેવી રીતે શાંત કરવું?",
            "ક્રોધ અને ચિંતામાંથી કેવી રીતે બહાર આવવું?",
            "'અસતો મા સદ્ગમય' શ્લોકનો સરળ અર્થ સમજાવો",
        ],
    },
    "dharma_purpose": {
        "en": [
            "What does Karmanye Vadhikaraste teach about work & stress?",
            "Explain Yada Yada Hi Dharmasya (BG 4.7)",
            "What does Vasudhaiva Kutumbakam mean today?",
            "How does Vidya Dadati Vinayam define true success?",
        ],
        "hi": [
            "फल की चिंता किए बिना श्रेष्ठ कर्म कैसे करें (गीता 2.47)?",
            "'यदा यदा हि धर्मस्य' (गीता 4.7) का क्या संदेश है?",
            "'वसुधैव कुटुम्बकम्' का आधुनिक जीवन में क्या अर्थ है?",
            "'विद्या ददाति विनयम्' सच्ची सफलता कैसे सिखाता है?",
        ],
        "mr": [
            "फळाची चिंता न करता उत्तम कर्म कसे करावे (गीता २.४७)?",
            "'यदा यदा हि धर्मस्य' (गीता ४.७) चा संदेश काय आहे?",
            "'वसुधैव कुटुम्बकम्' चा आजच्या जीवनात अर्थ काय?",
            "'विद्या ददाति विनयम्' खऱ्या यशाबद्दल काय सांगते?",
        ],
        "gu": [
            "ફળની ચિંતા વગર શ્રેષ્ઠ કર્મ કેવી રીતે કરવું (ગીતા ૨.૪૭)?",
            "'યદા યદા હિ ધર્મસ્ય' (ગીતા ૪.૭) નો સંદેશ શું છે?",
            "'વસુધૈવ કુટુમ્બકમ્' નો આજના જીવનમાં અર્થ શું છે?",
            "'વિદ્યા દદાતિ વિનયમ્' સાચી સફળતા વિશે શું શીખવે છે?",
        ],
    },
    "advaita_philosophy": {
        "en": [
            "Explain Vasamsi Jirnani (BG 2.22) on change & renewal",
            "How do the Gita and Upanishads describe the eternal Self?",
            "What does Gayatri Mantra pray for?",
            "What does Isha Upanishad Mantra 1 teach about non-clinging?",
        ],
        "hi": [
            "'वासांसि जीर्णानि' (गीता 2.22) परिवर्तन को कैसे समझाता है?",
            "गीता और उपनिषद अविनाशी आत्मा का क्या वर्णन करते हैं?",
            "गायत्री मंत्र में किस ज्ञान की प्रार्थना की गई है?",
            "ईशोपनिषद मंत्र 1 अनासक्ति के बारे में क्या सिखाता है?",
        ],
        "mr": [
            "'वासांसि जीर्णानि' (गीता २.२२) बदलाबद्दल काय शिकवते?",
            "गीता आणि उपनिषदे शाश्वत आत्म्याबद्दल काय सांगतात?",
            "गायत्री मंत्रात कोणत्या ज्ञानाची प्रार्थना आहे?",
            "ईशोपनिषद मंत्र १ अनासक्तीबद्दल काय शिकवते?",
        ],
        "gu": [
            "'વાસાંસિ જીર્ણાનિ' (ગીતા ૨.૨૨) પરિવર્તન વિશે શું સમજાવે છે?",
            "ગીતા અને ઉપનિષદો અવિનાશી આત્મા વિશે શું કહે છે?",
            "ગાયત્રી મંત્રમાં કયા જ્ઞાનની પ્રાર્થના છે?",
            "ઈશોપનિષદ મંત્ર ૧ અનાસક્તિ વિશે શું શીખવે છે?",
        ],
    },
    "daily_verse": {
        "en": [
            "Explain Karmanye Vadhikaraste (BG 2.47)",
            "What does Sarve Bhavantu Sukhinah mean?",
            "How do I make my mind my friend (BG 6.5)?",
            "Explain Yada Yada Hi Dharmasya (BG 4.7)",
        ],
        "hi": [
            "कर्मण्येवाधिकारस्ते (गीता 2.47) सरल भाषा में समझाइए",
            "'सर्वे भवन्तु सुखिनः' श्लोक का अर्थ क्या है?",
            "मन को अपना मित्र कैसे बनाएँ (गीता 6.5)?",
            "'यदा यदा हि धर्मस्य' (गीता 4.7) का अर्थ बताएँ",
        ],
        "mr": [
            "'कर्मण्येवाधिकारस्ते' (गीता २.४७) सोप्या भाषेत समजावून सांगा",
            "'सर्वे भवन्तु सुखिनः' श्लोकाचा अर्थ काय आहे?",
            "मन स्वतःचा मित्र कसे बनवावे (गीता ६.५)?",
            "'यदा यदा हि धर्मस्य' (गीता ४.७) चा अर्थ सांगा",
        ],
        "gu": [
            "'કર્મણ્યેવાધિકારસ્તે' (ગીતા ૨.૪૭) સરળ ભાષામાં સમજાવો",
            "'સર્વે ભવન્તુ સુખિનઃ' શ્લોકનો અર્થ શું છે?",
            "મનને પોતાનો મિત્ર કેવી રીતે બનાવવું (ગીતા ૬.૫)?",
            "'યદા યદા હિ ધર્મસ્ય' (ગીતા ૪.૭) નો અર્થ જણાવો",
        ],
    },
}

CRISIS_MESSAGES: Dict[str, str] = {
    "en": (
        "It sounds like you may be going through a very difficult moment. "
        "GitaSaar is an educational scripture study tool—not a therapist, crisis counselor, or medical service—and you deserve real human support right now.\n\n"
        "**Immediate Free & Confidential Help:**\n"
        "- **India (Tele-MANAS 24/7)**: Call **14416** or **1-800-891-4416**\n"
        "- **India (KIRAN Mental Health)**: Call **1800-599-0019**\n"
        "- **US & Canada**: Call or text **988**\n"
        "- **UK**: Call **111** or Samaritans **116 123**\n\n"
        "Please reach out to someone you trust or call one of these helplines right now."
    ),
    "hi": (
        "ऐसा लगता है कि आप इस समय बहुत कठिन दौर से गुज़र रहे हैं। "
        "गीतासार (GitaSaar) केवल एक शैक्षणिक अध्ययन माध्यम है—कोई चिकित्सक या संकट परामर्शदाता नहीं। इस समय आपको वास्तविक मानवीय सहायता की आवश्यकता है।\n\n"
        "**तत्काल नि:शुल्क और गोपनीय सहायता (24/7):**\n"
        "- **भारत (Tele-MANAS)**: कॉल करें **14416** या **1-800-891-4416**\n"
        "- **भारत (KIRAN हेल्पलाइन)**: कॉल करें **1800-599-0019**\n"
        "- **अंतरराष्ट्रीय (US/Canada)**: कॉल या टेक्स्ट **988**\n\n"
        "कृपया अभी किसी विश्वसनीय व्यक्ति से बात करें या इन हेल्पलाइन नंबरों पर संपर्क करें।"
    ),
    "mr": (
        "तुम्ही सध्या खूप कठीण मानसिक परिस्थितीतून जात आहात असे वाटते. "
        "गीतासार (GitaSaar) हे केवळ शैक्षणिक अभ्यासाचे साधन आहे—वैद्यकीय किंवा मानसोपचार सेवा नाही. तुम्हाला आत्ता प्रत्यक्ष मानवी आधाराची गरज आहे.\n\n"
        "**तातडीची मोफत व गोपनीय मदत (24/7):**\n"
        "- **भारत (Tele-MANAS)**: कॉल करा **14416** किंवा **1-800-891-4416**\n"
        "- **भारत (KIRAN हेल्पलाइन)**: कॉल करा **1800-599-0019**\n"
        "- **US/Canada**: कॉल किंवा टेक्स्ट **988**\n\n"
        "कृपया आत्ताच तुमच्या जवळच्या विश्वासू व्यक्तीशी बोला किंवा वरील हेल्पलाइनवर संपर्क साधा."
    ),
    "gu": (
        "એવું લાગે છે કે તમે અત્યારે ખૂબ જ મુશ્કેલ સમયમાંથી પસાર થઈ રહ્યા છો. "
        "ગીતાસાર (GitaSaar) માત્ર એક શૈક્ષણિક અભ્યાસનું સાધન છે—કોઈ તબીબી કે માનસિક સારવાર સેવા નથી. તમને અત્યારે સાચા માનવીય સહારાની જરૂર છે.\n\n"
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
            "en": "Timeless wisdom from the Bhagavad Gita & sacred shlokas.",
            "hi": "भगवद्गीता और कालजयी श्लोकों से जीवन के सरल उत्तर।",
            "mr": "भगवद्गीता आणि प्रसिद्ध श्लोकांमधून जीवनाची सोपी उत्तरे.",
            "gu": "ભગવદ્ગીતા અને પ્રખ્યાત શ્લોકોમાંથી જીવનના સરળ ઉત્તરો.",
        }
        guest_subs = {
            "en": "Ask everyday life questions and read verified Sanskrit shlokas in plain language — no Sanskrit needed.",
            "hi": "जीवन के प्रश्न पूछें और सत्यापित भगवद्गीता व प्रसिद्ध श्लोक सरल भाषा में पढ़ें।",
            "mr": "जीवनातील प्रश्न विचारा आणि सत्यापित भगवद्गीता व प्रसिद्ध श्लोक सोप्या भाषेत वाचा.",
            "gu": "જીવનના પ્રશ્નો પૂછો અને સત્યાપિત ભગવદ્ગીતા તથા પ્રખ્યાત શ્લોકો સરળ ભાષામાં વાંચો.",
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
