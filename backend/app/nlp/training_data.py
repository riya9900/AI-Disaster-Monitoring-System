"""Synthetic *training* data for the post classifier.

The sentences are generated from hand-written templates in English, Hindi and
Punjabi with a fixed random seed, so the dataset is reproducible.  This data is
**only for training**.  The held-out evaluation set (``app/data/eval_set.json``)
is written separately and never used for training.

Honest limitation: template data is cleaner than real social media text, so a
model trained on it will score lower on messy real posts than on clean ones.
"""
from __future__ import annotations

import random

LABELS = ["rescue_request", "resource_offer", "general_update", "irrelevant"]

LOCS = {
    "en": ["Ludhiana", "Patna", "Guwahati", "Mumbai", "Kochi", "Dehradun", "Shimla", "Chennai", "Jalandhar", "Delhi",
           "Bhuj", "Srinagar", "Amritsar", "Kolkata", "Wayanad", "Muzaffarpur", "Nagpur", "Surat", "Imphal", "Puri"],
    "hi": ["लुधियाना", "पटना", "गुवाहाटी", "मुंबई", "कोच्चि", "देहरादून", "शिमला", "चेन्नई", "जालंधर", "दिल्ली", "भुज",
           "श्रीनगर", "अमृतसर", "कोलकाता", "वायनाड", "मुजफ्फरपुर", "नागपुर", "सूरत", "इंफाल", "पुरी"],
    "pa": ["ਲੁਧਿਆਣਾ", "ਪਟਨਾ", "ਗੁਹਾਟੀ", "ਮੁੰਬਈ", "ਕੋਚੀ", "ਦੇਹਰਾਦੂਨ", "ਸ਼ਿਮਲਾ", "ਚੇਨਈ", "ਜਲੰਧਰ", "ਦਿੱਲੀ", "ਭੁਜ",
           "ਸ਼੍ਰੀਨਗਰ", "ਅੰਮ੍ਰਿਤਸਰ", "ਕੋਲਕਾਤਾ", "ਵਾਇਨਾਡ", "ਪਟਿਆਲਾ", "ਨਾਗਪੁਰ", "ਸੂਰਤ", "ਇੰਫਾਲ", "ਪੁਰੀ"],
}
RES = {
    "en": ["food packets", "drinking water", "medicines", "blankets", "dry ration", "tents", "water bottles", "first aid kits"],
    "hi": ["खाना", "पीने का पानी", "दवाइयां", "कंबल", "राशन", "तंबू", "पानी की बोतलें", "प्राथमिक उपचार किट"],
    "pa": ["ਖਾਣਾ", "ਪੀਣ ਵਾਲਾ ਪਾਣੀ", "ਦਵਾਈਆਂ", "ਕੰਬਲ", "ਰਾਸ਼ਨ", "ਤੰਬੂ", "ਪਾਣੀ ਦੀਆਂ ਬੋਤਲਾਂ", "ਫਸਟ ਏਡ ਕਿੱਟ"],
}

TEMPLATES = {
    "en": {
        "rescue_request": [
            "{n} people are trapped on the roof, please send a rescue boat{loc}",
            "Our house is flooded and we are stuck{loc}. Need help urgently",
            "Family stranded without food and water{loc}, please help",
            "Elderly and children need evacuation{loc}, water is rising fast",
            "Building has collapsed{loc}, people under debris, send rescue team",
            "We need a boat to get out{loc}. SOS",
            "Injured persons need an ambulance{loc}, please send doctors",
            "No drinking water since yesterday{loc}. Need water tankers",
            "Need medicines and a doctor urgently{loc}, patients are suffering",
            "Please send rescue team{loc}, village is cut off, we need food packets and tents",
            "SOS! {n} families need shelter and blankets{loc}",
            "Fire in our building{loc}, people stuck on upper floors, send fire brigade",
            "Mother is pregnant and we cannot leave the house{loc}, need immediate help",
            "We are running out of food{loc}. Please send help",
            "Need insulin and oxygen for a patient{loc}, roads are blocked",
            "Landslide blocked the road{loc}, tourists stranded, need rescue",
        ],
        "resource_offer": [
            "We are distributing {res}{loc}",
            "Free {res} available at the community hall{loc}",
            "Relief camp set up{loc} with {res}",
            "Our volunteers are providing {res} for flood victims{loc}",
            "We can accommodate {n} families at our school{loc}, contact us",
            "Boats and rescue team available{loc}, call us",
            "Medical team ready to help{loc}, free check-up and medicines",
            "Langar is running at the gurdwara{loc} for everyone affected",
            "Donating {res}, contact us if you need it{loc}",
            "Trucks with {res} have been dispatched{loc}",
            "Our NGO has {res} in stock{loc}, message us to collect",
            "Collection point open{loc} for {res}, volunteers needed too",
        ],
        "general_update": [
            "Water level in the river has crossed the danger mark{loc}",
            "IMD issues red alert for heavy rain{loc}",
            "Earthquake of magnitude {m} recorded{loc}, no damage reported yet",
            "Roads closed due to landslide{loc}, traffic diverted",
            "Officials say {n} villages affected by floods{loc}",
            "Fire brigade brought the blaze under control at a factory{loc}",
            "Schools shut{loc} due to waterlogging",
            "NDRF teams deployed{loc}; situation under control",
            "Dam gates opened, residents advised to move to higher ground{loc}",
            "Power supply restored in parts of the city{loc}",
            "Death toll rises to {n} after the building collapse{loc}, police said",
            "Cyclone warning issued for coastal areas{loc}",
            "Trains cancelled due to flooding on the tracks{loc}",
            "Government announces relief package for flood affected families{loc}",
        ],
        "irrelevant": [
            "Watching a great movie tonight with friends",
            "Fire sale! 50% off all shoes this weekend",
            "Happy birthday to my best friend",
            "This new phone is a disaster for battery life",
            "Match tonight at 7, who is winning?",
            "Traffic jam on the highway again, so annoying",
            "The flood of notifications on this app is annoying",
            "Best biryani in town, must try",
            "Exam results are out today, fingers crossed",
            "Anyone selling a used laptop?",
            "Check out my new vlog about street food",
            "Stock market ends higher today on strong earnings",
            "Lightning McQueen is my favourite character",
            "Your recharge plan is expiring tomorrow",
            "Hot weather today, drink lots of juice",
            "That song is fire, on repeat all day",
            "Our startup just raised a new round, so excited",
            "The cricket team stormed to victory last night",
            "New restaurant opening{loc} next week",
            "Brainstorming session at the office went really well",
        ],
    },
    "hi": {
        "rescue_request": [
            "{n} लोग छत पर फंसे हैं, कृपया बचाओ{loc}",
            "हमारे घर में पानी भर गया है, हमें बचाइए{loc}",
            "बच्चे और बुजुर्ग बिना खाने के फंसे हैं{loc}",
            "इमारत गिर गई है, मलबे में लोग दबे हैं{loc}, मदद भेजो",
            "हमें नाव चाहिए, पानी बढ़ रहा है{loc}",
            "घायल लोगों के लिए एम्बुलेंस भेजो{loc}",
            "पीने का पानी नहीं है, कल से प्यासे हैं{loc}",
            "दवाइयां और डॉक्टर की तुरंत जरूरत है{loc}",
            "राहत टीम भेजिए, गांव कट गया है{loc}, खाना और तंबू चाहिए",
            "एसओएस! {n} परिवारों को आश्रय और कंबल चाहिए{loc}",
            "इमारत में आग लगी है{loc}, लोग ऊपरी मंजिल पर फंसे हैं, दमकल भेजो",
            "गर्भवती महिला घर में फंसी है{loc}, तुरंत मदद चाहिए",
            "खाना खत्म हो रहा है{loc}, कृपया मदद करें",
            "मरीज के लिए इंसुलिन और ऑक्सीजन चाहिए{loc}, रास्ते बंद हैं",
            "भूस्खलन से सड़क बंद है{loc}, पर्यटक फंसे हैं, बचाव चाहिए",
        ],
        "resource_offer": [
            "{loc} में मुफ्त {res} उपलब्ध है",
            "हम {res} बांट रहे हैं{loc}",
            "राहत शिविर शुरू किया गया है{loc}, {res} उपलब्ध",
            "हमारी टीम बाढ़ पीड़ितों को {res} दे रही है{loc}",
            "लंगर चल रहा है{loc}, सभी प्रभावितों के लिए",
            "{n} परिवारों के रहने की व्यवस्था है{loc}, संपर्क करें",
            "मेडिकल टीम तैयार है{loc}, मुफ्त जांच और दवाइयां",
            "नावें और बचाव दल उपलब्ध हैं{loc}, हमें कॉल करें",
            "{res} के ट्रक भेज दिए गए हैं{loc}",
            "हमारे एनजीओ के पास {res} है{loc}, संपर्क करें",
        ],
        "general_update": [
            "नदी का जलस्तर खतरे के निशान से ऊपर पहुंचा{loc}",
            "मौसम विभाग ने भारी बारिश का रेड अलर्ट जारी किया{loc}",
            "{m} तीव्रता का भूकंप दर्ज किया गया{loc}, अभी नुकसान की सूचना नहीं",
            "भूस्खलन के कारण सड़क बंद है{loc}, यातायात डायवर्ट",
            "प्रशासन के अनुसार {n} गांव बाढ़ से प्रभावित{loc}",
            "दमकल ने फैक्ट्री की आग पर काबू पाया{loc}",
            "जलभराव के कारण स्कूल बंद रहेंगे{loc}",
            "एनडीआरएफ की टीमें तैनात की गई हैं{loc}",
            "बांध के गेट खोले गए, लोगों को ऊंचे स्थान पर जाने की सलाह{loc}",
            "शहर के कुछ हिस्सों में बिजली बहाल{loc}",
            "इमारत गिरने से मृतकों की संख्या {n} हुई{loc}, पुलिस ने बताया",
            "तटीय इलाकों के लिए चक्रवात की चेतावनी जारी{loc}",
        ],
        "irrelevant": [
            "आज रात दोस्तों के साथ बढ़िया फिल्म देख रहा हूं",
            "फायर सेल! सभी जूतों पर 50% की छूट",
            "मेरे सबसे अच्छे दोस्त को जन्मदिन की शुभकामनाएं",
            "आज रात 7 बजे मैच है, कौन जीतेगा?",
            "हाईवे पर फिर से जाम लगा है",
            "शहर की सबसे अच्छी बिरयानी, जरूर try करें",
            "आज परीक्षा के नतीजे आ गए हैं",
            "क्या कोई पुराना लैपटॉप बेच रहा है?",
            "मेरा नया वीडियो देखिए",
            "शेयर बाजार आज बढ़त के साथ बंद हुआ",
            "यह गाना बहुत बढ़िया है, दिन भर सुन रहा हूं",
            "{loc} में अगले हफ्ते नया रेस्तरां खुल रहा है",
        ],
    },
    "pa": {
        "rescue_request": [
            "{n} ਲੋਕ ਛੱਤ 'ਤੇ ਫਸੇ ਹੋਏ ਹਨ, ਕਿਰਪਾ ਕਰਕੇ ਬਚਾਓ{loc}",
            "ਸਾਡੇ ਘਰ ਵਿੱਚ ਪਾਣੀ ਭਰ ਗਿਆ ਹੈ, ਸਾਨੂੰ ਬਚਾਓ{loc}",
            "ਬੱਚੇ ਅਤੇ ਬਜ਼ੁਰਗ ਬਿਨਾਂ ਖਾਣੇ ਦੇ ਫਸੇ ਹਨ{loc}",
            "ਇਮਾਰਤ ਡਿੱਗ ਗਈ ਹੈ, ਮਲਬੇ ਵਿੱਚ ਲੋਕ ਦੱਬੇ ਹਨ{loc}, ਮਦਦ ਭੇਜੋ",
            "ਸਾਨੂੰ ਕਿਸ਼ਤੀ ਚਾਹੀਦੀ ਹੈ, ਪਾਣੀ ਵਧ ਰਿਹਾ ਹੈ{loc}",
            "ਜ਼ਖਮੀਆਂ ਲਈ ਐਂਬੂਲੈਂਸ ਭੇਜੋ{loc}",
            "ਪੀਣ ਵਾਲਾ ਪਾਣੀ ਨਹੀਂ ਹੈ, ਕੱਲ੍ਹ ਤੋਂ ਪਿਆਸੇ ਹਾਂ{loc}",
            "ਦਵਾਈਆਂ ਅਤੇ ਡਾਕਟਰ ਦੀ ਤੁਰੰਤ ਲੋੜ ਹੈ{loc}",
            "ਰਾਹਤ ਟੀਮ ਭੇਜੋ, ਪਿੰਡ ਕੱਟਿਆ ਗਿਆ ਹੈ{loc}, ਖਾਣਾ ਅਤੇ ਤੰਬੂ ਚਾਹੀਦੇ ਹਨ",
            "ਐਸਓਐਸ! {n} ਪਰਿਵਾਰਾਂ ਨੂੰ ਪਨਾਹ ਅਤੇ ਕੰਬਲ ਚਾਹੀਦੇ ਹਨ{loc}",
            "ਇਮਾਰਤ ਵਿੱਚ ਅੱਗ ਲੱਗੀ ਹੈ{loc}, ਲੋਕ ਉੱਪਰ ਫਸੇ ਹਨ, ਫਾਇਰ ਬ੍ਰਿਗੇਡ ਭੇਜੋ",
            "ਗਰਭਵਤੀ ਔਰਤ ਘਰ ਵਿੱਚ ਫਸੀ ਹੈ{loc}, ਤੁਰੰਤ ਮਦਦ ਚਾਹੀਦੀ ਹੈ",
            "ਖਾਣਾ ਖਤਮ ਹੋ ਰਿਹਾ ਹੈ{loc}, ਕਿਰਪਾ ਕਰਕੇ ਮਦਦ ਕਰੋ",
            "ਮਰੀਜ਼ ਲਈ ਇਨਸੁਲਿਨ ਅਤੇ ਆਕਸੀਜਨ ਚਾਹੀਦੀ ਹੈ{loc}, ਸੜਕਾਂ ਬੰਦ ਹਨ",
        ],
        "resource_offer": [
            "{loc} ਵਿੱਚ ਮੁਫ਼ਤ {res} ਉਪਲਬਧ ਹੈ",
            "ਅਸੀਂ {res} ਵੰਡ ਰਹੇ ਹਾਂ{loc}",
            "ਰਾਹਤ ਕੈਂਪ ਸ਼ੁਰੂ ਕੀਤਾ ਗਿਆ ਹੈ{loc}, {res} ਉਪਲਬਧ",
            "ਸਾਡੀ ਟੀਮ ਹੜ੍ਹ ਪੀੜਤਾਂ ਨੂੰ {res} ਦੇ ਰਹੀ ਹੈ{loc}",
            "ਲੰਗਰ ਚੱਲ ਰਿਹਾ ਹੈ{loc}, ਸਾਰੇ ਪ੍ਰਭਾਵਿਤਾਂ ਲਈ",
            "{n} ਪਰਿਵਾਰਾਂ ਦੇ ਰਹਿਣ ਦਾ ਪ੍ਰਬੰਧ ਹੈ{loc}, ਸੰਪਰਕ ਕਰੋ",
            "ਮੈਡੀਕਲ ਟੀਮ ਤਿਆਰ ਹੈ{loc}, ਮੁਫ਼ਤ ਜਾਂਚ ਅਤੇ ਦਵਾਈਆਂ",
            "ਕਿਸ਼ਤੀਆਂ ਅਤੇ ਬਚਾਅ ਦਲ ਉਪਲਬਧ ਹਨ{loc}, ਸਾਨੂੰ ਕਾਲ ਕਰੋ",
            "{res} ਦੇ ਟਰੱਕ ਭੇਜ ਦਿੱਤੇ ਗਏ ਹਨ{loc}",
            "ਸਾਡੀ ਸੰਸਥਾ ਕੋਲ {res} ਹੈ{loc}, ਸੰਪਰਕ ਕਰੋ",
        ],
        "general_update": [
            "ਦਰਿਆ ਦਾ ਪਾਣੀ ਦਾ ਪੱਧਰ ਖ਼ਤਰੇ ਦੇ ਨਿਸ਼ਾਨ ਤੋਂ ਉੱਪਰ ਪਹੁੰਚਿਆ{loc}",
            "ਮੌਸਮ ਵਿਭਾਗ ਨੇ ਭਾਰੀ ਮੀਂਹ ਦਾ ਰੈੱਡ ਅਲਰਟ ਜਾਰੀ ਕੀਤਾ{loc}",
            "{m} ਤੀਬਰਤਾ ਦਾ ਭੂਚਾਲ ਦਰਜ ਕੀਤਾ ਗਿਆ{loc}, ਹਾਲੇ ਨੁਕਸਾਨ ਦੀ ਸੂਚਨਾ ਨਹੀਂ",
            "ਜ਼ਮੀਨ ਖਿਸਕਣ ਕਾਰਨ ਸੜਕ ਬੰਦ ਹੈ{loc}",
            "ਪ੍ਰਸ਼ਾਸਨ ਅਨੁਸਾਰ {n} ਪਿੰਡ ਹੜ੍ਹ ਤੋਂ ਪ੍ਰਭਾਵਿਤ{loc}",
            "ਫਾਇਰ ਬ੍ਰਿਗੇਡ ਨੇ ਫੈਕਟਰੀ ਦੀ ਅੱਗ ਉੱਤੇ ਕਾਬੂ ਪਾਇਆ{loc}",
            "ਪਾਣੀ ਭਰਨ ਕਾਰਨ ਸਕੂਲ ਬੰਦ ਰਹਿਣਗੇ{loc}",
            "ਐਨਡੀਆਰਐਫ ਦੀਆਂ ਟੀਮਾਂ ਤੈਨਾਤ ਕੀਤੀਆਂ ਗਈਆਂ ਹਨ{loc}",
            "ਡੈਮ ਦੇ ਗੇਟ ਖੋਲ੍ਹੇ ਗਏ, ਲੋਕਾਂ ਨੂੰ ਉੱਚੀ ਥਾਂ 'ਤੇ ਜਾਣ ਦੀ ਸਲਾਹ{loc}",
            "ਸ਼ਹਿਰ ਦੇ ਕੁਝ ਹਿੱਸਿਆਂ ਵਿੱਚ ਬਿਜਲੀ ਬਹਾਲ{loc}",
            "ਇਮਾਰਤ ਡਿੱਗਣ ਨਾਲ ਮੌਤਾਂ ਦੀ ਗਿਣਤੀ {n} ਹੋਈ{loc}, ਪੁਲਿਸ ਨੇ ਦੱਸਿਆ",
        ],
        "irrelevant": [
            "ਅੱਜ ਰਾਤ ਦੋਸਤਾਂ ਨਾਲ ਵਧੀਆ ਫਿਲਮ ਦੇਖ ਰਿਹਾ ਹਾਂ",
            "ਫਾਇਰ ਸੇਲ! ਸਾਰੇ ਜੁੱਤਿਆਂ 'ਤੇ 50% ਛੋਟ",
            "ਮੇਰੇ ਸਭ ਤੋਂ ਚੰਗੇ ਦੋਸਤ ਨੂੰ ਜਨਮਦਿਨ ਦੀਆਂ ਵਧਾਈਆਂ",
            "ਅੱਜ ਰਾਤ 7 ਵਜੇ ਮੈਚ ਹੈ, ਕੌਣ ਜਿੱਤੇਗਾ?",
            "ਹਾਈਵੇ 'ਤੇ ਫਿਰ ਜਾਮ ਲੱਗਿਆ ਹੈ",
            "ਸ਼ਹਿਰ ਦੀ ਸਭ ਤੋਂ ਵਧੀਆ ਬਿਰਿਆਨੀ, ਜ਼ਰੂਰ ਖਾਓ",
            "ਅੱਜ ਪ੍ਰੀਖਿਆ ਦੇ ਨਤੀਜੇ ਆ ਗਏ ਹਨ",
            "ਕੀ ਕੋਈ ਪੁਰਾਣਾ ਲੈਪਟਾਪ ਵੇਚ ਰਿਹਾ ਹੈ?",
            "ਇਹ ਗਾਣਾ ਬਹੁਤ ਵਧੀਆ ਹੈ, ਸਾਰਾ ਦਿਨ ਸੁਣ ਰਿਹਾ ਹਾਂ",
            "{loc} ਵਿੱਚ ਅਗਲੇ ਹਫ਼ਤੇ ਨਵਾਂ ਰੈਸਟੋਰੈਂਟ ਖੁੱਲ੍ਹ ਰਿਹਾ ਹੈ",
        ],
    },
}

_LOC_FMT = {"en": [" in {l}", " near {l}", " at {l}", ""], "hi": [" ({l})", " {l} में", " {l} के पास", ""],
            "pa": [" ({l})", " {l} ਵਿੱਚ", " {l} ਨੇੜੇ", ""]}
_OPENERS = {"en": ["", "", "Urgent: ", "Please RT: ", "HELP! ", "Update: "], "hi": ["", "", "अर्जेंट: ", "मदद! "],
            "pa": ["", "", "ਜ਼ਰੂਰੀ: ", "ਮਦਦ! "]}
_TAILS = {"en": ["", "", " #flood", " #help", " Please share.", " 🙏"], "hi": ["", "", " कृपया शेयर करें", " 🙏"],
          "pa": ["", "", " ਕਿਰਪਾ ਕਰਕੇ ਸ਼ੇਅਰ ਕਰੋ", " 🙏"]}


def generate(per_template: int = 6, seed: int = 7) -> list[tuple[str, str, str]]:
    """Return (text, label, lang) triples."""
    rng = random.Random(seed)
    rows: list[tuple[str, str, str]] = []
    for lang, by_label in TEMPLATES.items():
        for label, templates in by_label.items():
            for tpl in templates:
                for _ in range(per_template):
                    loc = rng.choice(_LOC_FMT[lang]).format(l=rng.choice(LOCS[lang]))
                    text = tpl.format(loc=loc, n=rng.choice([3, 5, 12, 20, 45, 120, 300]), res=rng.choice(RES[lang]),
                                      m=rng.choice(["4.2", "5.1", "5.8", "6.3", "6.9"]))
                    if label != "irrelevant" or rng.random() < 0.3:
                        text = rng.choice(_OPENERS[lang]) + text
                    text = text.rstrip() + rng.choice(_TAILS[lang])
                    rows.append((text.strip(), label, lang))
    rng.shuffle(rows)
    return rows
