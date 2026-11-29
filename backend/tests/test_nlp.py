from app.nlp.duplicates import find_duplicate
from app.nlp.language import detect_language
from app.nlp.pipeline import analyze
from app.nlp.textutils import normalize_for_duplicates


def test_language_detection():
    assert detect_language("Please send help to the flood area").code == "en"
    assert detect_language("लुधियाना में बाढ़ आई है").code == "hi"
    assert detect_language("ਲੁਧਿਆਣਾ ਵਿੱਚ ਹੜ੍ਹ ਆਇਆ ਹੈ").code == "pa"


def test_english_rescue_request():
    a = analyze("SOS! 12 people trapped on roof in Ludhiana, water rising fast. Need boat urgently")
    assert a.is_relevant and a.category == "rescue_request"
    assert a.disaster_type == "flood" and a.urgency == "critical"
    assert a.primary_location["name"] == "Ludhiana" and a.primary_location["lat"] == 30.9010
    assert {"boat", "rescue"} <= {n["type"] for n in a.needs}
    assert a.affected_count == 12


def test_hindi_rescue_request():
    a = analyze("लुधियाना में 20 लोग छत पर फंसे हैं, बच्चे और बुजुर्ग हैं, कृपया बचाओ")
    assert a.language == "hi" and a.category == "rescue_request" and a.urgency == "critical"
    assert a.primary_location["name"] == "Ludhiana" and a.affected_count == 20


def test_punjabi_rescue_request():
    a = analyze("ਜਲੰਧਰ ਵਿੱਚ ਹੜ੍ਹ ਕਾਰਨ 30 ਪਰਿਵਾਰ ਫਸੇ ਹਨ, ਖਾਣਾ ਅਤੇ ਪੀਣ ਵਾਲਾ ਪਾਣੀ ਚਾਹੀਦਾ ਹੈ")
    assert a.language == "pa" and a.category == "rescue_request" and a.disaster_type == "flood"
    assert a.primary_location["name"] == "Jalandhar" and a.affected_count == 30
    assert {"food", "water"} <= {n["type"] for n in a.needs}


def test_resource_offer_is_low_urgency():
    a = analyze("Free food packets and drinking water available at gurdwara in Amritsar for flood victims")
    assert a.category == "resource_offer" and a.urgency == "low"
    assert {"food", "water"} <= {n["type"] for n in a.needs}


def test_irrelevant_posts_are_filtered():
    for t in ["Fire sale! 50% off all shoes this weekend", "Watching a great movie tonight",
              "ਇਹ ਫਿਲਮ ਤਾਂ ਪੂਰੀ ਆਫ਼ਤ ਸੀ, ਪੈਸੇ ਬਰਬਾਦ", "ऑफर! दिवाली सेल में सब कुछ आधे दाम पर"]:
        assert not analyze(t).is_relevant, t


def test_unknown_place_has_no_coordinates():
    a = analyze("Need medicines in Hamirpur village near the river, flood water everywhere")
    unresolved = [l for l in a.locations if l["name"] == "Hamirpur"]
    assert unresolved and unresolved[0]["lat"] is None and unresolved[0]["precision"] == "unresolved"


def test_casualty_negation_and_count():
    assert not analyze("No casualties reported after the fire in Delhi factory").casualty_mentioned
    a = analyze("Earthquake of magnitude 5.8 hits near Guwahati, 3 dead according to officials")
    assert a.casualty_mentioned and a.casualty_count == 3 and a.disaster_type == "earthquake"


def test_state_level_location_is_marked_approximate():
    a = analyze("IMD issues red alert for heavy rain in Kerala. Schools closed.")
    assert a.primary_location["name"] == "Kerala" and a.primary_location["precision"] == "state"


def test_exact_and_near_duplicates():
    a = normalize_for_duplicates("SOS 12 people trapped on roof in Ludhiana need boat")
    b = normalize_for_duplicates("RT @x: SOS 12 people trapped on roof in Ludhiana need boat https://t.co/1")
    assert find_duplicate(b, [(1, a, frozenset())], 0.55)[0] == 1


def test_similar_text_with_different_place_is_not_duplicate():
    a = normalize_for_duplicates("12 people trapped on the roof in Patna, please send a boat")
    b = normalize_for_duplicates("12 people trapped on the roof in Ludhiana, please send a boat")
    assert find_duplicate(b, [(1, a, frozenset({"Patna"}))], 0.55, frozenset({"Ludhiana"})) is None
