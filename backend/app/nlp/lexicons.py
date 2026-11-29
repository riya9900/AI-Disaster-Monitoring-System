"""Hand-written multilingual lexicons (English, Hindi, Punjabi).

Matching rules (see textutils.TermSet):
  * "term*"  -> prefix match (the word may continue)
  * "term"   -> whole-word match
  * spelling variants (nukta etc.) are folded automatically.

These lists are the "rule-based" half of the hybrid NLP system.  They are plain
data on purpose: a teacher or domain expert can read and extend them.
"""

# ---------------------------------------------------------------- disaster types
DISASTER_TERMS: dict[str, list[str]] = {
    "flood": [
        # en
        "flood*", "inundat*", "waterlogg*", "submerged", "overflow*", "dam release", "dam gates",
        "water level", "danger mark", "embankment*", "breach*", "cloudburst", "river bank*", "swollen", "baadh", "paani bhar*", "pani bhar*", "water rising", "water is rising",
        "rising water", "water entered", "water entering", "water has entered", "water everywhere", "knee deep", "waist deep", "neck deep", "chest deep",
        # hi
        "बाढ़*", "जलमग्न*", "पानी भर*", "डूब*", "जलभराव", "तटबंध", "उफान*", "बादल फट*", "जलस्तर", "जल स्तर", "पानी बढ़*", "पानी घुस*", "पानी आ गया", "पानी चढ़*", "कमर तक पानी", "गले तक पानी",
        # pa
        "ਹੜ੍ਹ*", "ਹੜ*", "ਪਾਣੀ ਭਰ*", "ਡੁੱਬ*", "ਬੰਨ੍ਹ*", "ਪਾਣੀ ਦਾ ਪੱਧਰ", "ਪਾਣੀ ਚੜ੍ਹ*", "ਪਾਣੀ ਵਧ*", "ਪਾਣੀ ਵੜ*", "ਪਾਣੀ ਆ ਗਿਆ",
    ],
    "earthquake": [
        "earthquake*", "quake*", "tremor*", "aftershock*", "magnitude", "seismic", "richter", "epicent*",
        "भूकंप*", "भूकम्प*", "झटके", "झटका", "कंपन", "तीव्रता",
        "ਭੂਚਾਲ*", "ਝਟਕ*", "ਕੰਬਣੀ", "ਤੀਬਰਤਾ",
    ],
    "fire": [
        "fire", "fires", "firefighter*", "fire brigade", "fire engine*", "blaze", "burning", "burnt", "flames",
        "wildfire*", "smoke", "inferno", "short circuit", "explosion*", "blast", "caught fire",
        "आग", "आगजनी", "आग लग*", "धुआं", "दमकल", "अग्निशमन", "लपटें", "लपटों", "जल रह*", "विस्फोट*", "धमाका", "ब्लास्ट",
        "ਅੱਗ", "ਅੱਗਜ਼ਨੀ", "ਅੱਗ ਲੱਗ*", "ਧੂੰਆਂ", "ਫਾਇਰ ਬ੍ਰਿਗੇਡ", "ਲਾਟਾਂ", "ਸੜ ਰਿਹ*", "ਧਮਾਕਾ", "ਬਲਾਸਟ",
    ],
    "landslide": [
        "landslide*", "land slide*", "landslip*", "mudslide*", "mud slide*", "rockslide*", "rock fall", "rockfall",
        "avalanche*", "boulders", "slope collapse",
        "भूस्खलन*", "लैंडस्लाइड", "पहाड़ खिसक*", "पहाड़ टूट*", "चट्टान*", "पहाड़ दरक*",
        "ਜ਼ਮੀਨ ਖਿਸਕ*", "ਢਿੱਗ*", "ਲੈਂਡਸਲਾਈਡ", "ਪਹਾੜ ਖਿਸਕ*", "ਚੱਟਾਨ*",
    ],
    "storm": [
        "cyclone*", "storm*", "hurricane*", "typhoon*", "tornado*", "gale*", "lightning", "thunderstorm*",
        "hailstorm*", "heavy rain*", "torrential", "strong wind*", "windstorm*", "squall*", "uprooted",
        "तूफान*", "चक्रवात*", "आंधी", "ओले", "ओलावृष्टि", "बिजली गिर*", "भारी बारिश", "तेज हवा*", "बवंडर", "आँधी",
        "ਤੂਫ਼ਾਨ*", "ਤੂਫਾਨ*", "ਚੱਕਰਵਾਤ", "ਹਨੇਰੀ", "ਗੜੇ*", "ਭਾਰੀ ਮੀਂਹ", "ਭਾਰੀ ਬਾਰਿਸ਼", "ਬਿਜਲੀ ਡਿੱਗ*", "ਝੱਖੜ*",
    ],
    "other": [
        "collapse*", "gas leak*", "stampede", "chemical leak*", "heatwave*", "heat wave*", "capsiz*", "derail*",
        "disaster*", "calamity", "emergency", "building fell", "bridge collapse*", "industrial accident",
        "इमारत गिर*", "मकान गिर*", "गैस रिसाव", "भगदड़", "हादसा", "आपदा", "आपातकाल", "लू", "पुल गिर*",
        "ਇਮਾਰਤ ਡਿੱਗ*", "ਘਰ ਡਿੱਗ*", "ਗੈਸ ਲੀਕ", "ਭਗਦੜ", "ਹਾਦਸਾ", "ਆਫ਼ਤ", "ਆਪਦਾ", "ਲੂ", "ਪੁਲ ਡਿੱਗ*",
    ],
}

# Phrases that look like disasters but are not (idioms, ads, entertainment).
FALSE_POSITIVE_TERMS: list[str] = [
    "fire sale", "on fire", "fire emoji", "fire hd", "firestick", "fire tv", "fire in my belly", "flood of",
    "disaster movie", "what a disaster", "absolute disaster", "complete disaster", "utter disaster", "total disaster", "is a disaster", "was a disaster", "storm in a teacup",
    "brain storm*", "brainstorm*", "lightning mcqueen", "lightning fast", "blast from the past", "blasting music",
    "burning calories", "burning question", "smoke detector sale", "bomb", "movie", "trailer", "episode", "song",
    "फिल्म", "गाना", "सेल", "ਫਿਲਮ", "ਗਾਣਾ", "ਸੇਲ",
]

# ---------------------------------------------------------------- needs / resources
NEED_TERMS: dict[str, list[str]] = {
    "food": [
        "food", "ration*", "meal*", "hungry", "hunger", "groceries", "rice", "flour", "khichdi", "langar",
        "biscuit*", "milk", "food packet*", "starving", "eat", "khana",
        "खाना", "भोजन", "राशन", "भूख*", "भूखे", "आटा", "चावल", "लंगर", "दूध", "खिचड़ी", "खाने",
        "ਖਾਣਾ", "ਖਾਣ", "ਲੰਗਰ", "ਰਾਸ਼ਨ", "ਭੁੱਖ*", "ਭੁੱਖੇ", "ਆਟਾ", "ਦੁੱਧ", "ਚੌਲ", "ਰੋਟੀ",
    ],
    "water": [
        "drinking water", "clean water", "safe water", "bottled water", "water bottle*", "water tanker*",
        "potable", "thirst*", "peene ka paani", "paani chahiye", "pani chahiye", "water supply", "need water", "no water", "without water", "water packet*",
        "पीने का पानी", "पीने के पानी", "पेयजल", "साफ पानी", "प्यास*", "प्यासे", "पानी चाहिए", "पानी की बोतल*",
        "पानी के टैंकर", "पानी की कमी", "पानी नहीं", "बिना पानी",
        "ਪੀਣ ਵਾਲਾ ਪਾਣੀ", "ਪੀਣ ਦਾ ਪਾਣੀ", "ਸਾਫ਼ ਪਾਣੀ", "ਪਿਆਸ*", "ਪਿਆਸੇ", "ਪਾਣੀ ਚਾਹੀਦਾ", "ਪਾਣੀ ਦੀਆਂ ਬੋਤਲਾਂ", "ਪਾਣੀ ਦੇ ਟੈਂਕਰ",
        "ਪਾਣੀ ਦੀ ਕਮੀ", "ਪਾਣੀ ਨਹੀਂ", "ਬਿਨਾਂ ਪਾਣੀ",
    ],
    "medicine": [
        "medicine*", "medication*", "insulin", "tablet*", "first aid", "antibiotic*", "ors", "bandage*",
        "oxygen", "medical suppl*", "syringe*", "painkiller*", "dressing",
        "दवा", "दवाएं", "दवाइयां", "दवाई", "इंसुलिन", "ऑक्सीजन", "प्राथमिक उपचार", "पट्टी", "गोलियां",
        "ਦਵਾਈ*", "ਦਵਾਈਆਂ", "ਦਵਾ", "ਇਨਸੁਲਿਨ", "ਆਕਸੀਜਨ", "ਫਸਟ ਏਡ", "ਪੱਟੀ", "ਗੋਲੀਆਂ",
    ],
    "medical_team": [
        "doctor*", "medical team*", "medical camp*", "ambulance*", "paramedic*", "nurse*", "hospital*", "injured",
        "wounded", "bleeding", "fracture*", "medical aid", "medical help", "medical assistance", "stretcher*",
        "medical officer*", "health camp*", "patient*",
        "डॉक्टर*", "चिकित्सा", "एम्बुलेंस", "एंबुलेंस", "अस्पताल*", "घायल*", "खून", "मेडिकल", "मरीज*", "स्वास्थ्य शिविर",
        "ਡਾਕਟਰ*", "ਐਂਬੂਲੈਂਸ*", "ਹਸਪਤਾਲ*", "ਜ਼ਖਮੀ", "ਜ਼ਖਮੀਆਂ", "ਮੈਡੀਕਲ", "ਮਰੀਜ਼*", "ਖੂਨ", "ਸਿਹਤ ਕੈਂਪ",
    ],
    "shelter": [
        "shelter*", "tent*", "relief camp*", "camp", "camps", "roof over", "homeless", "accommodat*", "safe place",
        "safe shelter", "temporary housing", "tarpaulin*", "त्रिपाल", "तिरपाल", "ਤ੍ਰਿਪਾਲ*", "ਤਰਪਾਲ*", "school building", "community hall",
        "आश्रय", "शरण*", "तंबू", "राहत शिविर", "शिविर", "बेघर", "रहने की जगह", "रहने की व्यवस्था", "ठिकाना", "आश्रयस्थल",
        "ਪਨਾਹ*", "ਤੰਬੂ", "ਰਾਹਤ ਕੈਂਪ", "ਕੈਂਪ", "ਬੇਘਰ", "ਸ਼ੈਲਟਰ", "ਰਹਿਣ ਦਾ ਪ੍ਰਬੰਧ", "ਰਹਿਣ ਦੀ ਥਾਂ", "ਰਹਿਣ ਲਈ",
    ],
    "rescue": [
        "rescue*", "bachao", "bachaao", "fase hue", "phase hue", "fase hain", "phase hain", "trapped", "stuck", "stranded", "evacuat*", "airlift*", "save us", "sos", "ndrf", "sdrf",
        "rescue team*", "rescue operation*", "buried", "under debris", "under rubble", "rubble", "need help",
        "बचाव", "बचाओ", "बचाइए", "फंसे", "फंसा", "फंसी", "फंस", "फसे", "फसा", "फसी", "रेस्क्यू", "निकालो", "निकालें",
        "एनडीआरएफ", "सेना", "हेलीकॉप्टर", "दबे", "मलबे में", "एसओएस", "निकासी",
        "ਬਚਾਅ", "ਬਚਾਓ", "ਬਚਾਈਏ", "ਫਸੇ", "ਫਸਿਆ", "ਫਸੀ", "ਫਸੀਆਂ", "ਫਸ ਗਏ", "ਫਸ ਗਿਆ", "ਰੈਸਕਿਊ", "ਕੱਢੋ", "ਕੱਢਣ", "ਐਨਡੀਆਰਐਫ",
        "ਫੌਜ", "ਹੈਲੀਕਾਪਟਰ", "ਦੱਬੇ", "ਐਸਓਐਸ",
    ],
    "boat": [
        "boat*", "raft*", "dinghy", "dinghies", "speedboat*", "motorboat*", "inflatable",
        "नाव", "नावें", "नावों", "बोट", "नौका*", "नौकाएं",
        "ਕਿਸ਼ਤੀ*", "ਕਿਸ਼ਤੀਆਂ", "ਬੇੜੀ", "ਬੋਟ", "ਬੇੜੀਆਂ",
    ],
    "clothing": [
        "blanket*", "clothes", "clothing", "warm clothes", "bedding", "mattress*", "sleeping bag*",
        "कंबल", "कपड़े", "बिस्तर", "गद्दे", 
        "ਕੰਬਲ", "ਕੱਪੜੇ", "ਬਿਸਤਰ*", "ਗੱਦੇ"
    ],
    "transport": [
        "transport*", "bus", "buses", "vehicle*", "truck*", "fuel", "diesel", "petrol", "tractor*", "tanker*", "lorry",
        "वाहन", "बसें", "ट्रक", "ईंधन", "डीजल", "पेट्रोल", "ट्रैक्टर", "टैंकर",
        "ਗੱਡੀ", "ਗੱਡੀਆਂ", "ਬੱਸਾਂ", "ਟਰੱਕ", "ਡੀਜ਼ਲ", "ਪੈਟਰੋਲ", "ਟਰੈਕਟਰ", "ਟੈਂਕਰ",
    ],
    "power": [
        "electricity", "power cut*", "power outage*", "no power", "generator*", "power supply", "blackout", "power failure",
        "बिजली गुल", "बिजली नहीं", "बिजली कट", "बिजली आपूर्ति", "जनरेटर", "बिजली बंद", "बिजली चली गई",
        "ਬਿਜਲੀ ਬੰਦ", "ਬਿਜਲੀ ਨਹੀਂ", "ਬਿਜਲੀ ਗੁੱਲ", "ਬਿਜਲੀ ਸਪਲਾਈ", "ਜਨਰੇਟਰ", "ਬਿਜਲੀ ਕੱਟ",
    ],
}

NEED_LABELS = {
    "food": "Food", "water": "Drinking water", "medicine": "Medicines", "medical_team": "Medical team / ambulance",
    "shelter": "Shelter", "rescue": "Rescue team", "boat": "Boats", "clothing": "Blankets & clothing",
    "transport": "Transport / fuel", "power": "Power / generator",
}

# ---------------------------------------------------------------- post category cues
OFFER_TERMS = [
    "available", "we are providing", "we are distributing", "distributing", "distribution", "providing", "provided",
    "free", "donat*", "volunteers", "offering", "we can provide", "we can", "has been set up", "have been set up",
    "set up", "setup", "open for", "langar", "sending", "dispatch*", "our team", "ready to help", "can host",
    "can accommodate", "will provide", "contact us", "call us", "we have", "running", "stocked", "collection point*",
    "उपलब्ध", "वितरण", "बांट*", "बाँट*", "मुफ्त", "निःशुल्क", "हम दे रहे", "मदद के लिए तैयार", "लंगर चल*", "व्यवस्था की गई",
    "व्यवस्था है", "व्यवस्था की", "खोला गया", "पहुंचा रहे", "हमारी टीम", "संपर्क करें", "तैयार हैं", "तैयार है", "दे रही", "दे रहे",
    "ਉਪਲਬਧ", "ਵੰਡ*", "ਮੁਫ਼ਤ", "ਮੁਫਤ", "ਲੰਗਰ ਚੱਲ*", "ਪ੍ਰਬੰਧ ਕੀਤਾ", "ਪ੍ਰਬੰਧ ਹੈ", "ਮਦਦ ਲਈ ਤਿਆਰ", "ਦੇ ਰਹੇ", "ਦੇ ਰਹੀ",
    "ਪਹੁੰਚਾ ਰਹੇ", "ਸਾਡੀ ਟੀਮ", "ਸੰਪਰਕ ਕਰੋ", "ਤਿਆਰ ਹਾਂ", "ਤਿਆਰ ਹਨ", "ਹਾਜ਼ਰ",
]

REQUEST_TERMS = [
    "need*", "required", "require*", "urgent*", "please send", "send help", "send ", "help", "trapped", "stuck",
    "stranded", "rescue us", "save us", "sos", "running out", "no food", "no water", "shortage", "lack of", "we have no",
    "please help", "request", "cannot", "can't", "unable", "waiting for", "pls", "plz", "bring", "want",
    "chahiye", "madad", "चाहिए", "जरूरत", "मदद", "बचाओ", "बचाइए", "फंस*", "फसे", "भेजो", "भेजिए", "कृपया", "नहीं है", "खत्म", "इंतजार", "गुहार",
    "ਚਾਹੀਦ*", "ਲੋੜ", "ਮਦਦ", "ਬਚਾਓ", "ਫਸੇ", "ਭੇਜੋ", "ਭੇਜੋ ਜੀ", "ਕਿਰਪਾ", "ਨਹੀਂ ਹੈ", "ਖਤਮ", "ਉਡੀਕ", "ਬੇਨਤੀ",
]

UPDATE_TERMS = [
    "reported", "according to", "officials", "official", "level", "rose", "warning", "alert", "advisory", "closed",
    "reopened", "evacuated", "imd", "ndma", "police said", "rainfall", "magnitude", "death toll", "traffic",
    "road blocked", "roads blocked", "relief operation*", "situation", "update", "deployed", "restored", "suspended",
    "declared", "issued", "authorities", "administration", "government", "brought under control", "controlled",
    "सूचना", "अलर्ट", "चेतावनी", "बंद", "जानकारी", "अपडेट", "मौसम विभाग", "प्रशासन", "रिपोर्ट", "तैनात", "जारी", "घोषित",
    "काबू", "सरकार", "बहाल", "स्थगित", "अधिकारियों",
    "ਸੂਚਨਾ", "ਅਲਰਟ", "ਚੇਤਾਵਨੀ", "ਬੰਦ", "ਅਪਡੇਟ", "ਪ੍ਰਸ਼ਾਸਨ", "ਮੌਸਮ ਵਿਭਾਗ", "ਤੈਨਾਤ", "ਜਾਰੀ", "ਐਲਾਨ", "ਕਾਬੂ", "ਸਰਕਾਰ",
    "ਬਹਾਲ", "ਅਧਿਕਾਰੀਆਂ",
]

# ---------------------------------------------------------------- urgency cues
# weight 4 : immediate danger to life
URGENCY_CRITICAL = [
    "trapped", "drowning", "drowned", "sinking", "collaps*", "dying", "not breathing", "unconscious", "no pulse",
    "life threatening", "life-threatening", "sos", "mayday", "immediate rescue", "bleeding heavily", "spreading fast",
    "on the roof", "on roof", "rooftop", "under debris", "under rubble", "buried", "critical condition", "save us",
    "फंसे", "फंसा", "फंसी", "फसे", "डूब रहे", "डूब रही", "डूबने", "जान खतरे", "जान का खतरा", "बेहोश", "सांस नहीं", "बचाओ",
    "एसओएस", "छत पर", "मरने", "दबे", "गंभीर", "गंभीर हालत",
    "ਫਸੇ", "ਫਸਿਆ", "ਫਸੀ", "ਫਸੀਆਂ", "ਫਸ ਗਏ", "ਫਸ ਗਿਆ", "ਡੁੱਬ ਰਹੇ", "ਡੁੱਬ ਰਹੀ", "ਜਾਨ ਨੂੰ ਖ਼ਤਰਾ", "ਜਾਨ ਨੂੰ ਖਤਰਾ", "ਬੇਹੋਸ਼", "ਬਚਾਓ",
    "ਐਸਓਐਸ", "ਛੱਤ 'ਤੇ", "ਛੱਤ ਤੇ", "ਛੱਤ ਉੱਤੇ", "ਮਰ ਰਹੇ", "ਦੱਬੇ", "ਗੰਭੀਰ", "ਗੰਭੀਰ ਹਾਲਤ",
]
# weight 2 : vulnerable people / worsening / time pressure
URGENCY_HIGH = [
    "injured", "wounded", "children", "child", "infant*", "baby", "babies", "elderly", "old age", "pregnant", "disabled",
    "patient*", "urgent*", "immediately", "asap", "right now", "since yesterday", "two days", "2 days", "3 days",
    "no food", "no water", "running out", "rising", "spreading", "stranded", "bleeding", "fracture*", "insulin",
    "oxygen", "cut off", "cut-off", "without food", "without water", "aftershock*", "red alert", "evacuation order",
    "घायल*", "बच्चे", "बच्चों", "बुजुर्ग", "गर्भवती", "मरीज*", "जरूरी", "अर्जेंट", "तुरंत", "कल से", "दो दिन", "2 दिन", "3 दिन",
    "बिना खाने", "बिना पानी", "बढ़ रहा", "बढ़ रही", "फैल रही", "कट गया", "कट गए", "रेड अलर्ट", "इंसुलिन", "ऑक्सीजन",
    "ਜ਼ਖਮੀ", "ਜ਼ਖਮੀਆਂ", "ਬੱਚੇ", "ਬੱਚਿਆਂ", "ਬਜ਼ੁਰਗ", "ਗਰਭਵਤੀ", "ਮਰੀਜ਼*", "ਜ਼ਰੂਰੀ", "ਤੁਰੰਤ", "ਕੱਲ੍ਹ ਤੋਂ", "ਦੋ ਦਿਨ", "2 ਦਿਨ", "3 ਦਿਨ",
    "ਪਾਣੀ ਵਧ*", "ਵਧ ਰਿਹਾ", "ਵਧ ਰਹੀ", "ਫੈਲ ਰਹੀ", "ਕੱਟੇ ਗਏ", "ਕੱਟ ਗਿਆ", "ਰੈੱਡ ਅਲਰਟ", "ਇਨਸੁਲਿਨ", "ਆਕਸੀਜਨ",
]
# weight 1 : ordinary need / warnings
URGENCY_MEDIUM = [
    "need*", "required", "require*", "shortage", "lack of", "warning", "alert", "advisory", "danger", "evacuat*",
    "damaged", "waterlogg*", "closed", "blocked", "missing", "request",
    "चाहिए", "जरूरत", "कमी", "चेतावनी", "अलर्ट", "खतरा", "क्षतिग्रस्त", "बंद", "लापता",
    "ਚਾਹੀਦ*", "ਲੋੜ", "ਕਮੀ", "ਚੇਤਾਵਨੀ", "ਅਲਰਟ", "ਖ਼ਤਰਾ", "ਖਤਰਾ", "ਨੁਕਸਾਨ", "ਬੰਦ", "ਲਾਪਤਾ",
]

# ---------------------------------------------------------------- casualties
CASUALTY_TERMS = [
    "dead", "died", "death*", "deaths", "killed", "bodies", "body", "casualt*", "fatalit*", "lost their lives", "lost his life",
    "lost her life", "missing", "drowned", "perished", "toll",
    "मौत*", "मृत*", "मारे गए", "मारे गये", "लापता", "जान गंवा*", "शव", "लाश*",
    "ਮੌਤ*", "ਮਰ ਗਏ", "ਮਰ ਗਿਆ", "ਮਰੇ", "ਮ੍ਰਿਤਕ*", "ਲਾਪਤਾ", "ਲਾਸ਼*", "ਜਾਨ ਗਵਾ*", "ਜਾਨਾਂ ਗਈਆਂ",
]
NEGATORS = ["no ", "zero", "nil", "without", "not ", "नहीं", "कोई", "ਨਹੀਂ", "ਕੋਈ", "ਬਿਨਾਂ", "none"]

# ---------------------------------------------------------------- people counts
PEOPLE_WORDS = (
    "people|persons|person|families|family|villagers|residents|children|kids|students|workers|tourists|individuals|"
    "households|labourers|laborers|pilgrims|"
    "लोग|लोगों|परिवार|परिवारों|बच्चे|बच्चों|ग्रामीण|ग्रामीणों|मजदूर|छात्र|छात्रों|श्रद्धालु|"
    "ਲੋਕ|ਲੋਕਾਂ|ਪਰਿਵਾਰ|ਪਰਿਵਾਰਾਂ|ਬੱਚੇ|ਬੱਚਿਆਂ|ਪਿੰਡ ਵਾਸੀ|ਮਜ਼ਦੂਰ|ਵਿਦਿਆਰਥੀ|ਸ਼ਰਧਾਲੂ"
)

# Romanised Hindi ("Hinglish") markers, used only when the text is written in Latin script.
ROMAN_HINDI_MARKERS = [
    "hai", "hain", "nahi", "nahin", "bachao", "madad", "paani", "pani", "chahiye", "log", "gaye", "gaya", "mein", "ko",
    "bahut", "abhi", "ghar", "bhai", "kripya", "jaldi", "fas", "phase", "fase", "baadh", "badh", "bhookh", "khana",
]
