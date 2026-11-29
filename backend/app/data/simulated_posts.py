"""SIMULATED disaster events for demonstration.

Every post here is invented for testing.  They are NOT real social-media posts and
NOT real emergencies; the application labels them "Simulated" everywhere.

Row: (language, text, minutes_ago, streamed)
``streamed=True`` rows are held back at start-up and released one by one by the
"live simulation" feature so the dashboard can be shown updating in real time.
"""

SCENARIOS = {
    "flood": {
        "title": "Punjab floods (simulated)",
        "posts": [
            ("en", "Heavy rain for 3 days. Sutlej is above the danger mark near Rupnagar, administration asks low-lying villages to stay alert.", 600, False),
            ("pa", "ਮੌਸਮ ਵਿਭਾਗ ਨੇ ਪੰਜਾਬ ਵਿੱਚ ਭਾਰੀ ਮੀਂਹ ਦਾ ਰੈੱਡ ਅਲਰਟ ਜਾਰੀ ਕੀਤਾ ਹੈ, ਅਗਲੇ 48 ਘੰਟੇ ਅਹਿਮ", 580, False),
            ("en", "Dam gates opened at 4pm. Villages downstream of Rupnagar please move to safer places immediately.", 540, False),
            ("hi", "रूपनगर के पास सतलुज का जलस्तर खतरे के निशान से ऊपर, निचले गांवों को खाली कराया जा रहा है", 520, False),
            ("en", "Water has entered our ground floor in Ludhiana (Jamalpur). 6 of us on the first floor with a 2 year old. Please send a boat asap", 480, False),
            ("en", "RT @sim_user_14: Water has entered our ground floor in Ludhiana (Jamalpur). 6 of us on the first floor with a 2 year old. Please send a boat asap", 470, False),
            ("hi", "लुधियाना के जमालपुर में घरों में पानी घुस गया है, छत पर 10 लोग हैं, नाव भेजिए", 460, False),
            ("pa", "ਲੁਧਿਆਣਾ ਦੇ ਪਿੰਡ ਵਿੱਚ ਪਾਣੀ ਭਰ ਗਿਆ ਹੈ, 25 ਲੋਕ ਛੱਤ 'ਤੇ ਫਸੇ ਹਨ, ਕਿਸ਼ਤੀ ਭੇਜੋ", 450, False),
            ("en", "Our gurdwara in Jalandhar is serving langar and has space for 200 people. Come with kids and elderly.", 440, False),
            ("pa", "ਅੰਮ੍ਰਿਤਸਰ ਦੇ ਗੁਰਦੁਆਰੇ ਵਿੱਚ ਲੰਗਰ ਅਤੇ ਰਹਿਣ ਦਾ ਪ੍ਰਬੰਧ ਹੈ, ਸਾਰੇ ਹੜ੍ਹ ਪੀੜਤ ਆ ਸਕਦੇ ਹਨ", 430, False),
            ("en", "Boats available in Ferozepur, 4 motorboats with trained rowers. Call the volunteers on the helpline.", 420, False),
            ("hi", "बुजुर्ग माँ बीमार हैं, दवाई खत्म हो गई है और गांव में पानी भरा है, गुरदासपुर, कृपया मदद करें", 410, False),
            ("pa", "ਸਾਡੇ ਪਿੰਡ ਵਿੱਚ ਪੀਣ ਵਾਲਾ ਪਾਣੀ ਨਹੀਂ ਹੈ, ਬੱਚੇ ਬਿਮਾਰ ਹਨ, ਗੁਰਦਾਸਪੁਰ, ਕਿਰਪਾ ਕਰਕੇ ਮਦਦ ਕਰੋ", 400, False),
            ("en", "We have no food since morning in Kapurthala, water up to knee level. 15 families. Please send food packets.", 390, False),
            ("en", "Village near Fazilka cut off, 40 people including children stranded on a tractor trolley. Need rescue boat urgently!", 380, False),
            ("hi", "फाजिल्का के पास गांव कट गया है, खाना और पीने का पानी खत्म, बच्चे भूखे हैं, राहत टीम भेजिए", 370, False),
            ("en", "Medical camp open in Patiala with free medicines and doctors. Bring ID if you have it.", 360, False),
            ("pa", "ਮੈਡੀਕਲ ਕੈਂਪ ਮੋਗਾ ਵਿੱਚ ਲੱਗਿਆ ਹੈ, ਡਾਕਟਰ ਅਤੇ ਦਵਾਈਆਂ ਮੁਫ਼ਤ ਮਿਲ ਰਹੀਆਂ ਹਨ", 350, False),
            ("en", "Road between Jalandhar and Kapurthala closed due to waterlogging, traffic diverted via bypass.", 340, False),
            ("hi", "चंडीगढ़ में आज दोपहर से लगातार बारिश, कई सड़कों पर जलभराव", 330, False),
            ("en", "Flood water receding in Patiala but many houses damaged. Ration kits distribution starts tomorrow at the town hall.", 320, False),
            ("hi", "हम 50 परिवारों के लिए खाना और कंबल बांट रहे हैं, शिविर गुरुद्वारा साहिब अमृतसर में है", 310, False),
            ("pa", "ਸਾਨੂੰ ਕੰਬਲ ਅਤੇ ਤਰਪਾਲਾਂ ਚਾਹੀਦੀਆਂ ਹਨ, ਘਰ ਡਿੱਗ ਗਏ ਹਨ, ਰੂਪਨਗਰ", 300, False),
            ("en", "3 villagers reported missing near Gurdaspur after the river breached an embankment, search on. Unconfirmed.", 290, False),
            ("hi", "सरकार ने बाढ़ प्रभावित जिलों के लिए राहत पैकेज की घोषणा की", 280, False),
            ("en", "Watching a great movie tonight, rain outside makes it perfect", 270, False),
            ("en", "Fire sale! 50% off all shoes this weekend only", 260, False),
            ("pa", "ਇਹ ਫਿਲਮ ਤਾਂ ਪੂਰੀ ਆਫ਼ਤ ਸੀ, ਪੈਸੇ ਬਰਬਾਦ", 250, False),
            ("en", "Tractors and diesel available for villagers of Fazilka who want to move to higher ground.", 240, False),
            ("pa", "ਜਲੰਧਰ ਵਿੱਚ ਬਿਜਲੀ ਬੰਦ ਹੈ ਅਤੇ ਪਾਣੀ ਭਰਿਆ ਹੈ, ਜਨਰੇਟਰ ਚਾਹੀਦਾ ਹੈ", 230, False),
            # ---- held back for the live stream
            ("en", "Day 3 and still no drinking water or electricity in Sangrur flood relief camp. People are falling sick. Need ORS and a doctor.", 40, True),
            ("hi", "सहायता चाहिए! पठानकोट में 30 लोग छत पर फंसे हैं, पानी तेजी से बढ़ रहा है, तुरंत नाव भेजें", 35, True),
            ("pa", "ਫਿਰੋਜ਼ਪੁਰ ਵਿੱਚ ਸਤਲੁਜ ਦਾ ਪਾਣੀ ਦਾ ਪੱਧਰ ਖ਼ਤਰੇ ਦੇ ਨਿਸ਼ਾਨ ਤੋਂ ਉੱਪਰ, ਪਿੰਡ ਖਾਲੀ ਕਰਵਾਏ ਜਾ ਰਹੇ ਹਨ", 30, True),
            ("en", "Free drinking water tankers and food packets arriving at Sangrur bus stand from our volunteers, 3 trucks.", 25, True),
            ("en", "A 9 month old baby with fever, no medicines left, road blocked by water near Mohali. Please help", 20, True),
            ("hi", "मोहाली में मेडिकल कैंप लगा है, डॉक्टर और दवाइयां मुफ्त उपलब्ध हैं", 15, True),
            ("en", "Please RT: need O negative blood donors at Civil Hospital Patiala for flood victims", 10, True),
            ("pa", "ਹੜ੍ਹ ਕਾਰਨ 3 ਲੋਕਾਂ ਦੀ ਮੌਤ, ਪ੍ਰਸ਼ਾਸਨ ਨੇ ਮੁਆਵਜ਼ੇ ਦਾ ਐਲਾਨ ਕੀਤਾ", 5, True),
        ],
    },
    "earthquake": {
        "title": "Assam earthquake (simulated)",
        "posts": [
            ("en", "Strong tremors felt in Guwahati just now, everyone out of their buildings. Anyone know the magnitude?", 300, False),
            ("en", "Magnitude 6.1 quake jolts Guwahati and surrounding districts. Buildings cracked, people out on the streets. No injuries reported so far.", 295, False),
            ("hi", "गुवाहाटी में भूकंप के तेज झटके, लोग घरों से बाहर निकले", 292, False),
            ("pa", "ਭੂਚਾਲ ਦੇ ਝਟਕੇ ਗੁਹਾਟੀ ਵਿੱਚ ਮਹਿਸੂਸ ਕੀਤੇ ਗਏ, ਲੋਕ ਘਰਾਂ ਤੋਂ ਬਾਹਰ ਨਿਕਲੇ", 290, False),
            ("en", "Aftershock of magnitude 4.8 hits Morigaon, officials say damage assessment under way.", 270, False),
            ("en", "Old building collapsed near Fancy Bazaar, Guwahati. People under debris, send ambulance and rescue team!", 265, False),
            ("hi", "गुवाहाटी में इमारत गिर गई है, मलबे में लोग दबे हैं, एम्बुलेंस और बचाव दल भेजो", 262, False),
            ("en", "RT @sim_user_52: Old building collapsed near Fancy Bazaar, Guwahati. People under debris, send ambulance and rescue team!", 260, False),
            ("en", "NDRF teams deployed in Guwahati and Morigaon. Control room numbers have been issued.", 250, False),
            ("pa", "ਐਨਡੀਆਰਐਫ ਦੀਆਂ ਟੀਮਾਂ ਗੁਹਾਟੀ ਵਿੱਚ ਤੈਨਾਤ ਕੀਤੀਆਂ ਗਈਆਂ ਹਨ", 245, False),
            ("en", "Morigaon: 12 houses collapsed in two villages, around 40 people homeless, need tents and blankets tonight.", 240, False),
            ("hi", "मोरीगांव में 20 परिवार बेघर हो गए हैं, तंबू और कंबल की तुरंत जरूरत है", 235, False),
            ("en", "Temple wall collapsed in Jorhat, many injured, ambulances needed urgently.", 230, False),
            ("en", "Relief camp at a school in Guwahati has 150 beds and hot meals for families who cannot return home.", 220, False),
            ("pa", "ਮੈਡੀਕਲ ਕੈਂਪ ਗੁਹਾਟੀ ਵਿੱਚ ਲੱਗਿਆ ਹੈ, ਡਾਕਟਰ ਅਤੇ ਦਵਾਈਆਂ ਮੁਫ਼ਤ ਮਿਲ ਰਹੀਆਂ ਹਨ", 215, False),
            ("en", "We have 3 ambulances and 2 doctors ready at Shillong, can reach Guwahati in 2 hours. Call us.", 210, False),
            ("hi", "जोरहाट में 5.2 तीव्रता का झटका, कोई नुकसान की खबर नहीं", 200, False),
            ("en", "Power cut across parts of Guwahati since the quake, hospitals running on generators. Need diesel for generators at the civil hospital.", 190, False),
            ("en", "Landslide on the road to Shillong after tremors, vehicles stuck. Traffic stopped.", 180, False),
            ("en", "Death toll rises to 7 in Assam after the earthquake, police said. Rescue operations continue.", 170, False),
            ("hi", "असम भूकंप में मृतकों की संख्या 7 हुई, प्रशासन ने बताया", 165, False),
            ("en", "Is the earthquake coming again?? Everyone is sleeping on the road in Silchar. Scared.", 150, False),
            ("en", "Best momos in town, you must try!", 140, False),
            ("en", "The new phone's battery is a total disaster, don't buy it", 135, False),
            ("pa", "ਅਸਾਮ ਵਿੱਚ ਭੂਚਾਲ ਤੋਂ ਬਾਅਦ ਸਕੂਲ ਬੰਦ ਰਹਿਣਗੇ, ਪ੍ਰਸ਼ਾਸਨ ਨੇ ਐਲਾਨ ਕੀਤਾ", 130, False),
            # stream
            ("en", "Elderly woman trapped under a collapsed wall in Dhemaji, family can hear her. Please send rescue team, no equipment here.", 28, True),
            ("hi", "डिब्रूगढ़ में मकान गिर गया है, 4 लोग फंसे हैं, बचाओ बचाओ", 22, True),
            ("en", "Food and water packets being distributed at Guwahati railway station by our volunteers, free for everyone.", 14, True),
            ("pa", "ਗੁਹਾਟੀ ਵਿੱਚ ਪੀਣ ਵਾਲਾ ਪਾਣੀ ਨਹੀਂ ਹੈ, ਬੱਚੇ ਪਿਆਸੇ ਹਨ, ਤੁਰੰਤ ਮਦਦ ਕਰੋ", 8, True),
        ],
    },
    "fire": {
        "title": "Urban fires (simulated)",
        "posts": [
            ("en", "Fire at a chemical godown in Thane, thick smoke across the area. Residents asked to stay indoors.", 200, False),
            ("hi", "ठाणे में केमिकल गोदाम में आग, पूरे इलाके में धुआं, लोगों को घर में रहने की सलाह", 198, False),
            ("en", "Fire brigade has brought the blaze under control at the Thane godown, cooling operations continue.", 150, False),
            ("en", "Request: elderly couple stuck on 3rd floor, building on fire in Mumbai Andheri. Fire brigade has not arrived!", 120, False),
            ("hi", "मेरी बिल्डिंग में आग लग गई है मुंबई में, तीसरी मंजिल पर फंसे हैं, बचाओ बचाओ", 118, False),
            ("en", "RT @sim_user_77: Request: elderly couple stuck on 3rd floor, building on fire in Mumbai Andheri. Fire brigade has not arrived!", 117, False),
            ("en", "Sirens ringing, smoke everywhere, people running out of the mall in Mumbai. Is everyone safe??", 110, False),
            ("en", "6 fire engines at the Andheri high-rise, 20 people rescued so far according to officials. Two are in hospital.", 100, False),
            ("pa", "ਮੁੰਬਈ ਵਿੱਚ ਇਮਾਰਤ ਵਿੱਚ ਅੱਗ ਲੱਗ ਗਈ ਹੈ, ਲੋਕ ਅੰਦਰ ਫਸੇ ਹਨ, ਫਾਇਰ ਬ੍ਰਿਗੇਡ ਭੇਜੋ", 95, False),
            ("en", "Burn victims from the Andheri fire need O positive blood donors at the municipal hospital. Please come.", 90, False),
            ("hi", "आज दिल्ली में फैक्ट्री में धमाका और आग, 8 मजदूर घायल, एम्बुलेंस मौके पर पहुंची", 80, False),
            ("en", "Factory blast in Noida, flames visible from highway. Fire tenders on the way. Avoid the sector 63 road.", 75, False),
            ("en", "No casualties reported after the fire in the Delhi factory, police said. Cause under investigation.", 70, False),
            ("en", "We are giving free water and ORS to firefighters and residents near the Andheri site. Volunteers welcome.", 60, False),
            ("pa", "ਦਿੱਲੀ ਵਿੱਚ ਫੈਕਟਰੀ ਵਿੱਚ ਧਮਾਕਾ ਅਤੇ ਅੱਗ, 8 ਮਜ਼ਦੂਰ ਜ਼ਖਮੀ, ਐਂਬੂਲੈਂਸਾਂ ਮੌਕੇ 'ਤੇ ਪਹੁੰਚੀਆਂ", 55, False),
            ("en", "Short circuit suspected in the Noida blaze, shops damaged. Traders say losses are heavy.", 50, False),
            ("en", "Hot weather today, drink lots of juice and stay cool", 45, False),
            ("en", "Our startup is on fire this quarter, so proud of the team!", 42, False),
            ("hi", "ऑफर! दिवाली सेल में सब कुछ आधे दाम पर", 40, False),
            # stream
            ("en", "Mumbai Kurla slum fire spreading fast, 50 families have lost their homes. Need tents, blankets and food urgently!", 26, True),
            ("hi", "कुर्ला में झुग्गियों में आग फैल रही है, बच्चे और बुजुर्ग फंसे हैं, दमकल भेजो", 20, True),
            ("en", "Relief camp opened at a community hall in Kurla with food and mattresses for 100 people.", 12, True),
            ("pa", "ਦਿੱਲੀ ਵਿੱਚ ਅੱਗ ਕਾਰਨ ਸਕੂਲ ਬੰਦ ਰਹਿਣਗੇ, ਪ੍ਰਸ਼ਾਸਨ ਨੇ ਐਲਾਨ ਕੀਤਾ", 6, True),
        ],
    },
}


def all_posts():
    """Yield (scenario, index, lang, text, minutes_ago, streamed) for every simulated post."""
    for key, sc in SCENARIOS.items():
        for i, (lang, text, mins, streamed) in enumerate(sc["posts"]):
            yield key, i, lang, text, mins, streamed
