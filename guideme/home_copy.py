"""Learner-facing Home copy in English, Hindi and Marathi."""

from guideme.contracts import ObservationOutcome, SessionPhase

LANGUAGES = ("English", "हिन्दी", "मराठी")

COPY = {
    "home": (
        "What would you like to learn?",
        "आप क्या सीखना चाहते हैं?",
        "तुम्हाला काय शिकायचे आहे?",
    ),
    "subtitle": (
        "I’ll guide you, one step at a time.",
        "मैं हर कदम पर आपका मार्गदर्शन करूँगा।",
        "मी तुम्हाला प्रत्येक पावलावर मार्गदर्शन करेन.",
    ),
    "language": ("Guide language", "निर्देशों की भाषा", "सूचनांची भाषा"),
    "settings": ("Settings", "सेटिंग्स", "सेटिंग्ज"),
    "size": ("Text size", "अक्षरों का आकार", "अक्षरांचा आकार"),
    "contrast": ("High contrast", "रंगों का अधिक अंतर", "रंगांमध्ये जास्त फरक"),
    "done": ("Back to home", "मुख्य स्क्रीन पर लौटें", "मुख्य स्क्रीनवर परत जा"),
    "learning_explanation": (
        "Save your language, text size, contrast and up to 30 verified lesson summaries on this device. "
        "Turning off saving clears this data. Reset clears history and restores default settings.",
        "अपनी भाषा, अक्षरों का आकार, रंगों का अंतर और सत्यापित पाठों के अधिकतम 30 सारांश इस डिवाइस पर "
        "सहेजें। सहेजना बंद करने पर यह डेटा मिट जाएगा। रीसेट करने से इतिहास मिटता है और मूल सेटिंग्स लौटती हैं।",
        "तुमची भाषा, अक्षरांचा आकार, रंगांमधील फरक आणि पडताळलेल्या धड्यांचे जास्तीत जास्त ३० सारांश "
        "या डिव्हाइसवर जतन करा. जतन करणे बंद केल्यावर हा डेटा मिटेल. रीसेट केल्यावर इतिहास मिटतो आणि मूळ सेटिंग्ज परत येतात.",
    ),
    "learning_on": ("Saving is on.", "सहेजना चालू है।", "डेटा जतन करणे सुरू आहे."),
    "learning_off": ("Saving is off.", "सहेजना बंद है।", "डेटा जतन करणे बंद आहे."),
    "learning_invalid": (
        "Saved data could not be read. Saving is off. Turn it on to start fresh.",
        "सहेजा गया डेटा पढ़ा नहीं जा सका। सहेजना बंद है। नई शुरुआत के लिए इसे चालू करें।",
        "जतन केलेला डेटा वाचता आला नाही. जतन करणे बंद आहे. नव्याने सुरू करण्यासाठी ते चालू करा.",
    ),
    "learning_unavailable": (
        "Saving is unavailable. Your settings apply for this session.",
        "सहेजने की सुविधा उपलब्ध नहीं है। आपकी सेटिंग्स इस सत्र के लिए लागू हैं।",
        "डेटा जतन करण्याची सुविधा उपलब्ध नाही. तुमची सेटिंग्ज या सत्रासाठी लागू आहेत.",
    ),
    "learning_failed": (
        "The change could not be saved. Your saved data is unchanged.",
        "बदलाव सहेजा नहीं जा सका। आपका सहेजा गया डेटा पहले जैसा है।",
        "बदल जतन करता आला नाही. तुमचा जतन केलेला डेटा पूर्वीसारखाच आहे.",
    ),
    "learning_enable": ("Turn on saving", "सहेजना चालू करें", "जतन करणे सुरू करा"),
    "learning_disable": ("Turn off and clear", "बंद करें और मिटाएँ", "बंद करा आणि मिटवा"),
    "learning_empty": ("No saved lessons.", "कोई पाठ सहेजा नहीं गया है।", "एकही धडा जतन केलेला नाही."),
    "learning_delete": ("Delete history", "इतिहास मिटाएँ", "इतिहास मिटवा"),
    "learning_reset": ("Reset saved data", "डेटा रीसेट करें", "डेटा रीसेट करा"),
    "learning_full": ("Full help", "पूरी मदद", "पूर्ण मदत"),
    "learning_hints": ("Hints", "संकेत", "सूचना"),
    "learning_independent": ("Independent", "बिना मदद", "मदतीशिवाय"),
    "learning_record": (
        "{lesson} ({version})\n{day} · Completed · {assistance}",
        "{lesson} ({version})\n{day} · पूरा किया · {assistance}",
        "{lesson} ({version})\n{day} · पूर्ण केला · {assistance}",
    ),
    "voice": ("Use voice", "बोलकर बताएँ", "बोलून सांगा"),
    "mic_off": (
        "Voice unavailable. Microphone off.",
        "बोलकर बताने की सुविधा उपलब्ध नहीं है। माइक्रोफ़ोन बंद है।",
        "बोलून सांगण्याची सुविधा उपलब्ध नाही. मायक्रोफोन बंद आहे.",
    ),
    "ask": (
        "What do you need help with?",
        "आपको किस काम में मदद चाहिए?",
        "तुम्हाला कोणत्या कामासाठी मदत हवी आहे?",
    ),
    "ask_short": ("Type a request…", "अपना सवाल लिखें…", "तुमचा प्रश्न लिहा…"),
    "find": ("Find help", "मदद ढूँढें", "मदत शोधा"),
    "help_off": (
        "Typed help is unavailable in this version.",
        "इस संस्करण में लिखकर मदद नहीं मिल सकती।",
        "या आवृत्तीत लिहून मदत मिळत नाही.",
    ),
    "practice": ("Practice a task", "किसी काम का अभ्यास करें", "एखाद्या कामाचा सराव करा"),
    "lessons_off": (
        "Lessons unavailable",
        "अभ्यास के पाठ उपलब्ध नहीं हैं",
        "सरावाचे धडे उपलब्ध नाहीत",
    ),
    "document": ("Find a document", "दस्तावेज़ ढूँढें", "दस्तऐवज शोधा"),
    "document_detail": (
        "Find a file in File Explorer.",
        "File Explorer में फ़ाइल ढूँढें।",
        "File Explorer मध्ये फाइल शोधा.",
    ),
    "text_size": ("Make text bigger", "अक्षर बड़े करें", "अक्षरे मोठी करा"),
    "text_size_detail": (
        "Find text size in Settings.",
        "सेटिंग्स में अक्षरों का आकार ढूँढें।",
        "सेटिंग्जमध्ये अक्षरांचा आकार शोधा.",
    ),
    "bluetooth": ("Find Bluetooth", "Bluetooth ढूँढें", "Bluetooth शोधा"),
    "bluetooth_detail": (
        "Find Bluetooth in Settings.",
        "सेटिंग्स में Bluetooth ढूँढें।",
        "सेटिंग्जमध्ये Bluetooth शोधा.",
    ),
    "privacy": (
        "You’re always in control of your computer.",
        "अपने कंप्यूटर का नियंत्रण हमेशा आपके हाथ में है।",
        "तुमच्या संगणकाचे नियंत्रण नेहमी तुमच्याच हातात आहे.",
    ),
    "access_off": ("Window access off", "विंडो देखना बंद है", "विंडो पाहणे बंद आहे"),
    "access_on": (
        "Window access on · selected window only",
        "विंडो देखना चालू है · केवल चुनी हुई विंडो",
        "विंडो पाहणे चालू आहे · फक्त निवडलेली विंडो",
    ),
    "no_instruction": ("No instruction yet.", "अभी कोई निर्देश नहीं है।", "अजून कोणतीही सूचना नाही."),
    "repeat": ("Repeat", "दोहराएँ", "पुन्हा सांगा"),
    "repeat_instruction": ("Repeat instruction", "निर्देश दोहराएँ", "सूचना पुन्हा सांगा"),
    "pause": ("Pause", "ठहरें", "थांबा"),
    "stop": ("Stop", "बंद करें", "बंद करा"),
}

SESSION_STATUS = {
    SessionPhase.IDLE: (
        "Desktop observation is off.", "डेस्कटॉप देखना बंद है।", "डेस्कटॉप पाहणे बंद आहे.",
    ),
    SessionPhase.OBSERVING: (
        "Checking the selected window.", "चुनी हुई विंडो की जाँच हो रही है।", "निवडलेली विंडो तपासत आहोत.",
    ),
    SessionPhase.STOPPED: (
        "Stopped. Desktop observation is off.",
        "सत्र बंद है। डेस्कटॉप देखना बंद है।",
        "सत्र बंद झाले. डेस्कटॉप पाहणे बंद आहे.",
    ),
}

PAUSED_STATUS = {
    None: (
        "Paused. Desktop observation is off.",
        "सत्र रुका है। डेस्कटॉप देखना बंद है।",
        "सत्र थांबवले आहे. डेस्कटॉप पाहणे बंद आहे.",
    ),
    ObservationOutcome.DISCOVERED: (
        "Window checked. Desktop observation is off.",
        "विंडो की जाँच हो गई। डेस्कटॉप देखना बंद है।",
        "विंडो तपासली. डेस्कटॉप पाहणे बंद आहे.",
    ),
    ObservationOutcome.AMBIGUOUS: (
        "Multiple controls matched. Desktop observation is off.",
        "एक से ज़्यादा विकल्प मिले। डेस्कटॉप देखना बंद है।",
        "एकापेक्षा जास्त पर्याय जुळले. डेस्कटॉप पाहणे बंद आहे.",
    ),
    ObservationOutcome.UNAVAILABLE: (
        "Desktop observation is unavailable.",
        "डेस्कटॉप देखने की सुविधा उपलब्ध नहीं है।",
        "डेस्कटॉप पाहण्याची सुविधा उपलब्ध नाही.",
    ),
    ObservationOutcome.FAILED: (
        "GuideMe could not check the selected window.",
        "GuideMe चुनी हुई विंडो की जाँच नहीं कर सका।",
        "GuideMe ला निवडलेली विंडो तपासता आली नाही.",
    ),
    ObservationOutcome.TIMED_OUT: (
        "The window check took too long and stopped.",
        "विंडो की जाँच में बहुत समय लगा, इसलिए जाँच बंद हो गई।",
        "विंडो तपासायला खूप वेळ लागला, त्यामुळे तपासणी बंद झाली.",
    ),
}
