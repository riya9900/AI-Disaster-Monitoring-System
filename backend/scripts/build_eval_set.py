"""Builds app/data/eval_set.json - the hand-labelled evaluation set.

Every post below was written and labelled by hand (not generated from the
training templates).  Labels follow these rules:

* category      rescue_request = asks for help; resource_offer = offers help/resources;
                general_update = news/alerts/status; irrelevant = not an emergency post
* disaster_type flood | earthquake | fire | landslide | storm | other  ("other" also when no hazard is named)
* urgency       critical = immediate danger to life; high = injured/vulnerable people, severe warnings,
                deaths; medium = ordinary need or notable warning; low = offers and minor news
* locations     place names written in the post (canonical English spelling)
* needs         resource types mentioned (food, water, medicine, medical_team, shelter, rescue, boat,
                clothing, transport, power)
* affected      number of people explicitly stated (None if not stated)
* casualty      True when deaths / missing people are mentioned (not negated)

Run:  python scripts/build_eval_set.py
"""
import json
from pathlib import Path

R, O, U, X = "rescue_request", "resource_offer", "general_update", "irrelevant"


def p(text, lang, cat, dtype=None, urg=None, locs=(), needs=(), affected=None, casualty=False):
    return {"text": text, "lang": lang, "relevant": cat != X, "category": cat, "disaster_type": dtype, "urgency": urg,
            "locations": list(locs), "needs": sorted(needs), "affected": affected, "casualty": casualty}


POSTS = [
    # ------------------------------------------------------------------ English
    p("Water has entered our ground floor in Patna. 6 of us are on the first floor with a 2 year old. Please send a boat asap", "en", R, "flood", "high", ["Patna"], ["boat"], 6),
    p("Cloudburst near Kedarnath, several pilgrims reported missing. NDRF team has reached the spot", "en", U, "flood", "high", ["Kedarnath"], ["rescue"], None, True),
    p("Our gurdwara in Jalandhar is serving langar and has space for 200 people. Come with kids and elderly", "en", O, "other", "low", ["Jalandhar"], ["food", "shelter"], 200),
    p("Magnitude 6.1 quake jolts Imphal. Buildings cracked, people out on the streets. No injuries reported so far", "en", U, "earthquake", "medium", ["Imphal"], []),
    p("Request: elderly couple stuck on 3rd floor, building on fire in Delhi Karol Bagh. Fire brigade has not arrived", "en", R, "fire", "critical", ["Delhi"], ["rescue"]),
    p("Relief camp at St Mary's School Kochi has 150 beds and hot meals for those displaced by the landslide", "en", O, "landslide", "low", ["Kochi"], ["food", "shelter"]),
    p("Heavy rain forecast for Chennai, Cuddalore and Nagapattinam for the next 48 hrs. IMD advisory says avoid travel", "en", U, "storm", "medium", ["Chennai", "Cuddalore", "Nagapattinam"], []),
    p("Day 3 and still no drinking water or electricity in Muzaffarpur flood relief camp. People are falling sick. Need ORS and a doctor", "en", R, "flood", "high", ["Muzaffarpur"], ["water", "power", "medicine", "medical_team", "shelter"]),
    p("Anyone know a good plumber in Pune? Water pipe burst in my kitchen", "en", X),
    p("That finale was an absolute disaster, cannot believe they ended it like that", "en", X),
    p("Fire at a chemical godown in Surat, thick smoke across the area. Residents asked to stay indoors", "en", U, "fire", "medium", ["Surat"], []),
    p("My brother is missing since the landslide in Chamoli. Last seen near the bridge. Please share", "en", R, "landslide", "high", ["Chamoli"], [], None, True),
    p("Boats available in Darbhanga, 4 motorboats with trained rowers. Call the volunteers on the helpline", "en", O, "other", "low", ["Darbhanga"], ["boat"]),
    p("Roads to Manali closed after landslide near Mandi, 200 tourists stranded, army has sent trucks", "en", U, "landslide", "high", ["Manali", "Mandi"], ["rescue", "transport"], 200),
    p("We have no food since morning in Guwahati, water up to knee level. 15 families. Please send food packets", "en", R, "flood", "high", ["Guwahati"], ["food"], 15),
    p("Cyclone landfall expected near Puri by evening. Fishermen advised not to venture into the sea. 2 lakh people being shifted", "en", U, "storm", "high", ["Puri"], [], 200000),
    p("Tractors and diesel available for villagers of Fazilka who want to move to higher ground", "en", O, "other", "low", ["Fazilka"], ["transport"]),
    p("A 9 month old baby with fever, no medicines left and roads blocked by landslide in Uttarkashi. Please help", "en", R, "landslide", "high", ["Uttarkashi"], ["medicine"]),
    p("3 labourers killed as wall collapses at construction site in Ahmedabad, police registered a case", "en", U, "other", "high", ["Ahmedabad"], [], 3, True),
    p("Flood water receding in Ludhiana but many houses still damaged. Distribution of ration kits starts tomorrow at the town hall", "en", U, "flood", "low", ["Ludhiana"], ["food", "shelter"]),
    p("Sirens ringing, smoke everywhere, people running out of the mall in Hyderabad. Is everyone safe??", "en", U, "fire", "high", ["Hyderabad"], []),
    p("Please RT: need O negative blood donors at Civil Hospital Shimla for landslide victims", "en", R, "landslide", "high", ["Shimla"], ["medical_team"]),
    p("Hi all, Diwali sale at our store, 20% off on lamps and lights", "en", X),
    p("Lol my phone fell in the flood of water at the beach today", "en", X),
    p("Lightning struck two cows in a village near Gaya last night, farmers are worried. No human casualties", "en", U, "storm", "low", ["Gaya"], []),
    p("A team of 12 doctors and 3 ambulances is ready at Srinagar for flood relief. Call the control room", "en", O, "flood", "low", ["Srinagar"], ["medical_team"]),
    p("Temple wall collapsed in Nagpur during a stampede, many injured, ambulances needed urgently", "en", R, "other", "critical", ["Nagpur"], ["medical_team"]),
    p("Heatwave alert in Rajasthan: temperatures cross 47C. Avoid going out between 12 and 4", "en", U, "other", "medium", ["Rajasthan"], []),
    p("We lost everything in the flood in Cuddalore. Kids need clothes and blankets, we are staying under a tarpaulin", "en", R, "flood", "high", ["Cuddalore"], ["clothing", "shelter"]),
    p("The dam gates were opened at 4pm. Villages downstream of Rupnagar please move to safer places", "en", U, "flood", "high", ["Rupnagar"], []),
    # ------------------------------------------------------------------ Hindi
    p("पटना के राजेंद्र नगर में घरों में पानी घुस गया है, छत पर 10 लोग हैं, नाव भेजिए", "hi", R, "flood", "critical", ["Patna"], ["boat"], 10),
    p("देहरादून में भारी बारिश से सड़कें बंद, प्रशासन ने स्कूलों की छुट्टी घोषित की", "hi", U, "storm", "low", ["Dehradun"], []),
    p("हम 50 परिवारों के लिए खाना और कंबल बांट रहे हैं, शिविर गुरुद्वारा साहिब अमृतसर में है", "hi", O, "other", "low", ["Amritsar"], ["food", "clothing", "shelter"], 50),
    p("बुजुर्ग माँ बीमार हैं, दवाई खत्म हो गई है और गांव में पानी भरा है, मुजफ्फरपुर, कृपया मदद करें", "hi", R, "flood", "high", ["Muzaffarpur"], ["medicine"]),
    p("मेरी बिल्डिंग में आग लग गई है, तीसरी मंजिल पर फंसे हैं, बचाओ बचाओ", "hi", R, "fire", "critical", [], ["rescue"]),
    p("शिमला में भूस्खलन से 4 लोगों की मौत, कई घायल, राहत कार्य जारी", "hi", U, "landslide", "high", ["Shimla"], ["medical_team"], 4, True),
    p("बाढ़ में सब कुछ बह गया, खाने और पीने के पानी की बहुत जरूरत है, दरभंगा", "hi", R, "flood", "high", ["Darbhanga"], ["food", "water"]),
    p("यह फिल्म तो बिल्कुल आपदा निकली, पैसे बर्बाद", "hi", X),
    p("भुज में 5.5 तीव्रता का भूकंप आया, लोग घरों से बाहर निकले, कोई नुकसान की खबर नहीं", "hi", U, "earthquake", "low", ["Bhuj"], []),
    p("मोहाली में मेडिकल कैंप लगा है, डॉक्टर और दवाइयां मुफ्त उपलब्ध हैं", "hi", O, "other", "low", ["Mohali"], ["medical_team", "medicine"]),
    p("सरकार ने बाढ़ प्रभावित जिलों के लिए राहत पैकेज की घोषणा की", "hi", U, "flood", "low", [], []),
    p("जालंधर में नदी का जलस्तर बढ़ रहा है, निचले इलाकों के लोग सुरक्षित स्थान पर जाएं", "hi", U, "flood", "medium", ["Jalandhar"], []),
    p("आज दिल्ली में तेज आंधी और ओलावृष्टि, कई पेड़ गिरे", "hi", U, "storm", "low", ["Delhi"], []),
    p("कृपया हमें एम्बुलेंस भेजें, बस पलट गई है, कई यात्री घायल हैं, लुधियाना हाईवे", "hi", R, "other", "high", ["Ludhiana"], ["medical_team"]),
    p("चेन्नई में बिजली गुल है और पानी भरा है, जनरेटर और पीने का पानी चाहिए", "hi", R, "flood", "medium", ["Chennai"], ["power", "water"]),
    p("हमारा एनजीओ नावें और 20 स्वयंसेवक लेकर गुवाहाटी पहुंच गया है", "hi", O, "other", "low", ["Guwahati"], ["boat"]),
    p("कल रात मेरे घर के पास तेज आवाज के साथ धमाका हुआ, धुआं ही धुआं, पुलिस पहुंची", "hi", U, "fire", "medium", [], []),
    p("ऑफर! दिवाली सेल में सब कुछ आधे दाम पर", "hi", X),
    # ------------------------------------------------------------------ Punjabi
    p("ਲੁਧਿਆਣਾ ਦੇ ਪਿੰਡ ਵਿੱਚ ਪਾਣੀ ਭਰ ਗਿਆ ਹੈ, 25 ਲੋਕ ਛੱਤ 'ਤੇ ਫਸੇ ਹਨ, ਕਿਸ਼ਤੀ ਭੇਜੋ", "pa", R, "flood", "critical", ["Ludhiana"], ["boat", "rescue"], 25),
    p("ਮੌਸਮ ਵਿਭਾਗ ਨੇ ਪੰਜਾਬ ਵਿੱਚ ਭਾਰੀ ਮੀਂਹ ਦਾ ਅਲਰਟ ਜਾਰੀ ਕੀਤਾ ਹੈ", "pa", U, "storm", "medium", ["Punjab"], []),
    p("ਅੰਮ੍ਰਿਤਸਰ ਦੇ ਗੁਰਦੁਆਰੇ ਵਿੱਚ ਲੰਗਰ ਅਤੇ ਰਹਿਣ ਦਾ ਪ੍ਰਬੰਧ ਹੈ, ਸਾਰੇ ਹੜ੍ਹ ਪੀੜਤ ਆ ਸਕਦੇ ਹਨ", "pa", O, "flood", "low", ["Amritsar"], ["food", "shelter"]),
    p("ਸਾਡੇ ਪਿੰਡ ਵਿੱਚ ਪੀਣ ਵਾਲਾ ਪਾਣੀ ਨਹੀਂ ਹੈ, ਬੱਚੇ ਬਿਮਾਰ ਹਨ, ਗੁਰਦਾਸਪੁਰ, ਕਿਰਪਾ ਕਰਕੇ ਮਦਦ ਕਰੋ", "pa", R, "other", "high", ["Gurdaspur"], ["water"]),
    p("ਇਮਾਰਤ ਵਿੱਚ ਅੱਗ ਲੱਗ ਗਈ ਹੈ, ਲੋਕ ਅੰਦਰ ਫਸੇ ਹਨ, ਫਾਇਰ ਬ੍ਰਿਗੇਡ ਭੇਜੋ, ਪਟਿਆਲਾ", "pa", R, "fire", "critical", ["Patiala"], ["rescue"]),
    p("ਭੂਚਾਲ ਦੇ ਝਟਕੇ ਸ਼੍ਰੀਨਗਰ ਵਿੱਚ ਮਹਿਸੂਸ ਕੀਤੇ ਗਏ, ਲੋਕ ਘਰਾਂ ਤੋਂ ਬਾਹਰ ਨਿਕਲੇ", "pa", U, "earthquake", "low", ["Srinagar"], []),
    p("ਫਿਰੋਜ਼ਪੁਰ ਵਿੱਚ ਸਤਲੁਜ ਦਾ ਪਾਣੀ ਦਾ ਪੱਧਰ ਖ਼ਤਰੇ ਦੇ ਨਿਸ਼ਾਨ ਤੋਂ ਉੱਪਰ, ਪਿੰਡ ਖਾਲੀ ਕਰਵਾਏ ਜਾ ਰਹੇ ਹਨ", "pa", U, "flood", "high", ["Ferozepur"], []),
    p("ਮੈਡੀਕਲ ਕੈਂਪ ਮੋਗਾ ਵਿੱਚ ਲੱਗਿਆ ਹੈ, ਡਾਕਟਰ ਅਤੇ ਦਵਾਈਆਂ ਮੁਫ਼ਤ ਮਿਲ ਰਹੀਆਂ ਹਨ", "pa", O, "other", "low", ["Moga"], ["medical_team", "medicine"]),
    p("ਸਾਨੂੰ ਕੰਬਲ ਅਤੇ ਤਰਪਾਲਾਂ ਚਾਹੀਦੀਆਂ ਹਨ, ਘਰ ਡਿੱਗ ਗਏ ਹਨ, ਰੂਪਨਗਰ", "pa", R, "other", "medium", ["Rupnagar"], ["clothing", "shelter"]),
    p("ਇਹ ਫਿਲਮ ਤਾਂ ਪੂਰੀ ਆਫ਼ਤ ਸੀ, ਪੈਸੇ ਬਰਬਾਦ", "pa", X),
    p("ਹੜ੍ਹ ਕਾਰਨ 3 ਲੋਕਾਂ ਦੀ ਮੌਤ, ਪ੍ਰਸ਼ਾਸਨ ਨੇ ਮੁਆਵਜ਼ੇ ਦਾ ਐਲਾਨ ਕੀਤਾ", "pa", U, "flood", "high", [], [], 3, True),
    p("ਬਠਿੰਡਾ ਵਿੱਚ ਗੜੇਮਾਰੀ ਨਾਲ ਫ਼ਸਲਾਂ ਦਾ ਨੁਕਸਾਨ, ਕਿਸਾਨ ਮੁਆਵਜ਼ੇ ਦੀ ਮੰਗ ਕਰ ਰਹੇ ਹਨ", "pa", U, "storm", "low", ["Bathinda"], []),
    p("ਅਸੀਂ ਟਰੈਕਟਰ ਅਤੇ ਟਰੱਕ ਲੈ ਕੇ ਕਪੂਰਥਲਾ ਪਹੁੰਚ ਗਏ ਹਾਂ, ਲੋਕਾਂ ਨੂੰ ਸੁਰੱਖਿਅਤ ਥਾਂ ਲਿਜਾਣ ਲਈ ਤਿਆਰ", "pa", O, "other", "low", ["Kapurthala"], ["transport"]),
    p("ਮੇਰੀ ਮਾਂ ਨੂੰ ਇਨਸੁਲਿਨ ਚਾਹੀਦੀ ਹੈ, ਸੜਕਾਂ ਬੰਦ ਹਨ, ਪਠਾਨਕੋਟ, ਤੁਰੰਤ ਮਦਦ ਕਰੋ", "pa", R, "other", "high", ["Pathankot"], ["medicine"]),
    p("ਅੱਜ ਮੈਚ ਵਿੱਚ ਭਾਰਤ ਨੇ ਧਮਾਕੇਦਾਰ ਜਿੱਤ ਹਾਸਲ ਕੀਤੀ", "pa", X),
    p("ਜਲੰਧਰ ਵਿੱਚ ਬਿਜਲੀ ਬੰਦ ਹੈ ਅਤੇ ਪਾਣੀ ਭਰਿਆ ਹੈ, ਜਨਰੇਟਰ ਚਾਹੀਦਾ ਹੈ", "pa", R, "flood", "medium", ["Jalandhar"], ["power"]),
    p("ਹਿਮਾਚਲ ਵਿੱਚ ਜ਼ਮੀਨ ਖਿਸਕਣ ਕਾਰਨ ਹਾਈਵੇ ਬੰਦ, ਪ੍ਰਸ਼ਾਸਨ ਮਲਬਾ ਹਟਾ ਰਿਹਾ ਹੈ", "pa", U, "landslide", "low", ["Himachal Pradesh"], []),
    p("ਮੋਹਾਲੀ ਵਿੱਚ ਫੈਕਟਰੀ ਵਿੱਚ ਧਮਾਕਾ ਅਤੇ ਅੱਗ, 8 ਮਜ਼ਦੂਰ ਜ਼ਖਮੀ, ਐਂਬੂਲੈਂਸਾਂ ਮੌਕੇ 'ਤੇ ਪਹੁੰਚੀਆਂ", "pa", U, "fire", "high", ["Mohali"], ["medical_team"], 8),
    # ------------------------------------------------------------------ Romanised Hindi ("Hinglish")
    p("Bhai Ludhiana mein bahut paani bhar gaya hai, ghar mein fase hue hain, jaldi bachao", "hi", R, "flood", "critical", ["Ludhiana"], ["rescue"]),
    p("Amritsar mein langar chal raha hai, khana aur peene ka paani free hai sabke liye", "hi", O, "other", "low", ["Amritsar"], ["food", "water"]),
]

for i, row in enumerate(POSTS, 1):
    row["id"] = f"E{i:03d}"

# (text_a, text_b, is_duplicate)
DUP_PAIRS = [
    ("SOS 12 people trapped on roof in Ludhiana water rising need boat",
     "RT @helpdesk: SOS 12 people trapped on roof in Ludhiana water rising need boat https://t.co/abc123", True),
    ("Free food and drinking water available at Gurdwara Sahib in Amritsar for flood victims",
     "Free food & drinking water available at Gurdwara Sahib Amritsar for flood victims!!", True),
    ("लुधियाना में 20 लोग छत पर फंसे हैं, कृपया बचाओ", "लुधियाना में 20 लोग छत पर फंसे हैं, कृपया बचाओ 🙏 #बाढ़", True),
    ("ਜਲੰਧਰ ਵਿੱਚ ਹੜ੍ਹ ਕਾਰਨ 30 ਪਰਿਵਾਰ ਫਸੇ ਹਨ, ਖਾਣਾ ਚਾਹੀਦਾ ਹੈ", "ਜਲੰਧਰ ਵਿੱਚ ਹੜ੍ਹ ਕਾਰਨ 30 ਪਰਿਵਾਰ ਫਸੇ ਹਨ ਖਾਣਾ ਚਾਹੀਦਾ ਹੈ!!", True),
    ("Need boat urgently, 20 people trapped in Ludhiana", "Free food available in Ludhiana for 20 families", False),
    ("12 people trapped on the roof in Patna, please send a boat", "12 people trapped on the roof in Ludhiana, please send a boat", False),
    ("Earthquake of magnitude 5.8 hits near Guwahati", "Magnitude 5.8 earthquake strikes near Guwahati", True),
    ("Earthquake of magnitude 5.8 hits near Guwahati", "Earthquake of magnitude 4.1 hits near Imphal", False),
    ("IMD issues red alert for heavy rain in Kerala, schools closed", "@newsdesk IMD issues red alert for heavy rain in Kerala, schools closed", True),
    ("पटना में बाढ़ से हालात खराब, राहत शिविर शुरू", "दिल्ली में आग लगने से कई दुकानें जलीं", False),
    ("Medical camp open in Moga with free medicines and doctors", "Dam gates opened at Bhakra, villagers asked to move to higher ground", False),
    ("Please help, family stranded in Muzaffarpur flood, no food since two days", "Please help!! Family stranded in Muzaffarpur flood no food since two days", True),
]

out = Path(__file__).resolve().parent.parent / "app" / "data" / "eval_set.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"posts": POSTS, "duplicate_pairs": [{"a": a, "b": b, "is_duplicate": d} for a, b, d in DUP_PAIRS]},
                          ensure_ascii=False, indent=1), encoding="utf-8")
print(f"wrote {out} - {len(POSTS)} posts, {len(DUP_PAIRS)} duplicate pairs")
