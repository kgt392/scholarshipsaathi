"""Hand-written interface text in English, Hindi and Marathi.

This is a fixed lookup table written by the team. No model translates anything at run time.
Scholarship content is shown in a language only when the official dataset has that text;
otherwise the app shows the official English text and says so.
"""
from __future__ import annotations

import streamlit as st

UI_LANGS = {"en": "English", "hi": "हिन्दी", "mr": "मराठी"}
# Content language names used by the backend -> UI code
CONTENT_TO_UI = {"english": "en", "hindi": "hi", "marathi": "mr"}
UI_TO_CONTENT = {v: k for k, v in CONTENT_TO_UI.items()}

# Native names of the 22 scheduled languages + English (for display).
NATIVE = {
    "english": "English", "hindi": "हिन्दी", "marathi": "मराठी", "bengali": "বাংলা", "tamil": "தமிழ்",
    "telugu": "తెలుగు", "gujarati": "ગુજરાતી", "kannada": "ಕನ್ನಡ", "malayalam": "മലയാളം", "punjabi": "ਪੰਜਾਬੀ",
    "odia": "ଓଡ଼ିଆ", "urdu": "اردو", "assamese": "অসমীয়া", "bodo": "बर'", "dogri": "डोगरी", "kashmiri": "کٲشُر",
    "konkani": "कोंकणी", "maithili": "मैथिली", "manipuri": "ꯃꯤꯇꯩꯂꯣꯟ", "nepali": "नेपाली", "sanskrit": "संस्कृतम्",
    "santali": "ᱥᱟᱱᱛᱟᱲᱤ", "sindhi": "سنڌي",
}

T: dict[str, dict[str, str]] = {
    # ---- navigation
    "nav.discover": {"en": "Discover", "hi": "खोजें", "mr": "शोधा"},
    "nav.saved": {"en": "Saved", "hi": "सहेजे गए", "mr": "जतन केलेले"},
    "nav.compare": {"en": "Compare", "hi": "तुलना", "mr": "तुलना"},
    "nav.reminders": {"en": "Reminders", "hi": "रिमाइंडर", "mr": "स्मरणपत्रे"},
    "nav.history": {"en": "History", "hi": "इतिहास", "mr": "इतिहास"},
    "nav.about": {"en": "About", "hi": "परिचय", "mr": "माहिती"},
    "nav.menu": {"en": "Menu", "hi": "मेनू", "mr": "मेनू"},
    "nav.lang": {"en": "App language", "hi": "ऐप की भाषा", "mr": "ॲपची भाषा"},
    "tagline": {"en": "Your Education Deserves<br>Every Opportunity.",
                "hi": "आपकी पढ़ाई को मिले<br>हर अवसर।", "mr": "तुमच्या शिक्षणाला मिळो<br>प्रत्येक संधी."},
    "side.foot": {"en": "Information from official Indian government portals.<br>Always confirm details on the official website before applying.",
                  "hi": "जानकारी आधिकारिक सरकारी पोर्टलों से।<br>आवेदन से पहले आधिकारिक वेबसाइट पर विवरण अवश्य जाँचें।",
                  "mr": "माहिती अधिकृत शासकीय पोर्टलवरून.<br>अर्ज करण्यापूर्वी अधिकृत संकेतस्थळावर तपशील नक्की तपासा."},
    # ---- hero
    "hero.kicker": {"en": "Multilingual · Official government sources", "hi": "बहुभाषी · आधिकारिक सरकारी स्रोत",
                    "mr": "बहुभाषिक · अधिकृत शासकीय स्रोत"},
    "hero.h1a": {"en": "Find scholarships that fit you —", "hi": "अपने लिए सही छात्रवृत्ति खोजें —",
                 "mr": "तुमच्यासाठी योग्य शिष्यवृत्ती शोधा —"},
    "hero.h1b": {"en": "in your own language.", "hi": "अपनी भाषा में।", "mr": "तुमच्या भाषेत."},
    "hero.p": {"en": "Describe what you need in English, हिंदी, मराठी or any of 22 Indian languages. We find matching government scholarships and link you straight to the official source.",
               "hi": "अपनी ज़रूरत हिंदी, English, मराठी या 22 भारतीय भाषाओं में से किसी में भी लिखें। हम मेल खाती सरकारी छात्रवृत्तियाँ खोजकर सीधे आधिकारिक स्रोत तक पहुँचाते हैं।",
               "mr": "तुमची गरज मराठी, हिंदी, English किंवा 22 भारतीय भाषांपैकी कोणत्याही भाषेत लिहा. आम्ही जुळणाऱ्या शासकीय शिष्यवृत्ती शोधून थेट अधिकृत स्रोताकडे नेतो."},
    "hero.typing": {"en": "People are asking", "hi": "लोग पूछ रहे हैं", "mr": "लोक विचारत आहेत"},
    # ---- stats
    "stat.schemes": {"en": "Scholarships & schemes", "hi": "छात्रवृत्ति व योजनाएँ", "mr": "शिष्यवृत्ती व योजना"},
    "stat.states": {"en": "States + All India", "hi": "राज्य + अखिल भारत", "mr": "राज्ये + अखिल भारत"},
    "stat.levels": {"en": "Every education level", "hi": "हर शिक्षा स्तर", "mr": "प्रत्येक शैक्षणिक स्तर"},
    "stat.langs": {"en": "Languages supported", "hi": "समर्थित भाषाएँ", "mr": "समर्थित भाषा"},
    # ---- banners
    "ban.param2": {"en": "<b>Powered by BharatGen Param 2</b> — search in your own language and we match the meaning, not just the exact words.",
                   "hi": "<b>BharatGen Param 2 द्वारा संचालित</b> — अपनी भाषा में खोजें, हम केवल शब्द नहीं, अर्थ मिलाते हैं।",
                   "mr": "<b>BharatGen Param 2 वर आधारित</b> — तुमच्या भाषेत शोधा, आम्ही फक्त शब्द नाही तर अर्थ जुळवतो."},
    "ban.unavail": {"en": "Smart multilingual search is being connected. Meanwhile you can browse and filter every scholarship below.",
                    "hi": "स्मार्ट बहुभाषी खोज जोड़ी जा रही है। तब तक आप नीचे सभी छात्रवृत्तियाँ देख और छाँट सकते हैं।",
                    "mr": "स्मार्ट बहुभाषिक शोध जोडला जात आहे. तोपर्यंत खाली सर्व शिष्यवृत्ती पाहा व गाळा."},
    # ---- search form
    "q.label": {"en": "What do you need help with?", "hi": "आपको किस चीज़ में मदद चाहिए?", "mr": "तुम्हाला कशासाठी मदत हवी आहे?"},
    "q.ph": {"en": "e.g. scholarship for my master's degree  /  मुझे इंजीनियरिंग के लिए छात्रवृत्ति चाहिए",
             "hi": "जैसे: मुझे इंजीनियरिंग की पढ़ाई के लिए छात्रवृत्ति चाहिए",
             "mr": "उदा.: मला इंजिनिअरिंगच्या शिक्षणासाठी शिष्यवृत्ती हवी आहे"},
    "q.lang": {"en": "Question language", "hi": "प्रश्न की भाषा", "mr": "प्रश्नाची भाषा"},
    "q.lang.help": {"en": "Auto detects the script you type in. Your words are matched directly — nothing is translated.",
                    "hi": "Auto आपकी लिपि पहचानता है। आपके शब्द सीधे मिलाए जाते हैं — कोई अनुवाद नहीं होता।",
                    "mr": "Auto तुमची लिपी ओळखते. तुमचे शब्द थेट जुळवले जातात — भाषांतर केले जात नाही."},
    "q.filters": {"en": "Narrow down (optional filters)", "hi": "और छाँटें (वैकल्पिक फ़िल्टर)", "mr": "अधिक गाळा (पर्यायी फिल्टर)"},
    "q.state": {"en": "State", "hi": "राज्य", "mr": "राज्य"},
    "q.state.help": {"en": "Selecting a state also shows All-India schemes.", "hi": "राज्य चुनने पर अखिल भारतीय योजनाएँ भी दिखेंगी।",
                     "mr": "राज्य निवडल्यावर अखिल भारतीय योजनाही दिसतील."},
    "q.level": {"en": "Education level", "hi": "शिक्षा स्तर", "mr": "शैक्षणिक स्तर"},
    "q.category": {"en": "Category", "hi": "श्रेणी", "mr": "प्रवर्ग"},
    "q.income": {"en": "Annual family income (₹)", "hi": "वार्षिक पारिवारिक आय (₹)", "mr": "वार्षिक कौटुंबिक उत्पन्न (₹)"},
    "q.income.ph": {"en": "Optional", "hi": "वैकल्पिक", "mr": "पर्यायी"},
    "q.income.help": {"en": "Hides schemes whose official income limit is lower. Schemes without a stated limit are still shown.",
                      "hi": "जिन योजनाओं की आधिकारिक आय-सीमा कम है वे छिप जाएँगी। जिनकी सीमा नहीं बताई गई, वे दिखेंगी।",
                      "mr": "ज्या योजनांची अधिकृत उत्पन्न मर्यादा कमी आहे त्या लपवल्या जातील. मर्यादा नमूद नसलेल्या दिसतील."},
    "q.open": {"en": "Only schemes open for applications", "hi": "केवल वे योजनाएँ जिनमें आवेदन खुले हैं", "mr": "फक्त अर्ज सुरू असलेल्या योजना"},
    "q.submit": {"en": "Search scholarships", "hi": "छात्रवृत्ति खोजें", "mr": "शिष्यवृत्ती शोधा"},
    "q.all": {"en": "All", "hi": "सभी", "mr": "सर्व"},
    "q.short": {"en": "Please type what you are looking for (at least 2 characters).",
                "hi": "कृपया लिखें कि आप क्या खोज रहे हैं (कम से कम 2 अक्षर)।",
                "mr": "कृपया तुम्ही काय शोधत आहात ते लिहा (किमान 2 अक्षरे)."},
    "q.spinner": {"en": "Finding scholarships that match your needs…", "hi": "आपकी ज़रूरत से मेल खाती छात्रवृत्तियाँ खोज रहे हैं…",
                  "mr": "तुमच्या गरजेशी जुळणाऱ्या शिष्यवृत्ती शोधत आहोत…"},
    "ex.label": {"en": "Try an example", "hi": "कोई उदाहरण आज़माएँ", "mr": "एखादे उदाहरण वापरून पाहा"},
    "need.label": {"en": "Or start from what describes you", "hi": "या जो आप पर लागू हो, उससे शुरू करें",
                   "mr": "किंवा तुम्हाला लागू होणाऱ्या पर्यायापासून सुरुवात करा"},
    "src.label": {"en": "Information from", "hi": "जानकारी का स्रोत", "mr": "माहितीचा स्रोत"},
    # ---- how it works
    "how.title": {"en": "How it works", "hi": "यह कैसे काम करता है", "mr": "हे कसे काम करते"},
    "how.1h": {"en": "Describe your need", "hi": "अपनी ज़रूरत बताइए", "mr": "तुमची गरज सांगा"},
    "how.1d": {"en": "Type in your own words and language — your course, state, or the help you need.",
               "hi": "अपने शब्दों और अपनी भाषा में लिखें — कोर्स, राज्य या जो मदद चाहिए।",
               "mr": "तुमच्या शब्दांत व भाषेत लिहा — अभ्यासक्रम, राज्य किंवा हवी असलेली मदत."},
    "how.2h": {"en": "See matching schemes", "hi": "मेल खाती योजनाएँ देखें", "mr": "जुळणाऱ्या योजना पाहा"},
    "how.2d": {"en": "Param 2 matches the meaning of your words with official scheme information, across languages.",
               "hi": "Param 2 आपके शब्दों का अर्थ आधिकारिक योजना-जानकारी से मिलाता है, भाषा चाहे कोई भी हो।",
               "mr": "Param 2 तुमच्या शब्दांचा अर्थ अधिकृत योजनेच्या माहितीशी जुळवते, भाषा कोणतीही असो."},
    "how.3h": {"en": "Apply on the official site", "hi": "आधिकारिक साइट पर आवेदन करें", "mr": "अधिकृत संकेतस्थळावर अर्ज करा"},
    "how.3d": {"en": "Save, compare, set deadline reminders and apply via the official portal.",
               "hi": "सहेजें, तुलना करें, अंतिम तिथि का रिमाइंडर लगाएँ और आधिकारिक पोर्टल से आवेदन करें।",
               "mr": "जतन करा, तुलना करा, अंतिम तारखेचे स्मरणपत्र लावा आणि अधिकृत पोर्टलवर अर्ज करा."},
    # ---- results
    "res.show_in": {"en": "Show results in", "hi": "परिणाम इस भाषा में दिखाएँ", "mr": "निकाल या भाषेत दाखवा"},
    "res.same": {"en": "Same as my question", "hi": "मेरे प्रश्न की भाषा", "mr": "माझ्या प्रश्नाची भाषा"},
    "res.found": {"en": "{n} scholarships found for “{q}”", "hi": "“{q}” के लिए {n} छात्रवृत्तियाँ मिलीं",
                  "mr": "“{q}” साठी {n} शिष्यवृत्ती सापडल्या"},
    "res.detected": {"en": "Question language: {lang}", "hi": "प्रश्न की भाषा: {lang}", "mr": "प्रश्नाची भाषा: {lang}"},
    "res.caption": {"en": "Ranked by how closely each scheme's official text matches your words. Relevance is not a guarantee of eligibility — always check the official criteria.",
                    "hi": "हर योजना का आधिकारिक विवरण आपके शब्दों से कितना मेल खाता है, उसी क्रम में। मेल खाना पात्रता की गारंटी नहीं है — आधिकारिक शर्तें ज़रूर देखें।",
                    "mr": "प्रत्येक योजनेचा अधिकृत मजकूर तुमच्या शब्दांशी किती जुळतो त्या क्रमाने. जुळणे म्हणजे पात्रतेची हमी नाही — अधिकृत अटी नक्की तपासा."},
    "res.none": {"en": "No closely matching scholarships found", "hi": "कोई निकट मेल खाती छात्रवृत्ति नहीं मिली",
                 "mr": "जवळून जुळणारी शिष्यवृत्ती सापडली नाही"},
    "res.none.d": {"en": "Try describing your need differently, or remove some filters.",
                   "hi": "अपनी ज़रूरत अलग शब्दों में लिखें या कुछ फ़िल्टर हटाएँ।",
                   "mr": "तुमची गरज वेगळ्या शब्दांत लिहा किंवा काही फिल्टर काढा."},
    "res.clear": {"en": "Clear results", "hi": "परिणाम हटाएँ", "mr": "निकाल काढा"},
    "res.top": {"en": "Best match", "hi": "सबसे अच्छा मेल", "mr": "सर्वोत्तम जुळणी"},
    "res.lang_note": {"en": "Some schemes have no {lang} summary yet — their official English text is shown instead. {lang} summaries were written by our team from the official English text (no machine translation in the app).",
                      "hi": "कुछ योजनाओं का {lang} सारांश अभी उपलब्ध नहीं है — वहाँ आधिकारिक अंग्रेज़ी पाठ दिखाया गया है। {lang} सारांश हमारी टीम ने आधिकारिक अंग्रेज़ी पाठ से लिखे हैं (ऐप में कोई मशीनी अनुवाद नहीं)।",
                      "mr": "काही योजनांचा {lang} सारांश अजून उपलब्ध नाही — तिथे अधिकृत इंग्रजी मजकूर दाखवला आहे. {lang} सारांश आमच्या टीमने अधिकृत इंग्रजी मजकुरावरून लिहिले आहेत (ॲपमध्ये यांत्रिक भाषांतर नाही)."},
    # ---- browse
    "br.title": {"en": "Explore all scholarships", "hi": "सभी छात्रवृत्तियाँ देखें", "mr": "सर्व शिष्यवृत्ती पाहा"},
    "br.sub": {"en": "Or search above to find the best matches for you.", "hi": "या ऊपर खोजें और अपने लिए सबसे अच्छे मेल पाएँ।",
               "mr": "किंवा वर शोधा आणि तुमच्यासाठी सर्वोत्तम जुळण्या मिळवा."},
    "br.kw": {"en": "Filter by name or keyword", "hi": "नाम या शब्द से छाँटें", "mr": "नाव किंवा शब्दाने गाळा"},
    "br.showing": {"en": "Showing {a} of {b} scholarships · page {p} of {t}", "hi": "{b} में से {a} छात्रवृत्तियाँ · पृष्ठ {p}/{t}",
                   "mr": "{b} पैकी {a} शिष्यवृत्ती · पान {p}/{t}"},
    "br.prev": {"en": "← Previous", "hi": "← पिछला", "mr": "← मागील"},
    "br.next": {"en": "Next →", "hi": "अगला →", "mr": "पुढील →"},
    "br.fallback": {"en": "<b>Browsing (smart search not yet active).</b> We couldn't run a smart search for “{q}” yet, so here is the full list filtered by your choices. These are <b>not</b> ranked by your words.",
                    "hi": "<b>सूची देख रहे हैं (स्मार्ट खोज अभी सक्रिय नहीं)।</b> “{q}” के लिए स्मार्ट खोज अभी नहीं हो सकी, इसलिए आपके फ़िल्टर के अनुसार पूरी सूची दी गई है। यह आपके शब्दों के क्रम में <b>नहीं</b> है।",
                    "mr": "<b>यादी पाहत आहात (स्मार्ट शोध अजून सुरू नाही).</b> “{q}” साठी स्मार्ट शोध अजून झाला नाही, म्हणून तुमच्या फिल्टरनुसार पूर्ण यादी दिली आहे. ती तुमच्या शब्दांनुसार क्रमाने <b>नाही</b>."},
    # ---- cards
    "card.level": {"en": "Education level", "hi": "शिक्षा स्तर", "mr": "शैक्षणिक स्तर"},
    "card.where": {"en": "Where it applies", "hi": "कहाँ लागू", "mr": "कुठे लागू"},
    "card.deadline": {"en": "Application deadline", "hi": "आवेदन की अंतिम तिथि", "mr": "अर्जाची अंतिम तारीख"},
    "card.benefits": {"en": "Financial benefits", "hi": "आर्थिक लाभ", "mr": "आर्थिक लाभ"},
    "card.who": {"en": "Who can apply", "hi": "कौन आवेदन कर सकता है", "mr": "कोण अर्ज करू शकतो"},
    "card.apply": {"en": "Apply on official portal ↗", "hi": "आधिकारिक पोर्टल पर आवेदन ↗", "mr": "अधिकृत पोर्टलवर अर्ज ↗"},
    "card.source": {"en": "Official source ↗", "hi": "आधिकारिक स्रोत ↗", "mr": "अधिकृत स्रोत ↗"},
    "card.why": {"en": "Why this matched — passages from the official text", "hi": "यह क्यों मेल खाया — आधिकारिक पाठ के अंश",
                 "mr": "हे का जुळले — अधिकृत मजकुरातील उतारे"},
    "card.details": {"en": "View details", "hi": "विवरण देखें", "mr": "तपशील पाहा"},
    "card.save": {"en": "Save", "hi": "सहेजें", "mr": "जतन करा"},
    "card.saved": {"en": "Saved", "hi": "सहेजा गया", "mr": "जतन केले"},
    "card.compare": {"en": "Compare", "hi": "तुलना करें", "mr": "तुलना करा"},
    "card.incompare": {"en": "In compare", "hi": "तुलना में", "mr": "तुलनेत"},
    "card.remind": {"en": "Remind me", "hi": "याद दिलाएँ", "mr": "आठवण करा"},
    "card.missing": {"en": "Not given in our source yet.", "hi": "हमारे स्रोत में अभी उपलब्ध नहीं।", "mr": "आमच्या स्रोतात अजून उपलब्ध नाही."},
    "card.missing_link": {"en": "See details on the official portal ↗", "hi": "आधिकारिक पोर्टल पर विवरण देखें ↗",
                          "mr": "अधिकृत पोर्टलवर तपशील पाहा ↗"},
    "card.not_stated": {"en": "Not stated", "hi": "उल्लेख नहीं", "mr": "नमूद नाही"},
    "card.deadline_ns": {"en": "Not officially stated", "hi": "आधिकारिक रूप से घोषित नहीं", "mr": "अधिकृतपणे जाहीर नाही"},
    "card.days_left": {"en": "{n} days left", "hi": "{n} दिन बाकी", "mr": "{n} दिवस बाकी"},
    "card.last_day": {"en": "Last day today", "hi": "आज अंतिम दिन", "mr": "आज शेवटचा दिवस"},
    "card.closed": {"en": "Deadline passed", "hi": "अंतिम तिथि निकल गई", "mr": "अंतिम तारीख उलटली"},
    "card.open": {"en": "Applications open", "hi": "आवेदन खुले हैं", "mr": "अर्ज सुरू"},
    "card.official_en": {"en": "Official text in English", "hi": "आधिकारिक पाठ अंग्रेज़ी में", "mr": "अधिकृत मजकूर इंग्रजीत"},
    "card.sec.overview": {"en": "Overview", "hi": "परिचय", "mr": "आढावा"},
    "card.sec.eligibility": {"en": "Eligibility", "hi": "पात्रता", "mr": "पात्रता"},
    "card.sec.benefits": {"en": "Benefits", "hi": "लाभ", "mr": "लाभ"},
    "card.sec.process": {"en": "How to apply", "hi": "आवेदन प्रक्रिया", "mr": "अर्ज प्रक्रिया"},
    "card.sec.summary_hindi": {"en": "Hindi summary", "hi": "हिंदी सारांश", "mr": "हिंदी सारांश"},
    "card.sec.summary_marathi": {"en": "Marathi summary", "hi": "मराठी सारांश", "mr": "मराठी सारांश"},
    # ---- page headers
    "pg.saved.t": {"en": "Saved Scholarships", "hi": "सहेजी गई छात्रवृत्तियाँ", "mr": "जतन केलेल्या शिष्यवृत्ती"},
    "pg.saved.s": {"en": "Your shortlist. Open details, compare, or set a deadline reminder.",
                   "hi": "आपकी चुनी हुई सूची। विवरण देखें, तुलना करें या रिमाइंडर लगाएँ।",
                   "mr": "तुमची निवडक यादी. तपशील पाहा, तुलना करा किंवा स्मरणपत्र लावा."},
    "pg.compare.t": {"en": "Compare Scholarships", "hi": "छात्रवृत्तियों की तुलना", "mr": "शिष्यवृत्तींची तुलना"},
    "pg.compare.s": {"en": "Pick up to 3 scholarships to see them side by side. Rows that differ are highlighted.",
                     "hi": "अधिकतम 3 छात्रवृत्तियाँ चुनकर साथ-साथ देखें। अलग पंक्तियाँ हाइलाइट होती हैं।",
                     "mr": "जास्तीत जास्त 3 शिष्यवृत्ती निवडून शेजारी शेजारी पाहा. वेगळ्या ओळी ठळक दिसतात."},
    "pg.rem.t": {"en": "Deadline Reminders", "hi": "अंतिम तिथि रिमाइंडर", "mr": "अंतिम तारीख स्मरणपत्रे"},
    "pg.rem.s": {"en": "Keep track of application dates so you never miss an opportunity.",
                 "hi": "आवेदन की तारीखों पर नज़र रखें ताकि कोई अवसर न छूटे।",
                 "mr": "अर्जाच्या तारखांवर लक्ष ठेवा, एकही संधी चुकू नये."},
    "pg.hist.t": {"en": "Search History", "hi": "खोज इतिहास", "mr": "शोध इतिहास"},
    "pg.hist.s": {"en": "Your recent searches. Run any of them again with one click.",
                  "hi": "आपकी हाल की खोजें। किसी को भी एक क्लिक में दोबारा चलाएँ।",
                  "mr": "तुमचे अलीकडील शोध. कोणताही शोध एका क्लिकमध्ये पुन्हा चालवा."},
    "pg.about.t": {"en": "About ScholarshipSaathi", "hi": "ScholarshipSaathi के बारे में", "mr": "ScholarshipSaathi विषयी"},
    "pg.about.s": {"en": "Your Education Deserves Every Opportunity.", "hi": "आपकी पढ़ाई को मिले हर अवसर।",
                   "mr": "तुमच्या शिक्षणाला मिळो प्रत्येक संधी."},
}

# Quick "describe yourself" starters: (key, material icon, filters, query per UI language)
NEEDS = [
    ("girls", ":material/school:", {"category": "Girls"},
     {"en": "Scholarship for girl students", "hi": "छात्राओं के लिए छात्रवृत्ति", "mr": "मुलींसाठी शिष्यवृत्ती"},
     {"en": "Girl student", "hi": "छात्रा", "mr": "विद्यार्थिनी"}),
    ("scst", ":material/diversity_3:", {"category": "SC/ST"},
     {"en": "Scholarship for SC/ST students", "hi": "अनुसूचित जाति/जनजाति विद्यार्थियों के लिए छात्रवृत्ति",
      "mr": "अनुसूचित जाती/जमातीच्या विद्यार्थ्यांसाठी शिष्यवृत्ती"},
     {"en": "SC / ST", "hi": "अनु. जाति / जनजाति", "mr": "अनु. जाती / जमाती"}),
    ("obc", ":material/groups:", {"category": "OBC/EBC/DNT"},
     {"en": "Scholarship for OBC students", "hi": "ओबीसी विद्यार्थियों के लिए छात्रवृत्ति", "mr": "इतर मागास वर्ग विद्यार्थ्यांसाठी शिष्यवृत्ती"},
     {"en": "OBC / EBC / DNT", "hi": "ओबीसी / ईबीसी", "mr": "इमाव / विजाभज"}),
    ("disability", ":material/accessible:", {"category": "Disability"},
     {"en": "Scholarship for students with disability", "hi": "दिव्यांग विद्यार्थियों के लिए छात्रवृत्ति",
      "mr": "दिव्यांग विद्यार्थ्यांसाठी शिष्यवृत्ती"},
     {"en": "Disability", "hi": "दिव्यांग", "mr": "दिव्यांग"}),
    ("merit", ":material/emoji_events:", {"category": "Merit"},
     {"en": "Merit scholarship for good marks", "hi": "अच्छे अंकों के लिए मेरिट छात्रवृत्ति", "mr": "चांगल्या गुणांसाठी गुणवत्ता शिष्यवृत्ती"},
     {"en": "Merit / toppers", "hi": "मेधावी", "mr": "गुणवंत"}),
    ("research", ":material/science:", {"education_level": "PhD"},
     {"en": "Fellowship for PhD research", "hi": "पीएचडी शोध के लिए फ़ेलोशिप", "mr": "पीएचडी संशोधनासाठी फेलोशिप"},
     {"en": "PhD / research", "hi": "पीएचडी / शोध", "mr": "पीएचडी / संशोधन"}),
    ("school", ":material/backpack:", {"education_level": "School"},
     {"en": "Scholarship for school students", "hi": "स्कूल के विद्यार्थियों के लिए छात्रवृत्ति", "mr": "शाळेतील विद्यार्थ्यांसाठी शिष्यवृत्ती"},
     {"en": "School student", "hi": "स्कूली विद्यार्थी", "mr": "शालेय विद्यार्थी"}),
    ("maha", ":material/location_on:", {"state": "Maharashtra"},
     {"en": "Scholarship in Maharashtra", "hi": "महाराष्ट्र में छात्रवृत्ति", "mr": "महाराष्ट्रातील शिष्यवृत्ती"},
     {"en": "Maharashtra", "hi": "महाराष्ट्र", "mr": "महाराष्ट्र"}),
]


def lang() -> str:
    return st.session_state.get("ui_lang") or "en"


def t(key: str, **kw) -> str:
    entry = T.get(key)
    if entry is None:
        return key
    text = entry.get(lang()) or entry["en"]
    return text.format(**kw) if kw else text


def content_lang(choice_ui: str | None, detected: str | None) -> str:
    """Which content language to show: an explicit choice, else the language of the question,
    else the app language. Returns 'english' | 'hindi' | 'marathi'."""
    if choice_ui in UI_TO_CONTENT:
        return UI_TO_CONTENT[choice_ui]
    if detected in CONTENT_TO_UI:
        return detected
    return UI_TO_CONTENT.get(lang(), "english")


def pick_text(s: dict, want: str) -> tuple[str, str]:
    """Return (summary text, language it is written in) for a scholarship card."""
    summaries = s.get("summaries") or {}
    if want in summaries:
        return summaries[want], want
    if "english" in summaries:
        return summaries["english"], "english"
    return " ".join((s.get("description") or "").split()), "english"


def pick_name(s: dict, want: str) -> tuple[str, str | None]:
    """(main title, secondary title). Shows the official local-language name first when asked for it."""
    en = s.get("name_en") or s.get("name") or ""
    local = s.get("name_local")
    if local and want in ("hindi", "marathi"):
        return local, en
    return en, local
